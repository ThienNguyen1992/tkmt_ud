# Code từng bước, Plan A (dữ liệu thật)

Hướng dẫn tự gõ lại đồ án **Plan A** (dữ liệu thật: Saudi Employee Attrition) từ đầu đến cuối, chia thành các đoạn code nhỏ. Nội dung khớp với `MSSV_DoAn.ipynb` (Bước 39 và 40, Bước 50 và 51 để chung một ô vì vẽ chung một hình); chạy xong sẽ ra đúng các con số trong báo cáo (F1 test 0,656; AUC 0,819).

**Chuẩn bị:** chạy từ thư mục `huong_A_du_lieu_that/`; cần tệp `data/saudi_attrition_raw.csv`.

**Thời gian chạy:** bước 'kiểm tra chéo lồng nhau' (Phần 3.5) mất khoảng 8 phút. Đặt `QUICK = True` ở Bước 1 để đọc kết quả đã lưu (`outputs/nb_tuning_cache.json`, tự tạo sau lần chạy đầy đủ đầu tiên); toàn bộ còn khoảng 2 đến 3 phút. Chạy đầy đủ cả notebook khoảng 12 phút.

**Hai đoạn dài chỉ là dữ liệu khai báo** (Bước 7 và Bước 9: thứ tự các mức và bảng mô tả cột). Không cần gõ tay, chép từ notebook.

## Cách dùng

1. Mở notebook `code_tung_buoc_A.ipynb` (cùng nội dung, mỗi bước một ô code) hoặc tự gõ vào một notebook trống, **chạy theo đúng thứ tự từ Bước 1**.
2. Mỗi bước có 3 phần: **làm gì và vì sao**, **code** (tối đa khoảng 15 dòng), **cần để ý**. Đọc phần đầu, tự gõ code, rồi so kết quả với phần cuối.
3. Các bước sau dùng biến của bước trước, nên không đảo thứ tự. Gặp lỗi `NameError` là đã bỏ sót một bước.

Tổng cộng **71 bước**.

## Mục lục

- Phần 0. Chuẩn bị môi trường (từ Bước 1)
- Phần 1. Bài toán và dữ liệu (từ Bước 4)
- Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train) (từ Bước 13)
- Phần 3. Mô hình học máy (từ Bước 30)
- Phần 4. Kiểm chứng và giải thích (từ Bước 52)
- Phần 5. AI đương đại: kiểm chứng số liệu của tác tử (từ Bước 69)

## Phần 0. Chuẩn bị môi trường

### Bước 1. Thư viện cơ bản, cờ QUICK, tắt cảnh báo có chọn lọc

Nhập numpy, pandas, matplotlib, scipy, các lớp của scikit-learn. `QUICK` quyết định ô tinh chỉnh (nested CV, mất 8 phút) chạy thật hay đọc kết quả đã lưu. Chỉ tắt `FutureWarning` và `DeprecationWarning` (thư viện báo sắp đổi API); cảnh báo khác vẫn hiện.

```python
import json, os, warnings
QUICK = False   # True: ô 3.5 đọc kết quả tinh chỉnh đã lưu thay vì chạy lại nested CV (khoảng 8 phút)

# Chỉ tắt cảnh báo "sắp đổi API" của thư viện (không ảnh hưởng kết quả); các cảnh báo khác vẫn hiện
os.environ["PYTHONWARNINGS"] = "ignore::FutureWarning,ignore::DeprecationWarning"   # áp dụng cả cho tiến trình con của joblib
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from scipy.stats import loguniform, randint
from sklearn.compose import ColumnTransformer
```

> **Cần để ý:** Hỏi: 'sao lại tắt cảnh báo?' Trả lời: chỉ tắt hai loại không ảnh hưởng kết quả. Đặt `QUICK = True` nếu đã có tệp `outputs/nb_tuning_cache.json` (tạo sau lần chạy đầy đủ đầu tiên) để chạy nhanh; chưa có thì giữ `False`.

### Bước 2. Nhập các lớp scikit-learn theo vai trò

Mỗi `import` đúng một vai trò: tiền xử lý (`ColumnTransformer`, `OrdinalEncoder`, `OneHotEncoder`, `SimpleImputer`, `StandardScaler`), mô hình (`DummyClassifier`, `LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`), đánh giá (`cross_validate`, `RepeatedStratifiedKFold`, `RandomizedSearchCV`, các độ đo), giải thích (`permutation_importance`).

```python
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, RocCurveDisplay, accuracy_score, confusion_matrix,
                             f1_score, make_scorer, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import (RandomizedSearchCV, RepeatedStratifiedKFold, StratifiedKFold,
                                     StratifiedShuffleSplit, cross_val_predict, cross_val_score, cross_validate, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
```

> **Cần để ý:** Học thuộc vai trò từng lớp: thầy có thể chỉ vào một dòng và hỏi 'cái này để làm gì?'

### Bước 3. Hằng số và kiểu vẽ

`RANDOM_STATE = 42` cho mọi thao tác ngẫu nhiên để kết quả tái lập được. Khai báo đường dẫn dữ liệu và ba màu dùng chung cho biểu đồ.

```python
RANDOM_STATE = 42
DATA_PATH = "data/saudi_attrition_raw.csv"
TEST_IDS_PATH = "data/split_test_ids.csv"      # chỉ để đối chiếu, không bắt buộc
NAVY, ORANGE, GREY = "#1f4e79", "#c8501e", "#6b7280"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
pd.set_option("display.width", 200, "display.max_columns", 40, "display.max_colwidth", 80)
```

> **Cần để ý:** Chạy lại phải ra đúng các con số trong báo cáo: đó là lý do cố định seed.

## Phần 1. Bài toán và dữ liệu

### Bước 4. Đọc dữ liệu thô

Đọc mọi cột dạng chuỗi (`dtype=str`, `keep_default_na=False`) để không bị pandas tự đổi kiểu hay biến ô trống thành NaN; bỏ khoảng trắng thừa ở tên cột; ép `ID` và `Allowances` về số nguyên.

```python
df = pd.read_csv(DATA_PATH, dtype=str, keep_default_na=False)
df.columns = [c.strip() for c in df.columns]          # tên cột có khoảng trắng thừa ở đầu/cuối
df["ID"] = df["ID"].astype(int)
df["Allowances"] = df["Allowances"].astype(int)       # số loại phụ cấp (0 đến 4)
print("Kích thước:", df.shape, "| ô trống:", int((df == "").sum().sum()), "| ID duy nhất:", df["ID"].is_unique)
df.head(3)
```

> **Cần để ý:** Kết quả mong đợi: `(1191, 35)`, ô trống 0, ID duy nhất True.

### Bước 5. Khai báo nhóm biến (nhãn, ID, cột rò rỉ, cột số)

Nhãn `Attrition` ánh xạ No=0, Yes=1. `Health_Issues` (Q31) là lý do nghỉ việc, chỉ có sau khi đã nghỉ, nên đưa vào `LEAKAGE_COLS` để loại khỏi mô hình. Chỉ có một cột số là `Allowances`.

```python
# Nhóm biến và thứ tự các mức (sau khi chuẩn hóa khoảng trắng). Xác định từ bảng câu hỏi và bảng mã của tác giả.
TARGET, ID_COL = 'Attrition', 'ID'
TARGET_MAPPING = {'No': 0, 'Yes': 1}
LEAKAGE_COLS = ['Health_Issues']            # Q31: lý do nghỉ việc, chỉ có sau khi đã nghỉ -> loại khỏi mô hình
NUMERIC_COLS = ['Allowances']
```

> **Cần để ý:** Câu hỏi hay gặp: 'vì sao bỏ Health_Issues?' (rò rỉ về ý nghĩa, đọc từ bảng câu hỏi gốc).

### Bước 6. Khai báo cột nhị phân và cột danh nghĩa

10 cột nhị phân (Yes/No, Male/Female) và 5 cột danh nghĩa (không có thứ tự: hôn nhân, ngành, phòng ban, chức danh, cách trả tiền làm thêm giờ).

```python
BINARY_COLS = ['Gender',
 'MedicalInsurance',
 'Bonus',
 'OverTime',
 'Rewards&Wages_Satisfaction',
 'Get_ Deserved_Promotion',
 'Useful_Training_Programs',
 'Recognition',
 'Job_Stability',
 'Job_Opportunities']
NOMINAL_COLS = ['Maritalstatus', 'Sector', 'Department', 'JobTitle', 'Payment_Overtime']
```

> **Cần để ý:** Phân loại đúng kiểu biến quyết định cách mã hóa ở pipeline (thứ bậc: thứ tự; danh nghĩa: one-hot).

### Bước 7. Thứ tự các mức của biến thứ bậc

Từ điển `ORDINAL_CATEGORIES`: mỗi cột thứ bậc (tuổi, kinh nghiệm, lương, mức hài lòng, ...) ghi rõ thứ tự từ thấp lên cao. Khai báo tay để mã hóa 0, 1, 2, ... đúng thứ tự thật chứ không theo bảng chữ cái.

```python
ORDINAL_CATEGORIES = {'Age': ['21 to 30', '31 to 40', '41 to 50', '51 to 60'],
 'Academic_degree': ['Diploma or secondary', "Bachelor's", "Master's", 'Ph.D'],
 'Years_Experience': ['Less than 5 years',
                      'From 5 to 10 years',
                      'From 11 to 15 years',
                      'From 16 to 20 years',
                      'From 21 to 25 years',
                      'From 26 to 30 years',
# ... (31 dòng nữa: chép từ ô code thứ 3 của MSSV_DoAn.ipynb (ô chứa dòng `ORDINAL_CATEGORIES = {'Age': ['21 to 30'`) hoặc từ notebook đi kèm)
```

> **Cần để ý:** Đoạn dài 39 dòng, chỉ cần hiểu ý; chép nguyên từ notebook.

### Bước 8. Mức của biến nhị phân, rồi chốt danh sách đặc trưng

`BINARY_LEVELS` ghi mức của từng cột nhị phân. Sau đó ghép các nhóm thành `FEATURE_COLS` (32 cột) và `assert` rằng 32 cột này cộng ID, nhãn và cột rò rỉ chính xác bằng toàn bộ 35 cột của dữ liệu: không sót, không thừa.

```python
BINARY_LEVELS = {'Gender': ['Female', 'Male'],
 'MedicalInsurance': ['No', 'Yes'],
 'Bonus': ['No', 'Yes'],
 'OverTime': ['No', 'Yes'],
 'Rewards&Wages_Satisfaction': ['No', 'Yes'],
 'Get_ Deserved_Promotion': ['No', 'Yes'],
 'Useful_Training_Programs': ['No', 'Yes'],
 'Recognition': ['No', 'Yes'],
 'Job_Stability': ['No', 'Yes'],
 'Job_Opportunities': ['No', 'Yes'],
 'Health_Issues': ['No', 'Yes']}
ORDINAL_COLS = list(ORDINAL_CATEGORIES)
FEATURE_COLS = NUMERIC_COLS + BINARY_COLS + NOMINAL_COLS + ORDINAL_COLS
assert set(FEATURE_COLS) | {ID_COL, TARGET} | set(LEAKAGE_COLS) == set(df.columns) and len(FEATURE_COLS) == 32
```

> **Cần để ý:** `assert` này là lưới an toàn: nếu quên xếp một cột vào nhóm nào, chạy sẽ báo lỗi ngay.

### Bước 9. Bảng mô tả 35 cột (`COLUMN_SPECS`)

Từ điển mô tả mỗi cột: số hiệu câu hỏi khảo sát, ý nghĩa, đơn vị, loại biến, và 'có biết lúc dự đoán không'. Đây là nội dung bảng mô tả cột mà Phần 1 của đề yêu cầu.

```python
# Bảng mô tả 35 cột: câu hỏi khảo sát, ý nghĩa, đơn vị, loại biến, có biết lúc dự đoán không
COLUMN_SPECS = {'ID': {'q': '—',
        'meaning': 'Mã phiếu trả lời',
        'unit': 'Không có',
        'var_type': 'Định danh (loại khỏi mô hình)',
        'known_at_pred': 'Có, nhưng chỉ là mã phiếu'},
 'Attrition': {'q': 'Q1',
               'meaning': 'Đã từng rời một tổ chức trước công việc hiện tại chưa (NHÃN)',
# ... (169 dòng nữa: chép từ ô code thứ 4 của MSSV_DoAn.ipynb (ô chứa dòng `# Bảng mô tả 35 cột: câu hỏi khảo sát, ý`) hoặc từ notebook đi kèm)
```

> **Cần để ý:** Đoạn rất dài (177 dòng) toàn là dữ liệu mô tả, không có logic. Khi theo dõi, chép nguyên từ notebook rồi chạy.

### Bước 10. Hiển thị bảng mô tả cột

Biến từ điển `COLUMN_SPECS` thành một bảng pandas để xem và nộp. Hàm `levels_text` viết gọn các giá trị của từng cột để bảng có thêm cột 'Các giá trị'.

```python
def levels_text(c):
    """Các giá trị của một cột, viết gọn để đọc trong bảng (dấu < là thứ tự từ thấp đến cao)."""
    if c in ORDINAL_CATEGORIES:
        v = ORDINAL_CATEGORIES[c]
        return ' < '.join(v) if len(v) <= 4 else f'{v[0]} < ... < {v[-1]} ({len(v)} mức)'
    if c in [ID_COL] + NUMERIC_COLS:
        return f'{df[c].min()} đến {df[c].max()}'
    v = df[c].map(lambda s: ' '.join(s.split())).value_counts().index      # gộp các cách viết chỉ khác khoảng trắng
    return ' / '.join(sorted(v)) if len(v) <= 4 else f'{len(v)} mức, ví dụ: ' + ', '.join(v[:3])

inventory = pd.DataFrame([{'Cột': c, 'Câu hỏi': s['q'], 'Ý nghĩa': s['meaning'], 'Đơn vị': s['unit'], 'Loại biến': s['var_type'],
                           'Các giá trị': levels_text(c), 'Biết lúc dự đoán?': s['known_at_pred']} for c, s in COLUMN_SPECS.items()])
with pd.option_context('display.max_colwidth', None):
    display(inventory)
```

> **Cần để ý:** Cột 'Biết lúc dự đoán?' trả lời câu hỏi của đề: cột nào có sau khi biết kết quả (phải loại).

### Bước 11. Hàm bỏ khoảng trắng thừa

Thay dấu cách không ngắt (`\xa0`), cắt đầu/cuối, gộp cách lặp. Dùng chung cho cả làm sạch và tách tập.

```python
def normalize_text(v):
    """Bỏ khoảng trắng thừa: dấu cách không ngắt (\xa0), cách ở đầu/cuối, cách lặp ở giữa."""
    if not isinstance(v, str):
        return v
    return " ".join(v.replace("\xa0", " ").split())
```

> **Cần để ý:** Hàm thuần túy, không học gì từ dữ liệu nên áp dụng cho test cũng không rò rỉ.

### Bước 12. Tách tập kiểm tra trước tiên (80/20, phân tầng)

`train_test_split(..., stratify=nhãn, random_state=42)` chỉ để lấy danh sách ID của tập test. Sau đó chia theo ID (không dùng dòng đã xáo) để giữ nguyên thứ tự dòng gốc. In kích thước và tỷ lệ nhãn của hai tập.

```python
label_all = df[TARGET].map(normalize_text).map(TARGET_MAPPING)
_, test_part = train_test_split(df, test_size=0.2, stratify=label_all, random_state=RANDOM_STATE)
test_ids = set(test_part[ID_COL])
if os.path.exists(TEST_IDS_PATH):                      # đối chiếu với danh sách ID test đã lưu từ lần đầu
    assert sorted(test_ids) == pd.read_csv(TEST_IDS_PATH)[ID_COL].tolist(), "tập test khác lần đã lưu"
is_test = df[ID_COL].isin(test_ids)
train_raw = df[~is_test].reset_index(drop=True)        # giữ thứ tự dòng gốc
test_raw = df[is_test].reset_index(drop=True)
assert not set(train_raw[ID_COL]) & set(test_raw[ID_COL])
print(f"train: {len(train_raw)} dòng, test: {len(test_raw)} dòng")
pd.DataFrame({"train": train_raw[TARGET].map(normalize_text).value_counts(normalize=True),
              "test": test_raw[TARGET].map(normalize_text).value_counts(normalize=True)}).round(4)
```

> **Cần để ý:** Kết quả: train 952, test 239; tỷ lệ Yes hai tập gần bằng nhau (phân tầng). Từ đây không được nhìn nhãn của test cho tới Phần 3.7.

## Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train)

### Bước 13. Khai báo cột tự gõ và lỗi gõ cần sửa

`Sector`, `Department`, `JobTitle` do người trả lời tự gõ nên có lệch hoa/thường. `TYPO_FIXES` sửa lỗi gõ rõ ràng ('manger assistant').

```python
FREE_TEXT_COLS = ["Sector", "Department", "JobTitle"]      # người trả lời tự gõ
TYPO_FIXES = {"manger assistant": "manager assistant"}      # lỗi gõ rõ ràng (bảng mã của tác giả ghi "Manager Assistant")
```

> **Cần để ý:** Chỉ sửa khi chắc chắn là lỗi gõ (bảng mã tác giả ghi 'Manager Assistant').

### Bước 14. Hàm nhận biết cột chữ

Cột chữ có thể mang dtype `object` hoặc `str` tùy phiên bản pandas, nên kiểm tra cả hai.

```python
def is_text(s):
    return str(s.dtype) in ("object", "str")
```

> **Cần để ý:** Chi tiết nhỏ do pandas 3.x.

### Bước 15. Hàm làm sạch `clean`

Bỏ khoảng trắng thừa ở mọi cột chữ, đưa 3 cột tự gõ về chữ thường, sửa lỗi gõ. Không xóa dòng, không điền ô.

```python
def clean(d):
    """Bỏ khoảng trắng thừa ở mọi cột chữ, thống nhất hoa/thường ở 3 cột tự gõ, sửa lỗi gõ. Không xóa dòng, không điền ô."""
    out = d.copy()
    for col in out.columns:
        if is_text(out[col]):
            out[col] = out[col].map(normalize_text)
    for col in FREE_TEXT_COLS:
        out[col] = out[col].str.casefold().replace(TYPO_FIXES)
    return out
```

> **Cần để ý:** Hàm trả bản sao, không sửa dữ liệu gốc: dễ so sánh trước và sau.

### Bước 16. Làm sạch train và test, lập bảng trước–sau

Áp `clean` cho cả hai tập, in kiểu dữ liệu của các cột, rồi đếm số dòng, số ô thiếu, số ô còn khoảng trắng thừa, số dòng trùng, tổng số mức của cột chữ, trước và sau.

```python
train, test = clean(train_raw), clean(test_raw)

text_cols = [c for c in train_raw.columns if is_text(train_raw[c])]
print("Kiểu dữ liệu:", len(text_cols), "cột chữ | cột số:", [c for c in train_raw.columns if c not in text_cols])
n_missing = lambda d: int(d.isna().sum().sum() + sum((d[c].map(normalize_text) == "").sum() for c in text_cols))
dirty = lambda d: int(sum((d[c] != d[c].map(normalize_text)).sum() for c in text_cols))
summary = pd.DataFrame([
    ("Số dòng", len(train_raw), len(train)),
    ("Ô thiếu (trống hoặc chỉ có dấu cách)", n_missing(train_raw), n_missing(train)),
    ("Ô có khoảng trắng thừa", dirty(train_raw), dirty(train)),
    ("Dòng trùng (bỏ ID)", int(train_raw.drop(columns=ID_COL).duplicated().sum()), int(train.drop(columns=ID_COL).duplicated().sum())),
    ("Tổng số mức của các cột chữ", sum(train_raw[c].nunique() for c in text_cols), sum(train[c].nunique() for c in text_cols)),
], columns=["Chỉ tiêu", "Trước", "Sau"])
assert len(train_raw) == len(train) and dirty(train) == 0 and dirty(train_raw) > 0
assert (train_raw[ID_COL] == train[ID_COL]).all() and (train_raw[TARGET].map(normalize_text) == train[TARGET]).all()
for col in FREE_TEXT_COLS:
    assert train[col].nunique() == train[col].str.casefold().nunique()
```

> **Cần để ý:** Kiểm chứng trước–sau là yêu cầu của đề. Mong đợi: ô thừa khoảng trắng 19.938 xuống 0; tổng số mức 213 xuống 188.

### Bước 17. Cột nào đổi số mức sau khi làm sạch

Liệt kê riêng các cột có số mức khác nhau trước và sau (ví dụ `JobTitle` 74 xuống 60).

```python
levels = pd.DataFrame({"mức trước": [train_raw[c].nunique() for c in text_cols], "mức sau": [train[c].nunique() for c in text_cols]},
                      index=text_cols).query("`mức trước` != `mức sau`")
display(summary); display(levels)
```

> **Cần để ý:** Cho thấy việc gộp hoa/thường có tác dụng thật.

### Bước 18. Kiểm tra logic giữa các câu trả lời

Ví dụ: kinh nghiệm ở tổ chức gần nhất không thể lớn hơn tổng kinh nghiệm; bắt đầu đi làm trước 16 tuổi; trả lời không làm thêm giờ nhưng vẫn có mục trả tiền làm thêm giờ.

```python
# Kiểm tra logic giữa các câu trả lời (chỉ báo cáo, không xóa dòng)
exp_idx = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_Experience"])}
last_idx = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_experience_lastorganization"])}
lo = {"Less than 5 years": 0, "From 5 to 10 years": 5, "From 11 to 15 years": 11, "From 16 to 20 years": 16,
      "From 21 to 25 years": 21, "From 26 to 30 years": 26, "From 31 to 35 years": 31}
hi = {"21 to 30": 30, "31 to 40": 40, "41 to 50": 50, "51 to 60": 60}
checks = pd.DataFrame([
    ("Kinh nghiệm ở tổ chức gần nhất > tổng kinh nghiệm", int((train["Years_experience_lastorganization"].map(last_idx) > train["Years_Experience"].map(exp_idx)).sum())),
    ("Bắt đầu đi làm trước 16 tuổi (suy từ khoảng tuổi và khoảng kinh nghiệm)", int((train["Years_Experience"].map(lo) > train["Age"].map(hi) - 16).sum())),
    ("OverTime = No nhưng Payment_Overtime là Yes/No", int(((train["OverTime"] == "No") & train["Payment_Overtime"].isin(["Yes", "No"])).sum())),
    ("OverTime = Yes nhưng Payment_Overtime = 'không làm thêm giờ'", int(((train["OverTime"] == "Yes") & (train["Payment_Overtime"] == "I don't have overtime")).sum())),
], columns=["Kiểm tra logic", "Số phiếu"])
checks["Tỷ lệ"] = (checks["Số phiếu"] / len(train)).round(4)
assert checks.loc[0, "Số phiếu"] == 0
```

> **Cần để ý:** Chỉ báo cáo, không xóa: khoảng tuổi và khoảng kinh nghiệm là khoảng thô nên có thể chỉ là sai số làm tròn. Mong đợi: 0 phiếu kinh nghiệm vô lý, 6 phiếu bắt đầu làm trước 16 tuổi, 112 phiếu 'OverTime = No' mà vẫn có mục trả tiền làm thêm giờ, 16 phiếu ngược lại.

### Bước 19. Bảng kết quả kiểm tra logic, ngoại lệ của `Allowances`

Hiển thị bảng vừa lập; tìm ngoại lệ của cột số duy nhất bằng quy tắc IQR (1,5 lần khoảng tứ phân vị).

```python
display(checks)
s = train["Allowances"]; q1, q3 = s.quantile([.25, .75]); iqr = q3 - q1
print("Allowances:", s.describe().round(3).to_dict(), "| ngoại lệ theo IQR:", int(((s < q1 - 1.5*iqr) | (s > q3 + 1.5*iqr)).sum()))
```

> **Cần để ý:** Kết quả: 0 ngoại lệ, vì `Allowances` chỉ nhận giá trị 0 đến 4.

### Bước 20. Bảng rút gọn và gộp mức thưa (`SHORT`)

`SHORT` rút gọn nhãn dài và gộp các mức rất thưa của 4 cột thứ bậc (lương từ 16k trở lên gộp thành '16k+', kinh nghiệm từ 11 năm gộp thành '11+', tuổi 41 trở lên gộp thành '41+', ...).

```python
SHORT = {'Less than 5000 SAR': '<5k',
 'From 5000 to 10000 S.R': '5–10k',
 'From 11000 to 15000 S.R': '11–15k',
 'From 16000 to 20000 S.R': '16k+',
 'From 21000 to 25000 S.R': '16k+',
 'From 26000 to 30000 S.R': '16k+',
 'S.R 31000 - and more': '16k+',
 'Less than 5 years': '<5 năm',
 'From 5 to 10 years': '5–10',
 'From 11 to 15 years': '11+',
 'From 16 to 20 years': '11+',
 'From 21 to 25 years': '11+',
 'From 26 to 30 years': '11+',
 'From 31 to 35 years': '11+',
 '21 to 30': '21–30',
 '31 to 40': '31–40',
 '41 to 50': '41+',
 '51 to 60': '41+',
 'I did not receive any training': '0',
 'From 1 to 3 training programs': '1–3',
 'From 4 to 6 training programs': '4–6',
 'From 7 training programs to more': '7+'}      # gộp nhãn mức rất thưa chỉ để hiển thị và kiểm định
```

> **Cần để ý:** Chỉ dùng để hiển thị và để bảng chéo của kiểm định chi bình phương đủ dày. Không đưa vào mô hình: mô hình vẫn dùng đủ các mức gốc.

### Bước 21. Danh sách cột thưa và khoảng tin cậy Wilson

`SPARSE_ORDINAL_COLS` là 4 cột thứ bậc cần gộp mức khi kiểm định (dùng `SHORT` ở trên). Hàm `wilson_ci` tính khoảng tin cậy Wilson cho tỷ lệ. Với nhóm nhỏ (n từ vài chục), khoảng tin cậy thông thường (Wald) sai nhiều; Wilson ổn định hơn khi n nhỏ hoặc tỷ lệ sát 0 hay 1.

```python
SPARSE_ORDINAL_COLS = ["MonthlySalary", "Years_experience_lastorganization", "Years_Experience", "Age"]

def wilson_ci(k, n, z=1.96):
    """Khoảng tin cậy Wilson 95% cho tỷ lệ (ổn định khi n nhỏ)."""
    k, n = np.asarray(k, float), np.asarray(n, float); p = k / n
    d = 1 + z**2 / n; c = (p + z**2 / (2*n)) / d
    h = z * np.sqrt(p*(1-p)/n + z**2/(4*n**2)) / d
    return c - h, c + h
```

> **Cần để ý:** Hỏi: 'sao dùng Wilson?' Trả lời: nhiều nhóm có n nhỏ.

### Bước 22. Hàm sắp xếp các mức của một cột

Trả về các mức theo đúng thứ tự thứ bậc (nếu có) để trục biểu đồ đi từ thấp lên cao.

```python
def level_order(col, d):
    if col in ORDINAL_CATEGORIES:
        present = set(d[col]); return [v for v in ORDINAL_CATEGORIES[col] if v in present]
    if col in BINARY_COLS or col in LEAKAGE_COLS or col == "Allowances":
        return sorted(d[col].unique())
    return list(d[col].value_counts().index)
```

> **Cần để ý:** Tránh biểu đồ có thứ tự theo bảng chữ cái, khó đọc.

### Bước 23. Hàm bảng tỷ lệ Yes theo từng mức

Với một cột, tính số người, số Yes, tỷ lệ Yes và khoảng Wilson của từng mức. Là nền cho các biểu đồ.

```python
y_train_yes = (train[TARGET] == "Yes").astype(int)

def rate_table(col, group=None):
    key = train[col].map(group) if group else train[col]
    order = list(dict.fromkeys(group.values())) if group else level_order(col, train)
    g = pd.DataFrame({"level": key, "y": y_train_yes}).groupby("level")["y"].agg(["size", "sum"]).reindex(order).dropna()
    g.columns = ["n", "n_yes"]; g["rate"] = g["n_yes"] / g["n"]
    g["ci_lo"], g["ci_hi"] = wilson_ci(g["n_yes"], g["n"])
    return g
```

> **Cần để ý:** Bảng số liệu gốc nằm sau mỗi biểu đồ.

### Bước 24. Phân phối nhãn trên train

Tỷ lệ Yes chung và 'mốc ngây thơ' (luôn đoán No), rồi bảng tóm tắt 32 đặc trưng: loại biến, số mức, mức nhiều người chọn nhất.

```python
overall = y_train_yes.mean()
print(f"Tỷ lệ Yes trên train: {overall:.1%} ({y_train_yes.sum()}/{len(train)}); mốc ngây thơ 'luôn đoán No': {1-overall:.1%}")
shares = {c: train[c].value_counts(normalize=True) for c in COLUMN_SPECS if c in FEATURE_COLS}
pd.DataFrame([{"Đặc trưng": c, "Ý nghĩa": COLUMN_SPECS[c]["meaning"], "Loại biến": COLUMN_SPECS[c]["var_type"], "Số mức": len(v),
               "Mức nhiều người chọn nhất": v.index[0], "Tỷ lệ": f"{v.iloc[0]:.0%}"} for c, v in shares.items()])
```

> **Cần để ý:** Mong đợi: Yes 43,3% (412/952), mốc ngây thơ 56,7%. Nhãn khá cân bằng. Mọi mô hình phải thắng mốc này.

### Bước 25. Hàm vẽ một ô biểu đồ cột có khoảng tin cậy

Mỗi cột là tỷ lệ Yes của một mức, thanh sai số là khoảng Wilson, đường ngang là tỷ lệ chung, nhãn trên cột ghi % và n.

```python
def rate_panel(ax, col, title, group=None, rotate=0):
    t = rate_table(col, group)
    x = np.arange(len(t))
    ax.bar(x, t["rate"], color=NAVY, zorder=2)
    ax.errorbar(x, t["rate"], yerr=[t["rate"] - t["ci_lo"], t["ci_hi"] - t["rate"]], fmt="none", ecolor="black", capsize=3, zorder=3)
    for xi, (r, hi_, n) in enumerate(zip(t["rate"], t["ci_hi"], t["n"])):
        ax.text(xi, hi_ + 0.02, f"{r:.0%}\nn={int(n)}", ha="center", va="bottom", fontsize=8, zorder=4, bbox={"fc": "white", "ec": "none", "pad": .5})
    ax.axhline(overall, color=ORANGE, ls="--", lw=1)
    ax.set_xticks(x, [str(i).replace("From ", "").replace(" training programs", "") for i in t.index], rotation=rotate, fontsize=8.5)
    ax.set_ylim(0, 1.05); ax.set_title(title, loc="left", fontsize=10, fontweight="bold"); ax.grid(axis="y", alpha=.2, zorder=0)
    return t
```

> **Cần để ý:** Một hàm dùng lại cho cả 4 ô ở bước sau.

### Bước 26. Biểu đồ 1: tỷ lệ Yes theo cơ hội việc làm, ổn định, thăng chức, đào tạo

4 ô cạnh nhau chọn theo câu hỏi 'nhãn liên quan thế nào với các đặc trưng?'. Có cơ hội việc làm nơi khác: 62% Yes so với 26%.

```python
fig, axes = plt.subplots(1, 4, figsize=(16, 3.9))
t_job = rate_panel(axes[0], "Job_Opportunities", "Có cơ hội việc làm\nở nơi khác (Q34)")
t_stab = rate_panel(axes[1], "Job_Stability", "Thấy công việc\nổn định (Q30)")
t_prom = rate_panel(axes[2], "Get_ Deserved_Promotion", "Được thăng chức\nxứng đáng (Q18)")
t_trn = rate_panel(axes[3], "Training_programs_ During_last_three_years", "Số chương trình đào tạo\ntrong 3 năm (Q19)",
                   group={k: SHORT[k] for k in ORDINAL_CATEGORIES["Training_programs_ During_last_three_years"]})
axes[0].set_ylabel("Tỷ lệ từng nghỉ việc (Yes)")
fig.suptitle(f"Người nói có cơ hội việc làm nơi khác từng nghỉ nhiều hơn rõ rệt ({t_job.loc['Yes','rate']:.0%} so với {t_job.loc['No','rate']:.0%})",
             x=0.01, ha="left", fontsize=12, fontweight="bold")
fig.text(0.01, 0.005, "Thanh sai số = khoảng tin cậy Wilson 95%; đường cam = tỷ lệ chung của tập train.", fontsize=8, color=GREY)
fig.tight_layout(rect=(0, 0.03, 1, 0.92)); plt.show()
```

> **Cần để ý:** Chỉ nói 'đi cùng', không nói 'gây ra'. Đây là quan sát, không phải thí nghiệm.

### Bước 27. Hàm bảng liên hệ đặc trưng–nhãn

Với mỗi đặc trưng: kiểm định chi bình phương, độ mạnh Cramér V, rồi hiệu chỉnh Benjamini–Hochberg vì làm 32 phép kiểm định. Trước khi kiểm định, các mức hiếm (dưới 20 phiếu) của 3 cột tự gõ được gộp thành 'other' và 4 cột thưa được gộp theo `SHORT`, để bảng chéo không quá thưa.

```python
def association_table(d):
    """Chi bình phương, Cramér's V và p hiệu chỉnh Benjamini–Hochberg cho từng đặc trưng với nhãn (chỉ train)."""
    y = (d[TARGET] == "Yes").astype(int); rows = []
    for col in FEATURE_COLS:
        x = d[col]
        if col in FREE_TEXT_COLS:                                  # gộp mức hiếm (< 20) để bảng chéo đủ dày
            x = x.where(x.map(x.value_counts()) >= 20, "other")
        elif col in SPARSE_ORDINAL_COLS:
            x = x.map(SHORT)
        ct = pd.crosstab(x, y); chi2, p, _, exp = stats.chi2_contingency(ct)
        rows.append({"Đặc trưng": col, "Số mức": ct.shape[0], "Cramér V": float(np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))),
                     "p": p, "Tỷ lệ ô kỳ vọng < 5": float((exp < 5).mean())})
    out = pd.DataFrame(rows)
    out["p hiệu chỉnh BH"] = stats.false_discovery_control(out["p"].to_numpy(), method="bh")
    out["Có ý nghĩa (BH < 0,05)"] = out["p hiệu chỉnh BH"] < 0.05
    return out.sort_values("Cramér V", ascending=False).reset_index(drop=True)
```

> **Cần để ý:** Hỏi: 'sao phải hiệu chỉnh?' Trả lời: kiểm định nhiều lần thì có kết quả 'có ý nghĩa' do may rủi; BH kiểm soát tỷ lệ phát hiện sai.

### Bước 28. Biểu đồ 2: độ mạnh liên hệ của các đặc trưng (Cramér V)

Xếp hạng đặc trưng theo Cramér V (0 là không liên hệ, 1 là hoàn toàn). Thanh xanh là có ý nghĩa sau hiệu chỉnh.

```python
assoc = association_table(train)
top = assoc.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(8.6, 5))
ax.barh(top["Đặc trưng"], top["Cramér V"], color=[NAVY if s else GREY for s in top["Có ý nghĩa (BH < 0,05)"]], zorder=2)
ax.set_xlabel("Cramér V (0 = không liên hệ, 1 = liên hệ hoàn toàn)"); ax.grid(axis="x", alpha=.2, zorder=0)
n_sig = int(assoc["Có ý nghĩa (BH < 0,05)"].sum())
ax.set_title(f"{n_sig}/{len(assoc)} đặc trưng có liên hệ ý nghĩa với nhãn; mạnh nhất là {assoc.loc[0,'Đặc trưng']} (V = {assoc.loc[0,'Cramér V']:.2f})",
             loc="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(); plt.show()
display(assoc.assign(**{"p": assoc["p"].map("{:.1e}".format), "p hiệu chỉnh BH": assoc["p hiệu chỉnh BH"].map("{:.1e}".format)}).round(4).head(12)); print("Không có ý nghĩa:", assoc.loc[~assoc["Có ý nghĩa (BH < 0,05)"], "Đặc trưng"].tolist())
```

> **Cần để ý:** Mong đợi: 24/32 có ý nghĩa; mạnh nhất `Job_Opportunities` (V = 0,36).

### Bước 29. Biểu đồ 3: tỷ lệ Yes theo mức hài lòng và cơ hội việc làm

Bản đồ nhiệt hai chiều: ở mọi mức hài lòng, có cơ hội nơi khác thì tỷ lệ Yes cao hơn (73/63/44% so với 45/22/12%). Số n ghi trong từng ô.

```python
sat = train.assign(y=y_train_yes).pivot_table(index="Job_Satisfaction", columns="Job_Opportunities", values="y", aggfunc="mean").reindex(ORDINAL_CATEGORIES["Job_Satisfaction"])
cnt = pd.crosstab(train["Job_Satisfaction"], train["Job_Opportunities"]).reindex(ORDINAL_CATEGORIES["Job_Satisfaction"])
fig, ax = plt.subplots(figsize=(6.6, 3.9))
im = ax.imshow(sat.values, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(2), ["Không có\ncơ hội khác", "Có\ncơ hội khác"]); ax.set_yticks(range(3), sat.index)
for i in range(3):
    for j in range(2):
        ax.text(j, i, f"{sat.values[i, j]:.0%}\nn={int(cnt.values[i, j])}", ha="center", va="center", color="white" if sat.values[i, j] > .5 else "black", fontsize=10)
ax.set_title("Tỷ lệ từng nghỉ việc theo mức hài lòng và cơ hội việc làm", loc="left", fontsize=10, fontweight="bold")
fig.colorbar(im, ax=ax, label="Tỷ lệ Yes"); fig.tight_layout(); plt.show()
```

> **Cần để ý:** Mỗi ô có n từ 80 đến 270: đọc xu hướng chung, không diễn giải chênh nhỏ giữa các ô.

## Phần 3. Mô hình học máy

### Bước 30. Rà soát rò rỉ: hiệu hai cột kinh nghiệm (Q6 trừ Q7)

Q6 là tổng kinh nghiệm, Q7 là kinh nghiệm ở tổ chức gần nhất. Nếu Q6 lớn hơn Q7 theo bậc thì người đó chắc chắn đã làm ở hơn một tổ chức, tức là đã từng nghỉ: lộ nhãn.

```python
e = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_Experience"])}
l = {v: i for i, v in enumerate(ORDINAL_CATEGORIES["Years_experience_lastorganization"])}
gap = train["Years_Experience"].map(e) - train["Years_experience_lastorganization"].map(l)
gap_tab = pd.DataFrame({"Hiệu số bậc (Q6 − Q7)": np.where(gap > 0, ">= 1", "0"), "y": y_train_yes}).groupby("Hiệu số bậc (Q6 − Q7)")["y"].agg(["size", "sum", "mean"])
gap_tab.columns = ["Số dòng", "Số người Yes", "Tỷ lệ Yes"]
display(gap_tab)
assert gap_tab.loc[">= 1", "Tỷ lệ Yes"] == 1.0
print(f"{int(gap_tab.loc['>= 1','Số người Yes'])}/{int(y_train_yes.sum())} người Yes ({gap_tab.loc['>= 1','Số người Yes']/y_train_yes.sum():.1%}) bị lộ nhãn chỉ nhờ hiệu hai cột này.")
```

> **Cần để ý:** Kết quả quan trọng nhất của đồ án: 196/196 dòng có hiệu >= 1 đều là Yes (trên train). Vì vậy bỏ Q7 khỏi mô hình chính.

### Bước 31. Khai báo bộ đặc trưng chính và thiết lập kiểm tra chéo

`FEATS` là 31 đặc trưng (bỏ Q7); có thêm bộ 'có Q7' chỉ để chứng minh Q7 làm điểm tăng giả tạo. Kiểm tra chéo lặp 5 fold × 3 lần.

```python
LEAKY_COL = "Years_experience_lastorganization"
FEATURE_SETS = {"chính (bỏ Q7)": [c for c in FEATURE_COLS if c != LEAKY_COL], "có Q7 (rò rỉ)": list(FEATURE_COLS)}
PRIMARY = "chính (bỏ Q7)"; FEATS = FEATURE_SETS[PRIMARY]
CV_SPLITS, CV_REPEATS = 5, 3
```

> **Cần để ý:** Lặp 3 lần vì 952 dòng là ít, một lần chia 5 fold cho kết quả dao động.

### Bước 32. Nhánh mã hóa thứ bậc/nhị phân

Mã hóa theo thứ tự đã khai báo (mức lạ thành NaN), điền giá trị hay gặp nhất, rồi chuẩn hóa.

```python
def _encoded_branch(categories):
    return Pipeline([("enc", OrdinalEncoder(categories=categories, handle_unknown="use_encoded_value", unknown_value=np.nan)),
                     ("imp", SimpleImputer(strategy="most_frequent")), ("sc", StandardScaler())])
```

> **Cần để ý:** Mọi bước này nằm trong pipeline nên được fit lại trong từng fold: không rò rỉ.

### Bước 33. Hàm dựng bộ tiền xử lý `ColumnTransformer`

Ghép 4 nhánh: số (điền trung vị, chuẩn hóa), thứ bậc, nhị phân, danh nghĩa (one-hot, gộp mức ít hơn 10 lần vào nhóm 'hiếm'). Có `assert` mọi đặc trưng đều thuộc đúng một nhóm.

```python
def make_preprocessor(features):
    num = [c for c in NUMERIC_COLS if c in features]; ordinal = [c for c in ORDINAL_CATEGORIES if c in features]
    binary = [c for c in BINARY_COLS if c in features]; nominal = [c for c in NOMINAL_COLS if c in features]
    assert set(num + ordinal + binary + nominal) == set(features), "có đặc trưng chưa xếp nhóm"
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("ord", _encoded_branch([ORDINAL_CATEGORIES[c] for c in ordinal]), ordinal),
        ("bin", _encoded_branch([BINARY_LEVELS[c] for c in binary]), binary),
        ("nom", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10, sparse_output=False))]), nominal),
    ], remainder="drop")
```

> **Cần để ý:** Sau tiền xử lý còn 88 cột. Hỏi: 'sao dùng Pipeline?' Để mỗi fold tự fit lại bước tiền xử lý, tránh thông tin từ fold kiểm tra lọt vào.

### Bước 34. Hàm tạo các mô hình

Hai mô hình ngây thơ (luôn đoán No; đoán ngẫu nhiên theo tỷ lệ) và ba mô hình thật: hồi quy logistic, rừng ngẫu nhiên (300 cây), boosting (HGB).

```python
def make_models():
    return {"Ngây thơ (luôn đoán No)": DummyClassifier(strategy="most_frequent"),
            "Ngây thơ (đoán ngẫu nhiên theo tỷ lệ)": DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
            "Hồi quy logistic": LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
            "Rừng ngẫu nhiên": RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE),
            "Boosting (HGB)": HistGradientBoostingClassifier(random_state=RANDOM_STATE)}
```

> **Cần để ý:** Đề yêu cầu mô hình ngây thơ + ít nhất 2 mô hình khác nhau.

### Bước 35. Hàm ghép tiền xử lý với mô hình

Một `Pipeline` gồm bước `prep` rồi bước `clf`.

```python
def make_pipeline(model, features):
    return Pipeline([("prep", make_preprocessor(features)), ("clf", model)])
```

> **Cần để ý:** Đây là đối tượng duy nhất được đưa vào `cross_validate`.

### Bước 36. Các độ đo và tách X, y của train

Độ đo chính F1 của lớp Yes, kèm recall, precision, ROC-AUC, accuracy. Lấy `X_train`, `y_train`. In thêm F1 của mốc luôn đoán Yes.

```python
SCORING = {"f1": make_scorer(f1_score, zero_division=0), "recall": make_scorer(recall_score, zero_division=0),
           "precision": make_scorer(precision_score, zero_division=0), "roc_auc": "roc_auc", "accuracy": "accuracy"}
METRICS = list(SCORING)
COMPLEXITY = {"Hồi quy logistic": 0, "Boosting (HGB)": 1, "Rừng ngẫu nhiên": 2}

X_train, y_train = train[FEATURE_COLS].copy(), train[TARGET].map(TARGET_MAPPING).astype(int)
print("X_train:", X_train.shape, "| số cột sau tiền xử lý (bộ chính):", make_preprocessor(FEATS).fit(X_train[FEATS], y_train).transform(X_train[FEATS]).shape[1])
print("Mốc F1 nếu luôn đoán Yes (trên train):", round(f1_score(y_train, np.ones(len(y_train), int)), 3))
```

> **Cần để ý:** Vì sao F1: accuracy dễ gây hiểu lầm (luôn đoán No đã được 56,7%); bỏ sót người Yes thường tốn kém hơn nhưng chỉ nhìn recall thì 'đoán Yes cho tất cả' được 100%. Luôn đoán Yes đã được F1 0,604 trên train, nên F1 của mô hình phải so với mốc này chứ không phải với 0.

### Bước 37. Hàm tóm tắt kết quả kiểm tra chéo

Với mỗi độ đo lấy trung bình và độ lệch chuẩn qua các lần chia.

```python
def summarize(res, label):
    row = dict(label)
    for m in METRICS:
        row[m] = float(np.mean(res[f"test_{m}"])); row[m + "_std"] = float(np.std(res[f"test_{m}"], ddof=1))
    row["thời gian fit (s)"] = float(np.mean(res["fit_time"]))
    return row
```

> **Cần để ý:** Độ lệch chuẩn là 'độ chắc chắn' của đề (Phần 4).

### Bước 38. So sánh mô hình bằng kiểm tra chéo trên train

Chạy `cross_validate` cho mọi mô hình trên cả hai bộ đặc trưng, ghép thành bảng `cv_table`.

```python
cv_main = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=RANDOM_STATE)
rows = []
for fs_name, feats in FEATURE_SETS.items():
    for name, model in make_models().items():
        res = cross_validate(make_pipeline(model, feats), X_train[feats], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
        rows.append(summarize(res, {"bộ đặc trưng": fs_name, "mô hình": name, "số đặc trưng": len(feats)}))
cv_table = pd.DataFrame(rows)
show = cv_table.assign(**{m: cv_table.apply(lambda r, m=m: f"{r[m]:.3f} ± {r[m+'_std']:.3f}", axis=1) for m in METRICS})
show[["bộ đặc trưng", "mô hình", *METRICS, "thời gian fit (s)"]].round(2)
```

> **Cần để ý:** Mong đợi (bộ chính): F1 logistic 0,703, rừng 0,737, boosting 0,731, ngây thơ 0.

### Bước 39 và 40. Biểu đồ so sánh mô hình; Biểu đồ: Q7 làm điểm tăng giả tạo

Hai ô: F1 và ROC-AUC của từng mô hình, kèm thanh sai số.

So bộ có Q7 với bộ chính. `assert` Q7 làm F1 tăng ở mọi mô hình, rồi ghi con số vào tiêu đề.

```python
SHORT_NAMES = {"Ngây thơ (luôn đoán No)": "Ngây thơ:\nluôn đoán No", "Ngây thơ (đoán ngẫu nhiên theo tỷ lệ)": "Ngây thơ:\nđoán ngẫu nhiên",
               "Hồi quy logistic": "Hồi quy\nlogistic", "Rừng ngẫu nhiên": "Rừng\nngẫu nhiên", "Boosting (HGB)": "Boosting\n(HGB)"}
models_order = list(make_models())
fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.4))
for ax, metric, title in zip(axes, ["f1", "roc_auc"], ["F1 (lớp Yes)", "ROC-AUC"]):
    for k, (fs, col) in enumerate({PRIMARY: NAVY, "có Q7 (rò rỉ)": ORANGE}.items()):
        sub = cv_table[cv_table["bộ đặc trưng"] == fs].set_index("mô hình").loc[models_order]
        x = np.arange(len(models_order)) + (k - .5) * .38
        ax.bar(x, sub[metric], .38, yerr=sub[metric + "_std"], color=col, capsize=3, label=fs, zorder=2)
        for xi, v, sd in zip(x, sub[metric], sub[metric + "_std"]):
            ax.text(xi, v + sd + .012, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xticks(np.arange(len(models_order)), [SHORT_NAMES[m] for m in models_order], fontsize=8.5)
    ax.set_ylim(0, 1.05); ax.set_title(title, loc="left", fontweight="bold"); ax.grid(axis="y", alpha=.25, zorder=0)
axes[0].legend(fontsize=8.5, loc="upper left")
real = list(COMPLEXITY)
f1_of = lambda fs: cv_table[(cv_table["bộ đặc trưng"] == fs) & cv_table["mô hình"].isin(real)].set_index("mô hình")["f1"].loc[real]
gain = f1_of("có Q7 (rò rỉ)") - f1_of(PRIMARY)
assert (gain > 0).all()
fig.suptitle(f"Cột Q7 (rò rỉ) làm F1 tăng thêm {gain.min():.2f}–{gain.max():.2f}; bỏ nó đi, mọi mô hình vẫn hơn hẳn đoán ngẫu nhiên",
             x=.01, ha="left", fontsize=11.5, fontweight="bold")
fig.text(.01, .005, f"CV {CV_SPLITS} fold × {CV_REPEATS} lần trên train (n={len(train)}); thanh sai số = độ lệch chuẩn giữa 15 lần.", fontsize=8, color=GREY)
fig.tight_layout(rect=(0, .03, 1, .93)); plt.show()
```

> **Cần để ý:** Rừng ngẫu nhiên và boosting sát nhau; logistic thấp hơn. Chứng minh bằng số rằng bỏ Q7 là đúng.

### Bước 41. Kiểm tra xáo trộn nhãn

Xáo ngẫu nhiên nhãn rồi chạy lại cùng quy trình. Nếu pipeline sạch thì điểm phải về mức đoán mò.

```python
y_shuffled = pd.Series(np.random.default_rng(RANDOM_STATE).permutation(y_train.to_numpy()), index=y_train.index)
rows = []
for label, target in (("nhãn thật", y_train), ("nhãn bị xáo trộn", y_shuffled)):
    res = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"], FEATS), X_train[FEATS], target, cv=cv_main, scoring=SCORING, n_jobs=-1)
    rows.append(summarize(res, {"kiểm tra": f"Rừng ngẫu nhiên với {label}"}))
sanity = pd.DataFrame(rows)
assert abs(sanity.loc[1, "roc_auc"] - 0.5) < 0.05, "nghi ngờ rò rỉ trong pipeline"
sanity[["kiểm tra", "f1", "roc_auc", "accuracy"]].round(3)
```

> **Cần để ý:** Mong đợi AUC khoảng 0,51 và F1 khoảng 0,33; `assert` AUC gần 0,5. Nếu cao thì nghi có rò rỉ ngầm.

### Bước 42. Không gian tìm siêu tham số

Với mỗi mô hình, khai báo các siêu tham số cần thử và miền giá trị (phân phối `loguniform`, `randint`, danh sách).

```python
SEARCH_SPACES = {
    "Hồi quy logistic": {"clf__C": loguniform(1e-3, 1e2)},
    "Rừng ngẫu nhiên": {"clf__max_depth": [3, 5, 8, None], "clf__min_samples_leaf": randint(1, 15), "clf__max_features": ["sqrt", 0.3, 0.5]},
    "Boosting (HGB)": {"clf__learning_rate": loguniform(0.01, 0.3), "clf__max_iter": randint(50, 300), "clf__max_leaf_nodes": randint(4, 32),
                       "clf__min_samples_leaf": randint(10, 60), "clf__l2_regularization": loguniform(1e-3, 10)},
}
```

> **Cần để ý:** Tên có tiền tố `clf__` vì tham số nằm trong bước `clf` của pipeline.

### Bước 43. Hàm dựng `RandomizedSearchCV`

Thử 20 cấu hình ngẫu nhiên, chấm bằng F1 qua kiểm tra chéo 5 fold trên train, rồi fit lại cấu hình tốt nhất.

```python
def make_search(name):
    return RandomizedSearchCV(make_pipeline(make_models()[name], FEATS), SEARCH_SPACES[name], n_iter=20, scoring=SCORING["f1"],
                              cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), random_state=RANDOM_STATE, n_jobs=1, refit=True)
```

> **Cần để ý:** Điểm tốt nhất của tìm kiếm là 'lạc quan' vì chọn theo chính nó.

### Bước 44. Kiểm tra chéo lồng nhau (nested CV)

Bọc cả bước tìm kiếm trong một kiểm tra chéo ngoài để ước lượng không lạc quan. Mất khoảng 8 phút; `QUICK = True` đọc lại kết quả đã lưu.

```python
outer = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=2, random_state=RANDOM_STATE + 1)
TUNING_CACHE = "outputs/nb_tuning_cache.json"
if QUICK and os.path.exists(TUNING_CACHE):
    tuned = pd.DataFrame(json.load(open(TUNING_CACHE, encoding="utf-8")))
    print(f"QUICK = True: đọc kết quả tinh chỉnh đã lưu ở {TUNING_CACHE} (không chạy lại nested CV)")
else:
    rows = []
    for name in SEARCH_SPACES:
        search = make_search(name).fit(X_train[FEATS], y_train)                          # tìm trên toàn bộ train
        nested = cross_validate(make_search(name), X_train[FEATS], y_train, cv=outer, scoring=SCORING, n_jobs=-1)   # ước lượng không lạc quan
        row = summarize(nested, {"mô hình": name})
        row["F1 tốt nhất khi tìm (lạc quan)"] = float(search.best_score_)
        row["siêu tham số"] = {k.replace("clf__", ""): (v.item() if isinstance(v, np.generic) else v) for k, v in search.best_params_.items()}
        rows.append(row)
    tuned = pd.DataFrame(rows)
    os.makedirs("outputs", exist_ok=True)
    json.dump(tuned.to_dict("records"), open(TUNING_CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
```

> **Cần để ý:** Hỏi: 'nested CV là gì?' Chọn tham số ở vòng trong, chấm điểm ở vòng ngoài trên phần chưa dùng để chọn.

### Bước 45. Bảng kết quả tinh chỉnh

So F1 'tốt nhất khi tìm' (lạc quan) với F1 nested (trung thực).

```python
tuned.assign(**{"F1 nested": tuned.apply(lambda r: f"{r['f1']:.3f} ± {r['f1_std']:.3f}", axis=1)})[["mô hình", "F1 tốt nhất khi tìm (lạc quan)", "F1 nested", "siêu tham số"]].round(3)
```

> **Cần để ý:** Mong đợi: nested thấp hơn lạc quan (logistic 0,707, rừng 0,723, boosting 0,711), nên tinh chỉnh gần như không giúp.

### Bước 46. Chọn mô hình bằng quy tắc đặt trước

Lấy F1 CV cao nhất; ứng viên cách không quá 0,005 coi là hòa và chọn mô hình đơn giản hơn. Quy tắc viết trước khi đọc test.

```python
TIE_TOLERANCE = 0.005
base = cv_table[(cv_table["bộ đặc trưng"] == PRIMARY) & cv_table["mô hình"].isin(COMPLEXITY)]
cols = ["mô hình", "dạng", "f1", "f1_std", "roc_auc", "recall"]
cands = pd.concat([base.assign(dạng="mặc định")[cols], tuned.assign(dạng="tinh chỉnh")[cols]], ignore_index=True)
tied = cands[cands["f1"] >= cands["f1"].max() - TIE_TOLERANCE].copy()
tied["độ phức tạp"] = tied["mô hình"].map(COMPLEXITY); tied["tinh chỉnh"] = (tied["dạng"] == "tinh chỉnh").astype(int)
chosen = tied.sort_values(["độ phức tạp", "tinh chỉnh", "f1"], ascending=[True, True, False]).iloc[0]
cands["được chọn"] = (cands["mô hình"] == chosen["mô hình"]) & (cands["dạng"] == chosen["dạng"])
display(cands.round(4))
CHOSEN_NAME, CHOSEN_FORM = chosen["mô hình"], chosen["dạng"]
if CHOSEN_FORM == "tinh chỉnh":
    final_model = make_pipeline(make_models()[CHOSEN_NAME], FEATS).set_params(**{f"clf__{k}": v for k, v in tuned.set_index("mô hình").loc[CHOSEN_NAME, "siêu tham số"].items()})
else:
    final_model = make_pipeline(make_models()[CHOSEN_NAME], FEATS)
```

> **Cần để ý:** Mong đợi chọn Rừng ngẫu nhiên mặc định (F1 CV 0,737 ± 0,026). Thành thật: đổi seed CV thì rừng và boosting gần hòa (mục 4.5).

### Bước 47. Dựng mô hình cuối

Nếu mô hình thắng ở dạng tinh chỉnh thì gắn siêu tham số đã chọn; nếu mặc định thì dùng nguyên. Lưu F1 CV để so với test.

```python
cv_f1, cv_f1_sd = float(chosen["f1"]), float(chosen["f1_std"])
print(f">>> Chọn: {CHOSEN_NAME} ({CHOSEN_FORM}); F1 CV = {cv_f1:.3f} ± {cv_f1_sd:.3f}")
```

> **Cần để ý:** Chưa đụng tới test ở bước này.

### Bước 48. Chấm tập test đúng một lần: huấn luyện và dự đoán

Huấn luyện lại trên toàn bộ train rồi dự đoán test một lần, kèm mô hình ngây thơ để so.

```python
X_test, y_test = test[FEATURE_COLS].copy(), test[TARGET].map(TARGET_MAPPING).astype(int)
final_model.fit(X_train[FEATS], y_train)
prob = final_model.predict_proba(X_test[FEATS])[:, 1]
pred = final_model.predict(X_test[FEATS])
naive = make_pipeline(make_models()["Ngây thơ (luôn đoán No)"], FEATS).fit(X_train[FEATS], y_train)
```

> **Cần để ý:** Dùng `predict()` (không dùng `proba >= 0,5`) để thống nhất với cách tính trong CV.

### Bước 49. Hàm tính các độ đo

Gom F1, recall, precision, AUC, accuracy vào một từ điển.

```python
def metrics_of(yt, yp, pr):
    return {"f1": f1_score(yt, yp, zero_division=0), "recall": recall_score(yt, yp, zero_division=0), "precision": precision_score(yt, yp, zero_division=0),
            "roc_auc": roc_auc_score(yt, pr), "accuracy": accuracy_score(yt, yp)}
```

> **Cần để ý:** Dùng lại ở Phần 4.

### Bước 50 và 51. Bảng kết quả test và ma trận nhầm lẫn; Đặt tiêu đề và hiển thị hình kết quả test

In kết quả test cạnh hai mốc ngây thơ (luôn đoán No, luôn đoán Yes) và ma trận nhầm lẫn, rồi vẽ ma trận và đường ROC.

Ghi kích thước tập test và tên mô hình vào tiêu đề chung của hình (ma trận nhầm lẫn và đường ROC dựng ở bước trước) rồi hiển thị.

```python
test_table = pd.DataFrame({"Mô hình đã chọn": metrics_of(y_test, pred, prob),
                           "Ngây thơ (luôn đoán No)": metrics_of(y_test, naive.predict(X_test[FEATS]), naive.predict_proba(X_test[FEATS])[:, 1]),
                           "Ngây thơ (luôn đoán Yes)": metrics_of(y_test, np.ones(len(y_test), int), np.ones(len(y_test)))}).T
display(test_table.round(4))
cm = pd.DataFrame(confusion_matrix(y_test, pred), index=["Thực tế No", "Thực tế Yes"], columns=["Đoán No", "Đoán Yes"]); display(cm)
gap_cv = test_table.loc["Mô hình đã chọn", "f1"] - cv_f1
print(f"F1 test − F1 CV = {gap_cv:+.3f} (độ lệch chuẩn CV = {cv_f1_sd:.3f})")

fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2))
ConfusionMatrixDisplay.from_estimator(final_model, X_test[FEATS], y_test, display_labels=["No", "Yes"], cmap="Blues", colorbar=False, ax=axes[0])
axes[0].set_title("Ma trận nhầm lẫn (ngưỡng 0,5)", loc="left", fontsize=10.5, fontweight="bold"); axes[0].set_xlabel("Mô hình dự đoán"); axes[0].set_ylabel("Thực tế")
RocCurveDisplay.from_estimator(final_model, X_test[FEATS], y_test, ax=axes[1], name="Mô hình đã chọn")
axes[1].plot([0, 1], [0, 1], "--", color=ORANGE, label="Đoán ngẫu nhiên"); axes[1].legend(loc="lower right", fontsize=9)
axes[1].set_title("Đường ROC", loc="left", fontsize=10.5, fontweight="bold")
axes[1].set_xlabel("Tỷ lệ dương tính giả (đoán Yes nhưng thực tế No)"); axes[1].set_ylabel("Tỷ lệ dương tính thật (recall)")
fig.suptitle(f"Kết quả trên tập test (n={len(y_test)}, đọc đúng một lần): {CHOSEN_NAME}", x=.01, ha="left", fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, .93)); plt.show()
```

> **Cần để ý:** Mong đợi F1 0,656, recall 0,612, precision 0,708, AUC 0,819, accuracy 0,724; ma trận 110/26/40/63. F1 test thấp hơn CV 0,081: giải thích ở 4.4. Mốc luôn đoán Yes được F1 0,602, nên phần hơn về F1 không lớn (xem Bước 53). Ghi rõ 'đọc đúng một lần' ngay trên hình để người xem biết test không bị dùng để chọn mô hình.

## Phần 4. Kiểm chứng và giải thích

### Bước 52. Hàm độ đo từ xác suất

Chuyển xác suất thành nhãn với ngưỡng `> 0,5` (khớp `predict()` khi xác suất đúng 0,5) rồi tính độ đo.

```python
def metrics_prob(y, p):
    return metrics_of(y, (p > 0.5).astype(int), p)       # trùng predict(): khi xác suất đúng 0,5 sklearn chọn lớp 0
```

> **Cần để ý:** Cần để bootstrap lấy lại cùng độ đo trên mẫu lấy lại.

### Bước 53. Bootstrap khoảng tin cậy 95% trên test

Lấy mẫu có hoàn lại 239 dòng test, 2.000 lần, tính lại độ đo và phần hơn so với hai mốc ngây thơ, lấy phân vị 2,5% và 97,5%. Có `assert` độ đo tính lại khớp bảng chính.

```python
yt = y_test.to_numpy(); assert all(abs(metrics_prob(yt, prob)[k] - test_table.loc["Mô hình đã chọn", k]) < 1e-12 for k in METRICS)
N_BOOT = 2000; rng = np.random.default_rng(RANDOM_STATE); boots = []
for _ in range(N_BOOT):
    idx = rng.integers(0, len(yt), len(yt))
    m = metrics_prob(yt[idx], prob[idx]); m["accuracy_hơn_ngây_thơ"] = m["accuracy"] - (1 - yt[idx].mean())
    m["f1_hơn_luôn_đoán_Yes"] = m["f1"] - f1_score(yt[idx], np.ones(len(idx), int)); boots.append(m)
boots = pd.DataFrame(boots)
point = metrics_prob(yt, prob); point["accuracy_hơn_ngây_thơ"] = point["accuracy"] - (1 - yt.mean())
point["f1_hơn_luôn_đoán_Yes"] = point["f1"] - f1_score(yt, np.ones(len(yt), int))
cv_ref = cv_table[(cv_table["bộ đặc trưng"] == PRIMARY) & (cv_table["mô hình"] == CHOSEN_NAME)].iloc[0]
ci = pd.DataFrame([{"chỉ số": k, "test": v, "CI95 thấp": np.percentile(boots[k], 2.5), "CI95 cao": np.percentile(boots[k], 97.5),
                    "CV trung bình (train)": cv_ref.get(k, np.nan)} for k, v in point.items()])
ci["CV nằm trong CI test"] = (ci["CV trung bình (train)"] >= ci["CI95 thấp"]) & (ci["CV trung bình (train)"] <= ci["CI95 cao"])
ci["CV nằm trong CI test"] = ci["CV nằm trong CI test"].astype(object)
ci.loc[~ci["chỉ số"].isin(METRICS), "CV nằm trong CI test"] = np.nan
display(ci.round(3))
```

> **Cần để ý:** Mong đợi: F1 0,575 đến 0,728; AUC 0,763 đến 0,870. Bootstrap chỉ tính dao động do chọn tập test, chưa tính dao động do huấn luyện. F1 hơn mốc luôn đoán Yes 0,054, nhưng khoảng tin cậy −0,033 đến 0,138 có chứa 0: chỉ nhìn F1 thì chưa chắc mô hình có ích, phải dựa vào accuracy và AUC.

### Bước 54. Biểu đồ khoảng tin cậy so với kiểm tra chéo

Điểm tròn là ước lượng trên test kèm khoảng tin cậy, hình thoi là trung bình CV trên train.

```python
d = ci[ci["chỉ số"].isin(METRICS)].iloc[::-1].reset_index(drop=True); y_pos = np.arange(len(d))
fig, ax = plt.subplots(figsize=(8.6, 4))
ax.errorbar(d["test"], y_pos, xerr=[d["test"] - d["CI95 thấp"], d["CI95 cao"] - d["test"]], fmt="o", color=NAVY, capsize=4, label="Test: ước lượng và CI 95% bootstrap", zorder=3)
ax.scatter(d["CV trung bình (train)"], y_pos, marker="D", color=ORANGE, zorder=4, label="Trung bình kiểm tra chéo (train)")
ax.set_yticks(y_pos, d["chỉ số"]); ax.set_xlim(.4, 1); ax.grid(axis="x", alpha=.25, zorder=0); ax.legend(loc="lower left", fontsize=9)
ax.set_title(f"Trung bình CV nằm trong khoảng tin cậy của test ở {int(d['CV nằm trong CI test'].astype(bool).sum())}/{len(d)} chỉ số", loc="left", fontsize=11, fontweight="bold")
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Trung bình CV nằm ngoài khoảng ở 3/5 chỉ số: không kết luận 'chỉ là nhiễu', nên chạy thêm kiểm tra ở 4.4.

### Bước 55. Độ quan trọng hoán vị

Xáo từng cột và đo AUC giảm bao nhiêu. Tính ngoài-fold trên train (mô hình không thấy fold đó) rồi đối chiếu trên test.

```python
N_PERM = 10
cv_imp = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE + 7); per_fold = []
for tr_idx, va_idx in cv_imp.split(X_train, y_train):
    pipe = make_pipeline(make_models()[CHOSEN_NAME], FEATS).fit(X_train.iloc[tr_idx][FEATS], y_train.iloc[tr_idx])
    r = permutation_importance(pipe, X_train.iloc[va_idx][FEATS], y_train.iloc[va_idx], scoring="roc_auc", n_repeats=N_PERM, random_state=RANDOM_STATE, n_jobs=-1)
    per_fold.append(r.importances_mean)
per_fold = np.vstack(per_fold)
r_te = permutation_importance(final_model, X_test[FEATS], y_test, scoring="roc_auc", n_repeats=30, random_state=RANDOM_STATE, n_jobs=-1)
imp = pd.DataFrame({"đặc trưng": FEATS, "giảm AUC (train, ngoài-fold)": per_fold.mean(0), "độ lệch chuẩn giữa fold": per_fold.std(0, ddof=1),
                    "giảm AUC (test)": r_te.importances_mean}).sort_values("giảm AUC (train, ngoài-fold)", ascending=False, ignore_index=True)
display(imp.head(10).round(4))
n_pos = int((imp.iloc[:, 1] > 2 * imp.iloc[:, 2]).sum()); print(f"Số đặc trưng có mức giảm > 2 độ lệch chuẩn giữa fold: {n_pos}/{len(imp)}")
j = imp.merge(assoc[["Đặc trưng", "Cramér V"]], left_on="đặc trưng", right_on="Đặc trưng")
rho, p_rho = stats.spearmanr(j["giảm AUC (train, ngoài-fold)"], j["Cramér V"]); rho_t, _ = stats.spearmanr(imp["giảm AUC (train, ngoài-fold)"], imp["giảm AUC (test)"])
```

> **Cần để ý:** Mong đợi: `Job_Opportunities` giảm 0,077 và `Years_Experience` 0,043, còn lại dưới 0,01. Các câu tương quan nhau chia sẻ importance nên từng câu bị đánh giá thấp.

### Bước 56. Đối chiếu importance với EDA, rồi vẽ biểu đồ

So hạng importance với Cramér V ở Phần 2 (Spearman) và giữa train với test, rồi vẽ.

```python
print(f"Spearman giữa importance hoán vị và Cramér V (Phần 2): rho = {rho:.2f} (p = {p_rho:.3g}, n = {len(j)}); giữa train và test: rho = {rho_t:.2f}")

dd = imp.head(12).iloc[::-1]; fig, ax = plt.subplots(figsize=(9.2, 5))
ax.barh(dd["đặc trưng"], dd["giảm AUC (train, ngoài-fold)"], xerr=dd["độ lệch chuẩn giữa fold"], color=NAVY, capsize=3, label="Ngoài-fold trên train (căn cứ chính)", zorder=2)
ax.scatter(dd["giảm AUC (test)"], dd["đặc trưng"], color=ORANGE, zorder=3, s=34, label="Trên test (đối chiếu)"); ax.axvline(0, color=GREY, lw=.8)
ax.set_xlabel("Mức giảm ROC-AUC khi xáo trộn đặc trưng (càng lớn = mô hình càng dựa vào)"); ax.grid(axis="x", alpha=.25, zorder=0); ax.legend(loc="lower right", fontsize=9)
ax.set_title("Mô hình dựa nhiều nhất vào: " + ", ".join(imp["đặc trưng"].head(3)), loc="left", fontsize=11, fontweight="bold")
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Mong đợi ρ = 0,61 (khớp EDA) và 0,57 (train với test). Có hợp lý không: có cơ hội việc làm nơi khác là động lực đổi việc kinh điển.

### Bước 57. Phân tích lỗi: các ca sai nặng nhất

Gắn xác suất dự đoán vào từng dòng test, lấy các ca sai có sai số lớn nhất, ghi loại lỗi (bỏ sót hay báo nhầm). Bảng có thêm Q7 để đọc lỗi, nhưng mô hình không dùng cột này.

```python
top_feats = imp["đặc trưng"].head(6).tolist()
show_cols = list(dict.fromkeys(top_feats + ["JobTitle", "Sector", "Years_Experience", LEAKY_COL]))      # Q7 chỉ để đọc lỗi, mô hình không dùng
err = test[[ID_COL, TARGET, *show_cols]].copy(); err["xác suất Yes"] = prob; err["sai số"] = np.abs(yt - prob)
is_wrong = (prob > 0.5) != (yt == 1)
wrong = err[is_wrong].sort_values("sai số", ascending=False); wrong["loại lỗi"] = np.where(wrong[TARGET] == "Yes", "bỏ sót Yes", "báo nhầm Yes")
print(f"Sai {int(is_wrong.sum())}/{len(err)} dòng: {int((wrong['loại lỗi']=='bỏ sót Yes').sum())} bỏ sót Yes, {int((wrong['loại lỗi']=='báo nhầm Yes').sum())} báo nhầm Yes; "
      f"{int(wrong['xác suất Yes'].between(.4, .6).sum())} ca sai có xác suất từ 0,4 đến 0,6")
display(wrong.head(10).round(3))
grp = err.assign(yes=(yt == 1), du_doan_yes=(prob > 0.5)).groupby("Job_Opportunities").apply(
    lambda g: pd.Series({"số dòng": len(g), "số người Yes": int(g["yes"].sum()), "recall": (g["du_doan_yes"] & g["yes"]).sum() / g["yes"].sum(),
                         "số người No": int((~g["yes"]).sum()), "báo nhầm Yes": int((g["du_doan_yes"] & ~g["yes"]).sum())}), include_groups=False)
display(grp.round(3))
print("Tỷ lệ Yes ở train theo Job_Opportunities:", train.groupby("Job_Opportunities")[TARGET].apply(lambda s: round((s == "Yes").mean(), 3)).to_dict())
```

> **Cần để ý:** Mong đợi: 66/239 sai, trong đó 36 ca có xác suất từ 0,4 đến 0,6; trong top 10 có 9 ca bỏ sót và đều có `Job_Opportunities` = No. Không suy diễn tâm lý từng người.

### Bước 58. Rà soát rò rỉ (a): quét từng đặc trưng một mình

Cho mỗi đặc trưng chạy một mô hình đơn giản chỉ với đặc trưng đó. Cột nào 'lộ' nhãn sẽ có AUC rất cao.

```python
# (a) Quét từng đặc trưng riêng lẻ: nếu có cột "lộ" nhãn, AUC của riêng nó sẽ rất cao
cv5 = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
scan = pd.DataFrame([{"đặc trưng": f, "AUC một mình": cross_val_score(Pipeline([("prep", make_preprocessor([f])), ("clf", LogisticRegression(max_iter=1000))]),
                      X_train[[f]], y_train, cv=cv5, scoring="roc_auc").mean()} for f in FEATS + [LEAKY_COL]]).sort_values("AUC một mình", ascending=False, ignore_index=True)
display(scan.head(6).round(3)); print("Thấp nhất:", scan.tail(3).round(3).to_dict("records"))
```

> **Cần để ý:** Mong đợi: cao nhất 0,683 (`Job_Opportunities`). Q7 một mình chỉ 0,635 vì nó chỉ lộ khi đi cặp với Q6.

### Bước 59. Rà soát rò rỉ (b): chuẩn bị bỏ/thêm cột

Tạo cột nhị phân từ `Health_Issues` để thử thêm lại.

```python
# (b) Bỏ/thêm các cột nghi vấn (cùng quy trình CV 5x3 của 3.4, mô hình đã chọn ở dạng mặc định)
Xh = train.copy(); Xh["Health_Issues_bin"] = (Xh["Health_Issues"] == "Yes").astype(int)
```

> **Cần để ý:** Mục đích: cho thấy thêm cột này không làm điểm vọt lên; bỏ nó là vì nguyên tắc.

### Bước 60. Pipeline có thêm cột `Health_Issues`

Thêm cột này qua nhánh `passthrough` ngoài bộ tiền xử lý chính.

```python
def with_health():
    ct = ColumnTransformer([("base", make_preprocessor(FEATS), FEATS), ("hi", "passthrough", ["Health_Issues_bin"])])
    return Pipeline([("prep", ct), ("clf", make_models()[CHOSEN_NAME])])
```

> **Cần để ý:** Dùng ở bước kế tiếp.

### Bước 61. Bảng bỏ/thêm cột

Chạy CV 5×3 cho: mô hình chính; bỏ `Years_Experience`; bỏ `Years_Experience` và `Age`; thêm Q7; thêm `Health_Issues`.

```python
configs = {"Mô hình chính (31 đặc trưng)": (None, FEATS),
           "Bỏ thêm Years_Experience": (None, [f for f in FEATS if f != "Years_Experience"]),
           "Bỏ thêm Years_Experience và Age": (None, [f for f in FEATS if f not in ("Years_Experience", "Age")]),
           "Thêm Q7": (None, FEATURE_SETS["có Q7 (rò rỉ)"]),
           "Thêm Health_Issues (lý do nghỉ việc)": (with_health, FEATS + ["Health_Issues_bin"])}
rows = []
for name, (factory, cols_) in configs.items():
    est = factory() if factory else make_pipeline(make_models()[CHOSEN_NAME], cols_)
    res = cross_validate(est, Xh[cols_], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
    rows.append({"cấu hình": name, "số cột": len(cols_), **{m: float(np.mean(res[f"test_{m}"])) for m in ("f1", "roc_auc", "accuracy")}, "f1_sd": float(np.std(res["test_f1"], ddof=1))})
ablation = pd.DataFrame(rows); display(ablation.round(3))
```

> **Cần để ý:** Mong đợi F1: 0,737; 0,708; 0,704; 0,759; 0,734. `Years_Experience` là điểm nghi vấn còn lại.

### Bước 62. Rà soát rò rỉ (c) và (d): dòng trùng, phân biệt train/test

Đếm dòng test trùng hệt một dòng train rồi bỏ đi xem điểm đổi bao nhiêu. Huấn luyện mô hình đoán 'dòng này thuộc train hay test'.

```python
# (c) Dòng test trùng hệt một dòng train (theo 31 đặc trưng) và ảnh hưởng của nó
key = lambda d: [tuple(r) for r in d[FEATS].astype(str).to_numpy()]
train_keys = set(key(train)); dup_mask = np.array([k in train_keys for k in key(test)])
print("Số dòng test trùng dòng train:", int(dup_mask.sum()))
display(pd.DataFrame({"toàn bộ test": metrics_prob(yt, prob), "bỏ dòng trùng": metrics_prob(yt[~dup_mask], prob[~dup_mask])}).T.round(4))

# (d) Phân biệt dòng train với dòng test chỉ bằng đặc trưng (AUC ~ 0,5 nghĩa là cùng phân phối)
X_adv = pd.concat([X_train[FEATS], X_test[FEATS]], ignore_index=True); is_test_adv = np.r_[np.zeros(len(X_train)), np.ones(len(X_test))]
adv = cross_val_score(make_pipeline(make_models()[CHOSEN_NAME], FEATS), X_adv, is_test_adv,
                      cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=RANDOM_STATE), scoring="roc_auc", n_jobs=-1).mean()
print(f"AUC phân biệt train/test: {adv:.3f}")
```

> **Cần để ý:** Mong đợi: 1 dòng trùng, F1 gần như không đổi; AUC phân biệt 0,448, xấp xỉ 0,5 nghĩa là hai tập cùng phân phối.

### Bước 63. Rà soát rò rỉ (e): chia lại 40 lần để đối chiếu

Cùng mô hình, 40 lần chia 80/20 khác nhau trên cả 1.191 dòng. Chỉ để đối chiếu, không dùng chọn hay đổi mô hình.

```python
# (e) Chỉ để ĐỐI CHIẾU (không dùng chọn/đổi mô hình): 40 lần chia 80/20 khác nhau trên cả 1.191 dòng với cùng mô hình mặc định
X_all = pd.concat([X_train, X_test], ignore_index=True); y_all = pd.concat([y_train, y_test], ignore_index=True); rows = []
for tr_i, te_i in StratifiedShuffleSplit(40, test_size=0.2, random_state=RANDOM_STATE + 11).split(X_all, y_all):
    m = make_pipeline(make_models()[CHOSEN_NAME], FEATS).fit(X_all.iloc[tr_i][FEATS], y_all.iloc[tr_i])
    rows.append(metrics_prob(y_all.iloc[te_i].to_numpy(), m.predict_proba(X_all.iloc[te_i][FEATS])[:, 1]))
rh = pd.DataFrame(rows); display(rh[["f1", "roc_auc", "accuracy"]].describe(percentiles=[.05, .5, .95]).loc[["mean", "std", "5%", "50%", "95%"]].round(3))
print(f"Tỷ lệ lần chia có F1 <= {point['f1']:.3f}: {(rh['f1'] <= point['f1']).mean():.2f}; AUC <= {point['roc_auc']:.3f}: {(rh['roc_auc'] <= point['roc_auc']).mean():.2f}")
```

> **Cần để ý:** Mong đợi: F1 trung bình 0,720; lần chia hiện tại ở đuôi 3%: khả năng cao là lần chia kém may, không phải rò rỉ hay lỗi pipeline.

### Bước 64. 4.5 (a): đổi seed kiểm tra chéo

Chạy lại CV 5×3 với 4 seed cho 3 mô hình mặc định.

```python
# (a) Chạy lại CV 5x3 của 3.4 với 4 seed khác nhau cho 3 mô hình mặc định
seed_rows = []
for rs in (0, 1, 2, RANDOM_STATE):
    cvx = RepeatedStratifiedKFold(n_splits=CV_SPLITS, n_repeats=CV_REPEATS, random_state=rs)
    seed_rows.append({"seed CV": rs, **{n: cross_val_score(make_pipeline(make_models()[n], FEATS), X_train[FEATS], y_train, cv=cvx,
                                                          scoring=SCORING["f1"], n_jobs=-1).mean() for n in COMPLEXITY}})
seeds = pd.DataFrame(seed_rows).set_index("seed CV")
seeds["rừng − boosting"] = seeds["Rừng ngẫu nhiên"] - seeds["Boosting (HGB)"]
display(seeds.round(3))
```

> **Cần để ý:** Mong đợi: rừng và boosting chênh không quá 0,006; logistic thấp hơn khoảng 0,02 đến 0,03. Hai mô hình tương đương.

### Bước 65. 4.5 (b): chọn ngưỡng bằng dự đoán ngoài-fold

Dự đoán xác suất ngoài-fold trên train, thử ngưỡng 0,20 đến 0,70, lấy ngưỡng có F1 cao nhất.

```python
# (b) Chọn ngưỡng bằng dự đoán ngoài-fold trên train (cách làm đúng nếu làm trước khi chấm test)
oof = cross_val_predict(make_pipeline(make_models()[CHOSEN_NAME], FEATS), X_train[FEATS], y_train,
                        cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), method="predict_proba", n_jobs=-1)[:, 1]
ths = np.round(np.arange(0.20, 0.71, 0.01), 2)
f1_oof = np.array([f1_score(y_train, (oof >= t).astype(int)) for t in ths])
best_t = float(ths[f1_oof.argmax()])
print(f"Ngưỡng có F1 ngoài-fold cao nhất trên train: {best_t:.2f} (F1 = {f1_oof.max():.3f}; ở ngưỡng 0,5: {f1_score(y_train, (oof >= 0.5).astype(int)):.3f})")
post = pd.DataFrame({"ngưỡng mặc định (kết quả chính)": metrics_of(y_test, pred, prob),
                     f"ngưỡng {best_t:.2f} chọn trên train (chỉ minh họa)": metrics_of(y_test, (prob >= best_t).astype(int), prob)}).T
display(post.round(3))
```

> **Cần để ý:** Mong đợi ngưỡng 0,40. Làm sau khi đã chấm test nên chỉ là phân tích sau, không thay kết quả chính (F1 0,656 ở 0,5).

### Bước 66. 4.6 (a): kiểm tra bước loại ngoại lệ của bài báo

Bài báo loại dòng có |z| > 3 ở cột số. Cột số duy nhất là `Allowances` (0 đến 4).

```python
# (a) Bài báo loại "ngoại lệ" có |z| > 3 ở cột số (Allowances là cột số duy nhất, giá trị 0-4) và còn 1.174 dòng
allow = pd.to_numeric(df["Allowances"])
print("Số dòng có |z| > 3 ở Allowances trên toàn bộ 1.191 dòng:", int((((allow - allow.mean()) / allow.std()).abs() > 3).sum()))
```

> **Cần để ý:** Mong đợi: 0 dòng. Bài báo còn 1.174 dòng nên bước này không tái tạo được.

### Bước 67. 4.6 (b): cấu hình giống bài báo

Dựng pipeline GIỮ Q7 và `Health_Issues`, như bài báo.

```python
# (b) Cấu hình gần với bài báo: GIỮ Q7 và Health_Issues (cả hai nằm trong tập đặc trưng chung bài báo chọn), CV 5x3 trên train
def paper_like(model):
    cols_ = FEATURE_SETS["có Q7 (rò rỉ)"]
    ct = ColumnTransformer([("base", make_preprocessor(cols_), cols_), ("hi", "passthrough", ["Health_Issues_bin"])])
    return Pipeline([("prep", ct), ("clf", model)]), cols_ + ["Health_Issues_bin"]
```

> **Cần để ý:** Chuẩn bị so sánh.

### Bước 68. 4.6 (b): so sánh hai cấu hình

Chạy CV 5×3 cho từng mô hình ở hai cấu hình rồi ghép thành bảng.

```python
rows = []
for n in COMPLEXITY:
    for label, (est, cols_) in {"mô hình chính (bỏ Q7, Health_Issues)": (make_pipeline(make_models()[n], FEATS), FEATS),
                                "giống bài báo (giữ Q7, Health_Issues)": paper_like(make_models()[n])}.items():
        res = cross_validate(est, Xh[cols_], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
        rows.append({"mô hình": n, "cấu hình": label, **{m: float(np.mean(res[f"test_{m}"])) for m in ("accuracy", "f1", "roc_auc")}})
paper_cmp = pd.DataFrame(rows).pivot(index="mô hình", columns="cấu hình", values=["accuracy", "f1"])
display(paper_cmp.round(3))
```

> **Cần để ý:** Mong đợi: giữ cột lộ nhãn thì accuracy CV tăng 0,02 đến 0,05, tối đa khoảng 0,82, vẫn thấp hơn 90% của bài báo.

## Phần 5. AI đương đại: kiểm chứng số liệu của tác tử

### Bước 69. Tái tạo cách làm sạch của tác tử AI

Dùng `clean` của mình trên dữ liệu thô, bỏ dòng trùng (không tính ID) như tác tử, rồi tính hiệu Q6 trừ Q7.

```python
c_all = clean(df)
feat_all = [k for k in c_all.columns if k not in (ID_COL, TARGET)]
dedup = c_all[~c_all.duplicated(subset=feat_all, keep="first")]               # bỏ dòng trùng (không tính ID), như tác tử
y_d = (dedup[TARGET] == "Yes").astype(int)
gap_d = dedup["Years_Experience"].map(e) - dedup["Years_experience_lastorganization"].map(l)
TRN = "Training_programs_ During_last_three_years"
quint = dedup.groupby(pd.qcut(dedup["ID"], 5), observed=True)[TARGET].apply(lambda s: (s == "Yes").mean()).to_numpy()
tn_, fp_, fn_, tp_ = 90, 45, 27, 76                                           # ma trận nhầm lẫn tác tử báo
```

> **Cần để ý:** Phần 5A: tự tính lại số của AI, không dùng mã của AI.

### Bước 70. Bảng 16 con số tác tử báo so với số mình tính lại

Mỗi dòng: con số tác tử báo (gõ cứng từ báo cáo của nó) và con số mình tính từ dữ liệu; tính độ lệch.

```python
rows = [("Số dòng sau bỏ dòng trùng (trừ ID)", 1190, len(dedup)), ("Tỷ lệ Attrition = Yes", 0.4319, y_d.mean()),
        ("Số dòng có tổng kinh nghiệm > kinh nghiệm ở tổ chức gần nhất", 250, int((gap_d > 0).sum())),
        ("Tỷ lệ Yes ở các dòng đó", 1.0, y_d[gap_d > 0].mean()), ("Số dòng hai khoảng bằng nhau", 940, int((gap_d == 0).sum())),
        ("Tỷ lệ Yes ở các dòng hai khoảng bằng nhau", 0.281, y_d[gap_d == 0].mean()),
        ("Tỷ lệ Yes khi Job_Opportunities = Yes", 0.609, y_d[dedup["Job_Opportunities"] == "Yes"].mean()),
        ("Tỷ lệ Yes khi Job_Opportunities = No", 0.262, y_d[dedup["Job_Opportunities"] == "No"].mean()),
        ("Tỷ lệ Yes khi đào tạo từ 7 khóa trở lên", 0.132, y_d[dedup[TRN] == "From 7 training programs to more"].mean()),
        ("Tỷ lệ Yes khi đào tạo 1-3 khóa", 0.520, y_d[dedup[TRN] == "From 1 to 3 training programs"].mean()),
        ("Tỷ lệ Yes ở nhóm ID thứ 4 (trong 5 nhóm)", 0.290, quint[3]),
        ("Accuracy từ ma trận nhầm lẫn", 0.697, (tn_ + tp_) / (tn_ + fp_ + fn_ + tp_)), ("Precision từ ma trận nhầm lẫn", 0.628, tp_ / (tp_ + fp_)),
        ("Recall từ ma trận nhầm lẫn", 0.738, tp_ / (tp_ + fn_)), ("F1 từ ma trận nhầm lẫn", 0.679, 2 * tp_ / (2 * tp_ + fp_ + fn_)),
        ("Balanced accuracy từ ma trận nhầm lẫn", 0.702, (tn_ / (tn_ + fp_) + tp_ / (tp_ + fn_)) / 2)]
agent_check = pd.DataFrame(rows, columns=["con số", "tác tử báo", "mình tính lại"])
agent_check["lệch"] = (agent_check["mình tính lại"] - agent_check["tác tử báo"]).round(4)
```

> **Cần để ý:** Đề chỉ yêu cầu kiểm chứng ít nhất 3 số; ở đây kiểm 16 số.

### Bước 71. Kết luận kiểm chứng

Đánh dấu số nào khớp (|lệch| <= 0,0015), in số khớp và `assert` tất cả khớp. In thêm F1 của mốc luôn đoán Yes trên tập test của tác tử.

```python
agent_check["khớp (|lệch| ≤ 0,0015)"] = agent_check["lệch"].abs() <= 0.0015
display(agent_check.round(4)); print(f"Khớp {int(agent_check.iloc[:, -1].sum())}/{len(agent_check)}")
print("F1 nếu luôn đoán Yes trên tập test của tác tử:", round(2 * (fn_ + tp_) / (2 * (fn_ + tp_) + tn_ + fp_), 3))
assert agent_check.iloc[:, -1].all()
```

> **Cần để ý:** Mong đợi: Khớp 16/16 (xem bảng). Mốc luôn đoán Yes là 0,604, tác tử được 0,679 nhưng không nhắc tới mốc này.
