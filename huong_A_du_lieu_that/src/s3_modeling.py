"""Giai đoạn 3 (hướng A): pipeline, so sánh mô hình bằng kiểm tra chéo, tinh chỉnh, chấm test một lần.

Chạy:  python -m src.s3_modeling              (dùng kết quả tinh chỉnh đã lưu, khoảng 15 giây)
       python -m src.s3_modeling --refresh-tuning   (tính lại tinh chỉnh + nested CV, khoảng 8 phút)

Trình tự (tập test chỉ được đọc ở bước cuối, sau khi mô hình đã được chọn bằng dữ liệu train):
  1. So sánh mô hình ngây thơ + 3 mô hình bằng CV lặp trên train (bộ đặc trưng chính và bộ có cột rò rỉ).
  2. Tinh chỉnh siêu tham số bằng RandomizedSearchCV; ước lượng không thiên lệch bằng nested CV.
  3. Chọn mô hình theo quy tắc cố định (khai báo ở `select_final`), huấn luyện lại trên toàn train.
  4. Chấm tập test đúng một lần.
"""

from __future__ import annotations

import json
import os
import sys
import time
import warnings

os.environ.setdefault("PYTHONWARNINGS", "ignore::FutureWarning")  # các tiến trình con của joblib cũng im lặng

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    confusion_matrix,
    f1_score,
    make_scorer,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RandomizedSearchCV, RepeatedStratifiedKFold, StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from src.common import (
    BINARY_COLS,
    BINARY_LEVELS,
    FEATURE_COLS,
    FIGURES_DIR,
    ID_COL,
    NOMINAL_COLS,
    NUMERIC_COLS,
    ORDINAL_CATEGORIES,
    RANDOM_STATE,
    TABLES_DIR,
    ensure_output_dirs,
)
from src.s2_clean_eda import load_clean_split, split_xy

OUTPUTS_MODELS_DIR = TABLES_DIR.parent / "models"

# Cột loại khỏi mô hình chính: hiệu (Years_Experience − Years_experience_lastorganization) khác 0
# thì CHẮC CHẮN là Yes (xem docs/giai_doan_3.md, mục 1). Vẫn chạy bản có cột này để đo mức thổi phồng.
LEAKY_COL = "Years_experience_lastorganization"
FEATURE_SETS = {
    "chính (bỏ Q7)": [c for c in FEATURE_COLS if c != LEAKY_COL],
    "có Q7 (rò rỉ)": list(FEATURE_COLS),
}
PRIMARY = "chính (bỏ Q7)"

CV_SPLITS, CV_REPEATS = 5, 3
N_ITER_SEARCH = 20
TIE_TOLERANCE = 0.005  # chênh F1 nhỏ hơn mức này coi là hòa -> chọn mô hình đơn giản hơn
COMPLEXITY = {"Hồi quy logistic": 0, "Boosting (HGB)": 1, "Rừng ngẫu nhiên": 2}

SCORING = {
    "f1": make_scorer(f1_score, zero_division=0),
    "recall": make_scorer(recall_score, zero_division=0),
    "precision": make_scorer(precision_score, zero_division=0),
    "roc_auc": "roc_auc",
    "accuracy": "accuracy",
}
METRICS = list(SCORING)


# ----------------------------------------------------------------------------- pipeline
def _encoded_branch(categories: list[list[str]]) -> Pipeline:
    """Mã hóa thứ bậc/nhị phân; mức lạ ở dữ liệu mới -> NaN -> điền mức phổ biến nhất của train."""
    return Pipeline([
        ("enc", OrdinalEncoder(categories=categories, handle_unknown="use_encoded_value", unknown_value=np.nan)),
        ("imp", SimpleImputer(strategy="most_frequent")),
        ("sc", StandardScaler()),
    ])


def make_preprocessor(features: list[str]) -> ColumnTransformer:
    num = [c for c in NUMERIC_COLS if c in features]
    ordinal = [c for c in ORDINAL_CATEGORIES if c in features]
    binary = [c for c in BINARY_COLS if c in features]
    nominal = [c for c in NOMINAL_COLS if c in features]
    assert set(num + ordinal + binary + nominal) == set(features), "có đặc trưng chưa được xếp nhóm"
    return ColumnTransformer(
        [
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
            ("ord", _encoded_branch([ORDINAL_CATEGORIES[c] for c in ordinal]), ordinal),
            ("bin", _encoded_branch([BINARY_LEVELS[c] for c in binary]), binary),
            ("nom", Pipeline([
                ("imp", SimpleImputer(strategy="most_frequent")),
                # mức hiếm (< 10 phiếu trong dữ liệu huấn luyện của fold) gộp thành một cột "infrequent"
                ("oh", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10, sparse_output=False)),
            ]), nominal),
        ],
        remainder="drop",
    )


def make_models() -> dict[str, object]:
    return {
        "Ngây thơ (luôn đoán No)": DummyClassifier(strategy="most_frequent"),
        "Ngây thơ (đoán ngẫu nhiên theo tỷ lệ)": DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
        "Hồi quy logistic": LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
        "Rừng ngẫu nhiên": RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE),
        "Boosting (HGB)": HistGradientBoostingClassifier(random_state=RANDOM_STATE),
    }


def make_pipeline(model, features: list[str]) -> Pipeline:
    return Pipeline([("prep", make_preprocessor(features)), ("clf", model)])


SEARCH_SPACES = {
    "Hồi quy logistic": {"clf__C": loguniform(1e-3, 1e2)},
    "Rừng ngẫu nhiên": {
        "clf__max_depth": [3, 5, 8, None],
        "clf__min_samples_leaf": randint(1, 15),
        "clf__max_features": ["sqrt", 0.3, 0.5],
    },
    "Boosting (HGB)": {
        "clf__learning_rate": loguniform(0.01, 0.3),
        "clf__max_iter": randint(50, 300),
        "clf__max_leaf_nodes": randint(4, 32),
        "clf__min_samples_leaf": randint(10, 60),
        "clf__l2_regularization": loguniform(1e-3, 10),
    },
}


def make_search(name: str, features: list[str]) -> RandomizedSearchCV:
    return RandomizedSearchCV(
        make_pipeline(make_models()[name], features),
        SEARCH_SPACES[name],
        n_iter=N_ITER_SEARCH,
        scoring=SCORING["f1"],
        cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE),
        random_state=RANDOM_STATE,
        n_jobs=1,
        refit=True,
    )


# ----------------------------------------------------------------------------- đánh giá
def _summarize(res: dict, label: dict) -> dict:
    row = dict(label)
    for m in METRICS:
        vals = res[f"test_{m}"]
        row[m] = float(np.mean(vals))
        row[f"{m}_std"] = float(np.std(vals, ddof=1))
    row["thời gian fit (s)"] = float(np.mean(res["fit_time"]))
    return row


def compare_models(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """CV lặp (5 fold × 3 lần = 15 điểm) cho từng mô hình và từng bộ đặc trưng."""
    cv = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=RANDOM_STATE)
    rows = []
    for fs_name, feats in FEATURE_SETS.items():
        for name, model in make_models().items():
            res = cross_validate(make_pipeline(model, feats), X[feats], y, cv=cv, scoring=SCORING, n_jobs=-1)
            rows.append(_summarize(res, {"bộ đặc trưng": fs_name, "mô hình": name, "số đặc trưng": len(feats)}))
    return pd.DataFrame(rows)


def sanity_checks(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Kiểm tra pipeline không rò rỉ ngầm: xáo trộn nhãn thì mô hình phải rơi về mức đoán ngẫu nhiên."""
    feats = FEATURE_SETS[PRIMARY]
    cv = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=RANDOM_STATE)
    rng = np.random.default_rng(RANDOM_STATE)
    y_shuffled = pd.Series(rng.permutation(y.to_numpy()), index=y.index)
    rows = []
    for label, target in (("nhãn thật", y), ("nhãn bị xáo trộn", y_shuffled)):
        res = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"], feats), X[feats], target,
                             cv=cv, scoring=SCORING, n_jobs=-1)
        rows.append(_summarize(res, {"kiểm tra": f"Rừng ngẫu nhiên với {label}"}))
    out = pd.DataFrame(rows)
    shuffled_auc = out.loc[1, "roc_auc"]
    assert abs(shuffled_auc - 0.5) < 0.05, f"AUC với nhãn xáo trộn = {shuffled_auc:.3f}: nghi ngờ rò rỉ trong pipeline"
    n_out = make_preprocessor(feats).fit(X[feats], y).transform(X[feats]).shape[1]
    out["số cột sau tiền xử lý"] = n_out
    return out


def tune_models(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Tinh chỉnh từng mô hình trên toàn train, và nested CV để có ước lượng không thiên lệch."""
    feats = FEATURE_SETS[PRIMARY]
    outer = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=2, random_state=RANDOM_STATE + 1)
    rows = []
    for name in SEARCH_SPACES:
        t0 = time.time()
        search = make_search(name, feats).fit(X[feats], y)
        nested = cross_validate(make_search(name, feats), X[feats], y, cv=outer, scoring=SCORING, n_jobs=-1)
        row = _summarize(nested, {"mô hình": name})
        row["F1 tốt nhất khi tìm (lạc quan)"] = float(search.best_score_)
        row["siêu tham số"] = json.dumps({k.replace("clf__", ""): (v if not isinstance(v, np.generic) else v.item())
                                         for k, v in search.best_params_.items()}, ensure_ascii=False)
        row["thời gian (s)"] = round(time.time() - t0, 1)
        rows.append(row)
    return pd.DataFrame(rows)


def load_or_run_tuning(X: pd.DataFrame, y: pd.Series, refresh: bool) -> tuple[pd.DataFrame, bool]:
    """Nested CV mất vài phút nên kết quả được lưu lại; dùng `--refresh-tuning` để tính lại từ đầu."""
    path = TABLES_DIR / "p3_tuning.csv"
    if path.exists() and not refresh:
        cached = pd.read_csv(path)
        if set(cached["mô hình"]) == set(SEARCH_SPACES):
            return cached, True
    tuned = tune_models(X, y)
    tuned.to_csv(path, index=False, encoding="utf-8-sig")
    return tuned, False


def rebuild_tuned(name: str, params_json: str) -> Pipeline:
    """Dựng lại pipeline đã tinh chỉnh từ siêu tham số đã lưu (không cần chạy lại tìm kiếm)."""
    pipe = make_pipeline(make_models()[name], FEATURE_SETS[PRIMARY])
    pipe.set_params(**{f"clf__{k}": v for k, v in json.loads(params_json).items()})
    return pipe


def select_final(cv_table: pd.DataFrame, tuned: pd.DataFrame) -> tuple[str, str, Pipeline, pd.DataFrame]:
    """Quy tắc chọn (cố định trước khi đọc tập test).

    1. Ứng viên: mỗi mô hình ở dạng mặc định (F1 từ CV lặp) và dạng đã tinh chỉnh (F1 từ nested CV),
       chỉ trên bộ đặc trưng chính. Bỏ qua mô hình ngây thơ.
    2. Lấy F1 trung bình cao nhất. Các ứng viên cách điểm cao nhất không quá 0,005 coi là hòa,
       chọn mô hình đơn giản nhất (logistic < boosting < rừng ngẫu nhiên), mặc định trước tinh chỉnh.
    """
    base = cv_table[(cv_table["bộ đặc trưng"] == PRIMARY) & cv_table["mô hình"].isin(COMPLEXITY)]
    cands = pd.concat([
        base.assign(dạng="mặc định")[["mô hình", "dạng", "f1", "f1_std", "roc_auc", "recall"]],
        tuned.assign(dạng="tinh chỉnh")[["mô hình", "dạng", "f1", "f1_std", "roc_auc", "recall"]],
    ], ignore_index=True)
    top = cands["f1"].max()
    tied = cands[cands["f1"] >= top - TIE_TOLERANCE].copy()
    tied["độ phức tạp"] = tied["mô hình"].map(COMPLEXITY)
    tied["tinh chỉnh"] = (tied["dạng"] == "tinh chỉnh").astype(int)
    chosen = tied.sort_values(["độ phức tạp", "tinh chỉnh", "f1"], ascending=[True, True, False]).iloc[0]
    name, form = chosen["mô hình"], chosen["dạng"]
    if form == "tinh chỉnh":
        model = rebuild_tuned(name, tuned.set_index("mô hình").loc[name, "siêu tham số"])
    else:
        model = make_pipeline(make_models()[name], FEATURE_SETS[PRIMARY])
    return name, form, model, cands.assign(được_chọn=lambda d: (d["mô hình"] == name) & (d["dạng"] == form))


def evaluate_once_on_test(model: Pipeline, X_tr, y_tr, X_te, y_te) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    """BƯỚC DUY NHẤT dùng tập test: huấn luyện lại trên toàn train rồi dự đoán một lần."""
    feats = FEATURE_SETS[PRIMARY]
    model.fit(X_tr[feats], y_tr)
    prob = model.predict_proba(X_te[feats])[:, 1]
    pred = model.predict(X_te[feats])  # cùng quy ước với CV (khi xác suất đúng 0,5 sklearn chọn lớp 0)
    dummy = make_pipeline(make_models()["Ngây thơ (luôn đoán No)"], feats).fit(X_tr[feats], y_tr)
    d_prob, d_pred = dummy.predict_proba(X_te[feats])[:, 1], dummy.predict(X_te[feats])

    def metrics(yt, yp, pr):
        return {"f1": f1_score(yt, yp, zero_division=0), "recall": recall_score(yt, yp, zero_division=0),
                "precision": precision_score(yt, yp, zero_division=0), "roc_auc": roc_auc_score(yt, pr),
                "accuracy": float((yt == yp).mean())}

    table = pd.DataFrame({"Mô hình đã chọn": metrics(y_te, pred, prob), "Ngây thơ (luôn đoán No)": metrics(y_te, d_pred, d_prob)}).T
    cm = pd.DataFrame(confusion_matrix(y_te, pred), index=["Thực tế No", "Thực tế Yes"], columns=["Đoán No", "Đoán Yes"])
    return table, cm, prob


# ----------------------------------------------------------------------------- biểu đồ
SHORT_NAMES = {
    "Ngây thơ (luôn đoán No)": "Ngây thơ:\nluôn đoán No",
    "Ngây thơ (đoán ngẫu nhiên theo tỷ lệ)": "Ngây thơ:\nđoán ngẫu nhiên",
    "Hồi quy logistic": "Hồi quy\nlogistic",
    "Rừng ngẫu nhiên": "Rừng\nngẫu nhiên",
    "Boosting (HGB)": "Boosting\n(HGB)",
}


def plot_cv_comparison(cv_table: pd.DataFrame) -> None:
    models = [m for m in cv_table["mô hình"].unique()]
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6))
    colors = {PRIMARY: "#1f4e79", "có Q7 (rò rỉ)": "#c8501e"}
    for ax, metric, title in zip(axes, ["f1", "roc_auc"], ["F1 (lớp Yes)", "ROC-AUC"]):
        w = 0.38
        for k, (fs, col) in enumerate(colors.items()):
            sub = cv_table[cv_table["bộ đặc trưng"] == fs].set_index("mô hình").loc[models]
            x = np.arange(len(models)) + (k - 0.5) * w
            ax.bar(x, sub[metric], w, yerr=sub[f"{metric}_std"], color=col, capsize=3, label=fs, zorder=2)
            for xi, v, sd in zip(x, sub[metric], sub[f"{metric}_std"]):
                ax.text(xi, v + sd + 0.012, f"{v:.2f}", ha="center", fontsize=8)
        ax.set_xticks(np.arange(len(models)), [SHORT_NAMES[m] for m in models], fontsize=8.5)
        ax.set_ylim(0, 1.05)
        ax.set_title(title, fontsize=11, fontweight="bold", loc="left")
        ax.grid(axis="y", alpha=0.25, zorder=0)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(fontsize=8.5, loc="upper left")
    real = [m for m in COMPLEXITY]
    f1_of = lambda fs: cv_table[(cv_table["bộ đặc trưng"] == fs) & cv_table["mô hình"].isin(real)].set_index("mô hình")["f1"]  # noqa: E731
    gain = (f1_of("có Q7 (rò rỉ)") - f1_of(PRIMARY)).loc[real]
    assert (gain > 0).all(), "câu kết luận về rò rỉ không còn đúng"
    rand_f1 = cv_table[(cv_table["bộ đặc trưng"] == PRIMARY) & cv_table["mô hình"].str.contains("ngẫu nhiên theo tỷ lệ")]["f1"].iloc[0]
    fig.suptitle(f"Cột Q7 (rò rỉ) làm F1 tăng thêm {gain.min():.2f}–{gain.max():.2f}; bỏ nó đi, "
                 f"mọi mô hình vẫn hơn hẳn đoán ngẫu nhiên (F1 {rand_f1:.2f})".replace(".", ","),
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, f"CV {CV_SPLITS} fold × {CV_REPEATS} lần trên train (n=952); thanh sai số = độ lệch chuẩn giữa 15 lần.",
             fontsize=8, color="#6b7280")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(FIGURES_DIR / "p3_fig1_so_sanh_cv.png", dpi=150)
    plt.close(fig)


def plot_test(model: Pipeline, X_te, y_te, title: str) -> None:
    feats = FEATURE_SETS[PRIMARY]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.4))
    ConfusionMatrixDisplay.from_estimator(model, X_te[feats], y_te, display_labels=["No", "Yes"],
                                          cmap="Blues", colorbar=False, ax=axes[0])
    axes[0].set_title("Ma trận nhầm lẫn (ngưỡng 0,5)", fontsize=10.5, fontweight="bold", loc="left")
    RocCurveDisplay.from_estimator(model, X_te[feats], y_te, ax=axes[1], name="Mô hình đã chọn")
    axes[1].plot([0, 1], [0, 1], "--", color="#c8501e", label="Đoán ngẫu nhiên")
    axes[1].legend(loc="lower right", fontsize=9)
    axes[1].set_title("Đường ROC", fontsize=10.5, fontweight="bold", loc="left")
    axes[0].set_xlabel("Mô hình dự đoán"), axes[0].set_ylabel("Thực tế")
    axes[1].set_xlabel("Tỷ lệ dương tính giả (đoán Yes nhưng thực tế No)")
    axes[1].set_ylabel("Tỷ lệ dương tính thật (recall)")
    fig.suptitle(title, fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIGURES_DIR / "p3_fig2_test.png", dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------------- chạy
def run_phase3() -> None:
    warnings.filterwarnings("ignore", category=UserWarning)
    ensure_output_dirs()
    OUTPUTS_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    train_df, test_df = load_clean_split()
    X_tr, y_tr = split_xy(train_df)  # từ đây tới `evaluate_once_on_test`, KHÔNG đụng tới test_df
    pd.set_option("display.width", 220, "display.max_columns", 40, "display.max_colwidth", 90)

    # 1) so sánh bằng CV lặp
    t0 = time.time()
    cv_table = compare_models(X_tr, y_tr)
    cv_table.to_csv(TABLES_DIR / "p3_cv_comparison.csv", index=False, encoding="utf-8-sig")
    show = cv_table.assign(**{m: cv_table.apply(lambda r, m=m: f"{r[m]:.3f} ± {r[m + '_std']:.3f}", axis=1) for m in METRICS})
    print(f"=== SO SÁNH MÔ HÌNH BẰNG CV LẶP ({CV_SPLITS}×{CV_REPEATS}, train n={len(X_tr)}) — {time.time()-t0:.0f}s ===")
    print(show[["bộ đặc trưng", "mô hình", "số đặc trưng", *METRICS, "thời gian fit (s)"]].to_string(index=False))
    plot_cv_comparison(cv_table)
    sanity = sanity_checks(X_tr, y_tr)
    sanity.to_csv(TABLES_DIR / "p3_sanity_shuffled_labels.csv", index=False, encoding="utf-8-sig")
    print("\n=== KIỂM TRA RÒ RỈ NGẦM: XÁO TRỘN NHÃN ===")
    print(sanity[["kiểm tra", "f1", "roc_auc", "accuracy", "số cột sau tiền xử lý"]].round(3).to_string(index=False))

    # 2) tinh chỉnh + nested CV
    t0 = time.time()
    tuned, cached = load_or_run_tuning(X_tr, y_tr, refresh="--refresh-tuning" in sys.argv)
    print(f"\n=== TINH CHỈNH (RandomizedSearchCV {N_ITER_SEARCH} tổ hợp) + NESTED CV "
          f"— {'đọc từ p3_tuning.csv' if cached else f'{time.time()-t0:.0f}s'} ===")
    print(tuned.assign(f1_nested=tuned.apply(lambda r: f"{r['f1']:.3f} ± {r['f1_std']:.3f}", axis=1))
          [["mô hình", "F1 tốt nhất khi tìm (lạc quan)", "f1_nested", "siêu tham số"]].to_string(index=False))

    # 3) chọn theo quy tắc cố định
    name, form, model, cands = select_final(cv_table, tuned)
    cands.to_csv(TABLES_DIR / "p3_selection.csv", index=False, encoding="utf-8-sig")
    cv_row = cands[cands["được_chọn"]].iloc[0]
    print("\n=== ỨNG VIÊN VÀ LỰA CHỌN (F1 trung bình, bộ đặc trưng chính) ===")
    print(cands.round(4).to_string(index=False))
    print(f"\n>>> Chọn: {name} ({form}); F1 CV = {cv_row['f1']:.3f} ± {cv_row['f1_std']:.3f}")

    # 4) chấm tập test ĐÚNG MỘT LẦN
    X_te, y_te = split_xy(test_df)
    test_table, cm, prob = evaluate_once_on_test(model, X_tr, y_tr, X_te, y_te)
    test_table.to_csv(TABLES_DIR / "p3_test_results.csv", encoding="utf-8-sig")
    cm.to_csv(TABLES_DIR / "p3_test_confusion.csv", encoding="utf-8-sig")
    pd.DataFrame({ID_COL: test_df[ID_COL].values, "y_true": y_te.values, "y_prob": prob}).to_csv(
        TABLES_DIR / "p3_test_predictions.csv", index=False, encoding="utf-8-sig")
    joblib.dump(model, OUTPUTS_MODELS_DIR / "final_model.joblib")
    spec = {"model": name, "form": form, "features": FEATURE_SETS[PRIMARY], "excluded_for_leakage": [LEAKY_COL],
            "cv_f1_mean": float(cv_row["f1"]), "cv_f1_std": float(cv_row["f1_std"]),
            "params": {k: (v.item() if isinstance(v, np.generic) else v)
                       for k, v in model.get_params().items() if k.startswith("clf__") and not callable(v)}}
    (TABLES_DIR / "p3_final_model_spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    plot_test(model, X_te, y_te, f"Kết quả trên tập test (n={len(y_te)}, đọc đúng một lần): {name}")

    f1_te = test_table.loc["Mô hình đã chọn", "f1"]
    gap = f1_te - cv_row["f1"]
    print(f"\n=== TẬP TEST (n={len(y_te)}), CHẤM ĐÚNG MỘT LẦN ===")
    print(test_table.round(4).to_string())
    print("\nMa trận nhầm lẫn:\n", cm.to_string())
    print(f"\nF1 test − F1 CV = {gap:+.3f} (độ lệch chuẩn CV = {cv_row['f1_std']:.3f})")


if __name__ == "__main__":
    run_phase3()
