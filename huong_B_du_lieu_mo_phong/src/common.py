"""Cấu hình dùng chung, hằng số phân nhóm biến và hàm đọc/kiểm tra dữ liệu."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = PROJECT_ROOT / "archive"
TRAIN_PATH = ARCHIVE_DIR / "train.csv"
TEST_PATH = ARCHIVE_DIR / "test.csv"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"
DOCS_DIR = PROJECT_ROOT / "docs"

RANDOM_STATE = 42

ID_COL = "Employee ID"
TARGET_COL = "Attrition"
TARGET_MAPPING: Dict[str, int] = {"Stayed": 0, "Left": 1}

NUMERIC_COLS: List[str] = [
    "Age",
    "Years at Company",
    "Monthly Income",
    "Number of Promotions",
    "Distance from Home",
    "Number of Dependents",
    "Company Tenure",
]

BINARY_COLS: List[str] = [
    "Gender",
    "Overtime",
    "Remote Work",
    "Leadership Opportunities",
    "Innovation Opportunities",
]

NOMINAL_COLS: List[str] = [
    "Job Role",
    "Marital Status",
]

ORDINAL_CATEGORIES: Dict[str, List[str]] = {
    "Work-Life Balance": ["Poor", "Fair", "Good", "Excellent"],
    "Job Satisfaction": ["Low", "Medium", "High", "Very High"],
    "Performance Rating": ["Low", "Below Average", "Average", "High"],
    "Education Level": [
        "High School",
        "Associate Degree",
        "Bachelor’s Degree",
        "Master’s Degree",
        "PhD",
    ],
    "Job Level": ["Entry", "Mid", "Senior"],
    "Company Size": ["Small", "Medium", "Large"],
    "Company Reputation": ["Poor", "Fair", "Good", "Excellent"],
    "Employee Recognition": ["Low", "Medium", "High", "Very High"],
}

ORDINAL_COLS: List[str] = list(ORDINAL_CATEGORIES.keys())
FEATURE_COLS: List[str] = NUMERIC_COLS + BINARY_COLS + NOMINAL_COLS + ORDINAL_COLS
EXPECTED_COLUMNS: List[str] = [ID_COL] + FEATURE_COLS + [TARGET_COL]

COLUMN_SPECS: Dict[str, Dict[str, str]] = {
    "Employee ID": {
        "meaning": "Mã định danh duy nhất của nhân viên",
        "unit": "Không có (ID)",
        "var_type": "Định danh (loại khỏi mô hình)",
        "known_at_pred": "Có (nhưng chỉ là khóa định danh, không mang ý nghĩa dự đoán)",
        "values_note": "Số nguyên từ 1 đến 74.498",
    },
    "Age": {
        "meaning": "Tuổi của nhân viên",
        "unit": "Năm (tuổi)",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (18–59 trên tập train)",
    },
    "Gender": {
        "meaning": "Giới tính của nhân viên",
        "unit": "Không có",
        "var_type": "Định tính nhị phân",
        "known_at_pred": "Có",
        "values_note": "Male, Female",
    },
    "Years at Company": {
        "meaning": "Số năm làm việc tại công ty hiện tại",
        "unit": "Năm",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (1–51 trên tập train)",
    },
    "Job Role": {
        "meaning": "Nhóm ngành/vai trò công việc",
        "unit": "Không có",
        "var_type": "Định tính danh nghĩa",
        "known_at_pred": "Có",
        "values_note": "Technology, Healthcare, Education, Media, Finance",
    },
    "Monthly Income": {
        "meaning": "Thu nhập hàng tháng của nhân viên",
        "unit": "Tiền tệ giả lập (thường hiểu là USD/tháng)",
        "var_type": "Định lượng liên tục/rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (1.316–16.149 trên tập train)",
    },
    "Work-Life Balance": {
        "meaning": "Mức độ cân bằng công việc – cuộc sống",
        "unit": "Thang đo 4 mức",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có (từ khảo sát định kỳ)",
        "values_note": "Poor < Fair < Good < Excellent",
    },
    "Job Satisfaction": {
        "meaning": "Mức độ hài lòng với công việc",
        "unit": "Thang đo 4 mức",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có (từ khảo sát định kỳ)",
        "values_note": "Low < Medium < High < Very High",
    },
    "Performance Rating": {
        "meaning": "Đánh giá hiệu suất làm việc gần nhất",
        "unit": "Thang đo 4 mức",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "Low < Below Average < Average < High",
    },
    "Number of Promotions": {
        "meaning": "Số lần được thăng chức",
        "unit": "Lần",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (0–4 trên tập train)",
    },
    "Overtime": {
        "meaning": "Có thường xuyên làm thêm giờ hay không",
        "unit": "Không có",
        "var_type": "Định tính nhị phân",
        "known_at_pred": "Có",
        "values_note": "No, Yes",
    },
    "Distance from Home": {
        "meaning": "Khoảng cách từ nhà đến nơi làm việc",
        "unit": "Đơn vị khoảng cách giả lập (km/dặm, không ghi rõ ở nguồn)",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (1–99 trên tập train)",
    },
    "Education Level": {
        "meaning": "Trình độ học vấn cao nhất",
        "unit": "Cấp bậc học vấn",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "High School < Associate Degree < Bachelor’s Degree < Master’s Degree < PhD",
    },
    "Marital Status": {
        "meaning": "Tình trạng hôn nhân",
        "unit": "Không có",
        "var_type": "Định tính danh nghĩa",
        "known_at_pred": "Có",
        "values_note": "Single, Married, Divorced",
    },
    "Number of Dependents": {
        "meaning": "Số người phụ thuộc",
        "unit": "Người",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có",
        "values_note": "Số nguyên (0–6 trên tập train)",
    },
    "Job Level": {
        "meaning": "Cấp bậc công việc hiện tại",
        "unit": "Cấp bậc",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "Entry < Mid < Senior",
    },
    "Company Size": {
        "meaning": "Quy mô công ty",
        "unit": "Nhóm quy mô",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "Small < Medium < Large",
    },
    "Company Tenure": {
        "meaning": "Số năm hoạt động/thâm niên gắn với công ty (cần lưu ý: có giá trị tới 128, lớn hơn tuổi nhân viên)",
        "unit": "Năm",
        "var_type": "Định lượng rời rạc",
        "known_at_pred": "Có (cần giải thích cẩn trọng ý nghĩa ở Phần 2)",
        "values_note": "Số nguyên (2–128 trên tập train)",
    },
    "Remote Work": {
        "meaning": "Có làm việc từ xa hay không",
        "unit": "Không có",
        "var_type": "Định tính nhị phân",
        "known_at_pred": "Có",
        "values_note": "No, Yes",
    },
    "Leadership Opportunities": {
        "meaning": "Có cơ hội phát triển vai trò lãnh đạo hay không",
        "unit": "Không có",
        "var_type": "Định tính nhị phân",
        "known_at_pred": "Có",
        "values_note": "No, Yes",
    },
    "Innovation Opportunities": {
        "meaning": "Có cơ hội tham gia đổi mới/sáng tạo hay không",
        "unit": "Không có",
        "var_type": "Định tính nhị phân",
        "known_at_pred": "Có",
        "values_note": "No, Yes",
    },
    "Company Reputation": {
        "meaning": "Đánh giá uy tín của công ty",
        "unit": "Thang đo 4 mức",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "Poor < Fair < Good < Excellent",
    },
    "Employee Recognition": {
        "meaning": "Mức độ ghi nhận đóng góp của nhân viên",
        "unit": "Thang đo 4 mức",
        "var_type": "Định tính thứ bậc",
        "known_at_pred": "Có",
        "values_note": "Low < Medium < High < Very High",
    },
    "Attrition": {
        "meaning": "Nhãn mục tiêu: nhân viên ở lại hay nghỉ việc",
        "unit": "Không có",
        "var_type": "Biến mục tiêu nhị phân (Nhãn)",
        "known_at_pred": "Không (là kết quả cần dự đoán)",
        "values_note": "Stayed (0), Left (1)",
    },
}


def ensure_output_dirs() -> None:
    """Tạo sẵn các thư mục outputs và docs nếu chưa tồn tại."""
    for path in (OUTPUTS_DIR, TABLES_DIR, FIGURES_DIR, DOCS_DIR):
        path.mkdir(parents=True, exist_ok=True)


def load_raw_splits() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc tập train và tập test gốc từ thư mục archive."""
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)
    return train_df, test_df


def validate_schema(df: pd.DataFrame, name: str = "dataset") -> None:
    """Kiểm tra đúng đủ 24 cột và tập giá trị hợp lệ của biến phân loại/nhãn."""
    missing_cols = set(EXPECTED_COLUMNS) - set(df.columns)
    extra_cols = set(df.columns) - set(EXPECTED_COLUMNS)
    assert not missing_cols and not extra_cols, (
        f"{name}: lệch cột (missing={missing_cols}, extra={extra_cols})"
    )
    assert len(df.columns) == 24, f"{name}: phải có đúng 24 cột, hiện có {len(df.columns)}"

    for col, allowed in ORDINAL_CATEGORIES.items():
        observed = set(df[col].dropna().unique())
        assert observed.issubset(set(allowed)), (
            f"{name} - {col}: phát hiện giá trị ngoài danh mục {observed - set(allowed)}"
        )

    observed_target = set(df[TARGET_COL].dropna().unique())
    assert observed_target == set(TARGET_MAPPING.keys()), (
        f"{name} - {TARGET_COL}: nhãn không khớp {observed_target}"
    )
