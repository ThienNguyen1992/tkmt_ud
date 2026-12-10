"""Giai đoạn 4 (hướng A): kiểm chứng và giải thích mô hình đã chọn ở Giai đoạn 3.

Chạy:  python -m src.s4_verify

Không thay đổi mô hình hay lựa chọn nào của Giai đoạn 3. Gồm:
  1. Bootstrap khoảng tin cậy 95% cho các chỉ số trên test (dùng dự đoán đã lưu ở Giai đoạn 3).
  2. Độ quan trọng hoán vị: (a) ngoài-fold trên train (căn cứ chính), (b) trên test (đối chiếu).
  3. Phân tích lỗi: các dự đoán sai chắc chắn nhất trên test.
  4. Rà soát rò rỉ: quét từng đặc trưng riêng lẻ, bỏ/thêm đặc trưng nghi vấn, dòng trùng train–test.
"""

from __future__ import annotations

import os
import warnings

os.environ.setdefault("PYTHONWARNINGS", "ignore::FutureWarning")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, StratifiedShuffleSplit, cross_val_score, cross_validate
from sklearn.pipeline import Pipeline

from src.common import FIGURES_DIR, ID_COL, RANDOM_STATE, TABLES_DIR, ensure_output_dirs
from src.s2_clean_eda import load_clean_split, split_xy
from src.s3_modeling import (
    CV_REPEATS,
    CV_SPLITS,
    FEATURE_SETS,
    LEAKY_COL,
    PRIMARY,
    SCORING,
    make_models,
    make_pipeline,
    make_preprocessor,
)

N_BOOT = 2000
N_PERM_REPEATS = 10
FEATS = FEATURE_SETS[PRIMARY]
MODEL_NAME = "Rừng ngẫu nhiên"
KEY_COLS_FOR_ERRORS = 6  # số đặc trưng quan trọng nhất đưa vào bảng lỗi


def metrics_from(y: np.ndarray, prob: np.ndarray) -> dict[str, float]:
    pred = (prob > 0.5).astype(int)  # trùng quy ước predict() của Giai đoạn 3 (hòa 0,5 -> lớp 0)
    return {"f1": f1_score(y, pred, zero_division=0), "recall": recall_score(y, pred, zero_division=0),
            "precision": precision_score(y, pred, zero_division=0), "roc_auc": roc_auc_score(y, prob),
            "accuracy": accuracy_score(y, pred)}


# ----------------------------------------------------------------------------- 1. bootstrap
def bootstrap_ci(y: np.ndarray, prob: np.ndarray, cv_ref: pd.Series) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)
    n = len(y)
    boots = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, n)
        if y[idx].min() == y[idx].max():  # không thể xảy ra ở n=239 nhưng chặn cho chắc
            continue
        m = metrics_from(y[idx], prob[idx])
        m["accuracy_trội_hơn_ngây_thơ"] = m["accuracy"] - (1 - y[idx].mean())  # trừ accuracy của "luôn đoán No"
        boots.append(m)
    b = pd.DataFrame(boots)
    point = metrics_from(y, prob)
    point["accuracy_trội_hơn_ngây_thơ"] = point["accuracy"] - (1 - y.mean())
    rows = []
    for k, v in point.items():
        lo, hi = np.percentile(b[k], [2.5, 97.5])
        row = {"chỉ số": k, "ước lượng trên test": v, "CI95 thấp": lo, "CI95 cao": hi}
        if k in cv_ref.index:
            row["CV trung bình (train)"] = cv_ref[k]
            row["CV nằm trong CI test"] = bool(lo <= cv_ref[k] <= hi)
        rows.append(row)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- 2. importance
def importance_oof(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Hoán vị từng đặc trưng trên phần dữ liệu CHƯA dùng để huấn luyện của mỗi fold (train, 5 fold)."""
    cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE + 7)
    per_fold = {"roc_auc": [], "f1": []}
    for tr_idx, va_idx in cv.split(X, y):
        pipe = make_pipeline(make_models()[MODEL_NAME], FEATS).fit(X.iloc[tr_idx][FEATS], y.iloc[tr_idx])
        r = permutation_importance(pipe, X.iloc[va_idx][FEATS], y.iloc[va_idx], scoring=["roc_auc", "f1"],
                                   n_repeats=N_PERM_REPEATS, random_state=RANDOM_STATE, n_jobs=-1)
        for s in per_fold:
            per_fold[s].append(r[s].importances_mean)
    out = pd.DataFrame({"đặc trưng": FEATS})
    for s, arrs in per_fold.items():
        a = np.vstack(arrs)
        out[f"{s}_giảm_tb"] = a.mean(0)
        out[f"{s}_giảm_sd_giữa_fold"] = a.std(0, ddof=1)
    return out.sort_values("roc_auc_giảm_tb", ascending=False, ignore_index=True)


def importance_test(model: Pipeline, X_te: pd.DataFrame, y_te: pd.Series) -> pd.DataFrame:
    r = permutation_importance(model, X_te[FEATS], y_te, scoring=["roc_auc", "f1"], n_repeats=30,
                               random_state=RANDOM_STATE, n_jobs=-1)
    return pd.DataFrame({"đặc trưng": FEATS, "test_roc_auc_giảm_tb": r["roc_auc"].importances_mean,
                         "test_f1_giảm_tb": r["f1"].importances_mean})


# ----------------------------------------------------------------------------- 4. rò rỉ
def single_feature_scan(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """ROC-AUC kiểm tra chéo khi chỉ dùng MỘT đặc trưng (hồi quy logistic). Nếu có cột 'lộ' nhãn, nó sẽ nổi lên."""
    cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    rows = []
    for f in FEATS + [LEAKY_COL]:
        pipe = Pipeline([("prep", make_preprocessor([f])), ("clf", LogisticRegression(max_iter=1000))])
        rows.append({"đặc trưng": f, "AUC một mình": cross_val_score(pipe, X[[f]], y, cv=cv, scoring="roc_auc").mean()})
    return pd.DataFrame(rows).sort_values("AUC một mình", ascending=False, ignore_index=True)


def ablation(X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """CV lặp (cùng thiết lập Giai đoạn 3) của Rừng ngẫu nhiên khi bỏ/thêm các cột nghi vấn."""
    cv = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=RANDOM_STATE)
    X = X.copy()
    X["Health_Issues_bin"] = (X["Health_Issues"] == "Yes").astype(int)

    def with_health() -> Pipeline:
        ct = ColumnTransformer([("base", make_preprocessor(FEATS), FEATS), ("hi", "passthrough", ["Health_Issues_bin"])])
        return Pipeline([("prep", ct), ("clf", make_models()[MODEL_NAME])])

    configs = {
        "Mô hình chính (31 đặc trưng)": (lambda: make_pipeline(make_models()[MODEL_NAME], FEATS), FEATS),
        "Bỏ thêm Years_Experience": (None, [f for f in FEATS if f != "Years_Experience"]),
        "Bỏ thêm Years_Experience và Age": (None, [f for f in FEATS if f not in ("Years_Experience", "Age")]),
        "Thêm Q7 (Years_experience_lastorganization)": (None, FEATURE_SETS["có Q7 (rò rỉ)"]),
        "Thêm Health_Issues (lý do nghỉ việc)": (with_health, FEATS + ["Health_Issues_bin"]),
    }
    rows = []
    for name, (factory, cols) in configs.items():
        est = factory() if factory else make_pipeline(make_models()[MODEL_NAME], cols)
        res = cross_validate(est, X[cols], y, cv=cv, scoring=SCORING, n_jobs=-1)
        rows.append({"cấu hình": name, "số cột": len(cols),
                     **{m: float(np.mean(res[f"test_{m}"])) for m in ("f1", "roc_auc", "accuracy")},
                     "f1_sd": float(np.std(res["test_f1"], ddof=1))})
    return pd.DataFrame(rows)


def duplicate_check(train_df: pd.DataFrame, test_df: pd.DataFrame, cols: list[str]) -> pd.Series:
    """Cờ True cho dòng test có đặc trưng trùng hệt một dòng train."""
    key_tr = set(map(tuple, train_df[cols].astype(str).to_numpy()))
    return pd.Series([tuple(r) in key_tr for r in test_df[cols].astype(str).to_numpy()], index=test_df.index)


def adversarial_validation(X_tr: pd.DataFrame, X_te: pd.DataFrame) -> float:
    """Phân biệt dòng train với dòng test chỉ bằng đặc trưng. AUC ~0,5 nghĩa là hai tập cùng phân phối."""
    X = pd.concat([X_tr[FEATS], X_te[FEATS]], ignore_index=True)
    is_test = np.r_[np.zeros(len(X_tr)), np.ones(len(X_te))]
    pipe = make_pipeline(make_models()[MODEL_NAME], FEATS)
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=RANDOM_STATE)
    return float(cross_val_score(pipe, X, is_test, cv=cv, scoring="roc_auc", n_jobs=-1).mean())


def repeated_holdout(X_all: pd.DataFrame, y_all: pd.Series, n_splits: int = 40) -> pd.DataFrame:
    """Chỉ để đối chiếu: nhiều lần chia 80/20 khác nhau trên toàn bộ 1.191 dòng, cùng Rừng ngẫu nhiên mặc định.
    Cho biết F1/AUC của MỘT lần chia 239 dòng dao động bao nhiêu. Không dùng để chọn hay đổi mô hình."""
    rows = []
    for tr, te in StratifiedShuffleSplit(n_splits, test_size=0.2, random_state=RANDOM_STATE + 11).split(X_all, y_all):
        pipe = make_pipeline(make_models()[MODEL_NAME], FEATS).fit(X_all.iloc[tr][FEATS], y_all.iloc[tr])
        rows.append(metrics_from(y_all.iloc[te].to_numpy(), pipe.predict_proba(X_all.iloc[te][FEATS])[:, 1]))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- biểu đồ
def plot_importance(imp: pd.DataFrame, top: int = 12) -> None:
    d = imp.head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9.6, 5.4))
    ax.barh(d["đặc trưng"], d["roc_auc_giảm_tb"], xerr=d["roc_auc_giảm_sd_giữa_fold"], color="#1f4e79",
            capsize=3, label="Ngoài-fold trên train (căn cứ chính)", zorder=2)
    ax.scatter(d["test_roc_auc_giảm_tb"], d["đặc trưng"], color="#c8501e", zorder=3, s=36, label="Trên test (đối chiếu)")
    ax.axvline(0, color="#6b7280", lw=0.8)
    ax.set_xlabel("Mức giảm ROC-AUC khi xáo trộn đặc trưng (càng lớn = mô hình càng dựa vào)")
    ax.grid(axis="x", alpha=0.25, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right", fontsize=9)
    names = ", ".join(imp["đặc trưng"].head(3))
    fig.suptitle(f"Mô hình dựa nhiều nhất vào: {names}", fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, f"Thanh sai số = độ lệch chuẩn giữa 5 fold. Mỗi đặc trưng xáo trộn {N_PERM_REPEATS} lần.",
             fontsize=8, color="#6b7280")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(FIGURES_DIR / "p4_fig1_do_quan_trong.png", dpi=150)
    plt.close(fig)


def plot_ci(ci: pd.DataFrame) -> None:
    d = ci[ci["chỉ số"].isin(["f1", "recall", "precision", "roc_auc", "accuracy"])].iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 4.3))
    y = np.arange(len(d))
    ax.errorbar(d["ước lượng trên test"], y, xerr=[d["ước lượng trên test"] - d["CI95 thấp"], d["CI95 cao"] - d["ước lượng trên test"]],
                fmt="o", color="#1f4e79", capsize=4, label="Test: ước lượng và CI 95% bootstrap", zorder=3)
    ax.scatter(d["CV trung bình (train)"], y, marker="D", color="#c8501e", zorder=4, label="Trung bình kiểm tra chéo (train)")
    ax.set_yticks(y, d["chỉ số"])
    ax.set_xlim(0.4, 1)
    ax.grid(axis="x", alpha=0.25, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower left", fontsize=9)
    inside = int(d["CV nằm trong CI test"].sum())
    fig.suptitle(f"Trung bình CV nằm trong khoảng tin cậy của test ở {inside}/{len(d)} chỉ số", fontsize=11.5,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIGURES_DIR / "p4_fig2_bootstrap_ci.png", dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------------- chạy
def run_phase4() -> None:
    warnings.filterwarnings("ignore", category=UserWarning)
    ensure_output_dirs()
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 60)
    import joblib

    train_df, test_df = load_clean_split()
    X_tr, y_tr = split_xy(train_df)
    X_te, y_te = split_xy(test_df)
    model = joblib.load(TABLES_DIR.parent / "models" / "final_model.joblib")
    preds = pd.read_csv(TABLES_DIR / "p3_test_predictions.csv")
    assert (preds[ID_COL].values == test_df[ID_COL].values).all() and (preds["y_true"].values == y_te.values).all()
    prob = preds["y_prob"].to_numpy()
    assert np.allclose(prob, model.predict_proba(X_te[FEATS])[:, 1]), "mô hình lưu không khớp dự đoán Giai đoạn 3"
    saved = pd.read_csv(TABLES_DIR / "p3_test_results.csv", index_col=0).loc["Mô hình đã chọn"]
    mine = metrics_from(y_te.to_numpy(), prob)
    assert all(abs(mine[k] - saved[k]) < 1e-9 for k in mine), "chỉ số tính lại không khớp Giai đoạn 3"

    # 1) bootstrap
    cv = pd.read_csv(TABLES_DIR / "p3_cv_comparison.csv")
    cv_ref = cv[(cv["bộ đặc trưng"] == PRIMARY) & (cv["mô hình"] == MODEL_NAME)].iloc[0][["f1", "recall", "precision", "roc_auc", "accuracy"]].astype(float)
    ci = bootstrap_ci(y_te.to_numpy(), prob, cv_ref)
    ci.to_csv(TABLES_DIR / "p4_bootstrap_ci.csv", index=False, encoding="utf-8-sig")
    print(f"=== 1. BOOTSTRAP {N_BOOT} lần trên test (n={len(y_te)}) ===")
    print(ci.round(3).to_string(index=False))
    plot_ci(ci)

    # 2) importance
    imp = importance_oof(X_tr, y_tr).merge(importance_test(model, X_te, y_te), on="đặc trưng")
    imp.to_csv(TABLES_DIR / "p4_permutation_importance.csv", index=False, encoding="utf-8-sig")
    print("\n=== 2. ĐỘ QUAN TRỌNG HOÁN VỊ (top 12; giảm ROC-AUC) ===")
    print(imp.head(12).round(4).to_string(index=False))
    n_pos = int((imp["roc_auc_giảm_tb"] > 2 * imp["roc_auc_giảm_sd_giữa_fold"]).sum())
    print(f"Số đặc trưng có mức giảm > 2 độ lệch chuẩn giữa fold: {n_pos}/{len(imp)}")
    assoc = pd.read_csv(TABLES_DIR / "p2_association.csv")
    j = imp.merge(assoc[["Đặc trưng", "Cramér V"]], left_on="đặc trưng", right_on="Đặc trưng")
    rho, p = spearmanr(j["roc_auc_giảm_tb"], j["Cramér V"])
    print(f"Tương quan hạng (Spearman) giữa độ quan trọng hoán vị và Cramér V của Giai đoạn 2: rho={rho:.2f}, p={p:.3g}, n={len(j)}")
    rho_t, _ = spearmanr(imp["roc_auc_giảm_tb"], imp["test_roc_auc_giảm_tb"])
    print(f"Tương quan hạng giữa importance ngoài-fold (train) và importance trên test: rho={rho_t:.2f}")
    plot_importance(imp)

    # 3) lỗi sai
    top_feats = imp["đặc trưng"].head(KEY_COLS_FOR_ERRORS).tolist()
    show_cols = list(dict.fromkeys(top_feats + ["JobTitle", "Sector", "Years_Experience"]))
    err = test_df[[ID_COL, "Attrition", *show_cols]].copy()
    err["xác_suất_Yes"] = prob
    err["sai_số"] = np.abs(y_te.to_numpy() - prob)
    wrong = err[(prob > 0.5) != (y_te.to_numpy() == 1)].sort_values("sai_số", ascending=False)
    wrong["loại_lỗi"] = np.where(wrong["Attrition"] == "Yes", "bỏ sót Yes", "báo nhầm Yes")
    wrong.to_csv(TABLES_DIR / "p4_errors_all.csv", index=False, encoding="utf-8-sig")
    worst = wrong.head(10)
    worst.to_csv(TABLES_DIR / "p4_worst_errors.csv", index=False, encoding="utf-8-sig")
    print(f"\n=== 3. LỖI SAI: {len(wrong)}/{len(err)} dòng sai; 10 trường hợp sai chắc chắn nhất ===")
    print(worst.round(3).to_string(index=False))
    # tỷ lệ Yes của train theo mức của đặc trưng quan trọng nhất, để đối chiếu với các ca sai
    f0 = top_feats[0]
    print(f"\nTỷ lệ Yes ở train theo {f0}:", train_df.groupby(f0)["Attrition"].apply(lambda s: round((s == 'Yes').mean(), 3)).to_dict())
    print(f"Tỷ lệ lỗi trên test theo {f0}:", err.assign(sai=(prob > 0.5) != (y_te.to_numpy() == 1)).groupby(f0)["sai"].mean().round(3).to_dict())
    fn = wrong[wrong["loại_lỗi"] == "bỏ sót Yes"]; fp = wrong[wrong["loại_lỗi"] == "báo nhầm Yes"]
    print(f"Bỏ sót Yes: {len(fn)}, xác suất Yes trung vị {fn['xác_suất_Yes'].median():.2f}; báo nhầm Yes: {len(fp)}, trung vị {fp['xác_suất_Yes'].median():.2f}")

    # 4) rò rỉ
    scan = single_feature_scan(X_tr, y_tr)
    scan.to_csv(TABLES_DIR / "p4_single_feature_auc.csv", index=False, encoding="utf-8-sig")
    print("\n=== 4a. QUÉT TỪNG ĐẶC TRƯNG RIÊNG LẺ (AUC kiểm tra chéo, hồi quy logistic) ===")
    print(scan.head(8).round(3).to_string(index=False))
    print("... thấp nhất:", scan.tail(3).round(3).to_dict("records"))
    abl = ablation(train_df, y_tr)
    abl.to_csv(TABLES_DIR / "p4_ablation.csv", index=False, encoding="utf-8-sig")
    print("\n=== 4b. BỎ/THÊM CỘT NGHI VẤN (Rừng ngẫu nhiên, CV 5×3 trên train) ===")
    print(abl.round(3).to_string(index=False))
    dup32 = duplicate_check(train_df, test_df, [c for c in FEATURE_SETS["có Q7 (rò rỉ)"]])
    dup31 = duplicate_check(train_df, test_df, FEATS)
    print(f"\n=== 4c. DÒNG TEST TRÙNG DÒNG TRAIN: {int(dup32.sum())} (32 đặc trưng), {int(dup31.sum())} (31 đặc trưng dùng trong mô hình) ===")
    keep = ~dup31.to_numpy()
    m_all = metrics_from(y_te.to_numpy(), prob)
    m_nodup = metrics_from(y_te.to_numpy()[keep], prob[keep])
    dup_tab = pd.DataFrame({"toàn bộ test": m_all, "bỏ dòng trùng": m_nodup}).T
    dup_tab.to_csv(TABLES_DIR / "p4_duplicate_effect.csv", encoding="utf-8-sig")
    print(dup_tab.round(4).to_string())

    adv = adversarial_validation(X_tr, X_te)
    print(f"\n=== 4d. PHÂN BIỆT TRAIN/TEST CHỈ BẰNG ĐẶC TRƯNG: AUC = {adv:.3f} (0,5 = cùng phân phối) ===")
    X_all = pd.concat([X_tr, X_te], ignore_index=True); y_all = pd.concat([y_tr, y_te], ignore_index=True)
    rh = repeated_holdout(X_all, y_all)
    rh.to_csv(TABLES_DIR / "p4_repeated_holdout.csv", index=False, encoding="utf-8-sig")
    q = rh[["f1", "roc_auc", "accuracy"]].describe(percentiles=[0.05, 0.5, 0.95]).loc[["mean", "std", "5%", "50%", "95%"]]
    print(f"\n=== 4e. ĐỐI CHIẾU: {len(rh)} lần chia 80/20 khác nhau trên toàn bộ {len(X_all)} dòng (không dùng để chọn mô hình) ===")
    print(q.round(3).to_string())
    print(f"Tỷ lệ lần chia có F1 <= {mine['f1']:.3f}: {(rh['f1'] <= mine['f1']).mean():.2f}; AUC <= {mine['roc_auc']:.3f}: {(rh['roc_auc'] <= mine['roc_auc']).mean():.2f}")


if __name__ == "__main__":
    run_phase4()
