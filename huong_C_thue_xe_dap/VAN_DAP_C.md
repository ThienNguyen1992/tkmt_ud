# Ôn vấn đáp & sửa code tại chỗ — Hướng C: Seoul Bike Sharing Demand (Hồi quy)

> Đủ **2 việc thầy sẽ hỏi trong buổi vấn đáp (~10 phút)**:
> 1. **Hỏi đáp về cách làm** (mục C1–C2): dữ liệu, code/pipeline, mô hình, kiểm chứng, **cách dùng AI** (bám sát `nhat_ky_ai.md` và bằng chứng `docs/agent_5a/`).
> 2. **Yêu cầu sửa code trực tiếp** (mục C3): kiểu yêu cầu hay gặp, **sửa ở biến/ô nào**, đoạn code copy chạy ngay và kết quả đã chạy thử.
>
> **Nguyên tắc vàng khi trả lời:** nói đúng bản chất dữ liệu, **không nói quá phần mình tự làm** (khai trung thực dùng AI ở đâu, kiểm chứng lại thế nào), và **không chọn siêu tham số/ngưỡng trên tập test** rồi coi đó là kết quả chính.

---

## Tóm tắt nhanh

| Tiêu chí | Hướng C |
|---|---|
| **Notebook chính** | `huong_C_thue_xe_dap/MSSV_DoAn.ipynb` |
| **Bài toán** | **Hồi quy** (xe/giờ) |
| **Quy mô sau lọc** | `8.760 × 14` → mở cửa `6.936` train / `1.529` test |
| **Nhãn đo cái gì?** | Số xe thuê trong từng giờ của **ngày hôm sau** (chỉ giờ mở cửa) |
| **Cách chia dữ liệu** | **Theo thời gian** (292 ngày đầu / 73 ngày cuối) |
| **Mô hình được chọn** | `HistGradientBoostingRegressor` tinh chỉnh (12 đặc trưng, có quá khứ) |
| **Độ đo chính** | **MAE** (kèm RMSE, R²) |
| **Kết quả test** | MAE **152,4** \| RMSE **221,9** \| R² **0,853** (mốc 260,5) |
| **Điểm ăn tiền nhất** | Code tự kiểm tra **không nhìn tương lai**, **bootstrap theo ngày và theo tuần**, phát hiện **mưa mùa lạnh ghi 3h/lần**; nói thẳng **tác tử AI dự báo tốt hơn** (MAE 139 so với 152) và tìm ra số 0 giả mà bài bỏ sót |
| **Thời gian chạy lại** | ~1–2 phút |

---

*(Chạy từ `huong_C_thue_xe_dap/MSSV_DoAn.ipynb`, toàn bộ chạy lại mất ~1–2 phút.)*

## C1. Khung trình bày 5 phút trên notebook

| Phút | Mở mục nào | Nói 1–2 câu + con số chính |
|---|---|---|
| 0–0,5 | Ô đầu & Phần 1 | Dữ liệu thật UCI 560 (CC BY 4.0, `8.760 × 14`, 12/2017–11/2018); bài toán **hồi quy** dự báo số xe thuê từng giờ ngày mai. Đọc ngày rõ `format="%d/%m/%Y"`, kiểm chứng bằng cột `Seasons`. |
| 0,5–1,3 | Phần 2 (2.1 → 2.2) | Loại 72 giờ đóng cửa (train), đổi **17 giờ độ ẩm 0%** thành `NaN`, tạo `prev_day` & `prev_week_mean` kèm **phép thử `assert` chống nhìn trước**. Biểu đồ: lệch phải, 2 đỉnh 8h & 18h ngày làm việc, giờ có mưa chỉ có ~18% số xe của giờ khô cùng tháng, cùng giờ. |
| 1,3–2,3 | Phần 3 (3.1 → 3.5) | **Chia theo thời gian** (`TimeSeriesSplit(5, test_size=28)` theo ngày). Mốc ngây thơ khó nhất: ngày mở cửa gần nhất (MAE **342,8**). Boosting mặc định `203,0` → tinh chỉnh (`absolute_error`) `186,0`. Chấm test 1 lần: MAE **152,4**, R² **0,853** (mốc `260,5`, giảm 41%). |
| 2,3–3,5 | Phần 4 (4.1 → 4.4) | **Bootstrap theo cụm ngày** (`140,2–165,1`, rộng hơn lấy từng giờ). Lỗi nặng ở 8h sáng (thiếu ~470 xe) và phát hiện **mưa mùa lạnh ghi 3h/lần (100%)**. Đổi sang chia ngẫu nhiên MAE tụt giả tạo `186 → 96` (cùng giờ: `136`). |
| 3,5–4,3 | Phần 5A | Kiểm chứng **10/10** số tác tử AI; tác tử phát hiện thêm **9 giờ điểm sương = 0 giả & 1 giờ nhiệt độ = 0 giả** bằng công thức Magnus. Trên cùng 1.529 giờ test, **tác tử dự báo tốt hơn**: MAE `139,0` so với `152,4`. Bỏ thời tiết → tốt nhất Ridge MAE `302,8` (gần mốc `342,8`). |
| 4,3–5 | Phần 6 | Sai số `152` là **lạc quan** vì dùng thời tiết đo thật; dữ liệu chỉ 1 năm, tổng cả thành phố (không biết trạm nào thiếu xe). |

## C2. Câu hỏi vấn đáp & gợi ý trả lời (Hướng C)

### Dữ liệu & Câu hỏi
1. **Sao phải ghi rõ `format="%d/%m/%Y"` và `assert` với `Seasons`?**
   Ngày kiểu `1/12/2017` dễ bị pandas hiểu nhầm thành 12/01. So khớp tháng với cột `Seasons` (12,1,2 = Winter; 3,4,5 = Spring...) chứng minh đọc đúng 100%.
2. **Vì sao loại giờ `Functioning Day = No`?**
   Khi đóng cửa, `count` luôn bằng 0 (72/72 giờ trong train, còn giờ mở cửa không giờ nào = 0). Đó là lịch vận hành, không phải nhu cầu khách.
3. **Sao biết `humidity = 0%` là lỗi cảm biến mà không phải trời khô?**
   Ở 17 giờ đó điểm sương từ `−3,4` đến `10,6 °C`, về vật lý không thể có độ ẩm 0%; giá trị thấp nhất ở các giờ bình thường là `10%`. Đổi thành `NaN` rồi để `SimpleImputer(strategy="median")` điền trong pipeline.
4. **Chứng minh `prev_day` và `prev_week_mean` không rò rỉ tương lai thế nào?**
   Dùng `by_hour.shift(1)` trước `rolling(7)`. Có phép thử tự động ở mục 2.1: xóa sạch `count` từ `15/03` và `01/08` trở đi thì hai biến này của chính ngày đó **không đổi** (`assert np.allclose`).

### Làm sạch, EDA, Mô hình & Code
5. **Sao bỏ `dew`, `season`, `date`?**
   `dew` tương quan `0,926` với `temp` (trùng thông tin). `season` và `date`: tập test rơi vào mùa thu trong khi train hầu như chưa có mùa thu, mô hình không học được gì đáng tin.
6. **Vì sao `Ridge` one-hot `hour` còn mô hình cây để `hour` dạng số?**
   Quan hệ theo giờ có **2 đỉnh** (8h và 18h), không tuyến tính — `Ridge` cần one-hot để gán trọng số riêng cho từng giờ, còn mô hình cây tự cắt ngưỡng được.
7. **Vì sao phải chia `TimeSeriesSplit` theo NGÀY mà không chia theo GIỜ hay ngẫu nhiên?**
   Các giờ kề nhau rất giống nhau. Đã thử ở mục 4.4: chia ngẫu nhiên `KFold` giảm MAE giả tạo từ `186,0` xuống `95,9` (hoặc `135,6` khi chấm trên đúng cùng các giờ). Chia theo ngày đảm bảo không có giờ nào cùng ngày lọt sang cả train và val.
8. **Vì sao lấy mốc ngây thơ *"ngày mở cửa gần nhất"* thay vì trung vị?**
   Trung vị (MAE `764,3`) quá dễ thắng. Người điều phối ngoài đời chỉ cần lấy số cùng giờ hôm trước là được `342,8` (tốt hơn cả Ridge không quá khứ `445,0`!).
9. **Vì sao tinh chỉnh lại chọn `loss = "absolute_error"`?**
   Khớp thẳng với độ đo mục tiêu là **MAE** (giảm sai số tuyệt đối trung bình, giảm CV từ `203,0 → 186,0`, thắng 4/5 fold). Con số 186 hơi lạc quan, vì là kết quả tốt nhất trong 25 lần thử trên cùng các fold.
10. **Tại sao `temp` đứng thứ 8 trong permutation importance dù EDA tương quan Spearman tới `0,66`?**
    Thông tin mùa của nhiệt độ đã nằm sẵn trong `prev_week_mean` (`+188,8`), nên khi xáo riêng `temp` mô hình vẫn đoán khá đúng.

### Kiểm chứng, Lỗi dữ liệu & AI
11. **Vì sao phải bootstrap *theo cụm ngày* (`boot_ci(ae, test["date"])`)?**
    Các giờ trong cùng ngày phụ thuộc nhau (cùng thời tiết/sự kiện). Lấy mẫu từng giờ rời cho CI hẹp giả tạo (`144,4–160,3`), còn lấy cả ngày là `140,2–165,1` — trung thực hơn. Các ngày liền nhau cũng sai giống nhau nên bài lấy thêm **theo tuần**: mức giảm so với mốc vẫn chắc (`52,7–182,4`), nhưng việc đoán thiếu 33 xe thì **chưa chắc** (`−70,1` đến `12,3`, có chứa 0).
12. **Lỗi dữ liệu nào mới phát hiện ở Phần 4.3 mà không sửa rồi chấm lại test?**
    Từ **tháng 11 đến tháng 3**, **100%** giờ ghi có mưa rơi vào giờ chia hết cho 3 (`0, 3, 6, ...`), trong khi tháng 4–10 chỉ ~`0,29–0,40` → có thể mùa lạnh trạm chỉ báo lượng mưa cộng dồn 3 giờ một lần. Không quay lại sửa rồi chấm lại cùng tập test để tránh làm đẹp giả tạo.
13. **Cách dùng AI & Phần 5A (theo `nhat_ky_ai.md`)?**
    - Khai thật: AI (Claude Opus 5.6) viết toàn bộ code, nhận xét và chạy subagent 5A; ngày 23/12/2026 viết lại toàn bộ lời văn. Chỉ kể những việc kiểm chứng bạn đã làm thật (các mục in đậm "Bạn" trong nhật ký); **trước khi chốt notebook có chạy thử 2 mô hình mặc định trên ~20% ngày cuối** (trùng phần lớn test — đã khai ở mục 3.5!).
    - Lỗi của AI đã sửa: nháp ghi nhầm train có 15 ngày lễ (đúng là 13); ban đầu dùng "đúng 24h trước" bị trống nhiều vì đóng cửa nên đổi sang "ngày mở cửa gần nhất"; đánh giá thấp phần chênh lệch do fold khác nhau.
    - Kiểm chứng 5A: tính lại 10 con số bằng code của bài, khớp **10/10**; tác tử phát hiện thêm **9 giờ điểm sương = 0 giả & 1 giờ nhiệt độ = 0 giả** (lúc 18h `29/11/2018` `temp=0.0` giữa `5.8` và `5.2`) nhờ công thức Magnus; nó cũng đặt câu hỏi "có biết trước thời tiết ngày mai không?". Bài thử theo thì **bỏ thời tiết → tốt nhất Ridge `302,8`**, gần mốc ngây thơ `342,8`.
14. **Tác tử AI dự báo tốt hơn em, vậy bài của em có giá trị gì?**
    Nói thẳng là tác tử tốt hơn trên cùng 1.529 giờ test: MAE `139,0` so với `152,4`. Phần hơn 13,4 xe/giờ có khoảng tin cậy không chứa 0 (`3,8–22,4` theo ngày, `0,8–22,6` theo tuần), nhưng cận dưới gần 0 nên bằng chứng không quá mạnh. Nó học **tỷ số** so với mức trung bình 7 ngày trước thay vì học thẳng số xe; cách này có thể giúp theo kịp mùa, nhưng bài chưa kiểm chứng riêng. Phần bài làm tốt hơn: xem kỹ lỗi nên tìm ra mưa mùa lạnh ghi 3 giờ một lần, chỉ khám phá trên train, có tinh chỉnh siêu tham số.

## C3. Danh sách yêu cầu sửa code tại chỗ (Hướng C)

*(Dán vào một ô code mới ở cuối notebook `MSSV_DoAn.ipynb`. Biến sẵn có: `df, train, test, TEST_START, WEATHER, PAST, FINAL_FEATS, MODELS, time_cv, make_pipeline, scores, cv_eval, final, RANDOM_STATE`.)*

| # | Thầy yêu cầu sửa gì? | Sửa / dán code gì? | Kết quả thật (đã kiểm) & câu chốt |
|---|---|---|---|
| **C1** | "Thêm mô hình `DecisionTreeRegressor`" | `DecisionTreeRegressor(max_depth=6)` (mục C3.1) | MAE **`276,5`**, RMSE **`392,9`**, R² **`0,672`** (kém xa Boosting `203,0`). |
| **C2** | "Đổi hàm loss của Boosting từ `squared_error` sang `absolute_error`" | So sánh 2 giá trị `loss` trên `time_cv` (mục C3.2) | `squared_error`: MAE **`203,0`** → `absolute_error`: **`188,6`**, R² **`0,836`** (riêng việc đổi loss đã kéo xuống gần hết mức tinh chỉnh!). |
| **C3** | "Bỏ `prev_week_mean` hoặc `prev_day` xem mất bao nhiêu?" | Bỏ từng biến trên `time_cv` (mục C3.3) | Đủ 12 cột: `203,0` \| bỏ `prev_week_mean`: `210,5` \| bỏ `prev_day`: `210,3` \| bỏ cả 2: `213,4`. Hai biến bù trừ nhau nên bỏ từng cái giảm nhẹ. |
| **C4** | "Đổi số fold `TimeSeriesSplit` (vd 4 fold × 21 ngày)" | Tạo `cv4` rồi chấm lại (mục C3.4) | MAE **`183,3`**, RMSE **`266,8`**, R² **`0,817`** (ổn định). |
| **C5** | "Dự báo thử 1 giờ cụ thể và đổi trời nắng thành mưa 5mm" | Lấy 1 giờ 18h ngày làm việc, sửa `rain = 5.0` (mục C3.5) | Ngày `2018-09-20` 18h: thật `1.786` \| `rain=0` → **`~1.978`** \| `rain=5mm` → **`~664`** xe (chỉ còn khoảng 1/3). Đây là dự báo của mô hình, không phải bằng chứng mưa gây ra. |
| **C6** | "Nếu KHÔNG lọc giờ đóng cửa thì kết quả sao?" | Bỏ lọc `open == "Yes"` rồi chấm test (mục C3.6) | `n_test=1.752`, MAE nhảy vọt lên **`268,7`**, R² tụt **`0,450`** (mô hình bị nhiễu bởi các giờ đóng cửa = 0). |
| **C7** | "Thử cộng bù `+33` xe do mô hình đoán thiếu thì MAE có giảm không?" | `test["pred"] + 33` (mục C3.7) | Không: độ lệch về gần `0`, nhưng MAE còn tăng nhẹ `152,4 → 153,1` (và **không** được chọn hằng số này trên test). |
| **C8** | "Thử xáo trộn nhãn (`sanity check`) xem pipeline có rò rỉ không?" | Xáo `count` trên `train` rồi chạy CV (mục C3.8) | MAE **`544,9`**, R² **`−0,083`** (không học được gì → quy trình không có dấu hiệu rò rỉ). |

```python
# C3.1 — Thêm DecisionTreeRegressor
from sklearn.tree import DecisionTreeRegressor
print("DT(6):", cv_eval(fit_predict(DecisionTreeRegressor(max_depth=6, random_state=RANDOM_STATE), FINAL_FEATS), time_cv).mean().round(2).to_dict())

# C3.2 — So loss squared_error vs absolute_error
for loss in ["squared_error", "absolute_error"]:
    m = HistGradientBoostingRegressor(loss=loss, random_state=RANDOM_STATE)
    print(loss, cv_eval(fit_predict(m, FINAL_FEATS), time_cv).mean().round(3).to_dict())

# C3.3 — Bỏ từng biến quá khứ
for name, cols_ in [("đủ 12", FINAL_FEATS), ("bỏ prev_week_mean", [c for c in FINAL_FEATS if c != "prev_week_mean"]),
                    ("bỏ prev_day", [c for c in FINAL_FEATS if c != "prev_day"]), ("bỏ cả 2", WEATHER + ["hour", "dow", "day_off"])]:
    print(name, cv_eval(fit_predict(HistGradientBoostingRegressor(random_state=RANDOM_STATE), cols_), time_cv).mean().round(2).to_dict())

# C3.4 — Đổi TimeSeriesSplit(4, test_size=21)
cv4 = [(np.flatnonzero(train["date"].isin(train_days[a])), np.flatnonzero(train["date"].isin(train_days[b])))
       for a, b in TimeSeriesSplit(4, test_size=21).split(train_days)]
print("CV 4x21:", cv_eval(fit_predict(HistGradientBoostingRegressor(random_state=RANDOM_STATE), FINAL_FEATS), cv4).mean().round(3).to_dict())

# C3.5 — Dự báo thử 1 giờ & đổi mưa 0 -> 5mm
s = test.loc[(test["day_off"] == 0) & (test["hour"] == 18) & (test["rain"] == 0)].iloc[[0]].copy()
print("Thật:", s["count"].iloc[0], "| rain=0:", round(final.predict(s[FINAL_FEATS])[0]))
s["rain"] = 5.0
print("rain=5mm:", round(final.predict(s[FINAL_FEATS])[0]))

# C3.6 — Không lọc giờ đóng cửa (kiểm tra tác hại)
tmp = df.sort_values(["date", "hour"]).copy()
tmp["humidity"] = tmp["humidity"].astype(float).mask(tmp["humidity"] == 0)
tmp["dow"] = tmp["date"].dt.day_of_week
tmp["day_off"] = ((tmp["dow"] >= 5) | (tmp["holiday"] == "Holiday")).astype(int)
tmp["prev_day"] = tmp.groupby("hour")["count"].shift(1)
tmp["prev_week_mean"] = tmp.groupby("hour")["count"].transform(lambda x: x.shift(1).rolling(7, min_periods=1).mean())
trc, tec = tmp[tmp["date"] < TEST_START], tmp[tmp["date"] >= TEST_START]
pc = make_pipeline(HistGradientBoostingRegressor(random_state=RANDOM_STATE), FINAL_FEATS).fit(trc[FINAL_FEATS], trc["count"]).predict(tec[FINAL_FEATS])
print("Giữ đóng cửa:", round(mean_absolute_error(tec["count"], pc), 1), "R2:", round(r2_score(tec["count"], pc), 3))

# C3.7 — Bù bias trung bình trên test (chỉ minh họa)
bias = -test["err"].mean()
print("Gốc MAE:", round(mean_absolute_error(test["count"], test["pred"]), 1), "| lệch:", round(test["err"].mean(), 1))
print(f"Cộng {bias:+.1f} MAE:", round(mean_absolute_error(test["count"], test["pred"] + bias), 1), "| lệch:", round((test["err"] + bias).mean(), 1))

# C3.8 — Xáo trộn nhãn trên train
rng = np.random.default_rng(RANDOM_STATE)
tr_sh = train.copy(); tr_sh["count"] = tr_sh["count"].to_numpy()[rng.permutation(len(tr_sh))]
r_sh = pd.DataFrame([scores(tr_sh["count"].iloc[b], make_pipeline(HistGradientBoostingRegressor(random_state=RANDOM_STATE), FINAL_FEATS).fit(tr_sh[FINAL_FEATS].iloc[a], tr_sh["count"].iloc[a]).predict(tr_sh[FINAL_FEATS].iloc[b])) for a, b in time_cv])
print("Xáo nhãn:", r_sh.mean().round(3).to_dict())
```

---

## Checklist nhanh trước khi vào phòng vấn đáp

1. Điền MSSV và họ tên ở ô đầu, đổi tên file thành `<MSSV>_DoAn.ipynb` (thay `<MSSV>` bằng mã số sinh viên của bạn).
2. **Lưu ý chạy lại:** Chạy lại từ đầu mất ~1–2 phút. Trước khi vấn đáp mở sẵn `data/seoul_bike_raw.csv` và kiểm tra *Restart & Run All*.
3. **Câu "cấm nói sai":** Nói rõ sai số MAE `152` là **lạc quan** vì dùng thời tiết đo thật (không phải dự báo thời tiết); không nói nhân quả (*mưa đi cùng số xe thấp*, không kết luận nhân quả).
4. **Mở sẵn bằng chứng AI:** `nhat_ky_ai.md` và `docs/agent_5a/ban_ghi_tac_tu.md`.
5. **Khi thầy yêu cầu sửa code:** tạo **một ô mới ở cuối notebook** rồi dán snippet chạy — không sửa đè làm hỏng kết quả chính đã báo cáo. Nếu thầy hỏi về ngưỡng hoặc đặc trưng thử trên `test`, luôn thêm 1 câu: *"Con số này chỉ để minh họa; nếu muốn chọn thật thì phải đánh giá bằng CV trên `train`."*
