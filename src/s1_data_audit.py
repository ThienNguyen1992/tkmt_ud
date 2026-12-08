"""Giai đoạn 1: Kiểm kê dữ liệu nguồn, đối chiếu cấu trúc 24 cột và rà soát rò rỉ dữ liệu."""

from __future__ import annotations

import pandas as pd
from scipy import stats

from src.common import (
    COLUMN_SPECS,
    ID_COL,
    TABLES_DIR,
    TARGET_COL,
    TARGET_MAPPING,
    TEST_PATH,
    TRAIN_PATH,
    ensure_output_dirs,
    load_raw_splits,
    validate_schema,
)


def summarize_dataset_overview(
    train_df: pd.DataFrame, test_df: pd.DataFrame
) -> pd.DataFrame:
    """Tạo bảng tóm tắt tổng quan cho hai tập train và test gốc."""
    overlap_ids = len(set(train_df[ID_COL]).intersection(set(test_df[ID_COL])))
    assert overlap_ids == 0, f"Phát hiện {overlap_ids} Employee ID trùng giữa train và test"

    total_rows = len(train_df) + len(test_df)
    rows = [
        ("Số dòng tập train (archive/train.csv)", f"{len(train_df):,}"),
        ("Số dòng tập test (archive/test.csv)", f"{len(test_df):,}"),
        ("Tổng số dòng toàn bộ dữ liệu", f"{total_rows:,}"),
        ("Tỷ lệ chia sẵn Train / Test", f"{len(train_df)/total_rows:.2%} / {len(test_df)/total_rows:.2%}"),
        ("Số cột", f"{train_df.shape[1]} (1 ID + 22 đặc trưng + 1 nhãn)"),
        ("Dung lượng train.csv / test.csv", f"{TRAIN_PATH.stat().st_size / 1e6:.2f} MB / {TEST_PATH.stat().st_size / 1e6:.2f} MB"),
        ("Số dòng trùng lặp hoàn toàn (Train / Test)", f"{train_df.duplicated().sum()} / {test_df.duplicated().sum()}"),
        ("Tổng số ô thiếu NaN (Train / Test)", f"{int(train_df.isna().sum().sum())} / {int(test_df.isna().sum().sum())}"),
        ("Số Employee ID giao nhau giữa Train và Test", str(overlap_ids)),
    ]
    return pd.DataFrame(rows, columns=["Hạng mục", "Giá trị"])


def build_column_inventory(
    train_df: pd.DataFrame, test_df: pd.DataFrame
) -> pd.DataFrame:
    """Xây dựng bảng mô tả và kiểm kê đầy đủ 24 cột."""
    records = []
    for idx, col in enumerate(train_df.columns, start=1):
        spec = COLUMN_SPECS[col]
        s_tr = train_df[col]
        s_te = test_df[col]
        if pd.api.types.is_numeric_dtype(s_tr):
            observed_range = f"{s_tr.min():,} .. {s_tr.max():,}"
        else:
            observed_range = ", ".join(map(str, s_tr.unique().tolist()))

        records.append(
            {
                "STT": idx,
                "Tên cột": col,
                "Kiểu dtype": str(s_tr.dtype),
                "Thiếu (Train)": int(s_tr.isna().sum()),
                "Thiếu (Test)": int(s_te.isna().sum()),
                "Số giá trị duy nhất (Train)": int(s_tr.nunique(dropna=True)),
                "Ý nghĩa": spec["meaning"],
                "Đơn vị": spec["unit"],
                "Loại biến": spec["var_type"],
                "Biết tại thời điểm dự đoán?": spec["known_at_pred"],
                "Giá trị quan sát (Train)": observed_range,
            }
        )
    return pd.DataFrame(records)


def audit_identifier_leakage(train_df: pd.DataFrame) -> pd.DataFrame:
    """Kiểm tra trên tập train xem Employee ID có mang tín hiệu rò rỉ với nhãn hay không."""
    y = train_df[TARGET_COL].map(TARGET_MAPPING)
    rho, p_val = stats.spearmanr(train_df[ID_COL], y)

    grouped = (
        train_df.groupby(TARGET_COL)[ID_COL]
        .agg(["count", "min", "median", "mean", "max"])
        .reset_index()
    )
    grouped["spearman_rho_with_target"] = round(float(rho), 6)
    grouped["spearman_p_value"] = round(float(p_val), 6)
    return grouped


def run_phase1_audit() -> None:
    """Chạy toàn bộ kiểm kê Giai đoạn 1 và xuất bảng CSV."""
    ensure_output_dirs()
    train_df, test_df = load_raw_splits()
    validate_schema(train_df, "train")
    validate_schema(test_df, "test")

    overview_df = summarize_dataset_overview(train_df, test_df)
    inventory_df = build_column_inventory(train_df, test_df)
    id_audit_df = audit_identifier_leakage(train_df)

    overview_df.to_csv(TABLES_DIR / "p1_dataset_summary.csv", index=False, encoding="utf-8-sig")
    inventory_df.to_csv(TABLES_DIR / "p1_column_inventory.csv", index=False, encoding="utf-8-sig")
    id_audit_df.to_csv(TABLES_DIR / "p1_id_leakage_check.csv", index=False, encoding="utf-8-sig")

    print("=== TÓM TẮT DỮ LIỆU NGUỒN ===")
    print(overview_df.to_string(index=False))
    print("\n=== KIỂM KÊ 24 CỘT (TẬP TRAIN) ===")
    print(
        inventory_df[
            ["STT", "Tên cột", "Kiểu dtype", "Thiếu (Train)", "Số giá trị duy nhất (Train)", "Loại biến"]
        ].to_string(index=False)
    )
    print("\n=== KIỂM TRA RÒ RỈ EMPLOYEE ID TRÊN TRAIN ===")
    print(id_audit_df.to_string(index=False))
    print(
        "\nĐã lưu bảng kiểm kê vào:\n"
        f"- {TABLES_DIR / 'p1_dataset_summary.csv'}\n"
        f"- {TABLES_DIR / 'p1_column_inventory.csv'}\n"
        f"- {TABLES_DIR / 'p1_id_leakage_check.csv'}"
    )


if __name__ == "__main__":
    run_phase1_audit()
