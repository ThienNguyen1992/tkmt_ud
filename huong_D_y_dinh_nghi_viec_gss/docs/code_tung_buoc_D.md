# Code từng bước, Hướng D (ý định nghỉ việc GSS — phân lớp)

Hướng dẫn tự gõ lại đồ án **Hướng D** (dữ liệu thật: *GSS Quality of Worklife*, NORC/NIOSH, Mỹ; bài toán **phân lớp nhị phân**) từ đầu đến cuối, chia thành các đoạn code nhỏ. Nội dung khớp với `MSSV_DoAn.ipynb`; chạy xong sẽ ra đúng các con số trong báo cáo (AUC test **0,794**; F1 **0,697**; độ nhạy **0,820**; chi phí/người **0,368** ở ngưỡng 1/3).

**Chuẩn bị:** chạy từ thư mục `huong_D_y_dinh_nghi_viec_gss/`; cần tệp `data/GSS_stata.zip` (nếu thiếu, Bước 4 sẽ tự tải khoảng 45 MB từ NORC). Bước 36 có đọc thêm tệp cũ `data/stata_qwl.zip` nếu còn; thiếu thì chỉ bỏ qua một phép kiểm tra.

**Thời gian chạy:** khoảng 2 phút (chậm nhất là bước tinh chỉnh `RandomizedSearchCV` ở Bước 24 và kiểm tra boosting của tác tử ở Bước 38).

**Ba đoạn dài chỉ là dữ liệu khai báo** (Bước 5: danh sách 91 cột `NEED_COLS`, Bước 7: bảng đặc tả 48 cột `SPEC`, và Bước 37: danh sách 36 cột phụ `EXTRA_COLS`). Không cần gõ tay, chép từ notebook.

## Cách dùng

1. Mở notebook `code_tung_buoc_D.ipynb` (cùng nội dung, mỗi bước một ô code) hoặc tự gõ vào một notebook trống, **chạy theo đúng thứ tự từ Bước 1**.
2. Mỗi bước có 3 phần: **làm gì và vì sao**, **code** (ngắn gọn, dễ tự gõ), **cần để ý**. Đọc phần đầu, tự gõ code, rồi so kết quả với phần cuối.
3. Các bước sau dùng biến của bước trước, nên không đảo thứ tự. Gặp lỗi `NameError` là đã bỏ sót một bước.

Tổng cộng **39 bước**.

## Mục lục

- Phần 0. Chuẩn bị môi trường (từ Bước 1)
- Phần 1. Bài toán và dữ liệu (từ Bước 4)
- Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train) (từ Bước 10)
- Phần 3. Mô hình học máy (từ Bước 20)
- Phần 4. Kiểm chứng và giải thích (từ Bước 29)
- Phần 5. AI đương đại (5A): kiểm chứng số liệu và so sánh tác tử (từ Bước 36)

## Phần 0. Chuẩn bị môi trường

### Bước 1. Thư viện chuẩn, dữ liệu, vẽ và cảnh báo

Nhập thư viện kiểm tra mã băm, đọc tệp zip trong bộ nhớ (`io`, `zipfile`), tải tệp nếu thiếu, xử lý bảng (`numpy`, `pandas`), vẽ biểu đồ (`matplotlib.pyplot`) và phân phối lấy mẫu siêu tham số.

```python
import hashlib, io, os, urllib.request, warnings, zipfile

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import loguniform, randint
```

> **Cần để ý:** Chạy từ thư mục `huong_D_y_dinh_nghi_viec_gss/` để đường dẫn `data/GSS_stata.zip` đúng.

### Bước 2. Nhập các lớp scikit-learn theo vai trò

Mỗi `import` đúng một vai trò: sao chép (`clone`), hiệu chuẩn xác suất (`calibration_curve`), tiền xử lý (`ColumnTransformer`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`), mô hình (`DummyClassifier`, `LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`), kiểm tra chéo và độ đo phân lớp. Dòng cuối chỉ tắt duy nhất cảnh báo `C` deprecated của scikit-learn 1.10.

```python
from sklearn.base import clone
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore", message="'C' was deprecated")
```

> **Cần để ý:** Khác Hướng C (hồi quy), đây là **phân lớp nhị phân** nên dùng `Classifier`, `StratifiedKFold` và `roc_auc_score`.

### Bước 3. Hằng số và kiểu vẽ chung

Cố định `RANDOM_STATE = 42` và thiết lập bảng màu, giao diện vẽ dùng chung suốt bài.

```python
RANDOM_STATE = 42
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25,
                     "axes.axisbelow": True, "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlesize": 10.5})
```

> **Cần để ý:** Cố định seed giúp tái lập chính xác mọi con số trong báo cáo.

## Phần 1. Bài toán và dữ liệu

### Bước 4. Khai báo đường dẫn và tự tải GSS_stata.zip nếu thiếu

NORC không ghi giấy phép mở kiểu CC BY cho dữ liệu này, nên bài nộp kèm code tải trực tiếp từ trang chủ GSS thay vì đăng lại tệp.

```python
DATA_PATH = "data/GSS_stata.zip"
DATA_URL = "https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip"
DATA_SHA256 = "d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe"
DTA_MEMBER = "GSS_stata/gss7224_r3a.dta"

if not os.path.exists(DATA_PATH):
    os.makedirs("data", exist_ok=True)
    request = urllib.request.Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=180) as r, open(DATA_PATH, "wb") as f:
        f.write(r.read())
```

> **Cần để ý:** Nếu đã có sẵn `data/GSS_stata.zip` cạnh notebook thì bước này chạy tức thì, không cần mạng. Tệp nặng khoảng 45 MB. `DTA_MEMBER` là tên tệp Stata nằm trong zip.

### Bước 5. Kiểm tra SHA-256 và chỉ đọc 91 cột cần dùng

Xác minh mã băm SHA-256, đọc tệp `gss7224_r3a.dta` trong zip vào bộ nhớ, đếm tổng số cột, rồi chỉ nạp 91 cột có tên trong `NEED_COLS`. Giữ mã số gốc (`convert_categoricals=False`) và đổi tên cột về chữ thường.

```python
with open(DATA_PATH, "rb") as f:
    assert hashlib.sha256(f.read()).hexdigest() == DATA_SHA256, "Tệp dữ liệu khác bản đã phân tích; các nhận xét có thể không còn đúng"

NEED_COLS = [
    "year", "id", "trynewjb", "wrkslf", "sex", "wtssps", "wrkgovt1", "wrkgovt2",
    "age", "educ", "realrinc", "hrs1", "yearsjob", "moredays", "localnum", "wrkhome",
    "chngtme", "mustwork", "secondwk", "laidoff", "wrkstat", "wrkgovt", "wrktype", "wrksched",
    "satjob1", "proudemp", "trustman", "respect", "safehlth", "learnnew", "workfast", "workdiff",
    "overwork", "knowwhat", "jobsecok", "fringeok", "promteok", "promtefr", "opdevel", "wkfreedm",
    "supcares", "suphelp", "cowrkint", "cowrkhlp", "hlpequip", "haveinfo", "wrktime", "manvsemp",
    "wkpraise", "fairearn", "wkdecide", "toofewwk", "famwkoff", "wkvsfam", "stress", "jobfind1",
    "famvswk", "safetywk", "safefrst", "teamsafe", "prodctiv", "wksmooth", "trdunion", "condemnd",
    "health1", "class", "partteam", "rincblls", "usedup", "hvylift", "handmove", "wkharsex",
    "wkharoth", "backpain", "painarms", "region", "race", "marital", "born", "wkracism", "wksexism",
    "wkageism", "hrsrelax", "physhlth", "mntlhlth", "hlthdays", "waypaid", "hurtatwk", "childs",
    "babies", "earnrs",
]
with zipfile.ZipFile(DATA_PATH) as z:
    with z.open(DTA_MEMBER) as f:
        dta_bytes = f.read()
    sr = pd.io.stata.StataReader(io.BytesIO(dta_bytes))
    n_total_cols = len(sr.variable_labels())
    gss = pd.read_stata(io.BytesIO(dta_bytes), columns=NEED_COLS, convert_categoricals=False)
del dta_bytes
gss.columns = gss.columns.str.lower()
print(f"Tệp gốc (Release 3a, 1972–2024): ({len(gss)}, {n_total_cols}) | đã nạp {gss.shape[1]} cột cần dùng")
```

> **Cần để ý:** Mong đợi: tệp gốc `(75699, 6943)`, đã nạp 91 cột (GSS 1972–2024, bản Release 3a). Danh sách `NEED_COLS` chỉ là khai báo, không cần gõ tay. Tệp giải nén nặng gần 600 MB nên bước này cần khoảng 2 GB RAM trống.

### Bước 6. Gộp cột wrkgovt của năm 2022 rồi lọc 6 năm khảo sát, có câu nhãn và đi làm thuê

Năm 2022, câu 'làm cho nhà nước hay tư nhân' được tách thành hai câu có/không. Code chỉ gộp lại những người trả lời rõ ràng một trong hai. Sau đó giữ 6 đợt có đủ cả câu nhãn `trynewjb` và phần QWL, người trả lời mã 1/2/3 và là người đi làm thuê (`wrkslf == 2`). Ghi lại số dòng qua từng bước lọc.

```python
# Năm 2022 NORC tách wrkgovt thành wrkgovt1 (nhà nước) và wrkgovt2 (tư nhân); chỉ gộp các dòng rõ ràng (1,2 -> 1 và 2,1 -> 2)
m22 = gss["year"] == 2022
gss.loc[m22 & (gss["wrkgovt1"] == 1) & (gss["wrkgovt2"] == 2), "wrkgovt"] = 1.0
gss.loc[m22 & (gss["wrkgovt1"] == 2) & (gss["wrkgovt2"] == 1), "wrkgovt"] = 2.0

WAVES = [2002, 2006, 2010, 2014, 2018, 2022]                       # các năm hỏi đủ cả câu nhãn và phần QWL (2024 chưa hỏi QWL)
df_waves = gss.loc[gss["year"].isin(WAVES)]
df_answered = df_waves.loc[df_waves["trynewjb"].isin([1, 2, 3])]
raw = df_answered.loc[df_answered["wrkslf"] == 2].reset_index(drop=True)
steps = {
    "Tệp gốc (1972–2024)": gss,
    "Các năm 2002, 2006, 2010, 2014, 2018, 2022": df_waves,
    "Trả lời câu nhãn (mã 1, 2, 3)": df_answered,
    "Đi làm thuê (bỏ người tự kinh doanh)": raw,
}
display(raw.groupby(raw["year"].astype(int)).size().rename("Số người đi làm thuê").to_frame().T)
pd.DataFrame({"Số dòng": {k: len(v) for k, v in steps.items()}})
```

> **Cần để ý:** Mong đợi: `75699 -> 17749 -> 9226 -> 8025` người đi làm thuê; từng năm là 1.536, 1.475, 1.000, 1.068, 1.249 và 1.697 người. 275 người của năm 2022 không gộp được nên `wrkgovt` để trống, pipeline sẽ điền.

### Bước 7. Khai báo đặc tả 48 cột SPEC (dữ liệu khai báo)

Mỗi phần tử gồm `(tên cột, ý nghĩa tiếng Việt, nhóm, loại biến, thang, mã thiếu của tệp cũ, hệ số đảo thang K)`. Có `K` thì đảo `K - x` để **số lớn luôn là nhiều hơn / tốt hơn**. Bảng không có câu nhãn, các cột nhạy cảm (giới tính, chủng tộc, hôn nhân, nơi sinh) và mã phiếu/trọng số.

```python
FACT, FEEL = "Đặc điểm công việc", "Hài lòng, cảm nhận"
AGREE, TRUE_, FREQ = "1 rất không đồng ý → 4 rất đồng ý", "1 hoàn toàn sai → 4 rất đúng", "1 không bao giờ → 4 thường xuyên"
# (tên cột GSS, ý nghĩa, nhóm, loại, thang sau khi làm sạch, mã thiếu, K). Có K: đảo thang bằng K - x để số lớn = nhiều hơn / tốt hơn
SPEC = [
    ("age", "Tuổi", FACT, "Số", "tuổi, 18–89 (89 = từ 89 trở lên)", (98, 99), None),
    ("educ", "Số năm đi học", FACT, "Số", "năm", (98, 99), None),
    ("realrinc", "Thu nhập cá nhân, quy về giá năm 1986", FACT, "Số", "USD/năm", (0,), None),
    ("hrs1", "Số giờ làm tuần trước", FACT, "Số", "giờ (89 = từ 89 trở lên)", (-1, 98, 99), None),
    ("yearsjob", "Thâm niên ở việc hiện tại", FACT, "Số", "năm", (98, 99), None),
    ("moredays", "Số ngày mỗi tháng làm thêm giờ", FACT, "Số", "ngày", (98, 99), None),
    ("localnum", "Quy mô nơi làm việc", FACT, "Thứ bậc", "1 (1–9 người) → 7 (từ 2.000)", (8, 9), None),
    ("wrkhome", "Mức độ làm việc tại nhà", FACT, "Thứ bậc", "1 (không) → 6 (chủ yếu ở nhà)", (8, 9), None),
    ("chngtme", "Được đổi giờ bắt đầu, kết thúc", FACT, "Thứ bậc", FREQ, (8, 9), 5),
    ("mustwork", "Bị bắt buộc làm thêm giờ", FACT, "Nhị phân", "0 không, 1 có", (8, 9), 2),
    ("secondwk", "Có công việc thứ hai", FACT, "Nhị phân", "0 không, 1 có", (8, 9), 2),
    ("laidoff", "Bị cho nghỉ việc trong năm qua", FACT, "Nhị phân", "0 không, 1 có", (8, 9), 2),
    ("wrkstat", "Toàn thời gian / bán thời gian / tạm vắng", FACT, "Định danh", "1 toàn thời gian, 2 bán thời gian, 3 tạm vắng", (8, 9), None),
    ("wrkgovt", "Làm cho nhà nước / tư nhân", FACT, "Định danh", "1 nhà nước, 2 tư nhân", (8, 9), None),
    ("wrktype", "Hình thức thuê (biên chế, thời vụ, qua môi giới...)", FACT, "Định danh", "1 tự do / tư vấn độc lập, 2 gọi thì làm, 3 qua công ty môi giới, 4 người của nhà thầu, 5 nhân viên chính thức", (8, 9), None),
    ("wrksched", "Ca làm việc", FACT, "Định danh", "1 ngày, 2 chiều, 3 đêm, 4 ca tách, 5 thất thường, 6 xoay ca", (8, 9), None),
    ("satjob1", "Mức hài lòng chung với công việc", FEEL, "Thứ bậc", "1 rất không hài lòng → 4 rất hài lòng", (8, 9), 5),
    ("proudemp", "Tự hào về nơi làm việc", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("trustman", "Tin tưởng ban quản lý", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("respect", "Được tôn trọng", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("safehlth", "Điều kiện an toàn, sức khỏe tốt", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("learnnew", "Việc đòi hỏi học điều mới", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("workfast", "Phải làm rất nhanh", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("workdiff", "Được làm nhiều việc khác nhau", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("overwork", "Quá nhiều việc để làm tốt", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("knowwhat", "Biết rõ được mong đợi gì", FEEL, "Thứ bậc", AGREE, (8, 9), 5),
    ("jobsecok", "Việc làm ổn định", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("fringeok", "Phúc lợi tốt", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("promteok", "Cơ hội thăng tiến tốt", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("promtefr", "Thăng tiến công bằng", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("opdevel", "Có cơ hội phát triển năng lực", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("wkfreedm", "Tự do quyết định cách làm", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("supcares", "Cấp trên quan tâm", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("suphelp", "Cấp trên giúp đỡ công việc", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("cowrkint", "Đồng nghiệp quan tâm", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("cowrkhlp", "Đồng nghiệp đáng tin cậy", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("hlpequip", "Đủ hỗ trợ và thiết bị", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("haveinfo", "Đủ thông tin để làm việc", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("wrktime", "Đủ thời gian để làm việc", FEEL, "Thứ bậc", TRUE_, (8, 9), 5),
    ("manvsemp", "Quan hệ quản lý - nhân viên", FEEL, "Thứ bậc", "1 rất tệ → 5 rất tốt", (8, 9), 6),
    ("wkpraise", "Làm tốt thì được khen", FEEL, "Thứ bậc", "1 không → 3 có", (8, 9), 4),
    ("fairearn", "Thu nhập so với mức xứng đáng", FEEL, "Thứ bậc", "1 thấp hơn nhiều → 5 cao hơn nhiều", (8, 9), None),
    ("wkdecide", "Được tham gia quyết định", FEEL, "Thứ bậc", FREQ, (8, 9), 5),
    ("toofewwk", "Thiếu người làm", FEEL, "Thứ bậc", FREQ, (8, 9), 5),
    ("famwkoff", "Khó xin nghỉ vì việc gia đình", FEEL, "Thứ bậc", "1 không khó → 4 rất khó", (8, 9), None),
    ("wkvsfam", "Công việc cản trở gia đình", FEEL, "Thứ bậc", FREQ, (8, 9), 5),
    ("stress", "Thấy công việc căng thẳng", FEEL, "Thứ bậc", "1 không bao giờ → 5 luôn luôn", (8, 9), 6),
    ("jobfind1", "Dễ tìm việc tương tự ở nơi khác", FEEL, "Thứ bậc", "1 không dễ → 3 rất dễ", (8, 9), 4),
]
```

> **Cần để ý:** Đoạn khai báo này không cần gõ tay. Gom toàn bộ thông tin làm sạch vào `SPEC` giúp hàm `clean()` rất ngắn và không bỏ sót cột nào.

### Bước 8. Tách nhóm cột và in bảng mô tả 48 đặc trưng

Tạo từ điển nhãn tiếng Việt `LABEL_VI` và ba danh sách `FACTS` (16 cột), `FEELS` (32 cột), `CATS` (4 cột định danh). Bảng mô tả có thêm dòng nhãn và cột 'Biết lúc dự đoán?'.

```python
LABEL_VI = {s[0]: s[1] for s in SPEC}
FACTS, FEELS = [s[0] for s in SPEC if s[2] == FACT], [s[0] for s in SPEC if s[2] == FEEL]
CATS = [s[0] for s in SPEC if s[3] == "Định danh"]
print(len(FACTS), "cột đặc điểm công việc +", len(FEELS), "cột hài lòng, cảm nhận")
KNOWN = {FACT: "Có", FEEL: "Có, nếu làm khảo sát"}
LABEL_ROW = ("trynewjb", "Khả năng tìm việc ở nơi khác trong 12 tháng tới (NHÃN)", "Nhãn", "Nhị phân", "1 có ý định (mã gốc 1, 2), 0 không (mã gốc 3)", "Không (cần dự đoán)")
with pd.option_context("display.max_rows", 60, "display.max_colwidth", None):
    display(pd.DataFrame([LABEL_ROW] + [(*s[:5], KNOWN[s[2]]) for s in SPEC],
                         columns=["Cột", "Ý nghĩa", "Nhóm", "Loại biến", "Đơn vị / thang (sau làm sạch)", "Biết lúc dự đoán?"]))
```

> **Cần để ý:** Mong đợi: `16 cột đặc điểm công việc + 32 cột hài lòng, cảm nhận`.

### Bước 9. Tạo nhãn nhị phân và tách train / test phân tầng

Gộp `1` (*Very likely*) và `2` (*Somewhat likely*) thành `1` (có ý định), `3` (*Not at all likely*) thành `0`. Tách 80/20 phân tầng theo cặp **(năm khảo sát, nhãn)** để tỷ lệ nhãn cân đều giữa 6 năm.

```python
y_all = raw["trynewjb"].isin([1, 2]).astype(int)                   # 1 "rất có thể", 2 "có thể" -> có ý định; 3 "không hề" -> không
idx_train, idx_test = train_test_split(raw.index, test_size=.2, random_state=RANDOM_STATE, stratify=raw["year"].astype(int).astype(str) + "_" + y_all.astype(str))
raw_train = raw.loc[idx_train]
print("Train:", len(idx_train), "người | Test:", len(idx_test), "người")
print(f"Tỷ lệ có ý định: train {y_all[idx_train].mean():.1%}, test {y_all[idx_test].mean():.1%}")
```

> **Cần để ý:** Mong đợi: train `6.420` người, test `1.605` người, cả hai đều `41,2%` có ý định. Từ đây Phần 2 chỉ dùng `raw_train`.

## Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train)

### Bước 10. Đếm ô thiếu và kiểm tra giá trị lạ

Bản GSS này ghi 'không biết / từ chối / không áp dụng' bằng mã khuyết riêng của Stata. Pandas đọc các mã đó thành `NaN`, nên đếm được thẳng bằng `isna()`. Ô này cũng đếm dòng trùng, người ghi 0 giờ làm và người có thâm niên dài hơn số tuổi trừ 14.

```python
spec_cols = [s[0] for s in SPEC]
print("Kiểu dữ liệu của 48 cột:", raw_train[spec_cols].dtypes.astype(str).value_counts().to_dict())
print("Dòng trùng (năm, mã phiếu):", int(raw_train.duplicated(["year", "id"]).sum()))
na_tbl = pd.DataFrame([{"Cột": c, "Ý nghĩa": vi, "Số ô thiếu (NaN)": int(raw_train[c].isna().sum()),
                        "Tỷ lệ": raw_train[c].isna().mean(), "Thiếu ở năm 2022": int(raw_train.loc[raw_train["year"] == 2022, c].isna().sum())}
                       for c, vi, _, _, _, _, _ in SPEC]).sort_values("Số ô thiếu (NaN)", ascending=False)
print("Tổng ô thiếu (NaN từ mã khuyết mở rộng Stata):", int(na_tbl["Số ô thiếu (NaN)"].sum()),
      f"= {na_tbl['Số ô thiếu (NaN)'].sum() / (len(raw_train) * len(SPEC)):.2%} tổng số ô | số người thiếu ít nhất một ô:",
      f"{raw_train[spec_cols].isna().any(axis=1).mean():.0%}")
print("hrs1 = 0:", int((raw_train["hrs1"] == 0).sum()), "người | yrs > age - 14:", int((raw_train["yearsjob"] > raw_train["age"] - 14).sum()))
na_tbl.head(8).round({"Tỷ lệ": 3})
```

> **Cần để ý:** Mong đợi: **3.337 ô thiếu** (1,08% số ô, rải trên 31% số người), nhiều nhất là thu nhập `realrinc` (`14,5%`). `wrkgovt` thiếu 246 ô, trong đó 220 ô là của năm 2022. Tệp cũ 1972–2014 thì khác: ô thiếu ghi bằng số `8, 9, 98, 99, 0, -1` nên `isna()` ra 0.

### Bước 11. Viết hàm clean(d) và áp dụng cho dữ liệu

Duyệt qua `SPEC`: giữ nguyên các ô `NaN`, đổi nốt mã thiếu kiểu cũ thành `NaN` nếu còn sót, rồi đảo chiều các cột có `K` (`out[c] = K - v`). Tách `X_train, X_test, y_train, y_test` theo đúng chỉ số đã chia.

```python
def clean(d):
    """Giữ NaN (mã khuyết Stata; lọc thêm mã thiếu cũ nếu còn); đảo thang để số lớn = nhiều hơn / tốt hơn."""
    out = pd.DataFrame(index=d.index)
    for c, _, _, _, _, miss, k in SPEC:
        v = d[c].astype(float)
        if c not in ("hrs1", "realrinc"):                          # bản Release 3a đã chuyển mã thiếu sang NaN; chỉ chặn đề phòng mã 8/9/98/99
            v = v.mask(v.isin(miss))
        out[c] = v if k is None else k - v
    return out

X, y = clean(raw), y_all
X_train, X_test, y_train, y_test = X.loc[idx_train], X.loc[idx_test], y[idx_train], y[idx_test]
```

> **Cần để ý:** Bước chặn mã thiếu chỉ để đề phòng: ở tệp mới không còn mã nào. Không xóa dòng (sẽ mất 31% số người); thay vào đó để `SimpleImputer` trong pipeline điền từ phần huấn luyện.

### Bước 12. Kiểm chứng tự động kết quả làm sạch bằng assert

Xác nhận số dòng không đổi, số `NaN` trước và sau bằng nhau (3.337), mọi biến thứ bậc và nhị phân nằm gọn trong thang hợp lệ, và phép đảo thang đúng chiều. Dòng cuối đếm người có thâm niên dài hơn số tuổi trừ 14.

```python
# Kiểm chứng: số dòng giữ nguyên, số ô thiếu không đổi, giá trị nằm trong thang, thang đảo đúng chiều
assert len(X) == len(raw) and X_train.isna().sum().sum() == raw_train[[s[0] for s in SPEC]].isna().sum().sum()
scale, binary = X[[s[0] for s in SPEC if s[3] == "Thứ bậc"]], X[["mustwork", "secondwk", "laidoff"]]
assert scale.min().eq(1).all() and scale.max().max() == 7 and scale.drop(columns=["localnum", "wrkhome"]).max().max() == 5
assert (binary.isin([0, 1]) | binary.isna()).all().all() and X["age"].dropna().between(18, 89).all()
assert (X.loc[raw["satjob1"] == 1, "satjob1"] == 4).all() and (X.loc[raw["stress"] == 1, "stress"] == 5).all()
print("Thâm niên dài hơn (tuổi - 14):", int((X_train["yearsjob"] > X_train["age"] - 14).sum()), "người")
```

> **Cần để ý:** Mọi `assert` đều qua nghĩa là không còn mã lạ kiểu 8/9/99 lẫn vào điểm hài lòng hay tuổi. Có 5 người khai thâm niên khó tin như vậy; bài chỉ báo cáo, không xóa.

### Bước 13. Bảng đối chiếu trước và sau khi làm sạch (train)

In bảng trước/sau để xác nhận không mất dữ liệu: số dòng (6.420) và số ô thiếu (3.337) không đổi, `satjob1` lớn nhất là 4, `hrs1` nhỏ nhất là 0, `age` lớn nhất là 89.

```python
pd.DataFrame({"Trước": [len(raw_train), int(raw_train[[s[0] for s in SPEC]].isna().sum().sum()), raw_train["satjob1"].max(), raw_train["hrs1"].min(), raw_train["age"].max()],
              "Sau": [len(X_train), int(X_train.isna().sum().sum()), X_train["satjob1"].max(), X_train["hrs1"].min(), X_train["age"].max()]},
             index=["Số dòng (train)", "Ô thiếu (NaN)", "satjob1 lớn nhất", "hrs1 nhỏ nhất", "age lớn nhất"])
```

> **Cần để ý:** Thứ thật sự thay đổi ở bước này là **chiều** của thang đo, nên bảng trước/sau trông giống nhau. Với tệp cũ, nếu không làm sạch thì người từ chối trả lời (mã 9) sẽ bị hiểu nhầm là 'cực kỳ không hài lòng' (thang gốc: 1 là rất hài lòng, 4 là rất không hài lòng).

### Bước 14. Thống kê mô tả các biến số trên train

Xem trung bình, trung vị, tứ phân vị và cực trị của 6 cột số liên tục (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`), rồi mức nhiều người chọn nhất của 42 cột còn lại.

```python
display(X_train[["age", "educ", "realrinc", "hrs1", "yearsjob", "moredays"]].describe().T.round(1))
shares = {s[0]: X_train[s[0]].value_counts(normalize=True) for s in SPEC if s[3] != "Số"}
with pd.option_context("display.max_colwidth", None):
    display(pd.DataFrame([(s[0], s[1], s[3], s[4], int(shares[s[0]].index[0]), f"{shares[s[0]].iloc[0]:.0%}") for s in SPEC if s[0] in shares],
                         columns=["Cột", "Ý nghĩa", "Loại biến", "Thang (sau làm sạch)", "Mức nhiều người chọn nhất", "Tỷ lệ"]))
```

> **Cần để ý:** Chú ý `realrinc` (quy về giá USD năm 1986) lệch phải mạnh: trung vị ~18.476, max ~234.367.

### Bước 15. Biểu đồ phân phối nhãn qua 6 năm và trọng số khảo sát

Vẽ biểu đồ cột chồng ngang 100% cho 3 mức trả lời gốc qua 6 năm, đồng thời so sánh tỷ lệ nhãn có và không dùng trọng số khảo sát `wtssps` (trọng số cũ `wtssall` không có cho năm 2022).

```python
lab = pd.crosstab(raw_train["year"].astype(int), raw_train["trynewjb"].map({1: "Rất có thể", 2: "Có thể", 3: "Không hề"}), normalize="index")[["Rất có thể", "Có thể", "Không hề"]]
fig, ax = plt.subplots(figsize=(8.5, 2.8)); left = np.zeros(len(lab))
for col, c in zip(lab, [ORANGE, "#f4b08f", "#c9c8c3"]):
    ax.barh(lab.index.astype(str), lab[col], left=left, color=c, edgecolor="white", linewidth=2, height=.7, label=col)
    for i, v in enumerate(lab[col]): ax.text(left[i] + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=9)
    left += lab[col].to_numpy()
ax.invert_yaxis(); ax.set(title="Khả năng nỗ lực tìm việc ở nơi khác trong năm tới (train)", xlim=(0, 1), xticks=[]); ax.grid(False)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, -.05)); fig.tight_layout(); plt.show()
w = raw_train["wtssps"]
print(f"Tỷ lệ có ý định: không trọng số {y_train.mean():.1%} | có trọng số khảo sát {np.average(y_train, weights=w):.1%}")
```

> **Cần để ý:** Tỷ lệ có ý định khá ổn định (40–44%) suốt 6 năm, kể cả 2022; chênh lệch do trọng số nhỏ (`41,2%` vs `42,0%`).

### Bước 16. Biểu đồ theo mức hài lòng chung và thâm niên

Định nghĩa hàm tiện ích `rate(groups)` rồi vẽ hai biểu đồ cột cho hai biến có quan hệ thô mạnh nhất: `satjob1` và `yearsjob`.

```python
def rate(groups):
    return y_train.groupby(groups, observed=True).agg(["mean", "size"])

fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.8), sharey=True)
sat = rate(X_train["satjob1"].map({1: "1. Rất không", 2: "2. Không lắm", 3: "3. Khá hài lòng", 4: "4. Rất hài lòng"}))
ten = rate(pd.cut(X_train["yearsjob"], [0, .9, 3, 5, 10, 20, 80], labels=["dưới 1", "1–3", "4–5", "6–10", "11–20", "trên 20"]))
for ax, t, title, xl in [(axes[0], sat, "Theo mức hài lòng chung", ""), (axes[1], ten, "Theo thâm niên ở việc hiện tại", "năm")]:
    ax.bar(t.index.astype(str), t["mean"], color=BLUE, width=.7)
    for i, (m, n) in enumerate(zip(t["mean"], t["size"])): ax.text(i, m + .028, f"{m:.0%}\n(n={n})", ha="center", fontsize=8.5, zorder=3, bbox={"fc": "white", "ec": "none", "pad": .5})
    ax.axhline(y_train.mean(), color="#444", lw=1, ls="--"); ax.set(title=title, xlabel=xl, ylim=(0, 1.1)); ax.grid(axis="x", visible=False)
axes[0].set_ylabel("tỷ lệ có ý định đổi việc"); axes[1].text(5.45, y_train.mean() + .015, "trung bình", ha="right", fontsize=8.5)
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Theo `satjob1`: giảm từ **87,5%** xuống **22,3%**. Theo `yearsjob`: giảm từ **56%** (dưới 1 năm) xuống **12%** (trên 20 năm).

### Bước 17. Tính chênh lệch tỷ lệ ở 31 câu hỏi cảm nhận khác

Với mỗi câu trong `FEELS` (trừ `satjob1`), tính tỷ lệ có ý định đổi việc ở mức điểm thấp nhất và cao nhất của thang, kèm cỡ mẫu `n thấp`, `n cao`.

```python
ends = []
for c in FEELS:
    if c != "satjob1":
        lo, hi = X_train[c].min(), X_train[c].max()
        ends.append((LABEL_VI[c], y_train[X_train[c] == lo].mean(), y_train[X_train[c] == hi].mean(), int((X_train[c] == lo).sum()), int((X_train[c] == hi).sum())))
ends = pd.DataFrame(ends, columns=["Câu hỏi", "Mức thấp nhất", "Mức cao nhất", "n thấp", "n cao"]).set_index("Câu hỏi")
ends["Chênh"] = ends["Mức cao nhất"] - ends["Mức thấp nhất"]
top = ends.loc[ends["Chênh"].abs().sort_values().index[-14:]]
```

> **Cần để ý:** Phải in kèm cỡ mẫu `n thấp`, `n cao` để tránh kết luận vội ở những đầu mút có quá ít người.

### Bước 18. Biểu đồ quả tạ 14 câu hỏi có chênh lệch lớn nhất

Vẽ biểu đồ dumbbell thể hiện khoảng cách từ nhóm chấm thấp nhất (cam) đến nhóm chấm cao nhất (xanh).

```python
fig, ax = plt.subplots(figsize=(9.5, 5.2)); pos = np.arange(len(top))
ax.hlines(pos, top["Mức thấp nhất"], top["Mức cao nhất"], color="#c9c8c3", lw=2, zorder=1)
ax.scatter(top["Mức thấp nhất"], pos, color=ORANGE, s=60, zorder=2, label="Người chọn mức thấp nhất của thang"); ax.scatter(top["Mức cao nhất"], pos, color=BLUE, s=60, zorder=2, label="Người chọn mức cao nhất")
ax.axvline(y_train.mean(), color="#444", lw=1, ls="--"); ax.set_yticks(pos, top.index)
ax.set(title="14 câu hỏi có chênh lệch lớn nhất (train)", xlabel="tỷ lệ có ý định đổi việc", xlim=(0, 1)); ax.grid(axis="y", visible=False)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.4, -.11), ncol=2); fig.tight_layout(); plt.show()
top.iloc[::-1].round(2)
```

> **Cần để ý:** Đứng đầu là **Tự hào về nơi làm việc** (79% vs 25%), **Việc làm ổn định** (74% vs 31%), và nhiều câu về **cấp trên / quản lý**.

### Bước 19. Biểu đồ theo tuổi và thu nhập, tách theo mức hài lòng

Kiểm tra xem tuổi và thu nhập còn liên quan tới ý định nghỉ việc **bên trong** từng nhóm hài lòng hay không, kèm tương quan Spearman giữa tuổi và thâm niên (`0,45`), giữa tuổi và thu nhập (`0,22`).

```python
fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.8))
two = pd.DataFrame({"y": y_train, "age": pd.cut(X_train["age"], [17, 29, 39, 49, 59, 90], labels=["18–29", "30–39", "40–49", "50–59", "từ 60"]),
                    "sat": np.where(X_train["satjob1"] == 4, "Rất hài lòng", "Chưa rất hài lòng"), "inc": pd.qcut(X_train["realrinc"], 5, labels=["thấp nhất", "2", "3", "4", "cao nhất"])}).loc[X_train["satjob1"].notna()]
for ax, k, t, xl in [(axes[0], "age", "Theo tuổi, tách theo mức hài lòng", "tuổi"), (axes[1], "inc", "Theo thu nhập, tách theo mức hài lòng", "nhóm thu nhập (mỗi nhóm 20%)")]:
    m = two.groupby([k, "sat"], observed=True)["y"].mean().unstack()
    for col, c in [("Chưa rất hài lòng", ORANGE), ("Rất hài lòng", BLUE)]: ax.plot(m.index.astype(str), m[col], color=c, lw=2, marker="o", ms=7, label=col)
    ax.set(title=t, xlabel=xl, ylim=(0, .85)); ax.legend(frameon=False)
    display(m.round(2).T)
axes[0].set_ylabel("tỷ lệ có ý định đổi việc"); fig.tight_layout(); plt.show()
print("Tương quan Spearman: tuổi - thâm niên", round(X_train["age"].corr(X_train["yearsjob"], method="spearman"), 2),
      "| tuổi - thu nhập", round(X_train["age"].corr(X_train["realrinc"], method="spearman"), 2))
```

> **Cần để ý:** Hai đường gần song song ở cả tuổi lẫn thu nhập: nhóm đặc điểm công việc bổ sung thông tin thật sự ngoài mức hài lòng.

## Phần 3. Mô hình học máy

### Bước 20. Ngưỡng chi phí, ba bộ đặc trưng và StratifiedKFold

Giả định bỏ sót người có ý định nghỉ đắt gấp 2 lần báo nhầm ⇒ ngưỡng tối ưu lý thuyết `1 / (1 + 2) = 1/3` (không dò trên dữ liệu). Thiết lập 3 bộ đặc trưng (`FACTS`, `FEELS`, cả hai) và CV 5 fold phân tầng.

```python
THRESHOLD = 1 / 3
SETS = {"Đặc điểm công việc": FACTS, "Hài lòng, cảm nhận": FEELS, "Cả hai": FACTS + FEELS}
cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
```

> **Cần để ý:** Câu hỏi vấn đáp kinh điển: 'sao chọn ngưỡng 1/3 mà không phải 0,5?' — suy thẳng từ tỷ lệ chi phí 2:1.

### Bước 21. Hàm dựng Pipeline, hàm độ đo và hàm đánh giá CV

Điền trung vị + chuẩn hóa cho biến số/thứ bậc; điền giá trị hay gặp nhất + one-hot cho 4 biến định danh. Độ đo chính để chọn mô hình là **AUC** (không phụ thuộc ngưỡng).

```python
def make_pipeline(model, features):
    cat = [f for f in features if f in CATS]; num = [f for f in features if f not in CATS]
    prep = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore"))]), cat)])
    return Pipeline([("prep", prep), ("model", model)])

def scores(t, p, thr=THRESHOLD):
    k = (np.asarray(p) >= thr).astype(int)
    return {"AUC": roc_auc_score(t, p), "accuracy": accuracy_score(t, k), "recall": recall_score(t, k), "precision": precision_score(t, k, zero_division=0), "F1": f1_score(t, k)}

def cv_eval(pipe, features, thr=THRESHOLD):
    rows = []
    for a, b in cv.split(X_train, y_train):
        m = clone(pipe).fit(X_train[features].iloc[a], y_train.iloc[a])
        rows.append(scores(y_train.iloc[b], m.predict_proba(X_train[features].iloc[b])[:, 1], thr))
    return pd.DataFrame(rows)
```

> **Cần để ý:** Dùng `clone(pipe)` trong từng fold để tiền xử lý luôn được fit lại sạch từ `iloc[a]`.

### Bước 22. So sánh 11 ứng viên bằng kiểm tra chéo

Gồm 2 mốc so sánh (lớp đông nhất; chỉ 1 câu `satjob1`) và 3 mô hình (`Logistic`, `Rừng ngẫu nhiên`, `Boosting`) × 3 bộ đặc trưng.

```python
MODELS = {"Logistic": LogisticRegression(max_iter=2000), "Rừng ngẫu nhiên": RandomForestClassifier(300, min_samples_leaf=5, n_jobs=-1, random_state=RANDOM_STATE),
          "Boosting": HistGradientBoostingClassifier(random_state=RANDOM_STATE)}

candidates = {("Ngây thơ: lớp đông nhất", "–"): (make_pipeline(DummyClassifier(strategy="most_frequent"), ["satjob1"]), ["satjob1"]),
              ("Chỉ 1 câu hài lòng (logistic)", "–"): (make_pipeline(LogisticRegression(), ["satjob1"]), ["satjob1"])}
for fs, feats in SETS.items():
    for name, model in MODELS.items():
        candidates[(name, fs)] = (make_pipeline(model, feats), feats)
cv_res = {k: cv_eval(*v) for k, v in candidates.items()}
cv_table = pd.DataFrame([{"Mô hình": k[0], "Đặc trưng": k[1], **r.mean(), "AUC_std": r["AUC"].std()} for k, r in cv_res.items()])
print("Độ chính xác khi luôn đoán lớp đông nhất:", round(1 - y_train.mean(), 3), "| các cột còn lại tính ở ngưỡng 1/3")
cv_table.round(3)
```

> **Cần để ý:** Mong đợi: mốc 1 câu hỏi (`0,708`) gần ngang 16 cột đặc điểm công việc (`0,712`); ghép cả hai lên **`0,805–0,809`** (Logistic ngang Rừng ngẫu nhiên).

### Bước 23. Biểu đồ AUC kiểm tra chéo

Bỏ mốc đoán bừa (0,5) rồi vẽ chấm kèm thanh sai số ± 1 độ lệch chuẩn giữa 5 fold.

```python
s = cv_table[cv_table["Mô hình"] != "Ngây thơ: lớp đông nhất"].sort_values("AUC")
fig, ax = plt.subplots(figsize=(9.5, 4.2))
ax.errorbar(s["AUC"], np.arange(len(s)), xerr=s["AUC_std"], fmt="none", ecolor="#8a8984", capsize=3, lw=1.5, zorder=1)
ax.scatter(s["AUC"], np.arange(len(s)), s=70, color=[GRAY if f == "–" else BLUE for f in s["Đặc trưng"]], zorder=2)
for i, (v, sd) in enumerate(zip(s["AUC"], s["AUC_std"])): ax.text(v + sd + .004, i, f"{v:.3f}", va="center", fontsize=9)
ax.set_yticks(np.arange(len(s)), [m if f == "–" else f"{m} ({f})" for m, f in zip(s["Mô hình"], s["Đặc trưng"])])
ax.set(title="AUC kiểm tra chéo (vạch: ± 1 độ lệch chuẩn giữa 5 fold; đoán bừa = 0,5)", xlabel="AUC", xlim=(.6, .85)); ax.grid(axis="y", visible=False)
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Chênh lệch giữa Rừng ngẫu nhiên và Logistic khi dùng cả hai bộ chỉ `0,001`, nhỏ hơn nhiều độ lệch chuẩn giữa các fold.

### Bước 24. Tinh chỉnh siêu tham số Logistic và Boosting

Dùng `RandomizedSearchCV` tối ưu `roc_auc` trên bộ `Cả hai` (48 cột): 15 giá trị `C` cho Logistic và 25 tổ hợp cho Boosting.

```python
ALL = SETS["Cả hai"]
searches = {
    "Logistic": RandomizedSearchCV(make_pipeline(LogisticRegression(max_iter=2000), ALL), {"model__C": loguniform(1e-3, 10)}, n_iter=15, scoring="roc_auc", cv=cv, random_state=RANDOM_STATE, n_jobs=4),
    "Boosting": RandomizedSearchCV(make_pipeline(HistGradientBoostingClassifier(random_state=RANDOM_STATE), ALL),
        {"model__learning_rate": loguniform(.01, .2), "model__max_iter": randint(60, 300), "model__max_leaf_nodes": randint(3, 24), "model__min_samples_leaf": randint(10, 80),
         "model__l2_regularization": loguniform(1e-3, 10)}, n_iter=25, scoring="roc_auc", cv=cv, random_state=RANDOM_STATE, n_jobs=4)}
```

> **Cần để ý:** Hai tìm kiếm đều dùng đúng cùng 5 fold `cv` để so sánh công bằng.

### Bước 25. Chạy tinh chỉnh và so sánh trước/sau

Chạy lần lượt hai `RandomizedSearchCV`, thêm vào `candidates` / `cv_res` và in bảng AUC mặc định vs tinh chỉnh.

```python
rows = []
for name, sr in searches.items():
    sr.fit(X_train[ALL], y_train)
    key = (name + " (tinh chỉnh)", "Cả hai")
    best_est = sr.best_estimator_; assert isinstance(best_est, Pipeline)
    candidates[key] = (best_est, ALL); cv_res[key] = cv_eval(best_est, ALL)
    rows.append({"Mô hình": name, "AUC mặc định": cv_res[(name, "Cả hai")]["AUC"].mean(), "AUC tinh chỉnh": cv_res[key]["AUC"].mean(),
                 "Siêu tham số": {k.replace("model__", ""): (round(float(v), 4) if isinstance(v, float) else int(v)) for k, v in sr.best_params_.items()}})
with pd.option_context("display.max_colwidth", None): display(pd.DataFrame(rows).round(4))
```

> **Cần để ý:** Mong đợi: logistic chọn **phạt mạnh hơn mặc định** (`C ≈ 0,0071`); boosting chọn **học chậm với nhiều cây nhỏ** (tốc độ 0,0181, 275 cây, tối đa 13 lá; khoảng dò chỉ có 3–23 lá). Boosting tinh chỉnh đạt **`0,8109`**, Logistic tinh chỉnh `0,8105`.

### Bước 26. Chọn mô hình cuối theo quy tắc đặt trước

Quy tắc: tìm mô hình có AUC CV cao nhất; nếu Logistic kém nó không quá 1 sai số chuẩn thì chọn Logistic vì dễ giải thích.

```python
auc = {k: r["AUC"].mean() for k, r in cv_res.items()}
best = max(auc, key=lambda k: auc[k]); se = cv_res[best]["AUC"].std() / np.sqrt(5)
logit = max([k for k in auc if k[0].startswith("Logistic")], key=lambda k: auc[k])
FINAL = logit if auc[logit] >= auc[best] - se else best
fmt_k = lambda k: f"{k[0]} — bộ {k[1]}"
gap = auc[best] - auc[logit]
ly_do = " (chênh <= 1 sai số chuẩn nên ưu tiên mô hình đơn giản hơn)" if FINAL == logit and gap <= se and best != logit else ""
print("1. Chọn mô hình trên tập train (kiểm tra chéo 5 fold):")
print(f"   - AUC cao nhất:      {fmt_k(best)}: {auc[best]:.4f} (sai số chuẩn {se:.4f})")
print(f"   - Logistic tốt nhất: {fmt_k(logit)}: {auc[logit]:.4f} (kém {gap:.4f}, tính từ số chưa làm tròn)")
print(f"   => Chọn: {fmt_k(FINAL)}{ly_do}")
final, FEATS = candidates[FINAL]
final = clone(final).fit(X_train[FEATS], y_train)
```

> **Cần để ý:** Boosting tinh chỉnh đứng đầu (`0,8109`), nhưng Logistic chỉ kém `0,0003` (tính từ số chưa làm tròn), nhỏ hơn 1 sai số chuẩn (`0,0062`), nên quy tắc chọn Logistic.

### Bước 27. Chấm một lần trên tập test và tính chi phí/người

Tính xác suất trên `X_test` cho mô hình đã chọn và mốc 1 câu hỏi, rồi so sánh ngưỡng 1/3, ngưỡng 0,5 và mô hình ngây thơ kèm chi phí `2 × bỏ sót + 1 × báo nhầm`.

```python
one_pipe, one_f = candidates[("Chỉ 1 câu hài lòng (logistic)", "–")]
p_test = final.predict_proba(X_test[FEATS])[:, 1]
p_one = clone(one_pipe).fit(X_train[one_f], y_train).predict_proba(X_test[one_f])[:, 1]
res_test = pd.DataFrame({"Mô hình chọn, ngưỡng 1/3": scores(y_test, p_test), "Mô hình chọn, ngưỡng 0,5": scores(y_test, p_test, .5),
                         "Chỉ 1 câu hài lòng, ngưỡng 1/3": scores(y_test, p_one), "Chỉ 1 câu hài lòng, ngưỡng 0,5": scores(y_test, p_one, .5),
                         "Ngây thơ: luôn đoán không": scores(y_test, np.zeros(len(y_test)))}).T
k_test = (p_test >= THRESHOLD).astype(int)
cost = lambda k, y=y_test: (2 * ((k == 0) & (y == 1)).sum() + ((k == 1) & (y == 0)).sum()) / len(y)
res_test["Chi phí/người"] = [cost(k_test), cost((p_test >= .5).astype(int)), cost((p_one >= THRESHOLD).astype(int)), cost((p_one >= .5).astype(int)), cost(np.zeros(len(y_test)))]
print("\n2. Mốc chi phí phụ trên tập test (bỏ sót = 2, báo nhầm = 1):")
print(f"   - Báo động tất cả mọi người: {cost(np.ones(len(y_test))):.3f}/người (để so với cột 'Chi phí/người' ở bảng dưới)")
res_test.round(3)
```

> **Cần để ý:** Mong đợi: AUC test **`0,794`** (CV `0,8105`); ở ngưỡng 1/3, chi phí **`0,368`**/người (thấp hơn nhiều so với `0,443` ở ngưỡng 0,5 dù accuracy thấp hơn).

### Bước 28. Biểu đồ ma trận nhầm lẫn và hiệu chuẩn xác suất

Kiểm tra số người bắt được/bỏ sót/báo nhầm trên tập test, vẽ đường cong hiệu chuẩn (`calibration_curve`) và đối chiếu xác suất trung bình với 3 mức trả lời gốc.

```python
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4))
cm = confusion_matrix(y_test, k_test); share = cm / cm.sum(1, keepdims=True)
axes[0].imshow(share, cmap="Blues", vmin=0, vmax=1.2); axes[0].grid(False)
for i in range(2):
    for j in range(2): axes[0].text(j, i, f"{cm[i, j]}\n({share[i, j]:.0%})", ha="center", va="center", fontsize=12, color="white" if share[i, j] > .65 else "#222")
axes[0].set(title="Ma trận nhầm lẫn (test, ngưỡng 1/3)", xticks=[0, 1], yticks=[0, 1], xticklabels=["Đoán: không", "Đoán: có"], yticklabels=["Thật: không", "Thật: có"])
obs, pred = calibration_curve(y_test, p_test, n_bins=8, strategy="quantile")
axes[1].plot([0, 1], [0, 1], color="#444", lw=1, ls="--"); axes[1].plot(pred, obs, color=BLUE, lw=2, marker="o", ms=7)
axes[1].set(title="Độ khớp giữa xác suất dự đoán và tỷ lệ thật (test)", xlabel="Xác suất mô hình đưa ra", ylabel="Tỷ lệ thật sự có ý định", xlim=(0, 1), ylim=(0, 1))
fig.tight_layout(); plt.show()
print("Kiểm tra xác suất mô hình đưa ra theo 3 mức trả lời gốc (trên tập test):")
print('(Kỳ vọng: "Rất có thể" > "Có thể" > "Không hề" — dù mô hình chỉ học nhãn 0/1)')
g = pd.Series(p_test, index=y_test.index).groupby(
    raw.loc[idx_test, "trynewjb"].map({1: "1. Rất có thể", 2: "2. Có thể", 3: "3. Không hề"})
).agg(["mean", "size"])
pd.DataFrame({
    "Câu trả lời gốc": g.index,
    "Xác suất dự đoán trung bình": g["mean"].round(2),
    "Số người": g["size"].astype(int),
}).reset_index(drop=True)
```

> **Cần để ý:** Xác suất trung bình đúng thứ tự: `0,62` (*rất có thể*) > `0,51` (*có thể*) > `0,31` (*không hề*), dù mô hình chỉ học 2 lớp.

## Phần 4. Kiểm chứng và giải thích

### Bước 29. Bootstrap 2.000 lần trên tập test

Lấy mẫu lại từng người (2.000 lần) và so mô hình đã chọn với mốc 1 câu hỏi trên **cùng** các mẫu lấy lại để có khoảng tin cậy của chênh lệch AUC. Chi phí/người cũng được tính lại ở mỗi lần rút.

```python
rng = np.random.default_rng(RANDOM_STATE); t = y_test.to_numpy(); boot = []
for _ in range(2000):
    i = rng.integers(0, len(t), len(t)); a, b = scores(t[i], p_test[i]), scores(t[i], p_one[i])
    boot.append({**a, "Chi phí/người": cost(k_test[i], t[i]), "AUC hơn mốc 1 câu hài lòng": a["AUC"] - b["AUC"]})
boot = pd.DataFrame(boot); point = {**scores(t, p_test), "Chi phí/người": cost(k_test), "AUC hơn mốc 1 câu hài lòng": roc_auc_score(t, p_test) - roc_auc_score(t, p_one)}
pd.DataFrame({"Ước lượng": point, "Cận dưới 95%": boot.quantile(.025), "Cận trên 95%": boot.quantile(.975)}).loc[list(point)].round(3)
```

> **Cần để ý:** Mong đợi: AUC `[0,771; 0,815]`; chi phí/người `0,368` (`[0,338; 0,398]`); hơn mốc 1 câu hỏi **`+0,100`** (`[0,080; 0,120]`, không chứa 0).

### Bước 30. Hàm tính độ quan trọng hoán vị theo nhóm cột

Hàm `drop_in_auc` xáo trộn một cột (hoặc cả nhóm cột) trên phần kiểm tra của 5 fold (chỉ dùng `train`) rồi đo mức giảm của AUC.

```python
def drop_in_auc(groups, repeats=5):
    rng = np.random.default_rng(RANDOM_STATE); out = []
    for a, b in cv.split(X_train, y_train):
        m = clone(final).fit(X_train[FEATS].iloc[a], y_train.iloc[a]); V, t = X_train[FEATS].iloc[b], y_train.iloc[b]
        base = roc_auc_score(t, m.predict_proba(V)[:, 1]); row = {}
        for g, cols in groups.items():
            d = []
            for _ in range(repeats):
                W = V.copy(); W[cols] = V[cols].to_numpy()[rng.permutation(len(V))]; d.append(base - roc_auc_score(t, m.predict_proba(W)[:, 1]))
            row[g] = np.mean(d)
        out.append(row)
    return pd.DataFrame(out)
```

> **Cần để ý:** Xáo cả nhóm cùng lúc giúp khắc phục vấn đề đa cộng tuyến giữa các câu hỏi cảm nhận giống nhau.

### Bước 31. 12 đặc trưng quan trọng nhất và tỷ số odds

Vẽ biểu đồ cột ngang kèm ± 1 độ lệch chuẩn giữa 5 fold; vì mô hình cuối là Logistic nên in thêm `exp(coef)` (tỷ số odds khi tăng 1 độ lệch chuẩn).

```python
imp = drop_in_auc({c: [c] for c in FEATS}); order = imp.mean().sort_values(); top = order.index[-12:]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.barh([LABEL_VI[c] for c in top], order[top], xerr=imp.std()[top], color=BLUE, height=.65, error_kw={"ecolor": "#444", "capsize": 3, "lw": 1})
ax.set(title="12 đặc trưng quan trọng nhất (ngoài fold)", xlabel="AUC giảm khi xáo trộn cột (vạch: ± 1 độ lệch chuẩn giữa 5 fold)"); ax.grid(axis="y", visible=False)
fig.tight_layout(); plt.show()
if hasattr(final[-1], "coef_"):
    names = [n.split("__")[1] for n in final[0].get_feature_names_out()]
    coef = pd.Series(final[-1].coef_[0], names)
    display(pd.DataFrame({"AUC giảm": order[top], "Tỷ số odds khi tăng 1 độ lệch chuẩn": np.exp(coef.reindex(top))}).iloc[::-1].rename(index=LABEL_VI).round(3))
```

> **Cần để ý:** Đứng đầu là `satjob1` (odds 0,598), `yearsjob` (0,673), `age` (0,697), `jobsecok` (0,782), `jobfind1` (1,254). Chú ý `wrktime` có odds > 1 do cộng tuyến với `overwork`.

### Bước 32. Độ quan trọng theo nhóm biến và tác động khi bỏ tuổi

Xáo cả nhóm `FACTS` vs `FEELS`, đo AUC kiểm tra chéo nếu bỏ cột nhạy cảm `age`, và in tỷ lệ có ý định theo từng mức của `wrktime`.

```python
g = drop_in_auc({"Cả nhóm đặc điểm công việc": [c for c in FEATS if c in FACTS], "Cả nhóm hài lòng, cảm nhận": [c for c in FEATS if c in FEELS]})
no_age = [c for c in FEATS if c != "age"]
print("Tỷ lệ có ý định theo mức 'đủ thời gian để làm việc', từ thấp đến cao:", y_train.groupby(X_train["wrktime"]).mean().round(2).tolist())
print("AUC giảm khi xáo cả nhóm:", g.mean().round(3).to_dict())
print(f"AUC kiểm tra chéo: đủ cột {cv_eval(final, FEATS)['AUC'].mean():.4f} | bỏ tuổi {cv_eval(make_pipeline(clone(final[-1]), no_age), no_age)['AUC'].mean():.4f}")
```

> **Cần để ý:** Mong đợi: xáo nhóm cảm nhận giảm `0,184` (gần gấp đôi `0,102`); bỏ `age` chỉ giảm `0,8105 -> 0,8022`. Số liệu thô của `wrktime` là 58%, 45%, 41%, 39%: càng đủ thời gian thì càng ít muốn đi, ngược với dấu của hệ số ở Bước 31. Vì vậy không diễn giải riêng một hệ số.

### Bước 33. Phân tích lỗi: 10 người mô hình sai nặng nhất

Gộp nhãn thật, câu trả lời gốc, xác suất, quyết định dự đoán, năm và giới tính (`sex`, chỉ dùng để kiểm tra công bằng, không đưa vào mô hình) rồi in 10 trường hợp sai nặng nhất, 5 ca báo nhầm nặng nhất và tỷ lệ bỏ sót theo câu trả lời gốc.

```python
e = X_test.assign(Thật=y_test, Gốc=raw.loc[idx_test, "trynewjb"].map({1: "Rất có thể", 2: "Có thể", 3: "Không hề"}), p=p_test, Đoán=k_test, year=raw.loc[idx_test, "year"].astype(int), sex=raw.loc[idx_test, "sex"].map({1: "Nam", 2: "Nữ"}))
e["Sai"] = (e["p"] - e["Thật"]).abs()
view = ["Thật", "Gốc", "p", "age", "yearsjob", "satjob1", "proudemp", "trustman", "jobsecok", "jobfind1", "laidoff", "realrinc"]
display(e.sort_values("Sai", ascending=False).head(10)[view].round(2))
print("5 ca báo nhầm nặng nhất:"); display(e[e["Thật"] == 0].sort_values("p", ascending=False).head(5)[view].round(2))
print("Tỷ lệ bỏ sót theo câu trả lời gốc:", e[e["Thật"] == 1].groupby("Gốc")["Đoán"].apply(lambda s: round((s == 0).mean(), 3)).to_dict())
```

> **Cần để ý:** 9 người muốn đi dù rất hài lòng, đều từ 48 tuổi và đã làm từ 7 năm trở lên: nhìn qua phiếu trả lời thì họ rất giống người muốn ở lại; 1 người ở lại dù không hài lòng. Cả 5 ca báo nhầm nặng nhất đều mới làm từ 3 năm trở xuống. Người trả lời 'có thể' bị bỏ sót 20,7%, người trả lời 'rất có thể' 14,9%.

### Bước 34. Phân tích lỗi theo nhóm tuổi, giới tính, hài lòng, thâm niên, năm

Kiểm tra mô hình có bỏ sót hay báo nhầm lệch giữa các nhóm hay không.

```python
e["Nhóm tuổi"] = pd.cut(e["age"], [17, 29, 44, 59, 90], labels=["18–29", "30–44", "45–59", "Từ 60"])
e["Hài lòng"] = e["satjob1"].map({1: "1. Không hài lòng", 2: "1. Không hài lòng", 3: "2. Khá hài lòng", 4: "3. Rất hài lòng"})
e["Thâm niên"] = pd.cut(e["yearsjob"], [0, .9, 5, 80], labels=["Dưới 1 năm", "1–5 năm", "Trên 5 năm"])
def seg(d): return pd.Series({"n": len(d), "Tỷ lệ có ý định": d["Thật"].mean(), "Xác suất trung bình": d["p"].mean(), "Tỷ lệ bị báo động": d["Đoán"].mean(), "Bỏ sót": (d.loc[d["Thật"] == 1, "Đoán"] == 0).mean(),
                              "Báo nhầm": d.loc[d["Thật"] == 0, "Đoán"].mean(), "AUC": roc_auc_score(d["Thật"], d["p"])})
pd.concat({k: e.groupby(k, observed=True)[["Thật", "Đoán", "p"]].apply(seg) for k in ["sex", "Nhóm tuổi", "Hài lòng", "Thâm niên", "year"]}).round(2)
```

> **Cần để ý:** Nhóm 18–29 bị báo nhầm 69%; nhóm rất hài lòng bị bỏ sót 48%; nhóm từ 60 tuổi bị bỏ sót 59% (chỉ có 32 người có ý định). Nam và nữ gần như nhau: cùng bỏ sót 18%, AUC 0,80 và 0,79. Xác suất trung bình của từng nhóm tuổi sát tỷ lệ thật, nên lệch chủ yếu do dùng chung một ngưỡng.

### Bước 35. Kiểm tra rò rỉ dữ liệu và độ bền theo thời gian (năm 2022)

Chứng minh bằng `assert` không chứa cột nhãn/mã; cố ý tạo bản đảo của nhãn (`4 - trynewjb`, giống cột `trynwjbr` của tệp cũ) để thấy rò rỉ trông thế nào (AUC = 1,000); học từ 2002–2018 rồi chấm năm 2022. Chỉ dùng tập train.

```python
assert not {"trynewjb", "trynwjbr", "year", "id"} & set(FEATS)
leak = X_train[FEATS].assign(trynwjbr=4 - raw_train["trynewjb"])   # tạo lại bản đảo thang tương đương cột trynwjbr ở tệp QWL cũ
lk = make_pipeline(LogisticRegression(max_iter=2000), list(leak)); lk_p = cross_val_predict(lk, leak, y_train, cv=cv, method="predict_proba")[:, 1]
is22 = (raw_train["year"] == 2022).to_numpy()
p_mix = cross_val_predict(final, X_train[FEATS], y_train, cv=cv, method="predict_proba")[:, 1]
p_time = clone(final).fit(X_train[FEATS][~is22], y_train[~is22]).predict_proba(X_train[FEATS][is22])[:, 1]
pd.DataFrame({"Có cột rò rỉ đảo nhãn (kiểm tra chéo)": scores(y_train, lk_p), "Mô hình chọn (kiểm tra chéo)": scores(y_train, p_mix),
              "Chỉ chấm năm 2022, học trộn các năm": scores(y_train[is22], p_mix[is22]), "Chỉ chấm năm 2022, học 2002–2018": scores(y_train[is22], p_time)}).T.round(3)
```

> **Cần để ý:** Mong đợi: thêm bản đảo của nhãn thì mọi chỉ số lên `1,000`; học 2002–2018 dự đoán 2022 đạt AUC **`0,820`**, ngang trộn các năm (`0,819`).

## Phần 5. AI đương đại (5A): kiểm chứng số liệu và so sánh tác tử

### Bước 36. Tự tính lại và đối chiếu 9 con số của tác tử AI

Tác tử chạy trước đó, trên tệp cũ 2002–2014. Vì vậy ô này lấy riêng 4 đợt đó từ dữ liệu mới (đúng 5.079 người), chia lại train/test như bản cũ rồi tính lại 9 con số tác tử báo (`docs/agent_5a/ban_ghi_tac_tu.md`). Nếu còn tệp cũ `data/stata_qwl.zip` thì kiểm tra thêm `trynwjbr == 4 - trynewjb`.

```python
# Lưu ý: tác tử 5A (docs/agent_5a/) chạy trước đó trên tệp cũ data/stata_qwl.zip (4 năm 2002–2014, 5.079 người).
# Để kiểm chứng trung thực, ô này tính lại 9 con số trên đúng 4 đợt 2002–2014 lấy từ tệp mới; tệp cũ (nếu còn cạnh notebook) chỉ dùng để kiểm tra cột trynwjbr.
AI_CLAIMS = {"Số người làm thuê có câu trả lời hợp lệ": 5079, "Tỷ lệ có ý định": .4095, "Tỷ lệ ở nhóm rất hài lòng": .2227, "Tỷ lệ ở nhóm rất không hài lòng": .8883,
             "Trung vị tuổi": 41, "Tỷ lệ ở người làm dưới 1 năm": .5737, "Số người test (tệp cũ 2002–2014)": 1016, "AUC test, chỉ 1 câu hài lòng (2002–2014)": .713, "Tỷ lệ thiếu ở cột thu nhập (2002–2014)": .138}
raw_old = raw[raw["year"] <= 2014].copy()
y_old = raw_old["trynewjb"].isin([1, 2]).astype(int)
X_old = X.loc[raw_old.index]
i_tr_old, i_te_old = train_test_split(raw_old.index, test_size=.2, random_state=RANDOM_STATE, stratify=raw_old["year"].astype(int).astype(str) + "_" + y_old.astype(str))
p_one_old = clone(one_pipe).fit(X_old.loc[i_tr_old, one_f], y_old.loc[i_tr_old]).predict_proba(X_old.loc[i_te_old, one_f])[:, 1]
MINE = {"Số người làm thuê có câu trả lời hợp lệ": len(raw_old), "Tỷ lệ có ý định": y_old.mean(), "Tỷ lệ ở nhóm rất hài lòng": y_old[X_old["satjob1"] == 4].mean(),
        "Tỷ lệ ở nhóm rất không hài lòng": y_old[X_old["satjob1"] == 1].mean(), "Trung vị tuổi": X_old["age"].median(), "Tỷ lệ ở người làm dưới 1 năm": y_old[X_old["yearsjob"] < 1].mean(),
        "Số người test (tệp cũ 2002–2014)": len(i_te_old), "AUC test, chỉ 1 câu hài lòng (2002–2014)": roc_auc_score(y_old.loc[i_te_old], p_one_old), "Tỷ lệ thiếu ở cột thu nhập (2002–2014)": X_old["realrinc"].isna().mean()}
assert AI_CLAIMS.keys() == MINE.keys()
if os.path.exists("data/stata_qwl.zip"):
    with zipfile.ZipFile("data/stata_qwl.zip") as zq:
        gq = pd.read_stata(io.BytesIO(zq.read("NIOSH-QWL.dta")), convert_categoricals=False)
    gq.columns = gq.columns.str.lower()
    rq = gq[gq["year"].isin([2002, 2006, 2010, 2014]) & gq["trynewjb"].isin([1, 2, 3]) & (gq["wrkslf"] == 2)]
    print("Tệp cũ stata_qwl.zip — TRYNWJBR có đúng là bản đảo của TRYNEWJB không:", bool((rq["trynwjbr"] == 4 - rq["trynewjb"]).all()))
pd.DataFrame([{"Đại lượng (2002–2014)": k, "AI báo cáo": AI_CLAIMS[k], "Tự tính": round(float(v), 4), "Kết luận": "Khớp" if abs(AI_CLAIMS[k] - v) <= .00051 else "LỆCH"} for k, v in MINE.items()])
```

> **Cần để ý:** Mong đợi: `TRYNWJBR` đúng là bản đảo (`True`), khớp **9/9** con số. Thiếu tệp cũ thì chỉ mất dòng kiểm tra `TRYNWJBR`, bảng 9 con số vẫn chạy.

### Bước 37. Khai báo 36 cột phụ tác tử dùng (dữ liệu khai báo)

Tác tử dùng thêm 36 cột so với bài này (48 + 36 = 84), trong đó có 7 cột nhạy cảm `SENSITIVE` (chủng tộc, giới tính, hôn nhân, nơi sinh, cảm giác bị phân biệt đối xử). Ở tệp mới, ô thiếu đã là `NaN` nên chỉ cần lấy thẳng cột.

```python
# 36 cột phụ tác tử dùng (trên tệp mới 2002–2022, mã thiếu đã được Stata chuyển sang NaN)
SENSITIVE = ["race", "sex", "marital", "born", "wkracism", "wksexism", "wkageism"]
EXTRA_COLS = ["famvswk", "safetywk", "safefrst", "teamsafe", "prodctiv", "wksmooth", "trdunion", "condemnd", "health1", "class",
              "partteam", "rincblls", "usedup", "hvylift", "handmove", "wkharsex", "wkharoth", "backpain", "painarms", "region",
              *SENSITIVE, "hrsrelax", "physhlth", "mntlhlth", "hlthdays", "waypaid", "hurtatwk", "childs", "babies", "earnrs"]
Z = X.assign(**{c: raw[c].astype(float) for c in EXTRA_COLS})
AGENT_CATS = ["wrkstat", "wrktype", "wrksched", "race", "marital", "waypaid", "region"]
```

> **Cần để ý:** Đoạn khai báo này không cần gõ tay. Tách `SENSITIVE` giúp kiểm chứng phần AUC tăng thêm thật ra đến từ đâu.

### Bước 38. Dựng lại boosting của tác tử theo từng bậc cột

Giữ nguyên cấu hình boosting của tác tử và thử trên 4 tập cột: 48 cột bài này → 77 cột không nhạy cảm → 78 cột (thêm riêng chủng tộc) → 84 cột gồm cả 7 cột nhạy cảm.

```python
def agent_model(cols):                                             # đúng cấu hình tác tử đã chọn
    return HistGradientBoostingClassifier(learning_rate=.03, max_iter=200, max_leaf_nodes=6, early_stopping=False, random_state=RANDOM_STATE, categorical_features=[c in AGENT_CATS for c in cols])
sets = {"Boosting của tác tử, 48 cột của bài này": list(X), "Boosting của tác tử, thêm các cột còn lại trừ cột nhạy cảm": [c for c in Z if c not in SENSITIVE],
        "Như dòng trên, thêm riêng chủng tộc": [c for c in Z if c not in SENSITIVE or c == "race"], "Boosting của tác tử, thêm cả cột nhạy cảm": list(Z)}
rows = {k: [roc_auc_score(y_train.iloc[b], agent_model(c).fit(Z.loc[idx_train, c].iloc[a], y_train.iloc[a]).predict_proba(Z.loc[idx_train, c].iloc[b])[:, 1]) for a, b in cv.split(X_train, y_train)] for k, c in sets.items()}
rows = {"Mô hình đã chọn của bài này (logistic, 48 cột)": cv_res[FINAL]["AUC"].tolist(), **rows}
display(pd.DataFrame({"Số cột": [48, *map(len, sets.values())], "AUC kiểm tra chéo": [np.mean(v) for v in rows.values()], "Độ lệch chuẩn": [np.std(v, ddof=1) for v in rows.values()]}, index=rows).round(4))
```

> **Cần để ý:** Mong đợi: 48 cột `0,8096`; 77 cột `0,8111`; thêm riêng chủng tộc lên `0,8149`; thêm đủ 7 cột nhạy cảm lên **`0,8158`** (Logistic của bài: `0,8105`). Phần hơn chủ yếu đến từ cột nhạy cảm, nhất là chủng tộc.

### Bước 39. So sánh trên tập test kèm khoảng tin cậy bootstrap

Cho mô hình dựng lại của tác tử học trên train mới rồi chấm trên test mới, tính bootstrap 95% của chênh lệch AUC và so chi phí/người ở ngưỡng 1/3.

```python
p_ai = agent_model(list(Z)).fit(Z.loc[idx_train], y_train).predict_proba(Z.loc[idx_test])[:, 1]
rng = np.random.default_rng(RANDOM_STATE); diff = []
for _ in range(2000):
    i = rng.integers(0, len(t), len(t)); diff.append(roc_auc_score(t[i], p_ai[i]) - roc_auc_score(t[i], p_test[i]))
print(f"Test (2002–2022): AUC dựng lại theo tác tử {roc_auc_score(t, p_ai):.3f}, bài này {roc_auc_score(t, p_test):.3f} | hơn {roc_auc_score(t, p_ai) - roc_auc_score(t, p_test):+.3f}, khoảng tin cậy 95% [{np.quantile(diff, .025):+.3f}; {np.quantile(diff, .975):+.3f}]")
print("Ở ngưỡng 1/3:", {k: round(v, 3) for k, v in scores(t, p_ai).items()}, "| chi phí/người:", round(cost((p_ai >= THRESHOLD).astype(int)), 3))
```

> **Cần để ý:** Mong đợi: AUC `0,800` so với `0,794`, chênh `+0,007` với khoảng tin cậy `[-0,003; +0,016]` (chứa 0); ở ngưỡng 1/3 mô hình tác tử tốn hơn (`0,393` vs `0,368`).
