"""Bước 0: kiểm tra tệp Excel gốc tải từ Mendeley và chuyển sang CSV, KHÔNG sửa giá trị nào.

Chạy một lần:  python -m src.s0_convert_raw
Notebook nộp bài chỉ cần đọc data/saudi_attrition_raw.csv (không cần openpyxl).
"""

from __future__ import annotations

import hashlib

import pandas as pd

from src.common import RAW_CSV_PATH, RAW_XLSX_PATH, RAW_XLSX_SHA256


def sha256_of(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def convert() -> None:
    digest = sha256_of(RAW_XLSX_PATH)
    assert digest == RAW_XLSX_SHA256, f"Tệp gốc khác với bản trên Mendeley: {digest}"

    xlsx = pd.read_excel(RAW_XLSX_PATH, sheet_name=None, dtype=str, keep_default_na=False)
    assert list(xlsx) == ["Sheet1"], f"Số sheet bất thường: {list(xlsx)}"
    df = xlsx["Sheet1"]
    df.to_csv(RAW_CSV_PATH, index=False, encoding="utf-8")

    back = pd.read_csv(RAW_CSV_PATH, dtype=str, keep_default_na=False)
    assert back.shape == df.shape and back.equals(df), "CSV không khớp với Excel gốc"
    print(f"SHA-256 khớp Mendeley. Đã ghi {RAW_CSV_PATH.name}: {df.shape[0]} dòng × {df.shape[1]} cột")


if __name__ == "__main__":
    convert()
