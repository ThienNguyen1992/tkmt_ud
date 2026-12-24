# Code từng bước, Hướng C (thuê xe đạp Seoul — hồi quy)

Hướng dẫn tự gõ lại đồ án **Hướng C** (dữ liệu thật: *Seoul Bike Sharing Demand*, bài toán **hồi quy**) từ đầu đến cuối, chia thành các đoạn code nhỏ. Nội dung khớp với `MSSV_DoAn.ipynb` (Bước 18 và 19 để chung một ô vì vẽ chung một hình); chạy xong sẽ ra đúng các con số trong báo cáo (MAE test **152,4** xe/giờ; RMSE **221,9**; R² **0,853** so với mốc ngây thơ ngày gần nhất MAE **260,5**).

**Chuẩn bị:** chạy từ thư mục `huong_C_thue_xe_dap/`; cần tệp `data/seoul_bike_raw.csv` (nếu thiếu, Bước 4 sẽ tự tải từ UCI).

**Thời gian chạy:** toàn bộ notebook khoảng 1 đến 2 phút trên máy nhiều nhân (chậm nhất là bước tinh chỉnh `RandomizedSearchCV` và độ quan trọng hoán vị).

**Một đoạn dài chỉ là dữ liệu khai báo** (Bước 6: bảng mô tả 14 cột `COLUMNS`). Không cần gõ tay, chép từ notebook.

## Cách dùng

1. Mở notebook `code_tung_buoc_C.ipynb` (cùng nội dung, mỗi bước một ô code) hoặc tự gõ vào một notebook trống, **chạy theo đúng thứ tự từ Bước 1**.
2. Mỗi bước có 3 phần: **làm gì và vì sao**, **code** (ngắn gọn, dễ tự gõ), **cần để ý**. Đọc phần đầu, tự gõ code, rồi so kết quả với phần cuối.
3. Các bước sau dùng biến của bước trước, nên không đảo thứ tự. Gặp lỗi `NameError` là đã bỏ sót một bước.

Tổng cộng **42 bước**.

## Mục lục

- Phần 0. Chuẩn bị môi trường (từ Bước 1)
- Phần 1. Bài toán và dữ liệu (từ Bước 4)
- Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train) (từ Bước 9)
- Phần 3. Mô hình học máy (từ Bước 20)
- Phần 4. Kiểm chứng và giải thích (từ Bước 30)
- Phần 5. AI đương đại (5A): kiểm chứng số liệu của tác tử (từ Bước 40)

## Phần 0. Chuẩn bị môi trường

### Bước 1. Thư viện chuẩn, numpy, pandas và matplotlib

Nhập thư viện kiểm tra mã băm/tải tệp (`hashlib`, `os`, `urllib.request`), các thư viện để chạy lại mã của tác tử AI ở Bước 42 (`contextlib`, `io`, `runpy`, `shutil`, `tempfile`), xử lý dữ liệu (`numpy`, `pandas`), vẽ biểu đồ (`matplotlib.pyplot`, `matplotlib.dates`) và phân phối lấy mẫu siêu tham số (`scipy.stats`).

```python
import contextlib, hashlib, io, os, runpy, shutil, tempfile, urllib.request

import numpy as np
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from scipy.stats import loguniform, randint
```

> **Cần để ý:** Chạy từ thư mục `huong_C_thue_xe_dap/` để đường dẫn tương đối `data/seoul_bike_raw.csv` hoạt động đúng.

### Bước 2. Nhập các lớp scikit-learn theo vai trò

Mỗi `import` đúng một vai trò: sao chép mô hình (`clone`), tiền xử lý (`ColumnTransformer`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`), mô hình (`DummyRegressor`, `Ridge`, `RandomForestRegressor`, `HistGradientBoostingRegressor`), kiểm tra chéo theo thời gian (`TimeSeriesSplit`, `KFold`, `RandomizedSearchCV`), độ đo hồi quy và độ quan trọng hoán vị.

```python
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, RandomizedSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
```

> **Cần để ý:** Học thuộc vai trò từng lớp: chú ý đây là **hồi quy** nên dùng `Regressor` và `mean_absolute_error` / `r2_score` / `root_mean_squared_error`.

### Bước 3. Hằng số và kiểu vẽ chung

Cố định `RANDOM_STATE = 42` để kết quả tái lập được. Khai báo ba màu `BLUE`, `ORANGE`, `GRAY` và thiết lập mặc định cho `matplotlib`.

```python
RANDOM_STATE = 42
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25,
                     "axes.axisbelow": True, "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlesize": 10.5})
```

> **Cần để ý:** Mọi thao tác ngẫu nhiên (mô hình, tinh chỉnh, bootstrap, hoán vị) đều dùng chung hạt giống này.

## Phần 1. Bài toán và dữ liệu

### Bước 4. Khai báo đường dẫn và tự tải dữ liệu nếu thiếu

Tệp *Seoul Bike Sharing Demand* (UCI id 560, CC BY 4.0) được lưu ở `data/seoul_bike_raw.csv`. Nếu chưa có tệp, code tự tải từ URL chính thức của UCI.

```python
DATA_PATH = "data/seoul_bike_raw.csv"
DATA_URL = "https://archive.ics.uci.edu/static/public/560/data.csv"
DATA_SHA256 = "e392e3be042e7c0e58b48329a777206acb7f3400da95ee7cf405da5eb99d283e"

if not os.path.exists(DATA_PATH):
    os.makedirs("data", exist_ok=True)
    urllib.request.urlretrieve(DATA_URL, DATA_PATH)
```

> **Cần để ý:** Nếu đã có sẵn `data/seoul_bike_raw.csv` cạnh notebook thì bước này không cần mạng.

### Bước 5. Kiểm tra SHA-256 và đọc dữ liệu thô

Xác nhận tệp dữ liệu khớp đúng mã băm SHA-256 của bản đã phân tích rồi đọc vào DataFrame `raw`.

```python
with open(DATA_PATH, "rb") as f:
    assert hashlib.sha256(f.read()).hexdigest() == DATA_SHA256, "Tệp dữ liệu khác bản đã phân tích; các nhận xét có thể không còn đúng"

raw = pd.read_csv(DATA_PATH)
print("Kích thước:", raw.shape)
raw.head(3)
```

> **Cần để ý:** Kết quả mong đợi: `(8760, 14)` (365 ngày × 24 giờ).

### Bước 6. Bảng mô tả 14 cột (dữ liệu khai báo)

Khai báo `COLUMNS` gồm tên gốc, tên ngắn, ý nghĩa, đơn vị, loại biến và có biết tại thời điểm dự báo hay không. Dùng `assert` kiểm tra khớp đúng thứ tự cột của `raw`.

```python
# (tên gốc, tên ngắn, ý nghĩa, đơn vị, loại biến, có biết lúc dự báo không)
COLUMNS = [
    ("Date", "date", "Ngày (ngày/tháng/năm)", "ngày", "Thời gian", "Có"),
    ("Rented Bike Count", "count", "Số xe được thuê trong giờ (NHÃN)", "xe/giờ", "Số nguyên", "Không (cần dự báo)"),
    ("Hour", "hour", "Giờ trong ngày, 0 đến 23", "giờ", "Số nguyên", "Có"),
    ("Temperature", "temp", "Nhiệt độ", "°C", "Số thực", "Qua dự báo thời tiết"),
    ("Humidity", "humidity", "Độ ẩm", "%", "Số nguyên", "Qua dự báo thời tiết"),
    ("Wind speed", "wind", "Tốc độ gió", "m/s", "Số thực", "Qua dự báo thời tiết"),
    ("Visibility", "visibility", "Tầm nhìn (tối đa ghi 2000)", "10 m", "Số nguyên", "Qua dự báo thời tiết"),
    ("Dew point temperature", "dew", "Nhiệt độ điểm sương", "°C", "Số thực", "Qua dự báo thời tiết"),
    ("Solar Radiation", "solar", "Bức xạ mặt trời", "MJ/m²", "Số thực", "Qua dự báo thời tiết"),
    ("Rainfall", "rain", "Lượng mưa", "mm", "Số thực", "Qua dự báo thời tiết"),
    ("Snowfall", "snow", "Lượng tuyết", "cm", "Số thực", "Qua dự báo thời tiết"),
    ("Seasons", "season", "Mùa", "Spring / Summer / Autumn / Winter", "Định tính danh nghĩa", "Có"),
    ("Holiday", "holiday", "Ngày lễ hay không", "Holiday / No Holiday", "Định tính nhị phân", "Có"),
    ("Functioning Day", "open", "Hệ thống có hoạt động không", "Yes / No", "Định tính nhị phân", "Có (giả định báo trước)"),
]
assert [c[0] for c in COLUMNS] == list(raw.columns)
pd.DataFrame(COLUMNS, columns=["Cột gốc", "Tên ngắn", "Ý nghĩa", "Đơn vị / giá trị", "Loại biến", "Biết lúc dự báo?"])
```

> **Cần để ý:** Đoạn khai báo này không cần gõ tay. Lưu ý: thời tiết là số đo thực tế trong tệp, khi dùng thật chỉ có *dự báo* thời tiết.

### Bước 7. Đổi tên cột, đọc ngày đúng định dạng và kiểm chứng mùa

Ghi rõ `format="%d/%m/%Y"` để không bị pandas hiểu nhầm `1/12/2017` là ngày 12 tháng 1. Kiểm chứng bằng cách đối chiếu tháng với cột `season` và chắc chắn đủ 365 ngày × 24 giờ.

```python
df = raw.rename(columns={c[0]: c[1] for c in COLUMNS})
df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")      # ghi rõ định dạng: 1/12/2017 là 1 tháng 12
SEASON_OF_MONTH = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring",
                   6: "Summer", 7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}
assert (df["date"].dt.month.map(SEASON_OF_MONTH) == df["season"]).all(), "đọc nhầm ngày/tháng"
assert (df.groupby("date").size() == 24).all() and df["date"].nunique() == 365
```

> **Cần để ý:** Nếu `assert` qua không báo lỗi nghĩa là cột ngày đã được đọc chuẩn và dữ liệu không khuyết giờ nào.

### Bước 8. Tách tập train / test theo thời gian

Dữ liệu là chuỗi thời gian theo giờ nên tuyệt đối không chia ngẫu nhiên từng dòng. Giữ 292 ngày đầu (80%) làm train, 73 ngày cuối (20%) làm test.

```python
all_days = np.sort(df["date"].unique())
TEST_START = pd.Timestamp(all_days[int(len(all_days) * .8)])
is_test = df["date"] >= TEST_START
print("Train:", df.loc[~is_test, "date"].min().date(), "đến", df.loc[~is_test, "date"].max().date(), "|", (~is_test).sum(), "giờ")
print("Test: ", df.loc[is_test, "date"].min().date(), "đến", df.loc[is_test, "date"].max().date(), "|", is_test.sum(), "giờ")
```

> **Cần để ý:** Mong đợi: train `2017-12-01` đến `2018-09-18` (7.008 giờ); test `2018-09-19` đến `2018-11-30` (1.752 giờ).

## Phần 2. Làm sạch và khám phá dữ liệu (chỉ dùng tập train)

### Bước 9. Thống kê mô tả các cột số trên tập train

Lọc `tr_raw = df[~is_test]` để mọi kiểm tra ở Phần 2 chỉ nhìn tập train, không đụng tới tập test.

```python
tr_raw = df[~is_test]
display(tr_raw[["count", "temp", "humidity", "wind", "visibility", "dew", "solar", "rain", "snow"]].describe().T.round(2))
```

> **Cần để ý:** Nhìn nhanh `min` của `humidity` bằng `0.0` — dấu hiệu lỗi cảm biến cần kiểm tra kỹ ở bước sau.

### Bước 10. Kiểm tra ô thiếu, dòng trùng, giờ đóng cửa và độ ẩm 0%

Kiểm tra kiểu dữ liệu, ô `NaN`, dòng trùng, trùng `(date, hour)`, giờ `Functioning Day = No` và những giờ có `humidity = 0%`.

```python
closed = tr_raw["open"] == "No"
text_cols = raw.columns.difference(raw.select_dtypes("number").columns, sort=False).tolist()
print("Kiểu dữ liệu trong tệp gốc:", raw.shape[1] - len(text_cols), "cột số | cột chữ:", text_cols)
print("Ô thiếu:", int(tr_raw.isna().sum().sum()), "| dòng trùng:", int(tr_raw.duplicated().sum()),
      "| trùng (ngày, giờ):", int(tr_raw.duplicated(["date", "hour"]).sum()))
print("Giờ đóng cửa:", int(closed.sum()), "| trong đó số xe = 0:", int((tr_raw.loc[closed, "count"] == 0).sum()),
      "| giờ mở cửa mà số xe = 0:", int((tr_raw.loc[~closed, "count"] == 0).sum()))
bad_hum = tr_raw["humidity"] == 0
print("Giờ có độ ẩm = 0%:", int(bad_hum.sum()), "| độ ẩm nhỏ nhất ngoài các giờ đó:", tr_raw.loc[~bad_hum, "humidity"].min(),
      "| điểm sương ở các giờ đó:", tr_raw.loc[bad_hum, "dew"].min(), "đến", tr_raw.loc[bad_hum, "dew"].max(), "°C")
print("Các giờ độ ẩm 0% rơi vào:", tr_raw.loc[bad_hum, "date"].dt.strftime("%d/%m/%Y").unique().tolist(),
      "| từ", tr_raw.loc[bad_hum, "hour"].min(), "đến", tr_raw.loc[bad_hum, "hour"].max(), "giờ sáng")
print("Ngày đóng cửa:", tr_raw.loc[closed, "date"].dt.strftime("%d/%m/%Y").unique().tolist())
```

> **Cần để ý:** Mong đợi: 0 ô thiếu, 0 dòng trùng, 72 giờ đóng cửa (đều `count = 0`), 17 giờ có độ ẩm 0% dù điểm sương từ -3,4 đến 10,6 °C. Các giờ độ ẩm 0% nằm trong 5 ngày của tháng 5/2018, từ 2 đến 7 giờ sáng.

### Bước 11. Viết hàm làm sạch và tạo biến nhu cầu quá khứ

Hàm `clean(d)` làm 3 việc: đổi độ ẩm `0%` thành `NaN` (để pipeline điền trung vị), thêm biến lịch (`dow`, `day_off`), lọc giờ mở cửa, rồi tạo `prev_day` (cùng giờ ngày mở cửa gần nhất) và `prev_week_mean` (trung bình cùng giờ 7 ngày mở cửa trước đó).

```python
def clean(d):
    """Độ ẩm 0% là lỗi đo -> ô thiếu (pipeline sẽ điền); thêm biến lịch và biến nhu cầu quá khứ; bỏ giờ đóng cửa."""
    out = d.sort_values(["date", "hour"]).copy()
    out["humidity"] = out["humidity"].astype(float).mask(out["humidity"] == 0)
    out["dow"] = out["date"].dt.day_of_week                                  # 0 = thứ Hai
    out["day_off"] = ((out["dow"] >= 5) | (out["holiday"] == "Holiday")).astype(int)
    out = out[out["open"] == "Yes"].copy()
    by_hour = out.groupby("hour")["count"]
    out["prev_day"] = by_hour.shift(1)                                       # cùng giờ, ngày mở cửa gần nhất trước đó
    out["prev_week_mean"] = by_hour.transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())  # cùng giờ, 7 ngày mở cửa trước
    return out.reset_index(drop=True)
```

> **Cần để ý:** Phải dùng `shift(1)` trước `rolling(7)` để không lấy cả chính ngày đang xét (tránh rò rỉ tương lai).

### Bước 12. Áp dụng hàm làm sạch và tách lại train / test

Chạy `clean(df)` rồi cắt theo mốc `TEST_START` đã cố định từ Bước 8.

```python
data = clean(df)
train = data[data["date"] < TEST_START].reset_index(drop=True)
test = data[data["date"] >= TEST_START].reset_index(drop=True)
```

> **Cần để ý:** Biến `prev_day` ở ngày đầu tiên của test lấy từ ngày mở cửa cuối cùng của train — đúng với thực tế dự báo ngày mai.

### Bước 13. Phép thử tự động chống nhìn trước tương lai

Cố ý xóa toàn bộ nhãn `count` từ một ngày `probe` trở đi; nếu `prev_day` và `prev_week_mean` của chính ngày `probe` không đổi thì biến quá khứ hoàn toàn chỉ nhìn về trước.

```python
# Tự kiểm tra: xóa hết nhãn từ một ngày trở đi thì biến quá khứ của chính ngày đó không được đổi
for probe in [pd.Timestamp("2018-03-15"), pd.Timestamp("2018-08-01")]:
    hidden = df.copy(); hidden["count"] = hidden["count"].astype(float).mask(hidden["date"] >= probe)
    a = data.loc[data["date"] == probe, ["prev_day", "prev_week_mean"]].to_numpy()
    b = clean(hidden).loc[lambda x: x["date"] == probe, ["prev_day", "prev_week_mean"]].to_numpy()
    assert np.allclose(a, b), "biến quá khứ dùng thông tin tương lai"
```

> **Cần để ý:** Mẹo rất đáng học khi vấn đáp: chứng minh không rò rỉ bằng unit test `assert` thay vì chỉ nói suông.

### Bước 14. Bảng đối chiếu trước và sau khi làm sạch (train)

Kiểm chứng số dòng giảm đúng 72 giờ đóng cửa, 17 độ ẩm 0 thành 17 ô `NaN`, số ô trống ở hai biến quá khứ, và tổng số xe được giữ nguyên.

```python
assert len(train) == (~closed).sum() and train["count"].min() > 0
pd.DataFrame({"trước": [len(tr_raw), int(closed.sum()), int(bad_hum.sum()), int(tr_raw["humidity"].isna().sum()), 0, tr_raw["count"].sum()],
              "sau": [len(train), 0, int((train["humidity"] == 0).sum()), int(train["humidity"].isna().sum()),
                      int(train[["prev_day", "prev_week_mean"]].isna().sum().sum()), train["count"].sum()]},
             index=["Số dòng (train)", "Giờ đóng cửa", "Độ ẩm = 0", "Ô thiếu ở độ ẩm", "Ô thiếu ở hai biến mới", "Tổng số xe"])
```

> **Cần để ý:** Mong đợi: `7008 -> 6936` dòng, độ ẩm 0 từ `17 -> 0`, ô thiếu từ `0 -> 17`, tổng số xe đều `4846055`. Hai biến quá khứ trống 48 ô (24 giờ × 2 biến) vì ngày đầu tiên chưa có ngày nào trước đó.

### Bước 15. Tóm tắt nhãn và tương quan Spearman với đặc trưng

Đếm số ngày mở cửa theo mùa và loại ngày. Tính tương quan hạng Spearman của các biến số với `count` (bền với quan hệ phi tuyến và lệch phải), đồng thời kiểm tra tương quan giữa `temp` và `dew`.

```python
y_desc = train["count"].describe().round(0)
open_days = train.drop_duplicates("date")
print("Số ngày mở cửa:", len(open_days), "| theo mùa:", open_days["season"].value_counts().to_dict(),
      "| ngày làm việc:", int((open_days["day_off"] == 0).sum()), "| cuối tuần, lễ:", int((open_days["day_off"] == 1).sum()))
corr = train[["temp", "dew", "humidity", "solar", "visibility", "wind", "rain", "snow", "prev_day", "prev_week_mean"]].corrwith(train["count"], method="spearman")
print("Tương quan nhiệt độ và điểm sương:", round(train["temp"].corr(train["dew"]), 3))
display(corr.sort_values(key=abs, ascending=False).round(2).to_frame("Spearman với số xe").T)
```

> **Cần để ý:** Mong đợi: `temp` và `dew` tương quan `0,926` (gần trùng thông tin nên bỏ `dew`); cao nhất với nhãn là `prev_week_mean` (`0,81`), `prev_day` (`0,73`), `temp` (`0,66`). Train có 289 ngày mở cửa, trong đó mùa thu chỉ 17 ngày.

### Bước 16. Biểu đồ 1: phân phối nhãn và xu hướng theo ngày (train)

Vẽ histogram số xe thuê mỗi giờ kèm đường trung vị và biểu đồ đường trung bình mỗi giờ theo ngày trong tập train.

```python
fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.6), gridspec_kw={"width_ratios": [1, 1.7]})
axes[0].hist(train["count"], bins=40, color=BLUE, edgecolor="white", linewidth=.5)
axes[0].axvline(train["count"].median(), color=ORANGE, lw=2)
axes[0].text(train["count"].median() + 60, axes[0].get_ylim()[1] * .93, f"trung vị {train['count'].median():.0f}")
axes[0].set(title="Phân phối số xe thuê mỗi giờ", xlabel="xe/giờ", ylabel="số giờ")
daily = train.groupby("date")["count"].mean()
axes[1].plot(daily.index, daily, color=BLUE, lw=1.2); axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
axes[1].set(title="Số xe trung bình mỗi giờ theo ngày (train)", ylabel="xe/giờ", ylim=(0, None))
fig.tight_layout(); plt.show()
y_desc.to_frame("số xe/giờ").T
```

> **Cần để ý:** Nhãn lệch phải (trung vị 460, trung bình 699). Nhu cầu biến thiên mạnh theo mùa nên cần kiểm tra theo thời gian và dùng biến quá khứ.

### Bước 17. Biểu đồ 2: nhu cầu theo giờ và loại ngày

Tách ngày làm việc (`day_off = 0`) với cuối tuần/ngày lễ (`day_off = 1`) để xem hình dạng theo giờ có giống nhau không.

```python
fig, ax = plt.subplots(figsize=(8.5, 3.8))
prof = train.groupby(["day_off", "hour"])["count"].mean().unstack(0)
for k, c, name in [(0, BLUE, "Ngày làm việc"), (1, ORANGE, "Cuối tuần, ngày lễ")]:
    ax.plot(prof.index, prof[k], color=c, lw=2, label=name)
ax.set(title="Số xe trung bình theo giờ và loại ngày (train)", xlabel="giờ trong ngày", ylabel="xe/giờ", xticks=range(0, 24, 2), ylim=(0, None))
ax.legend(frameon=False); fig.tight_layout(); plt.show()
prof.rename(columns={0: "Ngày làm việc", 1: "Cuối tuần, lễ"}).loc[[4, 8, 12, 15, 18, 22]].round(0).T
```

> **Cần để ý:** Ngày làm việc có 2 đỉnh rõ (8h: 1.291 xe, 18h: 1.699 xe); ngày nghỉ chỉ 1 đỉnh chiều. Tức là có **tương tác** giữa giờ và loại ngày.

### Bước 18 và 19. Biểu đồ 3a: số xe trung bình theo khoảng nhiệt độ; Biểu đồ 3b: so giờ mưa và không mưa trong cùng tháng, cùng giờ

Hai biểu đồ nằm cạnh nhau trong một hình. **Bên trái (3a):** chia nhiệt độ thành các khoảng bằng `pd.cut` để thấy quan hệ giữa nhiệt độ và nhu cầu không phải đường thẳng.

**Bên phải (3b):** so sánh theo cặp `(month, hour)` để tránh bị lẫn với mùa (mùa hè vừa nóng vừa mưa nhiều) và giờ cao điểm.

```python
TEMP_BINS = [-20, -10, -5, 0, 5, 10, 15, 20, 25, 30, 40]
fig, axes = plt.subplots(1, 2, figsize=(12.5, 3.8))
tb = train.groupby(pd.cut(train["temp"], TEMP_BINS), observed=True)["count"].agg(["mean", "size"])
axes[0].bar([f"{int(i.left)}–{int(i.right)}" if i.left >= 0 else f"{int(i.left)}..{int(i.right)}" for i in tb.index], tb["mean"], color=BLUE, width=.75)
axes[0].set(title="Số xe trung bình theo nhiệt độ", xlabel="°C", ylabel="xe/giờ"); axes[0].tick_params(axis="x", labelsize=8)
# So mưa / không mưa trong cùng tháng và cùng giờ để không lẫn với mùa và giờ cao điểm
r = train.assign(month=train["date"].dt.month, wet=np.where(train["rain"] > 0, "mưa", "khô"))
pair = r.groupby(["month", "hour", "wet"])["count"].mean().unstack().dropna()
m = pair.groupby("month").mean()
x = np.arange(len(m))
axes[1].bar(x - .2, m["khô"], .38, color=BLUE, label="Giờ không mưa"); axes[1].bar(x + .2, m["mưa"], .38, color=ORANGE, label="Giờ có mưa")
axes[1].set_xticks(x, [f"T{i}" for i in m.index]); axes[1].set(title="Giờ mưa và giờ khô trong cùng tháng, cùng giờ", ylabel="xe/giờ"); axes[1].legend(frameon=False)
fig.tight_layout(); plt.show()
print("Số giờ có mưa trong train:", int((train["rain"] > 0).sum()), "| tỷ số mưa/khô (trung bình các cặp tháng-giờ):", round(pair["mưa"].mean() / pair["khô"].mean(), 2))
tb.round(0).T
```

> **Cần để ý:** Tăng đến 25–30 °C (1.229 xe/giờ) rồi giảm nhẹ khi trên 30 °C (1.106), tức là quan hệ **không tuyến tính**. Mong đợi: 448 giờ mưa, tỷ số mưa/khô chỉ khoảng **0,18** (giảm ~82%).

## Phần 3. Mô hình học máy

### Bước 20. Khai báo hai bộ đặc trưng và hàm dựng Pipeline

So sánh hai bộ đặc trưng: **không có** và **có** nhu cầu quá khứ (`prev_day`, `prev_week_mean`). Bỏ `dew` (trùng `temp`), `season` và `date` (train hầu như chưa có mùa thu). Với `Ridge`, mã hóa one-hot cả `hour` vì quan hệ theo giờ không thẳng.

```python
WEATHER = ["temp", "humidity", "wind", "visibility", "solar", "rain", "snow"]
PAST = ["prev_day", "prev_week_mean"]
FEATURE_SETS = {"không có quá khứ": WEATHER + ["hour", "dow", "day_off"], "có quá khứ": WEATHER + ["hour", "dow", "day_off"] + PAST}

def make_pipeline(model, features):
    """Mô hình tuyến tính cần one-hot cho giờ (quan hệ không thẳng); mô hình cây để giờ ở dạng số."""
    cat = ["hour", "dow"] if isinstance(model, Ridge) else ["dow"]
    num = [f for f in features if f not in cat]
    prep = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    return Pipeline([("prep", prep), ("model", model)])
```

> **Cần để ý:** Đặt toàn bộ điền thiếu + chuẩn hóa + one-hot trong `Pipeline` để mỗi fold tự học riêng, không rò rỉ dữ liệu kiểm tra.

### Bước 21. Khai báo ba mô hình và dựng 5 fold theo thời gian

Ba họ mô hình: `Ridge` (tuyến tính), `RandomForestRegressor` và `HistGradientBoostingRegressor`. Chia `TimeSeriesSplit(5, test_size=28)` theo **ngày** để mọi giờ trong cùng một ngày luôn ở cùng phía.

```python
MODELS = {"Ridge": Ridge(), "Rừng ngẫu nhiên": RandomForestRegressor(300, min_samples_leaf=3, n_jobs=-1, random_state=RANDOM_STATE),
          "Boosting": HistGradientBoostingRegressor(random_state=RANDOM_STATE)}

train_days = np.sort(train["date"].unique())
time_cv = [(np.flatnonzero(train["date"].isin(train_days[a])), np.flatnonzero(train["date"].isin(train_days[b])))
           for a, b in TimeSeriesSplit(5, test_size=28).split(train_days)]
for a, b in time_cv:
    assert train["date"].iloc[a].max() < train["date"].iloc[b].min()
    print("học đến", train["date"].iloc[a].max().date(), "-> kiểm tra", train["date"].iloc[b].min().date(), "đến", train["date"].iloc[b].max().date(), f"({len(b)} giờ)")
```

> **Cần để ý:** Kiểm tra bằng `assert`: ngày lớn nhất của phần học luôn nhỏ hơn ngày nhỏ nhất của phần kiểm tra ở cả 5 fold.

### Bước 22. Hàm độ đo, 3 mốc ngây thơ và hàm đánh giá CV

Độ đo chính là **MAE**, kèm RMSE và R². Ba mốc ngây thơ: trung vị, trung bình theo giờ, và lấy đúng số xe cùng giờ của ngày mở cửa gần nhất (`prev_day`).

```python
def scores(y, p):
    return {"MAE": mean_absolute_error(y, p), "RMSE": root_mean_squared_error(y, p), "R2": r2_score(y, p)}

def naive_median(tr, te): return np.full(len(te), tr["count"].median())
def naive_hour(tr, te): return te["hour"].map(tr.groupby("hour")["count"].mean()).to_numpy()
def naive_prev(tr, te): return te["prev_day"].to_numpy()

def fit_predict(model, features):
    return lambda tr, te: make_pipeline(clone(model), features).fit(tr[features], tr["count"]).predict(te[features])

def cv_eval(predictor, cv):
    return pd.DataFrame([scores(train["count"].iloc[b], predictor(train.iloc[a], train.iloc[b])) for a, b in cv])
```

> **Cần để ý:** Dùng `clone(model)` để mỗi fold luôn bắt đầu từ một mô hình mới, không dính trọng số của fold trước.

### Bước 23. So sánh 9 ứng viên bằng kiểm tra chéo theo thời gian

Chạy 3 mốc ngây thơ + 3 mô hình × 2 bộ đặc trưng trên đúng 5 fold `time_cv` rồi tổng hợp thành bảng.

```python
candidates = {("Ngây thơ: trung vị", "–"): naive_median, ("Ngây thơ: trung bình theo giờ", "–"): naive_hour,
              ("Ngây thơ: ngày mở cửa gần nhất", "–"): naive_prev}
for fs, feats in FEATURE_SETS.items():
    for name, model in MODELS.items():
        candidates[(name, fs)] = fit_predict(model, feats)
cv_res = {k: cv_eval(p, time_cv) for k, p in candidates.items()}
cv_table = pd.DataFrame([{"mô hình": k[0], "đặc trưng": k[1], "MAE": r["MAE"].mean(), "MAE_std": r["MAE"].std(),
                          "RMSE": r["RMSE"].mean(), "R2": r["R2"].mean(), "MAE từng fold": r["MAE"].round(0).astype(int).tolist()} for k, r in cv_res.items()])
cv_table.round({"MAE": 1, "MAE_std": 1, "RMSE": 1, "R2": 3})
```

> **Cần để ý:** Mong đợi: mốc ngày gần nhất MAE `342,8`; Ridge có quá khứ `317,5`; Rừng ngẫu nhiên `222,7–225,2`; Boosting có quá khứ tốt nhất **`203,0`** (R² `0,812`).

### Bước 24. Biểu đồ so sánh MAE kiểm tra chéo

Vẽ biểu đồ cột ngang kèm thanh sai số ± 1 độ lệch chuẩn giữa 5 fold để thấy chênh lệch nào đáng kể, chênh lệch nào nằm trong nhiễu.

```python
s = cv_table.sort_values("MAE", ascending=False)
labels = [m if f == "–" else f"{m} ({f})" for m, f in zip(s["mô hình"], s["đặc trưng"])]
fig, ax = plt.subplots(figsize=(9.5, 4.2))
ax.barh(labels, s["MAE"], xerr=s["MAE_std"], height=.65, color=[GRAY if f == "–" else BLUE for f in s["đặc trưng"]], error_kw={"ecolor": "#444", "capsize": 3, "lw": 1})
for i, (v, sd) in enumerate(zip(s["MAE"], s["MAE_std"])):
    ax.text(v + sd + 10, i, f"{v:.0f}", va="center")
ax.set(title="MAE kiểm tra chéo theo thời gian (thấp hơn là tốt hơn; xám: ngây thơ)", xlabel="xe/giờ, vạch: ± 1 độ lệch chuẩn giữa 5 fold"); ax.grid(axis="y", visible=False)
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Độ lệch chuẩn giữa các fold khoảng 50–57 xe/giờ, lớn hơn chênh lệch giữa Rừng ngẫu nhiên và Boosting mặc định. Tuy vậy, so trong từng fold thì Boosting hơn Rừng ngẫu nhiên ở cả 5 fold.

### Bước 25. Tinh chỉnh siêu tham số HistGradientBoosting

Dùng `RandomizedSearchCV` thử 25 tổ hợp trên cùng `time_cv`, tối ưu `neg_mean_absolute_error`. Thử cả hai hàm mất mát `squared_error` và `absolute_error`.

```python
FEATS = FEATURE_SETS["có quá khứ"]
search = RandomizedSearchCV(
    make_pipeline(HistGradientBoostingRegressor(random_state=RANDOM_STATE), FEATS),
    {"model__loss": ["squared_error", "absolute_error"], "model__learning_rate": loguniform(.02, .3), "model__max_leaf_nodes": randint(8, 64),
     "model__min_samples_leaf": randint(10, 100), "model__l2_regularization": loguniform(1e-3, 10)},
    n_iter=25, scoring="neg_mean_absolute_error", cv=time_cv, random_state=RANDOM_STATE, n_jobs=4)
search.fit(train[FEATS], train["count"])
```

> **Cần để ý:** Ô này tốn thời gian nhất (khoảng 15–30 giây tùy máy).

### Bước 26. So sánh MAE mặc định và sau tinh chỉnh trên 5 fold

Chạy lại mô hình tốt nhất của `search` trên từng fold và đếm số fold cải thiện được so với cấu hình mặc định.

```python
tuned = cv_eval(lambda tr, te: clone(search.best_estimator_).fit(tr[FEATS], tr["count"]).predict(te[FEATS]), time_cv)
default_mae = cv_res[("Boosting", "có quá khứ")]["MAE"]
print("Siêu tham số tốt nhất:", {k.replace("model__", ""): (round(float(v), 4) if isinstance(v, float) else v) for k, v in search.best_params_.items()})
print(f"MAE mặc định {default_mae.mean():.1f} -> sau tinh chỉnh {tuned['MAE'].mean():.1f} | số fold tốt hơn: {(tuned['MAE'] < default_mae).sum()}/5")
pd.DataFrame({"mặc định": default_mae, "tinh chỉnh": tuned["MAE"]}).round(1).T
```

> **Cần để ý:** Mong đợi: hàm mất mát chọn `absolute_error`, MAE giảm từ `203,0` xuống **`186,0`**, tốt hơn ở 4/5 fold (lưu ý 186 hơi lạc quan vì chọn trên cùng fold).

### Bước 27. Chọn mô hình cuối và chấm một lần trên tập test

Áp dụng quy tắc chọn đã đặt trước (MAE kiểm tra chéo thấp nhất), huấn luyện trên toàn bộ `train` và dự báo đúng một lần trên `test`.

```python
best_key = min(cv_res, key=lambda k: cv_res[k]["MAE"].mean())
if tuned["MAE"].mean() < cv_res[best_key]["MAE"].mean():
    FINAL_NAME, FINAL_FEATS, final = "Boosting (tinh chỉnh, có quá khứ)", FEATS, clone(search.best_estimator_)
else:
    FINAL_NAME, FINAL_FEATS = f"{best_key[0]} ({best_key[1]})", FEATURE_SETS[best_key[1]]
    final = make_pipeline(clone(MODELS[best_key[0]]), FINAL_FEATS)
final.fit(train[FINAL_FEATS], train["count"])
test["pred"] = final.predict(test[FINAL_FEATS])
test["naive"] = naive_prev(train, test)
test["err"] = test["pred"] - test["count"]
```

> **Cần để ý:** `err = pred - count` nên số âm nghĩa là **đoán thiếu** (loại sai tốn kém hơn đối với điều phối xe).

### Bước 28. Bảng kết quả tập test so với 3 mốc ngây thơ

Tính MAE, RMSE, R² và xem mô hình đang lệch về phía đoán thiếu hay đoán thừa.

```python
res_test = pd.DataFrame({FINAL_NAME: scores(test["count"], test["pred"]),
                         "Ngây thơ: ngày mở cửa gần nhất": scores(test["count"], test["naive"]),
                         "Ngây thơ: trung bình theo giờ": scores(test["count"], naive_hour(train, test)),
                         "Ngây thơ: trung vị": scores(test["count"], naive_median(train, test))}).T
print("Mô hình chọn:", FINAL_NAME)
print(f"Test: {len(test)} giờ mở cửa trong {test['date'].nunique()} ngày, trung bình {test['count'].mean():.0f} xe/giờ")
print(f"Sai lệch trung bình (đoán − thật): {test['err'].mean():+.0f} xe/giờ | tỷ lệ giờ đoán thiếu: {(test['err'] < 0).mean():.0%}")
res_test.round({"MAE": 1, "RMSE": 1, "R2": 3})
```

> **Cần để ý:** Mong đợi: MAE **`152,4`**, RMSE **`221,9`**, R² **`0,853`** (so với mốc ngày gần nhất `260,5`); lệch trung bình `-33` xe/giờ (53% giờ đoán thiếu).

### Bước 29. Biểu đồ dự báo và thực tế trên tập test

Bên trái là biểu đồ phân tán từng giờ quanh đường chéo y = x; bên phải là chuỗi trung bình mỗi giờ theo từng ngày trong tập test.

```python
fig, axes = plt.subplots(1, 2, figsize=(13, 4), gridspec_kw={"width_ratios": [1, 1.8]})
lim = max(test["count"].max(), test["pred"].max()) * 1.03
axes[0].scatter(test["count"], test["pred"], s=10, color=BLUE, alpha=.35, linewidths=0); axes[0].plot([0, lim], [0, lim], color="#444", lw=1)
axes[0].set(title="Dự báo và thực tế (test)", xlabel="thực tế, xe/giờ", ylabel="dự báo, xe/giờ", xlim=(0, lim), ylim=(0, lim))
day = test.groupby("date")[["count", "pred"]].mean().asfreq("D")
axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
axes[1].plot(day.index, day["count"], color=BLUE, lw=2, marker="o", ms=3, label="Thực tế"); axes[1].plot(day.index, day["pred"], color=ORANGE, lw=2, marker="o", ms=3, label="Dự báo")
axes[1].set(title="Trung bình mỗi giờ theo ngày (test, chỗ đứt là ngày đóng cửa)", ylabel="xe/giờ", ylim=(0, None)); axes[1].legend(frameon=False)
fig.tight_layout(); plt.show()
```

> **Cần để ý:** Thấy rõ chỗ đứt là những ngày đóng cửa, và tháng 11 đường dự báo nằm thấp hơn thực tế.

## Phần 4. Kiểm chứng và giải thích

### Bước 30. Hàm bootstrap theo cụm ngày

Các giờ cùng ngày không độc lập (chung thời tiết, sự kiện), nên bootstrap phải lấy mẫu lại nguyên **cả ngày** (`groups=test['date']`), không lấy từng giờ rời.

```python
def boot_ci(values, groups=None, n=4000, seed=RANDOM_STATE):
    """Khoảng tin cậy 95% của trung bình; có groups thì lấy mẫu lại cả nhóm (ngày)."""
    rng = np.random.default_rng(seed); values = np.asarray(values, float)
    g = np.arange(len(values)) if groups is None else pd.factorize(groups)[0]
    total, size = np.bincount(g, values), np.bincount(g)
    idx = rng.integers(0, len(size), (n, len(size)))
    return np.percentile(total[idx].sum(1) / size[idx].sum(1), [2.5, 97.5])
```

> **Cần để ý:** Dùng `np.bincount` tính nhanh 4.000 lần lấy mẫu lại trong tích tắc.

### Bước 31. Khoảng tin cậy 95% trên tập test

Tính khoảng tin cậy 95% cho MAE mô hình (so sánh cách đúng theo ngày với cách sai từng giờ), MAE mốc ngây thơ, mức giảm MAE và sai lệch trung bình. Hai dòng cuối lấy mẫu lại theo **tuần**, vì các ngày liền nhau cũng giống nhau.

```python
ae, ae_naive = test["err"].abs(), (test["naive"] - test["count"]).abs()
week = (test["date"] - test["date"].min()).dt.days // 7
pd.DataFrame([("MAE mô hình", ae.mean(), *boot_ci(ae, test["date"])), ("MAE mô hình (lấy từng giờ, sai cách)", ae.mean(), *boot_ci(ae)),
              ("MAE ngây thơ (ngày gần nhất)", ae_naive.mean(), *boot_ci(ae_naive, test["date"])),
              ("Mức giảm MAE so với ngây thơ", (ae_naive - ae).mean(), *boot_ci(ae_naive - ae, test["date"])),
              ("Sai lệch trung bình (đoán − thật)", test["err"].mean(), *boot_ci(test["err"], test["date"])),
              ("Mức giảm MAE, lấy mẫu theo tuần", (ae_naive - ae).mean(), *boot_ci(ae_naive - ae, week)),
              ("Sai lệch trung bình, lấy mẫu theo tuần", test["err"].mean(), *boot_ci(test["err"], week))],
             columns=["đại lượng", "ước lượng", "cận dưới 95%", "cận trên 95%"]).round(1)
```

> **Cần để ý:** Mong đợi: MAE theo ngày `[140,2; 165,1]` (rộng hơn lấy từng giờ `[144,4; 160,3]`); mức giảm `[59,2; 161,9]` không chứa 0. Lấy theo tuần thì mức giảm vẫn chắc (`[52,7; 182,4]`), còn xu hướng đoán thiếu thì chưa chắc (`[-70,1; 12,3]`, có chứa 0).

### Bước 32. Tính độ quan trọng hoán vị ngoài fold

Đánh giá trên phần kiểm tra của 5 fold thời gian (chỉ dùng `train`): xáo trộn từng cột rồi đo mức tăng của MAE.

```python
imp = []
for a, b in time_cv:
    m_ = clone(final).fit(train[FINAL_FEATS].iloc[a], train["count"].iloc[a])
    imp.append(permutation_importance(m_, train[FINAL_FEATS].iloc[b], train["count"].iloc[b], scoring="neg_mean_absolute_error",
                                      n_repeats=5, random_state=RANDOM_STATE).importances_mean)
imp = pd.DataFrame(imp, columns=FINAL_FEATS)
order = imp.mean().sort_values()
```

> **Cần để ý:** Không tính trên `test` để tránh biến tập kiểm tra thành công cụ phân tích quá sâu.

### Bước 33. Vẽ biểu đồ độ quan trọng hoán vị

Vẽ biểu đồ cột ngang thể hiện MAE tăng thêm khi xáo trộn từng cột, kèm ± 1 độ lệch chuẩn giữa 5 fold.

```python
fig, ax = plt.subplots(figsize=(8.5, 4))
ax.barh(order.index, order, xerr=imp.std()[order.index], color=BLUE, height=.65, error_kw={"ecolor": "#444", "capsize": 3, "lw": 1})
ax.set(title="Độ quan trọng hoán vị (ngoài fold)", xlabel="MAE tăng thêm khi xáo trộn cột, xe/giờ (vạch: ± 1 độ lệch chuẩn giữa 5 fold)"); ax.grid(axis="y", visible=False)
fig.tight_layout(); plt.show()
order[::-1].round(1).to_frame("MAE tăng").T
```

> **Cần để ý:** Mong đợi: đứng đầu là `prev_week_mean` (+188,8), `hour` (+112,4), `humidity` (+75,5), `prev_day` (+53,5), `rain` (+53,3). Lưu ý `temp` thấp vì thông tin mùa đã nằm trong `prev_week_mean`.

### Bước 34. Phân tích lỗi: 10 giờ sai nặng nhất

Liệt kê 10 dòng có sai số tuyệt đối lớn nhất trên tập test để xem mô hình gãy ở tình huống nào.

```python
cols = ["date", "hour", "dow", "day_off", "temp", "rain", "prev_day", "count", "pred", "err"]
display(test.loc[ae.sort_values(ascending=False).index[:10], cols].round({"temp": 0, "rain": 1, "prev_day": 0, "pred": 0, "err": 0}))
```

> **Cần để ý:** 5/10 lần sai nặng nhất là **8h sáng ngày làm việc**, đều đoán thiếu (nặng nhất thiếu 1.040 xe ngày 24/10).

### Bước 35. Phân tích lỗi theo tháng, khung giờ, mưa và loại ngày

Gộp lỗi theo từng nhóm để đo cả MAE tuyệt đối lẫn tỷ lệ `MAE/thực tế`.

```python
e = test.assign(ae=ae, wet=np.where(test["rain"] > 0, "có mưa", "không mưa"), tháng=test["date"].dt.month, nghỉ=test["day_off"].map({0: "ngày làm việc", 1: "ngày nghỉ"}),
                khung_giờ=pd.cut(test["hour"], [-1, 6, 9, 16, 20, 23], labels=["0–6h", "7–9h", "10–16h", "17–20h", "21–23h"]))
parts = [e.groupby(c, observed=True).agg(n=("ae", "size"), thực_tế=("count", "mean"), MAE=("ae", "mean"), lệch=("err", "mean")).rename_axis("nhóm").reset_index().assign(theo=c)
         for c in ["tháng", "khung_giờ", "wet", "nghỉ"]]
seg = pd.concat(parts).set_index(["theo", "nhóm"]); seg["MAE/thực tế"] = seg["MAE"] / seg["thực_tế"]
display(seg.round({"thực_tế": 0, "MAE": 0, "lệch": 0, "MAE/thực tế": 2}))
```

> **Cần để ý:** Giờ mưa sai ít về số xe (101) nhưng sai rất nặng về tỷ lệ (**0,76**); khung `7–9h` đoán thiếu trung bình `-172` xe/giờ.

### Bước 36. Phân tích lỗi: 6 ngày có MAE lớn nhất

Tìm những ngày khó dự báo nhất kèm lượng mưa và cờ ngày nghỉ.

```python
worst = e.groupby("date").agg(MAE=("ae", "mean"), lệch=("err", "mean"), thực_tế=("count", "mean"), ngày_trước=("prev_day", "mean"), mưa_mm=("rain", "sum"), số_giờ_mưa=("rain", lambda s: (s > 0).sum()), nghỉ=("day_off", "max"))
worst.sort_values("MAE", ascending=False).head(6).round(0)
```

> **Cần để ý:** Nổi bật là kỳ nghỉ lễ 23–24/09 (đoán thừa) và ngày mưa lớn `2018-11-08` (thực tế 72 xe/giờ, đoán thừa 238 xe/giờ).

### Bước 37. Kiểm tra sâu cao điểm sáng và ngày mưa 08/11/2018

So sánh sai số của mô hình với mốc ngây thơ ở các giờ cao điểm ngày làm việc, và nhìn từng giờ của ngày mưa `2018-11-08`. Sau đó so số xe lúc 8h sáng lạnh giữa train và test, và xem ngày `2018-10-23` quanh lúc có mưa.

```python
work = test[test["day_off"] == 0]
display(work[work["hour"].isin([7, 8, 9, 18])].assign(sai_mô_hình=lambda d: d["err"].abs(), sai_ngây_thơ=lambda d: (d["naive"] - d["count"]).abs())
        .groupby("hour")[["count", "pred", "prev_day", "prev_week_mean", "sai_mô_hình", "sai_ngây_thơ"]].mean().round(0))
display(test.loc[test["date"] == "2018-11-08", ["hour", "rain", "count", "pred"]].round({"pred": 0}).set_index("hour").T)
for ten, d in {"train": train, "test": test}.items():
    lạnh = d.loc[(d["day_off"] == 0) & (d["hour"] == 8) & (d["temp"] <= 8), "count"]
    print(f"8h sáng ngày làm việc, từ 8 °C trở xuống, {ten}: {len(lạnh)} buổi, trung bình {lạnh.mean():.0f} xe")
display(test.loc[(test["date"] == "2018-10-23") & test["hour"].between(10, 13), ["hour", "rain", "count", "pred"]].round({"pred": 0}).set_index("hour").T)
```

> **Cần để ý:** Lúc 8h ngày làm việc, sai số mô hình (531) gần sát mốc ngây thơ (554). Ngày 08/11 mưa chỉ được ghi ở các giờ **0, 3, 6, 9, 12, 15, 18, 21**! 8h sáng ngày làm việc, trời từ 8 °C trở xuống: train trung bình 666 xe, test tới 1.789 xe, nên mô hình học từ mùa đông dễ đoán thiếu cho mùa thu.

### Bước 38. Phát hiện lỗi ghi lượng mưa mùa lạnh

Kiểm tra trên toàn bộ 12 tháng xem tỷ lệ giờ ghi có mưa rơi vào giờ chia hết cho 3 (`hour % 3 == 0`) có bất thường không.

```python
wet = df[df["rain"] > 0]
pd.DataFrame({"số giờ ghi có mưa": wet.groupby(wet["date"].dt.to_period("M")).size(),
              "tỷ lệ rơi vào giờ chia hết cho 3": wet.groupby(wet["date"].dt.to_period("M"))["hour"].apply(lambda h: (h % 3 == 0).mean()).round(2)}).T
```

> **Cần để ý:** Mong đợi: tháng 12/2017–03/2018 và tháng 11/2018 là **1,00 (100%)**, các tháng ấm khoảng 0,29–0,40. Không quay lại sửa rồi chấm lại trên test đã dùng!

### Bước 39. Kiểm tra rò rỉ dữ liệu: chia ngẫu nhiên vs chia theo thời gian

Đo thử chính mô hình cuối trên tập `train` nhưng đổi sang `KFold(5, shuffle=True)`, và so công bằng trên **đúng cùng các giờ** thuộc `time_cv`.

```python
final_pred = lambda tr, te: clone(final).fit(tr[FINAL_FEATS], tr["count"]).predict(te[FINAL_FEATS])
shuffled = cv_eval(final_pred, list(KFold(5, shuffle=True, random_state=RANDOM_STATE).split(train)))
timed = cv_eval(final_pred, time_cv)
# So công bằng hơn: cùng chấm trên đúng các giờ thuộc 5 fold thời gian
oof = np.empty(len(train))
for a, b in KFold(5, shuffle=True, random_state=RANDOM_STATE).split(train):
    oof[b] = final_pred(train.iloc[a], train.iloc[b])
same = np.concatenate([b for _, b in time_cv])
pd.DataFrame({"chia ngẫu nhiên từng giờ (mọi giờ)": shuffled.mean(), "chia ngẫu nhiên, chỉ chấm các giờ của 5 fold thời gian": pd.Series(scores(train["count"].iloc[same], oof[same])),
              "chia theo thời gian": timed.mean()}).round(3).T
```

> **Cần để ý:** Mong đợi: chia ngẫu nhiên giảm MAE giả tạo xuống **95,9** (mọi giờ) hoặc **135,6** (cùng giờ), so với **186,0** khi chia theo thời gian.

## Phần 5. AI đương đại (5A): kiểm chứng số liệu của tác tử

### Bước 40. Khai báo số tác tử báo và kiểm tra vật lý Magnus

Nhập 10 con số do tác tử AI (`docs/agent_5a/ban_ghi_tac_tu.md`) báo cáo. Dùng công thức Magnus tính điểm sương từ `temp` và `humidity` để tìm các giờ có số 0 giả lệch quá 2 °C.

```python
AI_CLAIMS = {"số giờ đóng cửa": 295, "số giờ có độ ẩm = 0": 17, "số xe trung bình/giờ khi mở cửa": 729.16, "giờ cao điểm nhất": 18,
             "tương quan Pearson nhiệt độ - số xe": 0.5627, "MAE test của mốc 'cùng giờ hôm trước'": 260.530,
             "R2 test của mốc 'cùng giờ hôm trước'": 0.439, "số giờ test (mở cửa)": 1529, "số giờ điểm sương = 0 giả": 9, "số giờ nhiệt độ = 0 giả": 1}
op = df[df["open"] == "Yes"]
# Điểm sương tính được từ nhiệt độ và độ ẩm (công thức Magnus); lệch quá 2 độ nghĩa là một trong ba số bị ghi sai
ok = df[df["humidity"] > 0]
g_ = np.log(ok["humidity"] / 100) + 17.62 * ok["temp"] / (243.12 + ok["temp"])
wrong = ok[(243.12 * g_ / (17.62 - g_) - ok["dew"]).abs() > 2]
```

> **Cần để ý:** Tác tử phát hiện được 9 giờ điểm sương = 0 giả và 1 giờ nhiệt độ = 0 giả mà cách làm ban đầu bỏ sót.

### Bước 41. Tự tính lại và đối chiếu 10 con số của tác tử

Tính lại bằng code của chính mình (không chạy mã của tác tử) và xem minh họa rõ nhất: 18h ngày `2018-11-29`.

```python
MINE = {"số giờ đóng cửa": (df["open"] == "No").sum(), "số giờ có độ ẩm = 0": (df["humidity"] == 0).sum(),
        "số xe trung bình/giờ khi mở cửa": op["count"].mean(), "giờ cao điểm nhất": op.groupby("hour")["count"].mean().idxmax(),
        "tương quan Pearson nhiệt độ - số xe": op["temp"].corr(op["count"]),
        "MAE test của mốc 'cùng giờ hôm trước'": mean_absolute_error(test["count"], test["naive"]),
        "R2 test của mốc 'cùng giờ hôm trước'": r2_score(test["count"], test["naive"]), "số giờ test (mở cửa)": len(test),
        "số giờ điểm sương = 0 giả": (wrong["dew"] == 0).sum(), "số giờ nhiệt độ = 0 giả": (wrong["temp"] == 0).sum()}
assert AI_CLAIMS.keys() == MINE.keys()
display(pd.DataFrame([{"đại lượng": k, "AI báo cáo": AI_CLAIMS[k], "tự tính": round(float(v), 4),
                       "kết luận": "khớp" if abs(AI_CLAIMS[k] - v) <= .0051 * max(1, abs(v) / 500) else "LỆCH"} for k, v in MINE.items()]))
df[(df["date"] == "2018-11-29") & df["hour"].between(16, 20)][["date", "hour", "temp", "dew", "humidity", "count"]]
```

> **Cần để ý:** Mong đợi: khớp **10/10**; lúc 18h ngày 29/11/2018 `temp` ghi `0,0` trong khi giờ trước 5,8 và giờ sau 5,2.

### Bước 42. Kiểm tra nhận định của tác tử: bỏ thời tiết mất bao nhiêu?

Đánh giá lại trên `time_cv` khi bỏ hết 7 biến thời tiết (tình huống không biết thời tiết ngày mai) để so với mô hình có thời tiết thực tế và mốc ngây thơ. Phần sau chạy lại mã của tác tử trong thư mục tạm để so hai bên trên đúng cùng các giờ của tập test.

```python
NO_WEATHER = ["hour", "dow", "day_off"] + PAST
rows = {f"{n}, không có thời tiết": cv_eval(fit_predict(m_, NO_WEATHER), time_cv).mean() for n, m_ in MODELS.items()}
rows["Mô hình đã chọn, có thời tiết đo thực tế"] = timed.mean()
rows["Ngây thơ: ngày mở cửa gần nhất"] = cv_res[("Ngây thơ: ngày mở cửa gần nhất", "–")].mean()
display(pd.DataFrame(rows).T.round({"MAE": 1, "RMSE": 1, "R2": 3}))

# So trên đúng cùng các giờ của tập kiểm tra: chạy lại mã của tác tử trong thư mục tạm để lấy dự báo từng giờ
AGENT_CODE = os.path.abspath("docs/agent_5a/final_analysis.py")
if os.path.exists(AGENT_CODE):
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        shutil.copy(DATA_PATH, os.path.join(tmp, "seoul_bike_raw.csv"))
        with contextlib.chdir(tmp):
            agent_res = runpy.run_path(AGENT_CODE)["res"]          # pB: dự báo khi biết đúng thời tiết
    both = test.merge(agent_res["pB"].rename_axis(["date", "hour"]).reset_index(), on=["date", "hour"], validate="1:1")
    assert len(both) == len(test)
    ae_ai = (both["pB"] - both["count"]).abs(); hơn = (both["pred"] - both["count"]).abs() - ae_ai
    print(f"MAE trên cùng {len(both)} giờ: bài này {ae.mean():.1f}, tác tử {ae_ai.mean():.1f} | tác tử hơn {hơn.mean():.1f} xe/giờ, khoảng tin cậy 95% "
          f"theo ngày {boot_ci(hơn, both['date']).round(1).tolist()}, theo tuần {boot_ci(hơn, week).round(1).tolist()}")
else:
    print("Không có thư mục docs/agent_5a nên bỏ qua phép so này")
```

> **Cần để ý:** Mong đợi: bỏ thời tiết, tốt nhất là Ridge MAE **`302,8`** (chỉ hơn mốc ngây thơ `342,8` một chút, thua xa `186,0`). Phần lớn sức mạnh mô hình đến từ thông tin thời tiết. So trên cùng 1.529 giờ: tác tử MAE **`139,0`**, bài này `152,4`; tác tử hơn 13,4 xe/giờ, khoảng tin cậy `[3,8; 22,4]` theo ngày và `[0,8; 22,6]` theo tuần, không chứa 0. Cần có thư mục `docs/agent_5a/`; thiếu thì phần này tự bỏ qua.
