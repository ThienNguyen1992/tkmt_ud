"""GSS-QWL: dự đoán ý định tìm việc mới (TRYNEWJB) ở người làm thuê, 2002/2006/2010/2014.
Chạy: PYTHONIOENCODING=utf8 python -I final_analysis.py > run_out.txt"""
import site, sys
sys.path.append(site.getusersitepackages())
sys.stdout.reconfigure(encoding="utf8")  # python -I bỏ qua PYTHONIOENCODING
import time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED, T0 = 42, time.time()
YEARS = [2002, 2006, 2010, 2014]

# Thang 1 chữ số: mã thiếu 0/8/9. TRYNWJBR (mã đảo của nhãn) và các biến đảo *R khác không được dùng.
ORDINAL = """satjob1 jobfind1 chngtme wrkhome famwkoff wkvsfam famvswk learnnew workfast workdiff overwork
knowwhat respect trustman safetywk safefrst teamsafe safehlth proudemp prodctiv wksmooth trdunion wkdecide
toofewwk promteok opdevel hlpequip haveinfo wkfreedm fringeok supcares condemnd promtefr cowrkint jobsecok
suphelp wrktime cowrkhlp manvsemp wkpraise fairearn health1 usedup stress localnum class
mustwork secondwk partteam hvylift handmove rincblls laidoff wkageism wkracism wksexism wkharsex wkharoth
backpain painarms wrkgovt sex born""".split()
NOMINAL = "wrkstat marital race wrktype wrksched waypaid region".split()
NUMERIC = {  # biến số và mã thiếu của nó (bỏ PRESTG80: trống toàn bộ năm 2014)
    "age": [98, 99], "yearsjob": [-1, 98, 99], "educ": [97, 98, 99], "childs": [9], "hrswrk": [98, 99],
    "moredays": [-1, 98, 99], "hrsrelax": [-1, 98, 99], "physhlth": [-1, 98, 99], "mntlhlth": [-1, 98, 99],
    "hlthdays": [-1, 98, 99], "hurtatwk": [-1, 8, 9], "babies": [9], "earnrs": [9],
    "conrinc": [0, 999998, 999999]}
NOM_MISS = {c: [0, 8, 9] for c in NOMINAL} | {"waypaid": [0, 98, 99], "race": [0], "marital": [9], "region": [0]}
FEATS = ORDINAL + list(NUMERIC) + NOMINAL

# ---------- 1. Đọc và làm sạch ----------
with zipfile.ZipFile(Path(__file__).parent / "stata_qwl.zip") as z, z.open("NIOSH-QWL.dta") as f:
    raw = pd.read_stata(f, convert_categoricals=False, columns=["year", "id", "wrkslf", "trynewjb", "wtssall"] + FEATS)
print("1. LÀM SẠCH\nTệp gốc:", raw.shape)
d = raw[raw.year.isin(YEARS)]; print("4 năm:", len(d))
d = d[d.wrkslf == 2]; print("Làm thuê (WRKSLF=2):", len(d))
print("TRYNEWJB (0=không được hỏi, 8=không biết, 9=không trả lời):", d.trynewjb.value_counts().sort_index().to_dict())
d = d[d.trynewjb.isin([1, 2, 3])].reset_index(drop=True)
assert not d.duplicated(["year", "id"]).any()
y = (d.trynewjb <= 2).astype(int)
X = d[FEATS].astype(float)
for c in FEATS:
    X[c] = X[c].mask(X[c].isin(NUMERIC.get(c) or NOM_MISS.get(c) or [0, 8, 9]))
assert X[ORDINAL].max().max() <= 7 and X.age.max() <= 89 and X.yearsjob.min() > 0
miss = X.isna().mean().sort_values(ascending=False)
print(f"Mẫu cuối: {len(d)} người, {len(FEATS)} đặc trưng; tỷ lệ thiếu cao nhất:", miss.head(5).round(3).to_dict())

# ---------- 2. Thống kê được hỏi ----------
def rate(m, name):
    w = d.wtssall[m]
    print(f"{name}: {y[m].sum()}/{m.sum()} = {y[m].mean():.2%} (có trọng số WTSSALL {np.average(y[m], weights=w):.2%})")
print("\n2. THỐNG KÊ MÔ TẢ")
allm = pd.Series(True, index=d.index)
rate(allm, "Tỷ lệ 'có'")
for t in YEARS: rate(d.year == t, f"  năm {t}")
for k, v in {1: "rất hài lòng", 2: "khá hài lòng", 3: "không hài lòng lắm", 4: "rất không hài lòng (Not at all)"}.items():
    rate(X.satjob1 == k, f"SATJOB1={k} {v}")
rate(X.yearsjob < 1, "YEARSJOB < 1 năm (mã 0,25 và 0,75)")
rate(X.yearsjob >= 1, "YEARSJOB >= 1 năm")
print(f"Trung vị tuổi: {X.age.median():.0f} (n={X.age.notna().sum()})")

# ---------- 3. Chia dữ liệu, so sánh mô hình bằng CV trên tập huấn luyện ----------
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=SEED,
                                      stratify=d.year.astype(int).astype(str) + "_" + y.astype(str))
print(f"\n3. CHIA 80/20 phân tầng theo nhãn x năm: train {len(ytr)} ('có' {ytr.mean():.2%}), test {len(yte)} ('có' {yte.mean():.2%})")
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

def prep():
    num = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", min_frequency=20))
    return ColumnTransformer([("num", num, ORDINAL + list(NUMERIC)), ("cat", cat, NOMINAL)])
only_sat = ColumnTransformer([("s", SimpleImputer(strategy="median"), ["satjob1"])])
models = {
    "Mốc đoán lớp đa số": (make_pipeline(prep(), DummyClassifier()), {}),
    "Logistic chỉ SATJOB1": (make_pipeline(only_sat, LogisticRegression()), {}),
    "Logistic L2": (make_pipeline(prep(), LogisticRegression(max_iter=3000)),
                    {"logisticregression__C": [.001, .003, .01, .03, .1, 1]}),
    "Random Forest": (make_pipeline(prep(), RandomForestClassifier(400, max_features="sqrt", random_state=SEED, n_jobs=-1)),
                      {"randomforestclassifier__min_samples_leaf": [3, 8, 15]}),
    "HistGradientBoosting": (make_pipeline(HistGradientBoostingClassifier(
                                 categorical_features=[c in NOMINAL for c in FEATS], early_stopping=False, random_state=SEED)),
                             {"histgradientboostingclassifier__learning_rate": [.03, .06],
                              "histgradientboostingclassifier__max_iter": [100, 200],
                              "histgradientboostingclassifier__max_leaf_nodes": [6, 15]}),
}
def scores(yt, p, t):
    h = p >= t
    return dict(nguong=t, acc=accuracy_score(yt, h), precision=precision_score(yt, h, zero_division=0),
                recall=recall_score(yt, h), F1=f1_score(yt, h), AUC=roc_auc_score(yt, p))
rows, fitted = [], {}
for name, (pipe, grid) in models.items():
    g = GridSearchCV(pipe, grid, scoring="roc_auc", cv=cv).fit(Xtr, ytr)
    m = g.best_estimator_
    oof = cross_val_predict(m, Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
    pr, rc, th = precision_recall_curve(ytr, oof)
    t = th[np.argmax((2 * pr * rc / np.maximum(pr + rc, 1e-9))[:-1])]
    p = m.predict_proba(Xte)[:, 1]
    fitted[name] = (m, p, t, g.best_score_)
    print(f"  {name}: CV AUC {g.best_score_:.4f} ± {g.cv_results_['std_test_score'][g.best_index_]:.4f}  {g.best_params_}")
    rows += [dict(model=name, **scores(yte, p, .5)), dict(model=name, **scores(yte, p, t))]
print("\n4. KẾT QUẢ TẬP KIỂM TRA (dòng 1: ngưỡng 0,5; dòng 2: ngưỡng tối đa F1 chọn từ dự đoán ngoài-fold của train)")
print(pd.DataFrame(rows).round(3).to_string(index=False))

best = max(fitted, key=lambda k: fitted[k][3])
m, p, t, _ = fitted[best]
print(f"\nMÔ HÌNH CHỌN (theo CV AUC, không nhìn tập kiểm tra): {best}")
for th in (.5, t): print(f"  ngưỡng {th:.3f} ma trận nhầm lẫn [[TN FP][FN TP]] = {confusion_matrix(yte, p >= th).tolist()}")
rng, yv = np.random.default_rng(SEED), yte.to_numpy()
idx = [rng.integers(0, len(yv), len(yv)) for _ in range(1000)]
bs = pd.DataFrame([scores(yv[i], p[i], .5) for i in idx])
print("  KTC 95% bootstrap, ngưỡng 0,5:", {c: bs[c].quantile([.025, .975]).round(3).tolist() for c in ["acc", "recall", "F1", "AUC"]})

# ---------- 5. Đặc trưng quan trọng ----------
pi = permutation_importance(m, Xte, yte, scoring="roc_auc", n_repeats=15, random_state=SEED)
imp = pd.DataFrame({"giam_AUC": pi.importances_mean, "sd": pi.importances_std}, index=FEATS).nlargest(12, "giam_AUC")
print("\n5. HOÁN VỊ trên tập kiểm tra\n" + imp.round(4).to_string())
lr = fitted["Logistic L2"][0]
co = pd.Series(lr[-1].coef_[0], lr[0].get_feature_names_out())
print("Hệ số logistic chuẩn hóa lớn nhất (theo trị tuyệt đối)\n" + co.loc[co.abs().nlargest(12).index].round(3).to_string())

# ---------- 6. Độ vững ----------
print("\n6. ĐỘ VỮNG")
tr = d.year < 2014
q = clone(m).fit(X[tr], y[tr]).predict_proba(X[~tr])[:, 1]
print("Train 2002-2010, test 2014:", {k: round(float(v), 3) for k, v in scores(y[~tr], q, .5).items()})
# Đặt SATJOB1 thành hằng số = xóa thông tin của nó mà giữ nguyên pipeline
Xn, Xm = Xtr.assign(satjob1=2.0), Xte.assign(satjob1=2.0)
print("Bỏ thông tin SATJOB1:", {k: round(float(v), 3) for k, v in scores(yte, clone(m).fit(Xn, ytr).predict_proba(Xm)[:, 1], .5).items()})
print(f"\nThời gian: {time.time() - T0:.0f} giây")
