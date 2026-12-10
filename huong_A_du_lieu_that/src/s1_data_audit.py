"""Giai đoạn 1 (hướng A): kiểm kê dữ liệu khảo sát, rà soát rò rỉ, tách tập test cố định.

Chạy:  python -m src.s1_data_audit
"""

from __future__ import annotations

import pandas as pd
from scipy import stats
from sklearn.model_selection import train_test_split

from src.common import (
    COLUMN_SPECS,
    ID_COL,
    LEAKAGE_COLS,
    RANDOM_STATE,
    TABLES_DIR,
    TARGET_COL,
    TARGET_MAPPING,
    TEST_IDS_PATH,
    TEST_SIZE,
    ensure_output_dirs,
    load_raw,
    normalize_text,
    validate_schema,
)


def summarize_overview(df: pd.DataFrame) -> pd.DataFrame:
    """Bảng tổng quan toàn bộ dữ liệu gốc (trước khi tách)."""
    text_cols = df.select_dtypes(exclude="number").columns
    blank_cells = int(sum((df[c].str.strip() == "").sum() for c in text_cols))
    dirty_cells = int(sum((df[c] != df[c].map(normalize_text)).sum() for c in text_cols))
    y = df[TARGET_COL].map(normalize_text)
    rows = [
        ("Số dòng (số phiếu khảo sát hợp lệ)", f"{len(df):,} (khảo sát gốc 1.200 phiếu)"),
        ("Số cột", f"{df.shape[1]} (1 ID + 1 nhãn + 33 đặc trưng)"),
        ("Ô trống", str(blank_cells)),
        ("Ô có khoảng trắng thừa (đầu/cuối, \\xa0, cách đôi)", f"{dirty_cells:,}"),
        ("Dòng trùng hoàn toàn", str(int(df.duplicated().sum()))),
        ("Dòng trùng khi bỏ ID (sau chuẩn hóa khoảng trắng)",
         str(int(df.drop(columns=ID_COL).apply(lambda s: s.map(normalize_text)).duplicated().sum()))),
        ("Nhãn Attrition = Yes / No", f"{(y == 'Yes').sum()} / {(y == 'No').sum()} ({(y == 'Yes').mean():.1%} Yes)"),
    ]
    return pd.DataFrame(rows, columns=["Hạng mục", "Giá trị"])


def build_column_inventory(df: pd.DataFrame) -> pd.DataFrame:
    """Bảng mô tả và kiểm kê đủ 35 cột."""
    records = []
    for idx, col in enumerate(df.columns, start=1):
        spec = COLUMN_SPECS[col]
        s = df[col]
        if pd.api.types.is_numeric_dtype(s):
            values, n_raw, n_clean, n_dirty = f"{s.min()} .. {s.max()}", s.nunique(), s.nunique(), 0
        else:
            clean = s.map(normalize_text)
            top = clean.value_counts()
            values = ", ".join(top.index[:8]) + (f", ... (+{len(top) - 8} mức)" if len(top) > 8 else "")
            n_raw, n_clean, n_dirty = s.nunique(), clean.nunique(), int((s != clean).sum())
        records.append({
            "STT": idx,
            "Tên cột": col,
            "Câu hỏi": spec["q"],
            "Ý nghĩa": spec["meaning"],
            "Đơn vị": spec["unit"],
            "Loại biến": spec["var_type"],
            "Biết lúc dự đoán?": spec["known_at_pred"],
            "Số mức (thô)": int(n_raw),
            "Số mức (sau bỏ khoảng trắng)": int(n_clean),
            "Ô có khoảng trắng thừa": n_dirty,
            "Giá trị quan sát": values,
        })
    return pd.DataFrame(records)


def make_or_check_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tách 80/20 phân tầng theo nhãn, lưu danh sách ID test. Nếu đã có tệp thì kiểm tra khớp."""
    y = df[TARGET_COL].map(normalize_text).map(TARGET_MAPPING)
    train_df, test_df = train_test_split(
        df, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE
    )
    new_ids = pd.DataFrame({ID_COL: sorted(test_df[ID_COL])})
    if TEST_IDS_PATH.exists():
        saved = pd.read_csv(TEST_IDS_PATH)
        assert saved[ID_COL].tolist() == new_ids[ID_COL].tolist(), "Tập test đã lưu khác với lần tách này!"
    else:
        new_ids.to_csv(TEST_IDS_PATH, index=False)
    assert not set(train_df[ID_COL]) & set(test_df[ID_COL])
    return train_df, test_df


def audit_id_on_train(train_df: pd.DataFrame) -> pd.DataFrame:
    """Chỉ trên train: ID (thứ tự phiếu) có liên quan tới nhãn không?"""
    y = train_df[TARGET_COL].map(normalize_text).map(TARGET_MAPPING)
    rho, p = stats.spearmanr(train_df[ID_COL], y)
    out = train_df.assign(_y=y).groupby("_y")[ID_COL].agg(["count", "min", "median", "max"])
    out.index = out.index.map({0: "No", 1: "Yes"}).rename(TARGET_COL)
    out["spearman_rho"] = round(float(rho), 4)
    out["p_value"] = round(float(p), 4)
    return out.reset_index()


def run_phase1_audit() -> None:
    ensure_output_dirs()
    df = load_raw()
    validate_schema(df, "raw")

    overview = summarize_overview(df)
    inventory = build_column_inventory(df)
    train_df, test_df = make_or_check_split(df)
    id_audit = audit_id_on_train(train_df)

    split_rows = []
    for name, part in (("train", train_df), ("test", test_df)):
        y = part[TARGET_COL].map(normalize_text)
        split_rows.append({"Tập": name, "Số dòng": len(part), "Tỷ lệ Yes": round((y == "Yes").mean(), 4)})
    split_df = pd.DataFrame(split_rows)

    overview.to_csv(TABLES_DIR / "p1_dataset_summary.csv", index=False, encoding="utf-8-sig")
    inventory.to_csv(TABLES_DIR / "p1_column_inventory.csv", index=False, encoding="utf-8-sig")
    id_audit.to_csv(TABLES_DIR / "p1_id_leakage_check.csv", index=False, encoding="utf-8-sig")
    split_df.to_csv(TABLES_DIR / "p1_split.csv", index=False, encoding="utf-8-sig")

    print("=== TỔNG QUAN DỮ LIỆU GỐC ===")
    print(overview.to_string(index=False))
    print("\n=== KIỂM KÊ 35 CỘT ===")
    print(inventory[["STT", "Tên cột", "Câu hỏi", "Loại biến", "Số mức (thô)",
                     "Số mức (sau bỏ khoảng trắng)", "Ô có khoảng trắng thừa"]].to_string(index=False))
    print("\n=== TÁCH TẬP (phân tầng theo nhãn, random_state=42) ===")
    print(split_df.to_string(index=False))
    print("\n=== ID ~ NHÃN (CHỈ TRÊN TRAIN) ===")
    print(id_audit.to_string(index=False))
    print(f"\nCột loại vì rò rỉ: {LEAKAGE_COLS}; cột định danh loại: ['{ID_COL}']")


if __name__ == "__main__":
    run_phase1_audit()
