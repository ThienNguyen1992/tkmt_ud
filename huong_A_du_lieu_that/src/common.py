"""Cấu hình dùng chung cho hướng A: đường dẫn, nhóm biến, mô tả cột, hàm đọc dữ liệu.

Dữ liệu: Saudi Employee Attrition Dataset (Alqahtani, Almagrabi, Alharbi — King Abdulaziz
University), Mendeley Data, DOI 10.17632/6z2hty8php.1, giấy phép CC BY 4.0.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
RAW_XLSX_PATH = RAW_DIR / "Original Dataset of Employee Attrition.xlsx"
RAW_CSV_PATH = DATA_DIR / "saudi_attrition_raw.csv"
TEST_IDS_PATH = DATA_DIR / "split_test_ids.csv"

# SHA-256 do Mendeley công bố cho tệp gốc (kiểm tra tệp tải về không bị thay đổi)
RAW_XLSX_SHA256 = "9a44efec36c467062d1a19230a31eb0c101b3407f0da0ed8c3e1812bbef79650"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"
DOCS_DIR = PROJECT_ROOT / "docs"

RANDOM_STATE = 42
TEST_SIZE = 0.2

ID_COL = "ID"
TARGET_COL = "Attrition"
TARGET_MAPPING: Dict[str, int] = {"No": 0, "Yes": 1}

# Cột bị loại khỏi tập đặc trưng ngay từ Phần 1 (lý do ở COLUMN_SPECS và docs/giai_doan_1.md)
LEAKAGE_COLS: List[str] = ["Health_Issues"]

NUMERIC_COLS: List[str] = ["Allowances"]

BINARY_COLS: List[str] = [
    "Gender",
    "MedicalInsurance",
    "Bonus",
    "OverTime",
    "Rewards&Wages_Satisfaction",
    "Get_ Deserved_Promotion",
    "Useful_Training_Programs",
    "Recognition",
    "Job_Stability",
    "Job_Opportunities",
]

NOMINAL_COLS: List[str] = [
    "Maritalstatus",
    "Sector",
    "Department",
    "JobTitle",
    "Payment_Overtime",
]

EXPERIENCE_LEVELS = [
    "Less than 5 years",
    "From 5 to 10 years",
    "From 11 to 15 years",
    "From 16 to 20 years",
    "From 21 to 25 years",
    "From 26 to 30 years",
    "From 31 to 35 years",
    "From 36 to 40 years",
]
LOW_MEDIUM_HIGH = ["Low", "Medium", "High"]
EASY_MEDIUM_DIFFICULT = ["Easy", "Medium", "Difficult"]
NO_SOMETIMES_YES = ["No", "Sometimes", "Yes"]

# Thứ tự mức (sau khi chuẩn hóa khoảng trắng bằng normalize_text)
ORDINAL_CATEGORIES: Dict[str, List[str]] = {
    "Age": ["21 to 30", "31 to 40", "41 to 50", "51 to 60"],
    "Academic_degree": ["Diploma or secondary", "Bachelor's", "Master's", "Ph.D"],
    "Years_Experience": EXPERIENCE_LEVELS,
    "Years_experience_lastorganization": EXPERIENCE_LEVELS,
    "MonthlySalary": [
        "Less than 5000 SAR",
        "From 5000 to 10000 S.R",
        "From 11000 to 15000 S.R",
        "From 16000 to 20000 S.R",
        "From 21000 to 25000 S.R",
        "From 26000 to 30000 S.R",
        "S.R 31000 - and more",
    ],
    "Training_programs_ During_last_three_years": [
        "I did not receive any training",
        "From 1 to 3 training programs",
        "From 4 to 6 training programs",
        "From 7 training programs to more",
    ],
    "Business_Travel": ["I do not travel for work", "Travel rarely", "Travel frequently"],
    "Job_Support": LOW_MEDIUM_HIGH,
    "Emotional_Commitment": LOW_MEDIUM_HIGH,
    "Job_Engagement": EASY_MEDIUM_DIFFICULT,
    "Distance_to_work": ["Close", "Medium", "Far"],
    "Work_Live_Balance": EASY_MEDIUM_DIFFICULT,
    "Physical_Stress": NO_SOMETIMES_YES,
    "Psychological_Exhaustion": NO_SOMETIMES_YES,
    "Environment_Satisfaction": LOW_MEDIUM_HIGH,
    "Job_Satisfaction": ["Not satisfied", "Satisfied", "Very satisfied"],
}
ORDINAL_COLS: List[str] = list(ORDINAL_CATEGORIES.keys())

BINARY_LEVELS: Dict[str, List[str]] = {c: ["No", "Yes"] for c in BINARY_COLS + LEAKAGE_COLS}
BINARY_LEVELS["Gender"] = ["Female", "Male"]

FEATURE_COLS: List[str] = NUMERIC_COLS + BINARY_COLS + NOMINAL_COLS + ORDINAL_COLS

# Thứ tự cột đúng như tệp gốc (sau khi bỏ khoảng trắng đầu/cuối tên cột)
EXPECTED_COLUMNS: List[str] = [
    "ID", "Attrition", "Gender", "Age", "Maritalstatus", "Academic_degree",
    "Years_Experience", "Years_experience_lastorganization", "Sector", "Department",
    "JobTitle", "MonthlySalary", "Allowances", "MedicalInsurance", "Bonus", "OverTime",
    "Payment_Overtime", "Rewards&Wages_Satisfaction", "Get_ Deserved_Promotion",
    "Training_programs_ During_last_three_years", "Useful_Training_Programs",
    "Business_Travel", "Job_Support", "Recognition", "Emotional_Commitment",
    "Job_Engagement", "Distance_to_work", "Work_Live_Balance", "Physical_Stress",
    "Psychological_Exhaustion", "Job_Stability", "Health_Issues",
    "Environment_Satisfaction", "Job_Satisfaction", "Job_Opportunities",
]
assert set(EXPECTED_COLUMNS) == {ID_COL, TARGET_COL, *FEATURE_COLS, *LEAKAGE_COLS}

# Mỗi cột: câu hỏi khảo sát (Q), ý nghĩa, đơn vị, loại biến, có biết lúc dự đoán không.
# "Tổ chức gần nhất" = tổ chức gần nhất người trả lời đã rời (theo đúng câu chữ khảo sát).
COLUMN_SPECS: Dict[str, Dict[str, str]] = {
    "ID": {"q": "—", "meaning": "Mã phiếu trả lời", "unit": "Không có", "var_type": "Định danh (loại khỏi mô hình)", "known_at_pred": "Có, nhưng chỉ là mã phiếu"},
    "Attrition": {"q": "Q1", "meaning": "Đã từng rời một tổ chức trước công việc hiện tại chưa (NHÃN)", "unit": "Không có", "var_type": "Nhãn nhị phân", "known_at_pred": "Không (mục tiêu dự đoán)"},
    "Gender": {"q": "Q2", "meaning": "Giới tính", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Age": {"q": "Q3", "meaning": "Nhóm tuổi", "unit": "Khoảng 10 năm", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Maritalstatus": {"q": "Q4", "meaning": "Tình trạng hôn nhân", "unit": "Không có", "var_type": "Định tính danh nghĩa", "known_at_pred": "Có"},
    "Academic_degree": {"q": "Q5", "meaning": "Bằng cấp cao nhất", "unit": "Cấp học", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Years_Experience": {"q": "Q6", "meaning": "Tổng số năm kinh nghiệm ở mọi tổ chức", "unit": "Khoảng 5 năm", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Years_experience_lastorganization": {"q": "Q7", "meaning": "Số năm kinh nghiệm ở tổ chức gần nhất", "unit": "Khoảng 5 năm", "var_type": "Định tính thứ bậc", "known_at_pred": "Có, nhưng cần thận trọng (xem mục rò rỉ)"},
    "Sector": {"q": "Q8", "meaning": "Lĩnh vực của tổ chức gần nhất", "unit": "Không có", "var_type": "Định tính danh nghĩa", "known_at_pred": "Có"},
    "Department": {"q": "Q9", "meaning": "Phòng ban ở tổ chức gần nhất", "unit": "Không có", "var_type": "Định tính danh nghĩa", "known_at_pred": "Có"},
    "JobTitle": {"q": "Q10", "meaning": "Chức danh ở tổ chức gần nhất (trả lời tự do)", "unit": "Không có", "var_type": "Định tính danh nghĩa (nhiều mức)", "known_at_pred": "Có"},
    "MonthlySalary": {"q": "Q11", "meaning": "Lương tháng gồm phụ cấp ở tổ chức gần nhất", "unit": "Riyal Ả Rập Xê Út (SAR), theo khoảng", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Allowances": {"q": "Q12", "meaning": "Số loại phụ cấp được nhận (nhà ở, đi lại, sinh hoạt, công tác)", "unit": "Số loại (0–4)", "var_type": "Định lượng rời rạc", "known_at_pred": "Có"},
    "MedicalInsurance": {"q": "Q13", "meaning": "Có được bảo hiểm y tế không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Bonus": {"q": "Q14", "meaning": "Có thưởng năm theo mục tiêu không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "OverTime": {"q": "Q15", "meaning": "Có làm thêm giờ không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Payment_Overtime": {"q": "Q16", "meaning": "Làm thêm giờ có được trả tiền không", "unit": "Không có", "var_type": "Định tính danh nghĩa (phụ thuộc OverTime)", "known_at_pred": "Có"},
    "Rewards&Wages_Satisfaction": {"q": "Q17", "meaning": "Hài lòng với thu nhập so với công sức", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Get_ Deserved_Promotion": {"q": "Q18", "meaning": "Được thăng chức xứng đáng", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Training_programs_ During_last_three_years": {"q": "Q19", "meaning": "Số chương trình đào tạo trong 3 năm gần nhất", "unit": "Khoảng số chương trình", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Useful_Training_Programs": {"q": "Q20", "meaning": "Đào tạo có hữu ích không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Business_Travel": {"q": "Q21", "meaning": "Tần suất đi công tác", "unit": "Mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Job_Support": {"q": "Q22", "meaning": "Mức hỗ trợ của tổ chức để hoàn thành công việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Recognition": {"q": "Q23", "meaning": "Có được cấp trên ghi nhận, khen ngợi không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Emotional_Commitment": {"q": "Q24", "meaning": "Mức gắn bó tình cảm với tổ chức", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Job_Engagement": {"q": "Q25", "meaning": "Mức độ KHÓ khi tham gia vào công việc (ra quyết định, góp ý)", "unit": "Thang 3 mức (Easy < Medium < Difficult)", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Distance_to_work": {"q": "Q26", "meaning": "Khoảng cách tới nơi làm việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Work_Live_Balance": {"q": "Q27", "meaning": "Mức độ KHÓ cân bằng công việc – cuộc sống", "unit": "Thang 3 mức (Easy < Medium < Difficult)", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Physical_Stress": {"q": "Q28", "meaning": "Có bị căng thẳng thể chất do công việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Psychological_Exhaustion": {"q": "Q29", "meaning": "Có bị kiệt sức tâm lý do công việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Job_Stability": {"q": "Q30", "meaning": "Có cảm thấy công việc ổn định, an toàn", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
    "Health_Issues": {"q": "Q31", "meaning": "Có vấn đề sức khỏe BUỘC phải nghỉ việc", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "KHÔNG — câu hỏi về lý do nghỉ việc, chỉ có sau khi đã nghỉ: LOẠI (rò rỉ)"},
    "Environment_Satisfaction": {"q": "Q32", "meaning": "Mức hài lòng với môi trường làm việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Job_Satisfaction": {"q": "Q33", "meaning": "Mức hài lòng chung với công việc", "unit": "Thang 3 mức", "var_type": "Định tính thứ bậc", "known_at_pred": "Có"},
    "Job_Opportunities": {"q": "Q34", "meaning": "Khi đang làm có cơ hội việc làm ở tổ chức khác không", "unit": "Không có", "var_type": "Định tính nhị phân", "known_at_pred": "Có"},
}
assert set(COLUMN_SPECS) == set(EXPECTED_COLUMNS)


def ensure_output_dirs() -> None:
    """Tạo sẵn các thư mục outputs và docs nếu chưa tồn tại."""
    for path in (OUTPUTS_DIR, TABLES_DIR, FIGURES_DIR, DOCS_DIR):
        path.mkdir(parents=True, exist_ok=True)


def normalize_text(value: object) -> object:
    """Bỏ khoảng trắng thừa: dấu cách không ngắt (\\xa0), cách ở đầu/cuối, cách lặp ở giữa."""
    if not isinstance(value, str):
        return value
    return re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()


def load_raw() -> pd.DataFrame:
    """Đọc dữ liệu gốc (đã chuyển sang CSV bằng s0_convert_raw), chỉ bỏ khoảng trắng ở tên cột.

    Giá trị trong các ô được giữ NGUYÊN (kể cả khoảng trắng thừa) để Phần 2 làm sạch và
    kiểm chứng trước–sau.
    """
    df = pd.read_csv(RAW_CSV_PATH, dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    df[ID_COL] = df[ID_COL].astype(int)
    df["Allowances"] = df["Allowances"].astype(int)
    return df


def validate_schema(df: pd.DataFrame, name: str = "dataset") -> None:
    """Kiểm tra đúng 35 cột và mọi giá trị (sau chuẩn hóa khoảng trắng) nằm trong danh mục."""
    assert list(df.columns) == EXPECTED_COLUMNS, f"{name}: lệch cột {list(df.columns)}"
    allowed: Dict[str, List[str]] = {**ORDINAL_CATEGORIES, **BINARY_LEVELS, TARGET_COL: list(TARGET_MAPPING)}
    for col, levels in allowed.items():
        observed = set(df[col].map(normalize_text).unique())
        assert observed.issubset(levels), f"{name} - {col}: giá trị ngoài danh mục {observed - set(levels)}"
    assert df[ID_COL].is_unique, f"{name}: ID bị trùng"


def load_split() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Trả về (train, test) theo danh sách ID test đã cố định ở Phần 1."""
    df = load_raw()
    test_ids = set(pd.read_csv(TEST_IDS_PATH)[ID_COL])
    is_test = df[ID_COL].isin(test_ids)
    return df[~is_test].reset_index(drop=True), df[is_test].reset_index(drop=True)
