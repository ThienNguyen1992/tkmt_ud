"""Giai đoạn 2 (hướng A): làm sạch, thống kê mô tả và biểu đồ. CHỈ DÙNG TẬP TRAIN.

Chạy:  python -m src.s2_clean_eda

Hàm `clean()` là phép biến đổi xác định (không học tham số từ dữ liệu) nên được dùng nguyên
vẹn cho tập test ở Phần 3 mà không gây rò rỉ.
"""

from __future__ import annotations

import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from src.common import (
    BINARY_COLS,
    FEATURE_COLS,
    FIGURES_DIR,
    ID_COL,
    LEAKAGE_COLS,
    ORDINAL_CATEGORIES,
    TABLES_DIR,
    TARGET_COL,
    TARGET_MAPPING,
    ensure_output_dirs,
    load_split,
    normalize_text,
    validate_schema,
)

FREE_TEXT_COLS = ["Sector", "Department", "JobTitle"]  # người trả lời tự gõ: khác nhau về hoa/thường
TYPO_FIXES = {"manger assistant": "manager assistant"}  # lỗi chính tả (Dataset Keys ghi "Manager Assistant")
RARE_MIN_COUNT = 20  # chỉ dùng khi kiểm định liên quan, để các ô của bảng chéo không quá thưa


# ----------------------------------------------------------------------------- làm sạch
def _is_text(s: pd.Series) -> bool:
    return str(s.dtype) in ("object", "str")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch xác định: bỏ khoảng trắng thừa, thống nhất chữ hoa/thường ở 3 cột tự gõ, sửa lỗi gõ.

    Không xóa dòng nào và không điền ô thiếu (dữ liệu không có ô trống).
    """
    out = df.copy()
    for col in out.columns:
        if _is_text(out[col]):
            out[col] = out[col].map(normalize_text)
    for col in FREE_TEXT_COLS:
        out[col] = out[col].str.casefold().replace(TYPO_FIXES)
    return out


def load_clean_split() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(train, test) đã làm sạch. Dùng ở Phần 3 trở đi."""
    train_df, test_df = load_split()
    return clean(train_df), clean(test_df)


def split_xy(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Đặc trưng (đã loại ID và Health_Issues) và nhãn 0/1."""
    return df[FEATURE_COLS].copy(), df[TARGET_COL].map(TARGET_MAPPING).astype(int)


def _count_dirty_cells(df: pd.DataFrame) -> int:
    return int(sum((df[c] != df[c].map(normalize_text)).sum() for c in df.columns if _is_text(df[c])))


def _count_blank_cells(df: pd.DataFrame) -> int:
    return int(sum((df[c].str.strip() == "").sum() for c in df.columns if _is_text(df[c])))


def verify_cleaning(raw: pd.DataFrame, cleaned: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bảng kiểm chứng trước–sau (kèm assert). Trả về (bảng tổng, bảng số mức theo cột)."""
    checked = [c for c in raw.columns if _is_text(raw[c])]
    dup = lambda d: int(d.drop(columns=[ID_COL]).duplicated().sum())  # noqa: E731
    label = lambda d: tuple(d[TARGET_COL].map(normalize_text).value_counts().sort_index())  # noqa: E731

    summary = pd.DataFrame(
        [
            ("Số dòng", len(raw), len(cleaned)),
            ("Số cột", raw.shape[1], cleaned.shape[1]),
            ("Ô trống", _count_blank_cells(raw), _count_blank_cells(cleaned)),
            ("Ô có khoảng trắng thừa", _count_dirty_cells(raw), _count_dirty_cells(cleaned)),
            ("Dòng trùng (bỏ ID)", dup(raw), dup(cleaned)),
            ("Số nhãn No / Yes", "{} / {}".format(*label(raw)), "{} / {}".format(*label(cleaned))),
            ("Tổng số mức của các cột chữ", sum(raw[c].nunique() for c in checked),
             sum(cleaned[c].nunique() for c in checked)),
        ],
        columns=["Chỉ tiêu", "Trước", "Sau"],
    )
    levels = pd.DataFrame(
        {"Số mức trước": [raw[c].nunique() for c in checked], "Số mức sau": [cleaned[c].nunique() for c in checked]},
        index=checked,
    )
    levels = levels[levels["Số mức trước"] != levels["Số mức sau"]]

    assert len(raw) == len(cleaned) and raw.shape[1] == cleaned.shape[1], "làm sạch không được đổi kích thước"
    assert _count_dirty_cells(raw) > 0 and _count_dirty_cells(cleaned) == 0, "còn khoảng trắng thừa"
    assert label(raw) == label(cleaned), "nhãn bị đổi"
    assert (raw[ID_COL].values == cleaned[ID_COL].values).all(), "thứ tự dòng bị đổi"
    for col in FREE_TEXT_COLS:  # không còn hai mức nào chỉ khác hoa/thường
        assert cleaned[col].nunique() == cleaned[col].str.casefold().nunique()
    assert "manger assistant" not in set(cleaned["JobTitle"])
    assert (levels["Số mức sau"] <= levels["Số mức trước"]).all()
    validate_schema(cleaned, "train đã làm sạch")
    return summary, levels


def check_logic(c: pd.DataFrame) -> pd.DataFrame:
    """Các kiểm tra logic giữa các câu trả lời (chỉ báo cáo, không xóa dòng)."""
    exp_order = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_Experience"])}
    last_order = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_experience_lastorganization"])}
    last_gt_total = (c["Years_experience_lastorganization"].map(last_order) > c["Years_Experience"].map(exp_order)).sum()

    lo = {"Less than 5 years": 0, "From 5 to 10 years": 5, "From 11 to 15 years": 11, "From 16 to 20 years": 16,
          "From 21 to 25 years": 21, "From 26 to 30 years": 26, "From 31 to 35 years": 31}
    hi = {"21 to 30": 30, "31 to 40": 40, "41 to 50": 50, "51 to 60": 60}
    before16 = (c["Years_Experience"].map(lo) > c["Age"].map(hi) - 16).sum()

    no_ot_but_paid = ((c["OverTime"] == "No") & c["Payment_Overtime"].isin(["Yes", "No"])).sum()
    ot_but_none = ((c["OverTime"] == "Yes") & (c["Payment_Overtime"] == "I don't have overtime")).sum()
    n = len(c)
    rows = [
        ("Kinh nghiệm ở tổ chức gần nhất > tổng kinh nghiệm", int(last_gt_total)),
        ("Bắt đầu đi làm trước 16 tuổi (cận dưới kinh nghiệm > cận trên tuổi − 16)", int(before16)),
        ("OverTime = No nhưng Payment_Overtime là Yes/No (mâu thuẫn)", int(no_ot_but_paid)),
        ("OverTime = Yes nhưng Payment_Overtime = 'không làm thêm giờ' (mâu thuẫn)", int(ot_but_none)),
    ]
    out = pd.DataFrame(rows, columns=["Kiểm tra logic", "Số phiếu"])
    out["Tỷ lệ"] = (out["Số phiếu"] / n).round(4)
    assert out.loc[0, "Số phiếu"] == 0
    return out


# ----------------------------------------------------------------------------- thống kê
def wilson_ci(k: np.ndarray | int, n: np.ndarray | int, z: float = 1.96) -> tuple[np.ndarray, np.ndarray]:
    """Khoảng tin cậy Wilson 95% cho tỷ lệ (ổn định khi n nhỏ)."""
    k, n = np.asarray(k, dtype=float), np.asarray(n, dtype=float)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


def level_order(col: str, c: pd.DataFrame) -> list[str]:
    """Thứ tự hiển thị của các mức: thứ bậc theo khai báo, nhị phân No<Yes, còn lại theo tần suất."""
    if col in ORDINAL_CATEGORIES:
        present = set(c[col])
        return [v for v in ORDINAL_CATEGORIES[col] if v in present]
    if col in BINARY_COLS or col in LEAKAGE_COLS:
        return sorted(c[col].unique())
    if col == "Allowances":
        return sorted(c[col].unique())
    return list(c[col].value_counts().index)


def rate_table(c: pd.DataFrame, col: str, group: dict | None = None) -> pd.DataFrame:
    """Tỷ lệ Attrition=Yes theo từng mức của `col` (có thể gộp mức bằng `group`)."""
    key = c[col].map(group) if group else c[col]
    order = list(dict.fromkeys(group.values())) if group else level_order(col, c)
    y = (c[TARGET_COL] == "Yes").astype(int)
    g = pd.DataFrame({"level": key, "y": y}).groupby("level")["y"].agg(["size", "sum"]).reindex(order).dropna()
    g.columns = ["n", "n_yes"]
    g["rate"] = g["n_yes"] / g["n"]
    g["ci_lo"], g["ci_hi"] = wilson_ci(g["n_yes"], g["n"])
    g.insert(0, "variable", col)
    return g.reset_index().assign(n=lambda d: d["n"].astype(int), n_yes=lambda d: d["n_yes"].astype(int))


def association_table(c: pd.DataFrame) -> pd.DataFrame:
    """Mức liên hệ giữa từng đặc trưng và nhãn: chi bình phương, Cramér's V, p đã hiệu chỉnh BH."""
    y = (c[TARGET_COL] == "Yes").astype(int)
    rows = []
    for col in FEATURE_COLS:
        x = c[col]
        if col in ("JobTitle", "Department", "Sector"):  # gộp mức hiếm để bảng chéo đủ dày
            counts = x.value_counts()
            x = x.where(x.map(counts) >= RARE_MIN_COUNT, "other")
        elif col in SPARSE_ORDINAL_COLS:  # cùng cách gộp với biểu đồ, để p-value khớp nhau
            x = x.map(_group(col, c))
        ct = pd.crosstab(x, y)
        chi2, p, _, expected = stats.chi2_contingency(ct)
        v = float(np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1))))
        rows.append({"Đặc trưng": col, "Số mức": int(ct.shape[0]), "Cramér V": v, "p": p,
                     "Tỷ lệ ô kỳ vọng < 5": float((expected < 5).mean())})
    out = pd.DataFrame(rows)
    out["p hiệu chỉnh BH"] = stats.false_discovery_control(out["p"].to_numpy(), method="bh")
    out["Có ý nghĩa (BH < 0,05)"] = out["p hiệu chỉnh BH"] < 0.05
    return out.sort_values("Cramér V", ascending=False).reset_index(drop=True)


def numeric_summary(c: pd.DataFrame) -> pd.DataFrame:
    """Tóm tắt biến định lượng duy nhất (Allowances) và số ngoại lệ theo IQR."""
    s = c["Allowances"]
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    out = s.describe().to_frame("Allowances").T
    out["ngoại lệ theo IQR"] = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
    return out.round(3)


# ----------------------------------------------------------------------------- biểu đồ
NAVY, ORANGE, GREY = "#1f4e79", "#c8501e", "#6b7280"

SHORT = {
    "Less than 5000 SAR": "<5k", "From 5000 to 10000 S.R": "5–10k", "From 11000 to 15000 S.R": "11–15k",
    "From 16000 to 20000 S.R": "16k+", "From 21000 to 25000 S.R": "16k+", "From 26000 to 30000 S.R": "16k+",
    "S.R 31000 - and more": "16k+",
    "Less than 5 years": "<5 năm", "From 5 to 10 years": "5–10", "From 11 to 15 years": "11+",
    "From 16 to 20 years": "11+", "From 21 to 25 years": "11+", "From 26 to 30 years": "11+",
    "From 31 to 35 years": "11+",
    "21 to 30": "21–30", "31 to 40": "31–40", "41 to 50": "41+", "51 to 60": "41+",
    "I did not receive any training": "0", "From 1 to 3 training programs": "1–3",
    "From 4 to 6 training programs": "4–6", "From 7 training programs to more": "7+",
}


SPARSE_ORDINAL_COLS = ["MonthlySalary", "Years_experience_lastorganization", "Years_Experience", "Age"]


def _group(col: str, c: pd.DataFrame) -> dict:
    """Bảng gộp mức (chỉ để hiển thị) cho các cột có mức quá thưa."""
    return {lvl: SHORT[lvl] for lvl in level_order(col, c)}


def bar_panel(ax: plt.Axes, tab: pd.DataFrame, title: str, overall: float, rotate: int = 0) -> None:
    x = np.arange(len(tab))
    ax.bar(x, tab["rate"], color=NAVY, width=0.62, zorder=2)
    ax.errorbar(x, tab["rate"], yerr=[tab["rate"] - tab["ci_lo"], tab["ci_hi"] - tab["rate"]],
                fmt="none", ecolor=GREY, capsize=3, lw=1.2, zorder=3)
    ax.axhline(overall, color=ORANGE, ls="--", lw=1.2, zorder=1)
    for xi, (r, n, hi) in enumerate(zip(tab["rate"], tab["n"], tab["ci_hi"])):  # nhãn nằm trên thanh sai số
        ax.text(xi, hi + 0.02, f"{r:.0%}\nn={n}", ha="center", va="bottom", color="black", fontsize=8.5, fontweight="bold")
    ax.set_xticks(x, tab["level"], rotation=rotate, ha="right" if rotate else "center", fontsize=9)
    ax.set_ylim(0, 1)
    ax.set_yticks(np.arange(0, 1.01, 0.2), [f"{t:.0%}" for t in np.arange(0, 1.01, 0.2)], fontsize=9)
    ax.set_title(title, fontsize=10.5, fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.25, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)


def draw_figure(c: pd.DataFrame, name: str, suptitle: str, panels: list[tuple], footnote: str = "") -> pd.DataFrame:
    """Vẽ lưới 2×2 (hoặc 1×n) các panel tỷ lệ nghỉ việc, lưu ảnh và trả về bảng số liệu gốc."""
    overall = float((c[TARGET_COL] == "Yes").mean())
    ncols = 2 if len(panels) > 2 else len(panels)
    nrows = int(np.ceil(len(panels) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.2 * ncols, 3.9 * nrows + 0.9), squeeze=False)
    tables = []
    for ax, (col, title, group) in zip(axes.ravel(), panels):
        tab = rate_table(c, col, group)
        tables.append(tab)
        bar_panel(ax, tab, title, overall)
    for ax in axes.ravel()[len(panels):]:
        ax.axis("off")
    wrapped = textwrap.fill(suptitle, width=88)
    top = 0.965 if "\n" not in wrapped else 0.935
    fig.suptitle(wrapped, fontsize=12.5, fontweight="bold", x=0.01, ha="left", y=0.995)
    fig.text(0.01, 0.005 if not footnote else 0.012,
             f"Đường cam đứt nét = tỷ lệ chung ({overall:.1%}). Thanh sai số = khoảng tin cậy Wilson 95%. Chỉ tập train (n={len(c)})."
             + (f"\n{footnote}" if footnote else ""), fontsize=8, color=GREY, va="bottom")
    fig.tight_layout(rect=(0, 0.06 if footnote else 0.035, 1, top))
    fig.savefig(FIGURES_DIR / f"{name}.png", dpi=150)
    plt.close(fig)
    return pd.concat(tables, ignore_index=True)


def rate_of(tab: pd.DataFrame, var: str, level: str) -> float:
    return float(tab[(tab["variable"] == var) & (tab["level"] == level)]["rate"].iloc[0])


def make_figures(c: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """5 biểu đồ chọn theo câu hỏi. Tiêu đề tính từ số liệu và có assert bảo vệ câu kết luận."""
    out: dict[str, pd.DataFrame] = {}

    # 1. Cảm nhận và thái độ
    t = pd.concat([rate_table(c, v) for v in ["Job_Satisfaction", "Rewards&Wages_Satisfaction"]])
    r_ns, r_vs = rate_of(t, "Job_Satisfaction", "Not satisfied"), rate_of(t, "Job_Satisfaction", "Very satisfied")
    assert r_ns > r_vs
    out["p2_fig1"] = draw_figure(
        c, "p2_fig1_cam_nhan",
        f"Người kém hài lòng với công việc từng nghỉ việc nhiều hơn hẳn người rất hài lòng ({r_ns:.0%} so với {r_vs:.0%})",
        [("Job_Satisfaction", "Hài lòng chung với công việc", None),
         ("Emotional_Commitment", "Gắn bó tình cảm với tổ chức", None),
         ("Job_Stability", "Cảm thấy công việc ổn định", None),
         ("Rewards&Wages_Satisfaction", "Hài lòng thu nhập so với công sức", None)])

    # 2. Cơ hội và phát triển
    t = rate_table(c, "Job_Opportunities")
    r_opp, r_noopp = rate_of(t, "Job_Opportunities", "Yes"), rate_of(t, "Job_Opportunities", "No")
    assert r_opp > r_noopp
    out["p2_fig2"] = draw_figure(
        c, "p2_fig2_co_hoi",
        f"Có cơ hội việc làm nơi khác đi cùng tỷ lệ nghỉ việc {r_opp:.0%}, so với {r_noopp:.0%} khi không có",
        [("Job_Opportunities", "Có cơ hội việc làm ở tổ chức khác", None),
         ("Get_ Deserved_Promotion", "Được thăng chức xứng đáng", None),
         ("Training_programs_ During_last_three_years", "Số chương trình đào tạo trong 3 năm", _group("Training_programs_ During_last_three_years", c)),
         ("Job_Support", "Mức hỗ trợ của tổ chức", None)])

    # 3. Lương và phúc lợi
    sal_tab = rate_table(c, "MonthlySalary", _group("MonthlySalary", c))
    sal_p = stats.chi2_contingency(pd.crosstab(c["MonthlySalary"].map(_group("MonthlySalary", c)), c[TARGET_COL]))[1]
    allow = rate_table(c, "Allowances")
    r_hi = c.loc[c["Allowances"] >= 3, TARGET_COL].eq("Yes").mean()
    r_lo = c.loc[c["Allowances"] <= 2, TARGET_COL].eq("Yes").mean()
    assert sal_p > 0.05 and r_hi < r_lo
    out["p2_fig3"] = draw_figure(
        c, "p2_fig3_luong_phuc_loi",
        f"Khoảng lương không phân biệt được người nghỉ việc (p = {sal_p:.2f}".replace(".", ",") + f"), nhưng nhận 3–4 loại phụ cấp thì nghỉ ít hơn ({r_hi:.0%} so với {r_lo:.0%})",
        [("MonthlySalary", "Lương tháng (nghìn SAR; 16k+ gộp 4 khoảng thưa)", _group("MonthlySalary", c)),
         ("Allowances", "Số loại phụ cấp được nhận", None),
         ("Bonus", "Có thưởng năm", None),
         ("MedicalInsurance", "Có bảo hiểm y tế", None)])

    # 4. Kinh nghiệm và tuổi
    e = rate_table(c, "Years_experience_lastorganization", _group("Years_experience_lastorganization", c))
    r_short, r_long = float(e["rate"].iloc[0]), float(e["rate"].iloc[-1])
    assert r_short > r_long
    out["p2_fig4"] = draw_figure(
        c, "p2_fig4_kinh_nghiem",
        f"Càng làm lâu ở tổ chức gần nhất càng ít nghỉ việc ({r_short:.0%} khi <5 năm, {r_long:.0%} khi từ 11 năm)",
        [("Years_experience_lastorganization", "Năm làm ở tổ chức gần nhất", _group("Years_experience_lastorganization", c)),
         ("Years_Experience", "Tổng năm kinh nghiệm", _group("Years_Experience", c)),
         ("Age", "Nhóm tuổi", _group("Age", c))],
        footnote="Lưu ý: cột 'năm ở tổ chức gần nhất' gắn một phần với định nghĩa nhãn (người chưa từng nghỉ chỉ có một tổ chức); xem mục rò rỉ ở Phần 1.")

    # 5. Bản đồ nhiệt: cơ hội việc làm × mức hài lòng
    out["p2_fig5"] = heatmap_opportunities_by_satisfaction(c)
    return out


def heatmap_opportunities_by_satisfaction(c: pd.DataFrame) -> pd.DataFrame:
    sat = ORDINAL_CATEGORIES["Job_Satisfaction"]
    y = (c[TARGET_COL] == "Yes").astype(int)
    g = pd.DataFrame({"opp": c["Job_Opportunities"], "sat": c["Job_Satisfaction"], "y": y}).groupby(["opp", "sat"])["y"].agg(["size", "mean"])
    rate = g["mean"].unstack().reindex(index=["No", "Yes"], columns=sat)
    size = g["size"].unstack().reindex(index=["No", "Yes"], columns=sat)
    assert (rate.loc["Yes"] > rate.loc["No"]).all(), "kết luận 'ở mọi mức hài lòng' không còn đúng"

    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    im = ax.imshow(rate.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i in range(2):
        for j in range(len(sat)):
            r = rate.values[i, j]
            ax.text(j, i, f"{r:.0%}\nn={int(size.values[i, j])}", ha="center", va="center",
                    color="white" if r > 0.55 else "black", fontsize=11, fontweight="bold")
    ax.set_xticks(range(len(sat)), sat)
    ax.set_yticks(range(2), ["Không có cơ hội việc làm khác", "Có cơ hội việc làm khác"])
    ax.set_xlabel("Mức hài lòng chung với công việc")
    fig.suptitle(textwrap.fill("Có cơ hội việc làm nơi khác thì tỷ lệ nghỉ việc cao hơn ở mọi mức hài lòng", width=62),
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left", y=0.99)
    fig.colorbar(im, ax=ax, format=lambda v, _: f"{v:.0%}", label="Tỷ lệ Attrition = Yes")
    fig.text(0.01, 0.01, f"Chỉ tập train (n={len(c)}). Số trong ô = tỷ lệ nghỉ việc và số phiếu.", fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    fig.savefig(FIGURES_DIR / "p2_fig5_ban_do_nhiet.png", dpi=150)
    plt.close(fig)
    long = rate.stack().rename("rate").to_frame().join(size.stack().rename("n")).reset_index()
    long.columns = ["Job_Opportunities", "Job_Satisfaction", "rate", "n"]
    return long


# ----------------------------------------------------------------------------- chạy
def run_phase2() -> None:
    ensure_output_dirs()
    train_raw, _ = load_split()  # tập test không được đọc vào phân tích nào ở đây
    c = clean(train_raw)
    summary, levels = verify_cleaning(train_raw, c)
    logic = check_logic(c)

    label = c[TARGET_COL].value_counts().rename_axis(TARGET_COL).reset_index(name="n")
    label["%"] = (label["n"] / label["n"].sum() * 100).round(2)
    nums = numeric_summary(c)
    assoc = association_table(c)
    all_rates = pd.concat([rate_table(c, col) for col in FEATURE_COLS], ignore_index=True)
    figs = make_figures(c)

    summary.to_csv(TABLES_DIR / "p2_before_after.csv", index=False, encoding="utf-8-sig")
    levels.to_csv(TABLES_DIR / "p2_levels_before_after.csv", encoding="utf-8-sig")
    logic.to_csv(TABLES_DIR / "p2_logic_checks.csv", index=False, encoding="utf-8-sig")
    label.to_csv(TABLES_DIR / "p2_label_distribution.csv", index=False, encoding="utf-8-sig")
    nums.to_csv(TABLES_DIR / "p2_numeric_summary.csv", encoding="utf-8-sig")
    assoc.to_csv(TABLES_DIR / "p2_association.csv", index=False, encoding="utf-8-sig")
    all_rates.to_csv(TABLES_DIR / "p2_attrition_rate_by_level.csv", index=False, encoding="utf-8-sig")
    for name, tab in figs.items():
        tab.to_csv(TABLES_DIR / f"{name}_table.csv", index=False, encoding="utf-8-sig")

    pd.set_option("display.width", 200, "display.max_columns", 30, "display.max_colwidth", 70)
    print("=== KIỂM CHỨNG LÀM SẠCH TRƯỚC–SAU (train) ===\n", summary.to_string(index=False))
    print("\nCác cột có số mức thay đổi:\n", levels.to_string())
    print("\n=== KIỂM TRA LOGIC GIỮA CÁC CÂU TRẢ LỜI ===\n", logic.to_string(index=False))
    print("\n=== PHÂN PHỐI NHÃN ===\n", label.to_string(index=False))
    print("\n=== BIẾN ĐỊNH LƯỢNG ===\n", nums.to_string())
    print("\n=== LIÊN HỆ ĐẶC TRƯNG – NHÃN (xếp theo Cramér V) ===\n",
          assoc.round(4).to_string(index=False))
    for name, tab in figs.items():
        print(f"\n--- Bảng số liệu của {name} ---\n", tab.round(3).to_string(index=False))
    print(f"\nĐã lưu bảng vào {TABLES_DIR} và ảnh vào {FIGURES_DIR}")


if __name__ == "__main__":
    run_phase2()
