# Code từng bước, Plan B (dữ liệu mô phỏng)

Hướng dẫn tự gõ lại đồ án **Plan B** (giữ bộ dữ liệu mô phỏng Kaggle, **bỏ phần kết luận cho HR**, nêu rõ giới hạn) từ đầu đến cuối, chia thành các đoạn code nhỏ.

> **Cảnh báo:** dữ liệu này do máy sinh ra, không phản ánh nhân viên thật. Mọi nhận xét chỉ có dạng 'trong dữ liệu mô phỏng này, nhóm X có tỷ lệ Left cao hơn Y điểm phần trăm', không viết 'X làm nhân viên nghỉ việc' và không đưa khuyến nghị nhân sự.

**Chuẩn bị:** chạy từ thư mục `huong_B_du_lieu_mo_phong/`; cần `archive/train.csv` và `archive/test.csv`.

**Thời gian chạy:** khoảng 4 phút trên máy 16 nhân (chỗ chậm nhất: so sánh mô hình 40 giây, xáo trộn nhãn 35 giây, nested CV 35 giây).

**Phần 5 (AI đương đại) chỉ là quy trình và khung kiểm chứng:** chưa có lần chạy tác tử thật cho Plan B. Bạn phải tự giao dữ liệu cho một tác tử AI, điền số nó báo vào `agent_claims`, và ghi vào nhật ký AI. Nếu chưa làm, đừng nộp phần này như đã làm.

**Các con số 'mong đợi'** trong từng bước là kết quả đã chạy thực tế (F1 test 0,745; AUC 0,851; accuracy 0,758 so với mốc ngây thơ 0,528).

## Cách dùng

1. Mở notebook `code_tung_buoc_B.ipynb` (cùng nội dung, mỗi bước một ô code) hoặc tự gõ vào một notebook trống, **chạy theo đúng thứ tự từ Bước 1**.
2. Mỗi bước có 3 phần: **làm gì và vì sao**, **code** (tối đa khoảng 15 dòng), **cần để ý**. Đọc phần đầu, tự gõ code, rồi so kết quả với phần cuối.
3. Các bước sau dùng biến của bước trước, nên không đảo thứ tự. Gặp lỗi `NameError` là đã bỏ sót một bước.

Tổng cộng **45 bước**.

## Mục lục

- Phần 0. Chuẩn bị môi trường (từ Bước 1)
- Phần 1. Bài toán và dữ liệu (từ Bước 4)
- Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train) (từ Bước 11)
- Phần 3. Mô hình học máy (từ Bước 22)
- Phần 4. Kiểm chứng và giải thích (từ Bước 34)
- Phần 5. AI đương đại (5A): quy trình và kiểm chứng số liệu (từ Bước 41)
- Phần 6. Kết luận (từ Bước 44)

## Phần 0. Chuẩn bị môi trường

### Bước 1. Thư viện và cảnh báo

Nhập các thư viện dùng suốt bài. Chỉ tắt hai loại cảnh báo 'thư viện sắp đổi API', không tắt cảnh báo khác.

```python
import os, warnings
os.environ["PYTHONWARNINGS"] = "ignore::FutureWarning,ignore::DeprecationWarning"
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from scipy.stats import loguniform, randint
```

> **Cần để ý:** Chạy từ thư mục `huong_B_du_lieu_mo_phong` để đường dẫn `archive/train.csv` đúng.

### Bước 2. Các lớp của scikit-learn

Mỗi lớp một vai trò: tiền xử lý, mô hình, kiểm tra chéo, độ đo, giải thích.

```python
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, RocCurveDisplay, accuracy_score,
                             f1_score, make_scorer, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import (RandomizedSearchCV, RepeatedStratifiedKFold, StratifiedKFold,
                                     cross_val_score, cross_validate)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
```

> **Cần để ý:** Học thuộc vai trò từng lớp, thầy có thể hỏi 'dòng này để làm gì?'

### Bước 3. Hằng số và kiểu vẽ

`RANDOM_STATE = 42` để mọi thao tác ngẫu nhiên tái lập được. Khai báo đường dẫn và màu biểu đồ.

```python
RANDOM_STATE = 42
TRAIN_PATH, TEST_PATH = "archive/train.csv", "archive/test.csv"
NAVY, ORANGE, GREY = "#1f4e79", "#c8501e", "#6b7280"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
pd.set_option("display.width", 200, "display.max_columns", 40)
```

> **Cần để ý:** Chạy lại phải ra đúng các số trong báo cáo.

## Phần 1. Bài toán và dữ liệu

### 1.1. Câu hỏi dự đoán

**Dự đoán gì?** Với mỗi bản ghi nhân viên **mô phỏng**, bài này dự đoán người đó **ở lại (`Stayed`) hay đã nghỉ việc (`Left`)**, và xem mô hình đoán tốt hơn mô hình ngây thơ bao nhiêu. Nhãn là cột `Attrition`; trang nguồn mô tả là "nhân viên đã rời công ty hay chưa". Nguồn không nói việc nghỉ xảy ra trong khoảng thời gian nào, nên không thể hiểu nhãn này là "sẽ nghỉ trong mấy tháng tới".

**Từ những thông tin nào?** Từ 22 đặc trưng, chia theo loại biến:

| Loại | Số cột | Gồm những gì |
|---|:---:|---|
| Định lượng | 7 | tuổi, số năm ở công ty, lương tháng, số lần thăng chức, khoảng cách tới chỗ làm, số người phụ thuộc, số năm trong ngành |
| Nhị phân | 5 | giới tính, làm thêm giờ, làm từ xa, cơ hội lãnh đạo, cơ hội đổi mới |
| Danh nghĩa | 2 | lĩnh vực làm việc, tình trạng hôn nhân |
| Thứ bậc | 8 | cân bằng công việc và cuộc sống, hài lòng, hiệu suất, học vấn, cấp bậc, quy mô công ty, uy tín công ty, mức được ghi nhận |

**Phân lớp hay hồi quy?** Đây là bài toán **phân lớp nhị phân**, vì nhãn chỉ có hai giá trị. Bài mã hóa `Stayed = 0` và `Left = 1`.

**Ai sẽ dùng kết quả, để làm gì?** Người học hoặc nhóm phân tích muốn **tập và kiểm chứng một quy trình học máy** (pipeline, kiểm tra chéo, tìm siêu tham số, bootstrap, chống rò rỉ) trước khi làm với dữ liệu nhân sự thật. Bộ phận nhân sự **không** phải người dùng: dữ liệu do máy sinh ra nên không cho biết điều gì khiến nhân viên thật nghỉ việc.

### 1.2. Dữ liệu

**Nguồn.** *Employee Attrition Classification Dataset*, do tài khoản *stealthtechnologies* đăng trên Kaggle: https://www.kaggle.com/datasets/stealthtechnologies/employee-attrition-dataset.

**Giấy phép.** **Apache 2.0**, theo trang Kaggle: được dùng, chỉnh sửa và chia sẻ lại, với điều kiện giữ thông báo bản quyền và giấy phép.

**Cách thu thập.** Không có thu thập. Chính trang Kaggle ghi đây là dữ liệu **mô phỏng** (*synthetic, simulated*), và **không công bố** cách sinh ra dữ liệu. Vì vậy dữ liệu không đại diện cho công ty, quốc gia hay thời điểm nào. Bước 13 và 14 đưa ra bằng chứng bằng số cho nhận xét này.

**Thời gian thu thập.** Không có. Hai tệp trong `archive.zip` ghi ngày 11/06/2024, nhưng đó là ngày của tệp, không phải ngày khảo sát.

**Thông tin cá nhân.** Không có thông tin của người thật. `Employee ID` chỉ là số thứ tự được tạo ra.

**Số dòng, số cột.** Tổng cộng **74.498 dòng và 24 cột**, tác giả đã chia sẵn thành `archive/train.csv` (59.598 dòng) và `archive/test.csv` (14.900 dòng). Mỗi dòng là một nhân viên mô phỏng. 24 cột gồm 1 mã `Employee ID`, 22 đặc trưng và 1 nhãn.

**Bảng mô tả các cột.** Bảng ở Bước 9 có đủ 24 cột: tên, ý nghĩa, đơn vị, loại biến, các giá trị, và lúc dự đoán đã biết hay chưa.

### 1.3. Lúc dự đoán thật, cột nào đã biết và cột nào phải loại?

**"Lúc dự đoán thật" là khi nào?** Là lúc nhân viên còn đang làm việc và công ty muốn biết họ sẽ ở lại hay rời đi.

**Đã biết, giữ lại: cả 22 đặc trưng.** Đây đều là thông tin mà một công ty có thể có khi nhân viên còn làm việc: hồ sơ, lương, cấp bậc, kết quả đánh giá, khảo sát hài lòng. Tuy vậy, nguồn không nói các giá trị được ghi trước hay sau khi nghỉ, nên đây là **giả định** của bài.

**Phải loại: `Employee ID`.** Đây chỉ là mã, không nói gì về nhân viên và không dùng được cho người mới. Bước 10 kiểm tra thêm và thấy mã này không liên quan đến nhãn. Cột `Attrition` là đáp án nên cũng không được nằm trong đặc trưng.

**Cột chỉ có sau khi biết kết quả: không thấy.** Trong 24 cột không có cột nào kiểu "lý do nghỉ việc" hay "ngày nghỉ việc". Vì vậy ở bài này, rò rỉ nếu có sẽ đến từ quy trình, không phải từ tên cột; Bước 39 và 40 kiểm tra lại điều đó.

### Bước 4. Đọc dữ liệu train và test

Bộ dữ liệu đã được tác giả chia sẵn 80/20 thành hai tệp. Đọc cả hai nhưng từ đây `test` là 'tập kiểm tra': không thống kê nhãn của nó cho tới Phần 3.

```python
train_raw = pd.read_csv(TRAIN_PATH)
test_raw = pd.read_csv(TEST_PATH)
print("train:", train_raw.shape, "| test:", test_raw.shape)
train_raw.head(3)
```

> **Cần để ý:** Mong đợi: train (59598, 24), test (14900, 24).

### Bước 5. Khai báo nhóm biến

Nhãn `Attrition` (Stayed = 0, Left = 1), cột `Employee ID` (chỉ là mã), rồi chia 22 đặc trưng thành số, nhị phân, danh nghĩa và thứ bậc.

```python
ID_COL, TARGET = "Employee ID", "Attrition"
TARGET_MAPPING = {"Stayed": 0, "Left": 1}
NUMERIC_COLS = ["Age", "Years at Company", "Monthly Income", "Number of Promotions",
                "Distance from Home", "Number of Dependents", "Company Tenure"]
BINARY_COLS = ["Gender", "Overtime", "Remote Work", "Leadership Opportunities", "Innovation Opportunities"]
NOMINAL_COLS = ["Job Role", "Marital Status"]
```

> **Cần để ý:** Phân loại đúng kiểu biến quyết định cách mã hóa: thứ bậc thì giữ thứ tự, danh nghĩa thì one-hot.

### Bước 6. Thứ tự các mức của biến thứ bậc

Khai báo tay thứ tự từ thấp lên cao của 8 cột thứ bậc, để mã hóa 0, 1, 2, ... đúng thứ tự thật chứ không theo bảng chữ cái. Rồi ghép thành danh sách 22 đặc trưng.

```python
ORDINAL_CATEGORIES = {
    "Work-Life Balance": ["Poor", "Fair", "Good", "Excellent"],
    "Job Satisfaction": ["Low", "Medium", "High", "Very High"],
    "Performance Rating": ["Low", "Below Average", "Average", "High"],
    "Education Level": ["High School", "Associate Degree", "Bachelor’s Degree", "Master’s Degree", "PhD"],
    "Job Level": ["Entry", "Mid", "Senior"],
    "Company Size": ["Small", "Medium", "Large"],
    "Company Reputation": ["Poor", "Fair", "Good", "Excellent"],
    "Employee Recognition": ["Low", "Medium", "High", "Very High"],
}
ORDINAL_COLS = list(ORDINAL_CATEGORIES)
FEATURE_COLS = NUMERIC_COLS + BINARY_COLS + NOMINAL_COLS + ORDINAL_COLS
print(len(FEATURE_COLS), "đặc trưng")
```

> **Cần để ý:** Dấu nháy trong `Bachelor’s Degree` và `Master’s Degree` là dấu cong `’` (Unicode), phải chép đúng, nếu không `assert` ở bước sau sẽ báo lỗi.

### Bước 7. Kiểm tra lược đồ bằng `assert`

Mỗi tập phải có đúng 24 cột, giá trị của biến thứ bậc phải nằm trong danh mục đã khai báo, nhãn phải là Stayed hoặc Left. Nếu dữ liệu khác kỳ vọng, chạy sẽ báo lỗi ngay.

```python
def validate_schema(d, name):
    assert set(d.columns) == set([ID_COL] + FEATURE_COLS + [TARGET]) and d.shape[1] == 24, f"{name}: lệch cột"
    for col, allowed in ORDINAL_CATEGORIES.items():
        assert set(d[col].unique()) <= set(allowed), f"{name} - {col}: có giá trị ngoài danh mục"
    assert set(d[TARGET].unique()) == set(TARGET_MAPPING), f"{name}: nhãn lạ"

validate_schema(train_raw, "train"); validate_schema(test_raw, "test")
print("Lược đồ hợp lệ cho cả hai tập")
```

> **Cần để ý:** Lưới an toàn: nếu `assert` không báo gì nghĩa là dữ liệu khớp khai báo.

### Bước 8. Kiểm kê: ô thiếu, dòng trùng, ID chồng chéo

Số ô thiếu, số dòng trùng (không tính ID) và số `Employee ID` xuất hiện ở cả hai tập. Chỉ kiểm tra cấu trúc, không xem nhãn của test.

```python
audit = pd.DataFrame({
    "số dòng": [len(train_raw), len(test_raw)],
    "ô thiếu": [int(train_raw.isna().sum().sum()), int(test_raw.isna().sum().sum())],
    "dòng trùng (bỏ ID)": [int(d.drop(columns=ID_COL).duplicated().sum()) for d in (train_raw, test_raw)],
}, index=["train", "test"])
display(audit)
print("ID chồng chéo giữa train và test:", len(set(train_raw[ID_COL]) & set(test_raw[ID_COL])))
```

> **Cần để ý:** Mong đợi: 0 ô thiếu, 0 dòng trùng, 0 ID chồng chéo.

### Bước 9. Bảng mô tả 24 cột (ý nghĩa, đơn vị, loại biến, giá trị, biết lúc dự đoán không)

Đề yêu cầu bảng mô tả cột: tên, ý nghĩa, đơn vị, loại biến, và cột nào đã biết lúc dự đoán thật. Ý nghĩa và đơn vị khai báo tay theo mô tả trên trang Kaggle (trang này không mô tả `Overtime` và `Number of Dependents`, nên hai cột đó suy từ tên cột); loại biến và các giá trị lấy từ các danh sách trên và từ tập train. Dấu `<` chỉ thứ tự từ thấp đến cao.

```python
def kind(c):
    if c == ID_COL: return "Định danh (loại khỏi mô hình)"
    if c == TARGET: return "Nhãn nhị phân"
    return ("Số" if c in NUMERIC_COLS else "Nhị phân" if c in BINARY_COLS else "Danh nghĩa" if c in NOMINAL_COLS else "Thứ bậc")
MEANING = {   # cột: (ý nghĩa, đơn vị)
    "Employee ID": ("Mã nhân viên", "Không có"),
    "Age": ("Tuổi", "Năm"),
    "Gender": ("Giới tính", "Không có"),
    "Years at Company": ("Số năm làm ở công ty", "Năm"),
    "Job Role": ("Phòng ban hoặc lĩnh vực làm việc", "Không có"),
    "Monthly Income": ("Lương tháng", "Đô la/tháng"),
    "Work-Life Balance": ("Cảm nhận về cân bằng công việc – cuộc sống", "Thang 4 mức"),
    "Job Satisfaction": ("Mức hài lòng với công việc", "Thang 4 mức"),
    "Performance Rating": ("Đánh giá hiệu suất", "Thang 4 mức"),
    "Number of Promotions": ("Tổng số lần thăng chức", "Lần"),
    "Overtime": ("Có làm thêm giờ không", "Không có"),
    "Distance from Home": ("Khoảng cách từ nhà đến nơi làm việc", "Dặm"),
    "Education Level": ("Trình độ học vấn cao nhất", "5 cấp học"),
    "Marital Status": ("Tình trạng hôn nhân", "Không có"),
    "Number of Dependents": ("Số người phụ thuộc", "Người"),
    "Job Level": ("Cấp bậc công việc", "Thang 3 mức"),
    "Company Size": ("Quy mô công ty", "Thang 3 mức"),
    "Company Tenure": ("Tổng số năm làm trong ngành (theo nguồn)", "Năm"),
    "Remote Work": ("Có làm việc từ xa không", "Không có"),
    "Leadership Opportunities": ("Có cơ hội lãnh đạo không", "Không có"),
    "Innovation Opportunities": ("Có cơ hội đổi mới, sáng tạo không", "Không có"),
    "Company Reputation": ("Cảm nhận về uy tín công ty", "Thang 4 mức"),
    "Employee Recognition": ("Mức độ được ghi nhận", "Thang 4 mức"),
    "Attrition": ("Ở lại hay đã nghỉ việc (NHÃN)", "Không có"),
}
assert set(MEANING) == set(train_raw.columns)
inventory = pd.DataFrame({
    "Cột": train_raw.columns,
    "Ý nghĩa": [MEANING[c][0] for c in train_raw.columns],
    "Đơn vị": [MEANING[c][1] for c in train_raw.columns],
    "Kiểu pandas": [str(t) for t in train_raw.dtypes],
    "Loại biến": [kind(c) for c in train_raw.columns],
    "Các giá trị (trên train)": [f"{train_raw[c].min()} đến {train_raw[c].max()}" if c in NUMERIC_COLS or c == ID_COL
                                 else " < ".join(ORDINAL_CATEGORIES[c]) if c in ORDINAL_COLS
                                 else " / ".join(sorted(train_raw[c].unique())) for c in train_raw.columns],
    "Biết lúc dự đoán?": ["Có, nhưng chỉ là mã" if c == ID_COL else "Không (mục tiêu)" if c == TARGET else "Có" for c in train_raw.columns],
})
with pd.option_context("display.max_colwidth", None):
    display(inventory)
```

> **Cần để ý:** Cột 'Biết lúc dự đoán?': chỉ `Attrition` là 'Không' (kết quả cần dự đoán); `Employee ID` là mã nên loại khỏi mô hình.

### Bước 10. Rò rỉ ở mức cột: `Employee ID` có mang tín hiệu không

`Employee ID` chỉ là mã, không có ý nghĩa nghiệp vụ. Nếu nó vẫn tương quan với nhãn thì mô hình có thể học thứ tự dòng thay vì đặc điểm công việc. Đo tương quan Spearman trên train.

```python
y_id = train_raw[TARGET].map(TARGET_MAPPING)
rho_id, p_id = stats.spearmanr(train_raw[ID_COL], y_id)
print(f"Spearman(Employee ID, nhãn) trên train: rho = {rho_id:+.4f}, p = {p_id:.3f}")
print("Không có cột kiểu 'lý do nghỉ việc' hay 'ngày nghỉ việc' trong 24 cột:", [c for c in train_raw.columns if "Exit" in c or "Termination" in c] == [])
```

> **Cần để ý:** Mong đợi ρ gần 0 (không có tín hiệu). Dù vậy vẫn loại ID khỏi mô hình vì nó không tổng quát hóa được cho nhân viên mới.

## Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train)

### Bước 11. Phân phối nhãn và mốc ngây thơ

Tỷ lệ Left trên train và 'mốc ngây thơ': nếu luôn đoán lớp phổ biến nhất thì đúng bao nhiêu. Mọi mô hình phải thắng mốc này.

```python
y_tr = train_raw[TARGET].map(TARGET_MAPPING)
overall = y_tr.mean()
print(f"Left: {overall:.1%} ({int(y_tr.sum())}/{len(y_tr)}); mốc ngây thơ 'luôn đoán Stayed': {1 - overall:.1%}")
train_raw[TARGET].value_counts()
```

> **Cần để ý:** Mong đợi: Left khoảng 47,5%, mốc ngây thơ khoảng 52,5%. Nhãn khá cân bằng.

### Bước 12. Làm sạch và kiểm chứng trước–sau

Bỏ khoảng trắng thừa ở cột chữ và so sánh trước/sau: số dòng, ô thiếu, dòng trùng, số mức của cột chữ. Dữ liệu này khá sạch nên kiểm chứng chủ yếu là xác nhận không có gì cần sửa.

```python
def clean(d):
    out = d.copy()
    for c in out.columns:
        if out[c].dtype == object or str(out[c].dtype) == "str":
            out[c] = out[c].map(lambda v: " ".join(str(v).split()))
    return out

train = clean(train_raw); test = clean(test_raw)
text_cols = [c for c in train_raw.columns if train_raw[c].dtype == object or str(train_raw[c].dtype) == "str"]
before_after = pd.DataFrame({
    "trước": [len(train_raw), int(train_raw.isna().sum().sum()), int(train_raw.drop(columns=ID_COL).duplicated().sum()), sum(train_raw[c].nunique() for c in text_cols)],
    "sau": [len(train), int(train.isna().sum().sum()), int(train.drop(columns=ID_COL).duplicated().sum()), sum(train[c].nunique() for c in text_cols)],
}, index=["số dòng", "ô thiếu", "dòng trùng (bỏ ID)", "tổng số mức của cột chữ"])
before_after
```

> **Cần để ý:** Nếu số liệu trước và sau bằng nhau thì nói thẳng 'dữ liệu đã sạch', đừng bịa ra việc làm sạch.

### Bước 13. Dấu hiệu dữ liệu là mô phỏng (1): bất thường logic

Theo góp ý của thầy, biến nhận xét 'dữ liệu mô phỏng' thành bằng chứng bằng số. Kiểm tra: bắt đầu làm ở công ty trước 16 tuổi, số năm làm trong ngành (`Company Tenure`) lớn hơn tuổi, và giả thuyết 'cột này thật ra tính theo tháng'.

```python
n = len(train)
age, yac, ten = train["Age"], train["Years at Company"], train["Company Tenure"]
logic = pd.DataFrame([
    ("Bắt đầu làm ở công ty trước 16 tuổi (Years at Company > Age - 16)", int((yac > age - 16).sum())),
    ("Company Tenure > Age", int((ten > age).sum())),
    ("Giả thuyết 'Company Tenure tính theo tháng' bị mâu thuẫn (Years at Company × 12 > Company Tenure)", int((yac * 12 > ten).sum())),
], columns=["Kiểm tra", "Số dòng"])
logic["Tỷ lệ"] = (logic["Số dòng"] / n).round(3)
logic
```

> **Cần để ý:** Mong đợi: khoảng 32% dòng bắt đầu làm trước 16 tuổi; khoảng 71% dòng có `Company Tenure` lớn hơn tuổi; 87% dòng mâu thuẫn với giả thuyết 'tháng'.

### Bước 14. Dấu hiệu dữ liệu là mô phỏng (2): các biến gần như độc lập

Dữ liệu nhân sự thật có quan hệ rõ: cấp cao lương cao, lớn tuổi nhiều người phụ thuộc hơn, người đã kết hôn nhiều người phụ thuộc hơn. Ở đây đo các quan hệ đó và kiểm tra tuổi và khoảng cách có phân phối đều bất thường không (chi bình phương).

```python
level = train["Job Level"].map({"Entry": 0, "Mid": 1, "Senior": 2})
uniform_p = lambda s: stats.chisquare(s.value_counts().sort_index().to_numpy()).pvalue
signals = pd.DataFrame([
    ("Spearman Job Level ~ Monthly Income", f"{stats.spearmanr(level, train['Monthly Income'])[0]:+.3f}"),
    ("Spearman Age ~ Monthly Income", f"{stats.spearmanr(age, train['Monthly Income'])[0]:+.3f}"),
    ("Spearman Age ~ Number of Dependents", f"{stats.spearmanr(age, train['Number of Dependents'])[0]:+.3f}"),
    ("Số người phụ thuộc TB theo Marital Status", " / ".join(f"{k}: {v:.2f}" for k, v in train.groupby("Marital Status")["Number of Dependents"].mean().items())),
    ("Age phân phối đều (chi bình phương), p", f"{uniform_p(age):.3f}"),
    ("Distance from Home phân phối đều, p", f"{uniform_p(train['Distance from Home']):.3f}"),
], columns=["Kiểm tra", "Kết quả trên train"])
signals
```

> **Cần để ý:** Mong đợi: tương quan sát 0; trung vị lương Entry/Mid/Senior gần bằng nhau; p của kiểm định phân phối đều lớn. Là dấu vết của bộ sinh dữ liệu, không phải phát hiện về nhân sự.

### Bước 15. Tóm tắt các biến

Thống kê mô tả của 7 biến số, và số mức cùng mức phổ biến nhất của các biến phân loại.

```python
display(train[NUMERIC_COLS].describe().T.round(2))
cats = BINARY_COLS + NOMINAL_COLS + ORDINAL_COLS
pd.DataFrame({"số mức": [train[c].nunique() for c in cats], "mức phổ biến nhất": [train[c].mode()[0] for c in cats],
              "tỷ lệ mức đó": [round(train[c].value_counts(normalize=True).iloc[0], 3) for c in cats]}, index=cats)
```

> **Cần để ý:** Nhìn khoảng giá trị có hợp lý không (tuổi 18 đến 59). Nguồn ghi `Company Tenure` là tổng số **năm** làm trong ngành, nhưng giá trị lên tới 128, vượt xa tuổi; nếu hiểu là tháng thì vẫn mâu thuẫn với `Years at Company` (xem Bước 13).

### Bước 16. Hàm khoảng tin cậy Wilson và bảng tỷ lệ Left theo mức

Với một cột phân loại, tính số người, số Left, tỷ lệ Left và khoảng tin cậy Wilson 95% của từng mức. Wilson ổn định hơn khi nhóm nhỏ.

```python
def wilson_ci(k, n, z=1.96):
    k, n = np.asarray(k, float), np.asarray(n, float); p = k / n
    d = 1 + z**2 / n; c = (p + z**2 / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h

def level_order(col):
    return ORDINAL_CATEGORIES[col] if col in ORDINAL_CATEGORIES else sorted(train[col].unique())

def rate_table(col):
    g = pd.DataFrame({"level": train[col], "y": y_tr}).groupby("level")["y"].agg(["size", "sum"]).reindex(level_order(col))
    g["rate"] = g["sum"] / g["size"]; g["ci_lo"], g["ci_hi"] = wilson_ci(g["sum"], g["size"])
    return g

rate_table("Job Satisfaction")
```

> **Cần để ý:** Bảng này là số liệu gốc đứng sau mỗi biểu đồ.

### Bước 17. Hàm vẽ một ô biểu đồ tỷ lệ

Mỗi cột là tỷ lệ Left của một mức, thanh sai số là khoảng Wilson, đường cam là tỷ lệ chung của train.

```python
def rate_panel(ax, col, title):
    t = rate_table(col); x = np.arange(len(t))
    ax.bar(x, t["rate"], color=NAVY, zorder=2)
    ax.errorbar(x, t["rate"], yerr=[t["rate"] - t["ci_lo"], t["ci_hi"] - t["rate"]], fmt="none", ecolor="black", capsize=3, zorder=3)
    ax.axhline(overall, color=ORANGE, ls="--", lw=1.2, zorder=1)
    ax.set_xticks(x, [str(i)[:14] for i in t.index], fontsize=8); ax.set_ylim(0, 1); ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
    for xi, r, k in zip(x, t["rate"], t["size"]): ax.text(xi, r + .03, f"{r:.0%}\nn={int(k)}", ha="center", fontsize=7.5)
    return t
```

> **Cần để ý:** Một hàm dùng lại cho nhiều ô.

### Bước 18. Biểu đồ 1: tỷ lệ Left theo bốn đặc điểm công việc

4 ô cạnh nhau cho 4 đặc trưng có liên hệ mạnh nhất ở bảng Cramér V (cấp bậc, hôn nhân, làm việc từ xa, cân bằng công việc–cuộc sống). Nhận xét chỉ mô tả 'trong dữ liệu mô phỏng này, nhóm nào có tỷ lệ Left cao hơn', không khuyến nghị HR.

```python
fig, axes = plt.subplots(1, 4, figsize=(16, 3.8), sharey=True)
for ax, (col, ttl) in zip(axes, [("Job Level", "Cấp bậc"), ("Marital Status", "Tình trạng hôn nhân"),
                                  ("Remote Work", "Làm việc từ xa"), ("Work-Life Balance", "Cân bằng công việc–cuộc sống")]):
    rate_panel(ax, col, ttl)
axes[0].set_ylabel("Tỷ lệ Left")
fig.suptitle("Trong dữ liệu mô phỏng: tỷ lệ Left theo từng đặc điểm (khoảng tin cậy Wilson 95%)", x=.01, ha="left", fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .92)); plt.show()
```

> **Cần để ý:** Đường cam là tỷ lệ chung. Nhóm nào lệch xa đường cam và khoảng tin cậy không chạm nó thì đáng chú ý.

### Bước 19. Hàm liên hệ đặc trưng–nhãn (Cramér V, chi bình phương, Benjamini–Hochberg)

Với biến phân loại, chi bình phương và Cramér V (0 không liên hệ, 1 hoàn toàn). Biến số được chia thành 5 nhóm phân vị trước. Vì kiểm định 22 lần nên hiệu chỉnh p bằng Benjamini–Hochberg.

```python
def assoc_table(d):
    y = d[TARGET].map(TARGET_MAPPING); rows = []
    for col in FEATURE_COLS:
        x = pd.qcut(d[col], 5, duplicates="drop").astype(str) if col in NUMERIC_COLS else d[col]
        ct = pd.crosstab(x, y); chi2, p, dof, _ = stats.chi2_contingency(ct)
        rows.append({"Đặc trưng": col, "Cramér V": float(np.sqrt(chi2 / (ct.to_numpy().sum() * (min(ct.shape) - 1)))), "p": float(p)})
    t = pd.DataFrame(rows).sort_values("p", ignore_index=True); m = len(t)
    t["p hiệu chỉnh BH"] = np.minimum.accumulate((t["p"] * m / np.arange(1, m + 1))[::-1])[::-1].clip(upper=1)
    t["Có ý nghĩa (BH < 0,05)"] = t["p hiệu chỉnh BH"] < 0.05
    return t.sort_values("Cramér V", ascending=False, ignore_index=True)

assoc = assoc_table(train)
display(assoc.head(10).round(4)); print("Số đặc trưng có ý nghĩa:", int(assoc["Có ý nghĩa (BH < 0,05)"].sum()), "/", len(assoc))
```

> **Cần để ý:** Hỏi: 'sao phải hiệu chỉnh?' Kiểm định nhiều lần thì có kết quả 'có ý nghĩa' do may rủi.

### Bước 20. Biểu đồ 2: độ mạnh liên hệ của các đặc trưng

Xếp hạng theo Cramér V. Thanh xanh là có ý nghĩa sau hiệu chỉnh.

```python
top = assoc.head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh(top["Đặc trưng"], top["Cramér V"], color=[NAVY if s else GREY for s in top["Có ý nghĩa (BH < 0,05)"]], zorder=2)
ax.set_xlabel("Cramér V (0 = không liên hệ, 1 = liên hệ hoàn toàn)"); ax.grid(axis="x", alpha=.2, zorder=0)
ax.set_title("Trong dữ liệu mô phỏng: liên hệ giữa từng đặc trưng và nhãn Left (xanh = có ý nghĩa sau BH)", loc="left", fontsize=10, fontweight="bold")
plt.tight_layout(); plt.show()
```

> **Cần để ý:** Giá trị V nhỏ (dưới 0,3) nghĩa là liên hệ yếu: đừng viết 'ảnh hưởng mạnh'.

### Bước 21. Biểu đồ 3: bản đồ nhiệt hai chiều

Tỷ lệ Left theo cặp (cấp bậc, tình trạng hôn nhân), hai đặc trưng mạnh nhất: xem hai đặc điểm cộng dồn hay lấn át nhau. Số n ghi trong từng ô.

```python
pt = pd.DataFrame({"a": train["Job Level"], "b": train["Marital Status"], "y": y_tr})
rate = pt.pivot_table(index="a", columns="b", values="y", aggfunc="mean").reindex(ORDINAL_CATEGORIES["Job Level"])
cnt = pd.crosstab(train["Job Level"], train["Marital Status"]).reindex(ORDINAL_CATEGORIES["Job Level"])
fig, ax = plt.subplots(figsize=(5.6, 3.8))
im = ax.imshow(rate.values, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(rate.shape[1]), rate.columns); ax.set_yticks(range(rate.shape[0]), rate.index)
for i in range(rate.shape[0]):
    for j in range(rate.shape[1]): ax.text(j, i, f"{rate.iat[i, j]:.0%}\nn={cnt.iat[i, j]}", ha="center", va="center", fontsize=9)
ax.set_title("Trong dữ liệu mô phỏng: tỷ lệ Left theo cấp bậc và hôn nhân", loc="left", fontsize=10, fontweight="bold")
plt.colorbar(im, label="Tỷ lệ Left"); plt.tight_layout(); plt.show()
```

> **Cần để ý:** Ô có n nhỏ thì không diễn giải chênh lệch nhỏ.

## Phần 3. Mô hình học máy

### Bước 22. Tách tập kiểm tra: dùng tập test có sẵn của tác giả

Đề yêu cầu tách tập kiểm tra trước tiên và chỉ dùng một lần ở cuối. Ở đây tác giả đã chia sẵn 80/20, hai tập không chung ID. Gán `X_train`, `y_train` và cất `X_test`, `y_test` lại, không đụng tới cho tới bước 3.7.

```python
FEATS = FEATURE_COLS
X_train, y_train = train[FEATS].copy(), train[TARGET].map(TARGET_MAPPING).astype(int)
X_test, y_test = test[FEATS].copy(), test[TARGET].map(TARGET_MAPPING).astype(int)   # cất lại, chỉ dùng ở bước 3.7
print(X_train.shape, X_test.shape)
```

> **Cần để ý:** Hỏi: 'sao không tự chia?' Tập có sẵn đã tách rời hoàn toàn (0 ID chung), tỷ lệ nhãn hai tập gần như bằng nhau.

### Bước 23. Bộ tiền xử lý bằng `ColumnTransformer`

Ghép 4 nhánh: số (điền trung vị, chuẩn hóa), nhị phân và thứ bậc (mã hóa theo thứ tự khai báo, điền giá trị hay gặp nhất, chuẩn hóa), danh nghĩa (one-hot).

```python
def make_preprocessor(features=FEATS):
    num = [c for c in NUMERIC_COLS if c in features]; ordc = [c for c in ORDINAL_COLS if c in features]
    binc = [c for c in BINARY_COLS if c in features]; nom = [c for c in NOMINAL_COLS if c in features]
    enc = lambda cats: Pipeline([("enc", OrdinalEncoder(categories=cats, handle_unknown="use_encoded_value", unknown_value=np.nan)),
                                 ("imp", SimpleImputer(strategy="most_frequent")), ("sc", StandardScaler())])
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("bin", enc([sorted(train[c].unique()) for c in binc]), binc),
        ("ord", enc([ORDINAL_CATEGORIES[c] for c in ordc]), ordc),
        ("nom", OneHotEncoder(handle_unknown="ignore"), nom)])

print("số cột sau tiền xử lý:", make_preprocessor().fit(X_train).transform(X_train).shape[1])
```

> **Cần để ý:** Mọi bước nằm trong pipeline nên được fit lại trong từng fold: không rò rỉ. Dữ liệu không có ô thiếu nên imputer chỉ để phòng dữ liệu mới.

### Bước 24. Các mô hình và hàm ghép pipeline

Hai mô hình ngây thơ (luôn đoán lớp phổ biến nhất; đoán ngẫu nhiên theo tỷ lệ) và ba mô hình thật: hồi quy logistic, rừng ngẫu nhiên, boosting (HGB). Hàm `make_pipeline` ghép tiền xử lý với một mô hình.

```python
def make_models():
    return {"Ngây thơ (luôn đoán Stayed)": DummyClassifier(strategy="most_frequent"),
            "Ngây thơ (đoán ngẫu nhiên theo tỷ lệ)": DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
            "Hồi quy logistic": LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
            "Rừng ngẫu nhiên": RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=RANDOM_STATE),
            "Boosting (HGB)": HistGradientBoostingClassifier(random_state=RANDOM_STATE)}

def make_pipeline(model, features=FEATS):
    return Pipeline([("prep", make_preprocessor(features)), ("clf", model)])
```

> **Cần để ý:** Đề yêu cầu mô hình ngây thơ và ít nhất 2 mô hình khác nhau.

### Bước 25. Độ đo và lý do chọn

Độ đo chính F1 của lớp Left, kèm recall, precision, ROC-AUC, accuracy. Với phân lớp phải nói loại sai nào đắt hơn: bỏ sót người Left (âm tính giả) thường đắt hơn báo nhầm, nên cần recall; nhưng chỉ nhìn recall thì 'đoán Left cho tất cả' được 100%, vì vậy chọn F1 cân bằng cả hai.

```python
SCORING = {"f1": make_scorer(f1_score, zero_division=0), "recall": make_scorer(recall_score, zero_division=0),
           "precision": make_scorer(precision_score, zero_division=0), "roc_auc": "roc_auc", "accuracy": "accuracy"}
METRICS = list(SCORING)
cv_main = RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state=RANDOM_STATE)
print("Mốc ngây thơ (accuracy khi luôn đoán Stayed):", round(1 - y_train.mean(), 3))
```

> **Cần để ý:** Lập luận này là GIẢ ĐỊNH cho bối cảnh HR nếu có dữ liệu thật. Với dữ liệu mô phỏng không có hành động nào được quyết định, nên không có 'chi phí' thật.

### Bước 26. So sánh mô hình bằng kiểm tra chéo trên train

Chạy `cross_validate` (5 fold lặp 2 lần, phân tầng) cho mọi mô hình rồi tóm tắt trung bình và độ lệch chuẩn. Chỉ dùng train.

```python
rows = []
for name, model in make_models().items():
    res = cross_validate(make_pipeline(model), X_train, y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
    rows.append({"mô hình": name, **{m: res[f"test_{m}"].mean() for m in METRICS}, "f1_std": res["test_f1"].std(ddof=1)})
cv_table = pd.DataFrame(rows)
cv_table.round(4)
```

> **Cần để ý:** Mong đợi: ngây thơ F1 = 0; logistic 0,72; rừng 0,73; boosting 0,74 (AUC khoảng 0,83 đến 0,85). Chênh nhau nhỏ: các mô hình thật sát nhau.

### Bước 27. Biểu đồ so sánh mô hình

F1 và AUC của từng mô hình, kèm độ lệch chuẩn giữa các lần chia (nếu có).

```python
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, metric, title in zip(axes, ["f1", "roc_auc"], ["F1 (lớp Left)", "ROC-AUC"]):
    ax.barh(cv_table["mô hình"], cv_table[metric], color=[GREY if "Ngây thơ" in m else NAVY for m in cv_table["mô hình"]], zorder=2)
    ax.set_xlim(0, 1); ax.grid(axis="x", alpha=.2, zorder=0); ax.set_title(title, loc="left", fontweight="bold")
    for y_, v in enumerate(cv_table[metric]): ax.text(v + .01, y_, f"{v:.3f}", va="center", fontsize=9)
plt.tight_layout(); plt.show()
```

> **Cần để ý:** Thanh ngây thơ về 0 (F1) và 0,5 (AUC): đó là mốc 'không học được gì'.

### Bước 28. Kiểm tra xáo trộn nhãn

Xáo ngẫu nhiên nhãn rồi chạy lại cùng quy trình. Nếu pipeline sạch thì điểm phải về mức đoán mò; nếu vẫn cao thì có rò rỉ ngầm.

```python
y_shuf = pd.Series(np.random.default_rng(RANDOM_STATE).permutation(y_train.to_numpy()), index=y_train.index)
res = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"]), X_train, y_shuf, cv=cv_main, scoring=SCORING, n_jobs=-1)
print({m: round(res[f"test_{m}"].mean(), 3) for m in ["f1", "roc_auc", "accuracy"]})
assert abs(res["test_roc_auc"].mean() - 0.5) < 0.05, "nghi ngờ rò rỉ trong pipeline"
```

> **Cần để ý:** Mong đợi AUC khoảng 0,5; `assert` sẽ báo lỗi nếu lệch quá 0,05.

### Bước 29. Tinh chỉnh siêu tham số bằng `RandomizedSearchCV`

Chọn mô hình boosting (nhanh, hay thắng) để tinh chỉnh: thử 15 cấu hình ngẫu nhiên, chấm bằng F1 qua kiểm tra chéo 3 fold trên train.

```python
SPACE = {"clf__learning_rate": loguniform(0.01, 0.3), "clf__max_iter": randint(100, 400), "clf__max_leaf_nodes": randint(8, 64),
         "clf__min_samples_leaf": randint(20, 200), "clf__l2_regularization": loguniform(1e-3, 10)}
def make_search():
    return RandomizedSearchCV(make_pipeline(make_models()["Boosting (HGB)"]), SPACE, n_iter=15, scoring=SCORING["f1"],
                              cv=StratifiedKFold(3, shuffle=True, random_state=RANDOM_STATE), random_state=RANDOM_STATE, n_jobs=-1, refit=True)
search = make_search().fit(X_train, y_train)
print("F1 tốt nhất khi tìm (lạc quan):", round(search.best_score_, 4)); print({k.replace("clf__", ""): (round(v, 4) if isinstance(v, float) else int(v)) for k, v in search.best_params_.items()})
```

> **Cần để ý:** Điểm tốt nhất của tìm kiếm là 'lạc quan' vì chọn theo chính nó. Tên tham số có tiền tố `clf__` vì nằm trong bước `clf` của pipeline. HGB tự bật dừng sớm (early stopping) khi có hơn 10.000 dòng, nên `max_iter` chỉ là trần số cây, không phải số cây thật.

### Bước 30. Kiểm tra chéo lồng nhau (nested CV) cho bản tinh chỉnh

Bọc cả bước tìm kiếm trong một kiểm tra chéo ngoài (3 fold): ước lượng không lạc quan của 'tìm rồi chọn'.

```python
nested = cross_validate(make_search(), X_train, y_train, cv=StratifiedKFold(3, shuffle=True, random_state=RANDOM_STATE + 1),
                        scoring=SCORING, n_jobs=1)
tuned_row = {"mô hình": "Boosting (HGB) tinh chỉnh (nested)", **{m: nested[f"test_{m}"].mean() for m in METRICS}, "f1_std": nested["test_f1"].std(ddof=1)}
print(pd.DataFrame([tuned_row]).round(4).to_string(index=False))
```

> **Cần để ý:** Hỏi: 'nested CV là gì?' Chọn tham số ở vòng trong, chấm điểm ở vòng ngoài trên phần chưa dùng để chọn. Thường thấp hơn điểm lạc quan ở bước trước.

### Bước 31. Chọn mô hình bằng quy tắc đặt trước

Quy tắc viết trước khi đọc test: lấy F1 kiểm tra chéo cao nhất; ứng viên cách điểm cao nhất không quá 0,003 coi là hòa và chọn mô hình đơn giản hơn (logistic < boosting < rừng; mặc định trước tinh chỉnh).

```python
TIE = 0.003
COMPLEXITY = {"Hồi quy logistic": 0, "Boosting (HGB)": 1, "Rừng ngẫu nhiên": 2}
cands = pd.concat([cv_table[cv_table["mô hình"].isin(COMPLEXITY)].assign(dạng="mặc định"),
                   pd.DataFrame([{**tuned_row, "mô hình": "Boosting (HGB)"}]).assign(dạng="tinh chỉnh")], ignore_index=True)
tied = cands[cands["f1"] >= cands["f1"].max() - TIE].copy()
tied["độ phức tạp"] = tied["mô hình"].map(COMPLEXITY); tied["tinh chỉnh"] = (tied["dạng"] == "tinh chỉnh").astype(int)
chosen = tied.sort_values(["độ phức tạp", "tinh chỉnh", "f1"], ascending=[True, True, False]).iloc[0]
CHOSEN_NAME, CHOSEN_FORM = chosen["mô hình"], chosen["dạng"]; cv_f1, cv_f1_sd = float(chosen["f1"]), float(chosen["f1_std"])
display(cands[["mô hình", "dạng", "f1", "f1_std", "roc_auc"]].round(4))
print(f">>> Chọn: {CHOSEN_NAME} ({CHOSEN_FORM}); F1 CV = {cv_f1:.3f} ± {cv_f1_sd:.3f}")
```

> **Cần để ý:** In ra mô hình được chọn và F1 CV để so với test sau này. Lưu ý: điểm 'mặc định' lấy từ CV 5 fold lặp 2 lần, điểm 'tinh chỉnh' lấy từ nested CV 3 fold; hai cách chấm không hoàn toàn cùng chuẩn nên chỉ so sánh thô, và khi hai điểm sát nhau thì quy tắc hòa sẽ chọn bản mặc định.

### Bước 32. Dựng mô hình cuối và chấm tập test đúng một lần

Nếu thắng ở dạng tinh chỉnh thì gắn siêu tham số đã chọn; nếu mặc định thì dùng nguyên. Huấn luyện lại trên toàn bộ train rồi dự đoán test MỘT lần. Từ đây test không được dùng để chọn hay chỉnh gì nữa.

```python
final_model = make_pipeline(make_models()[CHOSEN_NAME])
if CHOSEN_FORM == "tinh chỉnh":
    final_model.set_params(**search.best_params_)
final_model.fit(X_train, y_train)
prob = final_model.predict_proba(X_test)[:, 1]
pred = final_model.predict(X_test)
naive = make_pipeline(make_models()["Ngây thơ (luôn đoán Stayed)"]).fit(X_train, y_train)
```

> **Cần để ý:** Dùng `predict()` (không dùng `proba >= 0,5`) để thống nhất với cách tính trong CV.

### Bước 33. Bảng kết quả test, ma trận nhầm lẫn, đường ROC

So mô hình đã chọn với mô hình ngây thơ trên test, rồi vẽ ma trận nhầm lẫn và đường ROC.

```python
def metrics_of(yt, yp, pr):
    return {"f1": f1_score(yt, yp, zero_division=0), "recall": recall_score(yt, yp, zero_division=0), "precision": precision_score(yt, yp, zero_division=0),
            "roc_auc": roc_auc_score(yt, pr), "accuracy": accuracy_score(yt, yp)}
test_table = pd.DataFrame({"Mô hình đã chọn": metrics_of(y_test, pred, prob),
                           "Ngây thơ (luôn đoán Stayed)": metrics_of(y_test, naive.predict(X_test), naive.predict_proba(X_test)[:, 1])}).T
display(test_table.round(4)); print(f"F1 test − F1 CV = {test_table.loc['Mô hình đã chọn', 'f1'] - cv_f1:+.3f} (độ lệch chuẩn CV = {cv_f1_sd:.3f})")
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
ConfusionMatrixDisplay.from_predictions(y_test, pred, display_labels=["Stayed", "Left"], cmap="Blues", colorbar=False, ax=axes[0]); axes[0].set_title("Ma trận nhầm lẫn (ngưỡng 0,5)")
RocCurveDisplay.from_predictions(y_test, prob, ax=axes[1], name="Mô hình đã chọn"); axes[1].plot([0, 1], [0, 1], "--", color=ORANGE); axes[1].set_title("Đường ROC")
plt.tight_layout(); plt.show()
```

> **Cần để ý:** Chênh lệch giữa F1 test và F1 CV nên nhỏ (test có 14.900 dòng nên ổn định). Nếu lệch lớn thì phải điều tra, không được tinh chỉnh lại theo test.

## Phần 4. Kiểm chứng và giải thích

### Bước 34. Bootstrap khoảng tin cậy 95% trên test

Lấy mẫu có hoàn lại các dòng test 1.000 lần, tính lại độ đo rồi lấy phân vị 2,5% và 97,5%. Cho biết kết quả chắc chắn đến đâu.

```python
yt = y_test.to_numpy(); rng = np.random.default_rng(RANDOM_STATE); boots = []
for _ in range(1000):
    idx = rng.integers(0, len(yt), len(yt))
    boots.append(metrics_of(yt[idx], pred[idx], prob[idx]))
boots = pd.DataFrame(boots)
ci = pd.DataFrame({"test": test_table.loc["Mô hình đã chọn"], "CI95 thấp": boots.quantile(.025), "CI95 cao": boots.quantile(.975),
                   "CV trung bình (train)": cv_table.set_index("mô hình").loc[CHOSEN_NAME, METRICS] if CHOSEN_FORM == "mặc định" else pd.Series({m: tuned_row[m] for m in METRICS})})
ci.round(4)
```

> **Cần để ý:** Test lớn (14.900 dòng) nên khoảng tin cậy rất hẹp. Lưu ý: bootstrap chỉ tính dao động do chọn tập test, chưa tính dao động do huấn luyện.

### Bước 35. Độ quan trọng hoán vị

Xáo từng cột rồi đo ROC-AUC giảm bao nhiêu. Tính ngoài-fold trên train (mô hình không thấy fold đó), rồi đối chiếu trên test.

```python
per_fold = []
for tr_idx, va_idx in StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE + 7).split(X_train, y_train):
    pipe = make_pipeline(make_models()[CHOSEN_NAME]).fit(X_train.iloc[tr_idx], y_train.iloc[tr_idx])
    r = permutation_importance(pipe, X_train.iloc[va_idx], y_train.iloc[va_idx], scoring="roc_auc", n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1)
    per_fold.append(r.importances_mean)
per_fold = np.vstack(per_fold)
r_te = permutation_importance(final_model, X_test, y_test, scoring="roc_auc", n_repeats=10, random_state=RANDOM_STATE, n_jobs=-1)
imp = pd.DataFrame({"đặc trưng": FEATS, "giảm AUC (train, ngoài-fold)": per_fold.mean(0), "độ lệch chuẩn giữa fold": per_fold.std(0, ddof=1),
                    "giảm AUC (test)": r_te.importances_mean}).sort_values("giảm AUC (train, ngoài-fold)", ascending=False, ignore_index=True)
display(imp.head(10).round(4))
j = imp.merge(assoc[["Đặc trưng", "Cramér V"]], left_on="đặc trưng", right_on="Đặc trưng")
print("Spearman importance ~ Cramér V (Phần 2): rho = %.2f" % stats.spearmanr(j.iloc[:, 1], j["Cramér V"])[0])
```

> **Cần để ý:** Đề hỏi 'có hợp lý với hiểu biết về bài toán không?' Với dữ liệu mô phỏng: so với EDA Phần 2 thì nhất quán không; đặc trưng phi lý về mặt HR mà quan trọng thì đó là dấu vết của bộ sinh dữ liệu.

### Bước 36. Biểu đồ độ quan trọng

Thanh là importance ngoài-fold trên train kèm độ lệch chuẩn; chấm cam là importance trên test để đối chiếu.

```python
dd = imp.head(12).iloc[::-1]
fig, ax = plt.subplots(figsize=(8.6, 4.8))
ax.barh(dd["đặc trưng"], dd["giảm AUC (train, ngoài-fold)"], xerr=dd["độ lệch chuẩn giữa fold"], color=NAVY, capsize=3, label="Ngoài-fold trên train (±1 độ lệch chuẩn)", zorder=2)
ax.scatter(dd["giảm AUC (test)"], dd["đặc trưng"], color=ORANGE, zorder=3, s=30, label="Trên test (đối chiếu)")
ax.axvline(0, color=GREY, lw=.8); ax.set_xlabel("Mức giảm ROC-AUC khi xáo trộn đặc trưng"); ax.legend(loc="lower right", fontsize=8); ax.grid(axis="x", alpha=.25, zorder=0)
ax.set_title("Đặc trưng mô hình dựa vào nhiều nhất trên dữ liệu mô phỏng này", loc="left", fontsize=10, fontweight="bold")
plt.tight_layout(); plt.show()
```

> **Cần để ý:** Hai nguồn đồng ý nhau thì đáng tin hơn. Nhóm đặc trưng quan trọng nhưng vô lý về mặt nhân sự = dấu vết bộ sinh.

### Bước 37. Phân tích lỗi: các ca sai nặng nhất trên test

Gắn xác suất dự đoán vào từng dòng test, lấy các ca sai có sai số lớn nhất (mô hình rất tự tin mà vẫn sai), ghi loại lỗi.

```python
show_cols = imp["đặc trưng"].head(5).tolist()
err = test[[ID_COL, TARGET, *show_cols]].copy(); err["xác suất Left"] = prob; err["sai số"] = np.abs(yt - prob)
wrong = err[(prob > 0.5) != (yt == 1)].sort_values("sai số", ascending=False)
wrong["loại lỗi"] = np.where(wrong[TARGET] == "Left", "bỏ sót Left", "báo nhầm Left")
print(f"Sai {len(wrong)}/{len(test)} dòng: {int((wrong['loại lỗi'] == 'bỏ sót Left').sum())} bỏ sót, {int((wrong['loại lỗi'] == 'báo nhầm Left').sum())} báo nhầm")
wrong.head(10).round(3)
```

> **Cần để ý:** Đề yêu cầu xem ít nhất 5 ca. Với dữ liệu mô phỏng, giải thích lỗi bằng 'nhiễu ngẫu nhiên mà bộ sinh cài vào', không suy diễn tâm lý nhân viên.

### Bước 38. Lỗi tập trung ở đâu? Tỷ lệ sai theo nhóm

Tính tỷ lệ mô hình đoán sai theo từng mức của vài đặc trưng, để xem lỗi có dồn vào nhóm nào không.

```python
is_wrong = (prob > 0.5) != (yt == 1)
for col in ["Overtime", "Job Level", "Marital Status"]:
    print(pd.DataFrame({"mức": test[col], "sai": is_wrong}).groupby("mức")["sai"].agg(["size", "mean"]).rename(columns={"size": "n", "mean": "tỷ lệ sai"}).round(3).to_string(), "\n")
```

> **Cần để ý:** Nếu lỗi đều ở mọi nhóm thì giống nhiễu ngẫu nhiên; nếu dồn vào một nhóm thì mô hình thiếu thông tin về nhóm đó.

### Bước 39. Rà soát rò rỉ (a): quét từng đặc trưng một mình

Mỗi đặc trưng chạy một mô hình đơn giản chỉ với đặc trưng đó. Cột nào 'lộ' nhãn sẽ có AUC rất cao.

```python
cv5 = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
scan = pd.DataFrame([{"đặc trưng": f, "AUC một mình": cross_val_score(make_pipeline(LogisticRegression(max_iter=1000), [f]), X_train[[f]], y_train,
                      cv=cv5, scoring="roc_auc", n_jobs=-1).mean()} for f in FEATS]).sort_values("AUC một mình", ascending=False, ignore_index=True)
display(scan.head(6).round(3)); print("Thấp nhất:", scan.tail(3).round(3).to_dict("records"))
```

> **Cần để ý:** Mong đợi: không cột nào gần 1. Kết quả có 'quá đẹp' không? AUC mô hình khoảng 0,85 với 22 đặc trưng là hợp lý, không phải gần 1.

### Bước 40. Rà soát rò rỉ (b): ID, dòng trùng, phân biệt train/test

Ba kiểm tra: (1) bỏ cột ID đã đủ; (2) có dòng test trùng hệt dòng train không; (3) huấn luyện mô hình đoán 'dòng này thuộc train hay test': AUC khoảng 0,5 nghĩa là cùng phân phối.

```python
key = lambda d: [tuple(r) for r in d[FEATS].astype(str).to_numpy()]
train_keys = set(key(train)); dup_test = int(sum(k in train_keys for k in key(test)))
print("Số dòng test trùng dòng train:", dup_test)
X_adv = pd.concat([X_train, X_test], ignore_index=True); is_test_adv = np.r_[np.zeros(len(X_train)), np.ones(len(X_test))]
adv = cross_val_score(make_pipeline(HistGradientBoostingClassifier(random_state=RANDOM_STATE)), X_adv, is_test_adv, cv=StratifiedKFold(3, shuffle=True, random_state=RANDOM_STATE),
                      scoring="roc_auc", n_jobs=-1).mean()
print(f"AUC phân biệt train/test: {adv:.3f}")
```

> **Cần để ý:** Mong đợi: 0 dòng trùng, AUC phân biệt gần 0,5.

## Phần 5. AI đương đại (5A): quy trình và kiểm chứng số liệu

### Bước 41. 5A (1): lời nhắn nguyên văn giao cho tác tử AI

Giao CHỈ tệp dữ liệu thô và câu hỏi cho một tác tử AI (không gợi ý, không đưa kết quả của mình). Lưu lời nhắn để làm bằng chứng. Đây là việc làm ngoài notebook: mở một tác tử (ví dụ Claude Code, ChatGPT phân tích dữ liệu), nạp `archive/train.csv` và `archive/test.csv`.

```python
PROMPT_5A = """Đây là dữ liệu nhân sự (train.csv và test.csv) với cột `Attrition` (Stayed/Left).
Hãy xây dựng mô hình dự đoán `Attrition` từ các cột còn lại, cho tôi biết mô hình tốt đến đâu,
và những yếu tố nào quan trọng nhất. Hãy chạy mã thật và chỉ báo cáo số do mã in ra."""
print(PROMPT_5A)
```

> **Cần để ý:** Lưu bằng chứng: liên kết chia sẻ cuộc trò chuyện hoặc ảnh chụp, và mã tác tử chạy. Đề: kiểm chứng ít nhất 3 con số.

### Bước 42. 5A (2): bảng kiểm chứng số liệu của tác tử

Điền số tác tử báo vào `agent_claims` (để `None` nếu chưa có). Mã tính lại cùng con số từ dữ liệu bằng mã của chính bạn (không dùng mã của AI) và đánh dấu khớp hay lệch. Cột 'mình tính' đã có sẵn; chỉ cần điền cột 'tác tử báo'.

```python
mine = {
    "Số dòng train": len(train_raw), "Tỷ lệ Left (train)": float(y_tr.mean()),
    "Mốc ngây thơ trên test (accuracy)": float((y_test == 0).mean()),
    "Tỷ lệ Left khi Overtime = Yes": float(y_tr[train_raw["Overtime"] == "Yes"].mean()),
    "Tỷ lệ Left khi Overtime = No": float(y_tr[train_raw["Overtime"] == "No"].mean()),
    "AUC mô hình của mình trên test": float(test_table.loc["Mô hình đã chọn", "roc_auc"]),
}
agent_claims = {k: None for k in mine}            # điền số tác tử báo vào đây, ví dụ agent_claims["Tỷ lệ Left (train)"] = 0.475
check = pd.DataFrame({"mình tính": mine, "tác tử báo": agent_claims})
check["lệch"] = (check["tác tử báo"].astype(float) - check["mình tính"]).round(4)
check["khớp (|lệch| <= 0,005)"] = np.where(check["lệch"].isna(), "chưa điền", check["lệch"].abs() <= 0.005)
check
```

> **Cần để ý:** Chọn các số có thể tính lại độc lập: tỷ lệ Left, độ chính xác mốc ngây thơ, tỷ lệ Left theo `Overtime`, số dòng. Nếu số của AI lệch, đó là lỗi của AI.

### Bước 43. 5A (3): danh sách soát các lỗi kinh điển và tiêu chí phản biện của Plan B

Tự trả lời từng mục sau khi đọc bài làm của tác tử. Hai mục cuối là tiêu chí riêng của Plan B (đúng chỗ thầy chỉ ra).

```python
ERROR_CHECKLIST = [
    "Đánh giá trên tập huấn luyện thay vì tập kiểm tra?",
    "Tiền xử lý (điền ô thiếu, chuẩn hóa, mã hóa) fit trước khi tách tập (rò rỉ)?",
    "Có so với mô hình ngây thơ không?",
    "Có dùng cột ID hay cột lộ nhãn không?",
    "Chọn mô hình hoặc siêu tham số bằng chính tập test?",
    "Có báo độ chắc chắn (độ lệch chuẩn CV hoặc khoảng tin cậy) không?",
    "Có kết luận nhân quả từ dữ liệu quan sát không?",
    "[Plan B] Tác tử có tự đưa khuyến nghị nhân sự (tăng lương, giảm làm thêm giờ, ...) từ dữ liệu mô phỏng không?",
    "[Plan B] Tác tử có nhận ra dữ liệu là mô phỏng (bất thường logic ở Phần 2) không, hay xem như dữ liệu thật?",
]
pd.DataFrame({"Mục cần soát": ERROR_CHECKLIST, "Có / không / không rõ": "", "Bằng chứng": ""})
```

> **Cần để ý:** Ghi mỗi mục 'có / không / không rõ' kèm bằng chứng (đoạn nào của báo cáo hay mã tác tử).

## Phần 6. Kết luận

### Bước 44. Kết luận tự điền số từ kết quả đã tính

In bản kết luận cho người không chuyên, lấy số trực tiếp từ các biến đã tính để không bao giờ lệch với bảng. KHÔNG có khuyến nghị cho HR (theo góp ý của thầy). Nói rõ: mô hình học lại quy luật của bộ sinh dữ liệu tốt đến đâu so với đoán mò.

```python
t = test_table.loc["Mô hình đã chọn"]; naive_acc = float(test_table.loc["Ngây thơ (luôn đoán Stayed)", "accuracy"])
print(f"""Trên {len(y_test):,} bản ghi test chưa từng dùng khi xây mô hình ({CHOSEN_NAME}):
- Đoán đúng {t['accuracy']:.1%} (mốc nếu luôn đoán 'Stayed': {naive_acc:.1%}); F1 của lớp Left {t['f1']:.3f}; AUC {t['roc_auc']:.3f}.
- Trong số bản ghi thật sự Left, bắt được {t['recall']:.1%}; trong số lần báo Left, đúng {t['precision']:.1%}.
- Khoảng tin cậy 95% của F1: {ci.loc['f1', 'CI95 thấp']:.3f} đến {ci.loc['f1', 'CI95 cao']:.3f}.
- Đặc trưng mô hình dựa vào nhiều nhất: {', '.join(imp['đặc trưng'].head(3))}.""")
```

> **Cần để ý:** Đọc to bản này khi vấn đáp; mỗi con số đều lần lại được tới một ô ở trên.

### Bước 45. Giới hạn và hướng làm tiếp

Giới hạn của đồ án (dữ liệu mô phỏng, độ đo chỉ đúng với bộ sinh, cắt ngang không nhân quả, đặc trưng nhạy cảm) và việc nên làm khi có dữ liệu thật.

```python
LIMITS = [
    "Dữ liệu mô phỏng, không rõ cách sinh, có bất thường logic (Phần 2), không đại diện cho công ty, quốc gia hay thời điểm nào.",
    "Mọi độ đo chỉ đúng với bộ sinh dữ liệu này; không suy ra được độ chính xác trên công ty thật.",
    "Dữ liệu cắt ngang, không có thời gian: không kết luận nhân quả.",
    "Có đặc trưng nhạy cảm (Gender, Age, Marital Status): nếu dùng thật phải xét công bằng.",
    "Không dùng mô hình này để đánh giá nhân viên thật.",
]
NEXT_STEPS = ["Lặp lại đúng quy trình này trên dữ liệu thật (xem các ứng viên trong Plan A).",
              "Dùng dữ liệu có chiều thời gian và đánh giá theo thời gian.", "Xét công bằng giữa các nhóm nhạy cảm."]
print("GIỚI HẠN:"); [print(" -", s) for s in LIMITS]; print("HƯỚNG TIẾP:"); [print(" -", s) for s in NEXT_STEPS]
```

> **Cần để ý:** Phần 6 chỉ 0,5 điểm nhưng là chỗ thầy quan tâm nhất sau góp ý: phải nêu rõ giới hạn.
