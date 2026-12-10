"""Giai đoạn 2 (mục bổ sung theo góp ý của thầy): dấu hiệu cho thấy dữ liệu là mô phỏng.

Mục tiêu: biến nhận xét "dữ liệu mô phỏng" thành bằng chứng định lượng, để Phần 1 và
Phần 6 nói rõ giới hạn có căn cứ. Chỉ dùng tập train (không chạm vào test.csv).
"""

from __future__ import annotations

import pandas as pd
from scipy import stats

from src.common import TABLES_DIR, ensure_output_dirs, load_raw_splits

JOB_LEVEL_ORDER = {"Entry": 0, "Mid": 1, "Senior": 2}


def _chi2_uniform_p(series: pd.Series) -> float:
    """p-value của kiểm định chi bình phương: các giá trị có xuất hiện đều nhau không."""
    counts = series.value_counts().sort_index().to_numpy()
    return float(stats.chisquare(counts).pvalue)


def build_synthetic_signals(train_df: pd.DataFrame) -> pd.DataFrame:
    """Tính các dấu hiệu bất thường so với dữ liệu nhân sự thật."""
    n = len(train_df)
    age = train_df["Age"]
    yac = train_df["Years at Company"]
    tenure = train_df["Company Tenure"]
    income = train_df["Monthly Income"]
    level = train_df["Job Level"].map(JOB_LEVEL_ORDER)

    started_before_16 = int((yac > age - 16).sum())
    tenure_gt_age = int((tenure > age).sum())
    yac_gt_tenure = int((yac > tenure).sum())
    months_conflict = int((yac * 12 > tenure).sum())
    rho_level_income = float(stats.spearmanr(level, income)[0])
    median_income_by_level = train_df.groupby("Job Level")["Monthly Income"].median()
    rho_age_dep = float(stats.spearmanr(age, train_df["Number of Dependents"])[0])
    rho_age_income = float(stats.spearmanr(age, income)[0])
    dep_by_marital = train_df.groupby("Marital Status")["Number of Dependents"].mean()

    rows = [
        (
            "Bắt đầu làm ở công ty hiện tại trước 16 tuổi (Years at Company > Age - 16)",
            f"{started_before_16:,} dòng ({started_before_16 / n:.1%})",
            "Gần 0%",
        ),
        (
            "Company Tenure > Age",
            f"{tenure_gt_age:,} dòng ({tenure_gt_age / n:.1%})",
            "0% nếu là thâm niên cá nhân (năm)",
        ),
        (
            "Years at Company > Company Tenure",
            f"{yac_gt_tenure:,} dòng",
            "Company Tenure luôn ≥ Years at Company, nên Company Tenure gắn với cá nhân chứ không phải tuổi công ty",
        ),
        (
            "Giả thuyết Company Tenure tính theo tháng: Years at Company × 12 > Company Tenure",
            f"{months_conflict:,} dòng ({months_conflict / n:.1%})",
            "0% nếu đơn vị là tháng, nên giả thuyết 'tháng' bị bác bỏ",
        ),
        (
            "Tương quan Spearman Job Level ~ Monthly Income",
            f"ρ = {rho_level_income:+.3f}; trung vị Entry/Mid/Senior = "
            + " / ".join(f"{median_income_by_level[k]:,.0f}" for k in JOB_LEVEL_ORDER),
            "Dương rõ rệt (cấp cao lương cao hơn)",
        ),
        (
            "Tương quan Spearman Age ~ Monthly Income",
            f"ρ = {rho_age_income:+.3f}",
            "Dương (thâm niên tăng lương)",
        ),
        (
            "Tương quan Spearman Age ~ Number of Dependents",
            f"ρ = {rho_age_dep:+.3f}",
            "Dương (lớn tuổi thường nhiều người phụ thuộc hơn)",
        ),
        (
            "Số người phụ thuộc trung bình theo Marital Status",
            " / ".join(f"{k}: {v:.2f}" for k, v in dep_by_marital.items()),
            "Single thấp hơn hẳn Married",
        ),
        (
            "Age phân phối đều từ 18 đến 59 (kiểm định chi bình phương)",
            f"p = {_chi2_uniform_p(age):.3f}",
            "Không đều (lực lượng lao động thật lệch về nhóm tuổi giữa)",
        ),
        (
            "Distance from Home phân phối đều từ 1 đến 99 (kiểm định chi bình phương)",
            f"p = {_chi2_uniform_p(train_df['Distance from Home']):.3f}",
            "Lệch phải (đa số ở gần)",
        ),
    ]
    return pd.DataFrame(rows, columns=["Kiểm tra", "Kết quả trên train.csv", "Kỳ vọng ở dữ liệu thật"])


def run_synthetic_signals() -> pd.DataFrame:
    ensure_output_dirs()
    train_df, _ = load_raw_splits()  # chỉ dùng train
    signals = build_synthetic_signals(train_df)
    out_path = TABLES_DIR / "p2a_synthetic_signals.csv"
    signals.to_csv(out_path, index=False, encoding="utf-8-sig")
    print("=== DẤU HIỆU DỮ LIỆU MÔ PHỎNG (TẬP TRAIN) ===")
    print(signals.to_string(index=False))
    print(f"\nĐã lưu: {out_path}")
    return signals


if __name__ == "__main__":
    run_synthetic_signals()
