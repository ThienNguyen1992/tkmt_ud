# Báo cáo Giai đoạn 3 (hướng A) — Xây dựng và so sánh mô hình

**Phạm vi:** toàn bộ so sánh và tinh chỉnh chỉ dùng **tập train (952 dòng)**. Tập test (239 dòng) được đọc **đúng một lần**, ở cuối, sau khi mô hình đã được chốt bằng một quy tắc viết sẵn trong code (`select_final`).
Lệnh chạy: `python -m src.s3_modeling` (khoảng 15 giây, dùng kết quả tinh chỉnh đã lưu) hoặc `python -m src.s3_modeling --refresh-tuning` (tính lại, khoảng 8 phút). Kết quả ở `outputs/tables/p3_*.csv`, `outputs/figures/p3_*.png`, `outputs/models/final_model.joblib`.

---

## 1. Phát hiện rò rỉ trước khi dựng mô hình: cột `Years_experience_lastorganization` (Q7)

Giai đoạn 2 đã ghi nhận Q7 "dính" với định nghĩa nhãn. Ở đây đo cụ thể: lấy `Years_Experience` (Q6, tổng số năm làm việc) trừ `Years_experience_lastorganization` (Q7, số năm ở tổ chức gần nhất), tính theo số bậc của băng giá trị, trên tập train:

| Hiệu số bậc (Q6 − Q7) | Số dòng | Trong đó `Yes` |
|---:|---:|---:|
| 0 | 756 | 216 (28,6%) |
| ≥ 1 | 196 | **196 (100%)** |

Nếu tổng số năm làm việc lớn hơn số năm ở tổ chức gần nhất thì người đó chắc chắn đã làm ở nơi khác, tức là nhãn `Yes`. Như vậy 196 trong 412 người `Yes` (47,6%) có thể "lộ" nhãn chỉ nhờ hiệu hai cột này, không cần mô hình học được gì về lý do nghỉ việc.

**Quyết định:** mô hình chính **bỏ Q7** (31 đặc trưng). Vẫn chạy song song bản **có Q7** (32 đặc trưng) để đo mức thổi phồng, nhưng bản này không được dùng để chọn mô hình.

## 2. Thiết kế

| Hạng mục | Lựa chọn | Lý do |
|---|---|---|
| Tách dữ liệu | Dùng lại tập test cố định từ Giai đoạn 1 (stratified 80/20, `random_state=42`) | Tránh chọn mô hình theo test |
| Làm sạch | `clean()` của Giai đoạn 2 (xác định, không học tham số) | An toàn khi áp lên test |
| Tiền xử lý | `ColumnTransformer` trong `Pipeline`: số → điền trung vị + chuẩn hóa; thứ bậc → `OrdinalEncoder` theo thứ tự khai báo trong `ORDINAL_CATEGORIES`; nhị phân → mã 0/1; danh nghĩa (`Sector`, `Department`, `JobTitle`, `Maritalstatus`, `Payment_Overtime`) → one-hot, mức có dưới 10 dòng trong dữ liệu huấn luyện của fold gộp thành "hiếm" | Mọi bước học tham số đều nằm trong pipeline nên chỉ thấy dữ liệu huấn luyện của từng fold. Sau tiền xử lý còn 88 cột |
| Mô hình ngây thơ | (a) luôn đoán `No`; (b) đoán ngẫu nhiên theo tỷ lệ lớp | Mốc so sánh |
| Mô hình | Hồi quy logistic, Rừng ngẫu nhiên (300 cây), Boosting (`HistGradientBoosting`) | Một mô hình tuyến tính dễ giải thích và hai mô hình cây phi tuyến |
| So sánh | CV phân tầng lặp, 5 fold × 3 lần = 15 điểm | n=952 nhỏ, lặp để ước lượng ổn định hơn |
| Tinh chỉnh | `RandomizedSearchCV`, 20 tổ hợp, tối ưu F1, cho cả 3 mô hình; **nested CV** (5 fold × 2 lần) để có ước lượng không lạc quan | F1 tốt nhất lúc tìm luôn cao hơn thực tế vì đã chọn theo chính nó |

### Chọn thước đo
Lớp cần chú ý là `Yes` (đã từng nghỉ việc, 43,3% dữ liệu). Chọn **F1 của lớp Yes** làm thước đo chính, kèm Recall, Precision, ROC-AUC, Accuracy.
- Bỏ sót một người `Yes` (âm tính giả) thường tốn kém hơn báo nhầm (dương tính giả), nên cần Recall; nhưng chỉ nhìn Recall thì mô hình "đoán Yes cho tất cả" đạt 100%. F1 cân bằng Recall và Precision.
- Accuracy dễ gây hiểu lầm: mô hình ngây thơ "luôn đoán No" đã đạt 56,7% (train) mà F1 bằng 0.
- Lưu ý: đây là khảo sát hồi tưởng, nhãn là "đã từng nghỉ việc", không có hành động nào được ra quyết định từ dự đoán; "chi phí" của hai loại lỗi ở đây chỉ mang tính giả định để lập luận chọn thước đo.

## 3. Kết quả so sánh bằng CV lặp (train, trung bình ± độ lệch chuẩn giữa 15 lần)

### 3.1. Bộ đặc trưng chính (bỏ Q7, 31 đặc trưng)
| Mô hình | F1 | Recall | Precision | ROC-AUC | Accuracy |
|---|---:|---:|---:|---:|---:|
| Ngây thơ: luôn đoán No | 0,000 ± 0,000 | 0,000 | 0,000 | 0,500 | 0,567 ± 0,002 |
| Ngây thơ: đoán ngẫu nhiên | 0,404 ± 0,048 | 0,386 | 0,424 | 0,493 | 0,507 |
| Hồi quy logistic | 0,703 ± 0,036 | 0,697 | 0,712 | 0,822 | 0,746 |
| **Rừng ngẫu nhiên** | **0,737 ± 0,026** | 0,713 | 0,764 | 0,861 | 0,780 |
| Boosting (HGB) | 0,731 ± 0,025 | 0,718 | 0,747 | 0,850 | 0,772 |

### 3.2. Bản có Q7 (chỉ để đo mức rò rỉ, không dùng để chọn)
| Mô hình | F1 | ROC-AUC | Accuracy |
|---|---:|---:|---:|
| Hồi quy logistic | 0,759 ± 0,043 | 0,893 | 0,799 |
| Rừng ngẫu nhiên | 0,759 ± 0,025 | 0,887 | 0,798 |
| Boosting (HGB) | 0,776 ± 0,026 | 0,903 | 0,812 |

Thêm Q7 làm F1 tăng 0,02 đến 0,06 và AUC tăng 0,03 đến 0,07. Mức tăng này là phần nhờ rò rỉ, không phải nhờ đặc trưng "đúng nghĩa". Xem `p3_fig1_so_sanh_cv.png`.

### 3.3. Kiểm tra pipeline không rò rỉ ngầm
Xáo trộn ngẫu nhiên nhãn rồi chạy lại Rừng ngẫu nhiên với cùng quy trình CV: F1 = 0,327, ROC-AUC = 0,511, Accuracy = 0,539 (so với 0,737 / 0,861 / 0,780 khi dùng nhãn thật). Khi nhãn vô nghĩa thì mô hình rơi về mức đoán ngẫu nhiên, nên không có kênh rò rỉ nào trong pipeline (code có `assert` |AUC − 0,5| < 0,05).

## 4. Tinh chỉnh siêu tham số (bộ đặc trưng chính)

| Mô hình | F1 tốt nhất lúc tìm (lạc quan) | F1 nested CV (ước lượng thật) | Siêu tham số tìm được |
|---|---:|---:|---|
| Hồi quy logistic | 0,713 | 0,707 ± 0,019 | `C` = 0,0746 (điều chuẩn mạnh) |
| Rừng ngẫu nhiên | 0,744 | 0,723 ± 0,031 | `max_depth`=None, `max_features`="sqrt", `min_samples_leaf`=3 |
| Boosting (HGB) | 0,756 | 0,711 ± 0,032 | `learning_rate`≈0,112, `max_iter`=212, `max_leaf_nodes`=4, `min_samples_leaf`=14, `l2`≈0,006 |

**Tinh chỉnh gần như không giúp ích:** F1 nested của Rừng ngẫu nhiên (0,723) và Boosting (0,711) thấp hơn bản mặc định (0,737 và 0,731); chỉ Hồi quy logistic nhỉnh hơn (0,707 so với 0,703), mức chênh nhỏ hơn độ lệch chuẩn 0,019 đến 0,036. Khoảng cách giữa "tốt nhất lúc tìm" và nested (đến 0,045 với Boosting) cho thấy việc tìm kiếm chủ yếu khớp nhiễu của 952 dòng. Với dữ liệu cỡ này, siêu tham số mặc định đã gần mức tốt nhất đạt được.

## 5. Chọn mô hình và kết quả trên tập test

**Quy tắc chọn (cố định trước khi đọc test):** trong 6 ứng viên (3 mô hình × {mặc định, tinh chỉnh}), lấy F1 CV cao nhất; các ứng viên cách điểm cao nhất không quá 0,005 coi là hòa và chọn mô hình đơn giản hơn. Kết quả: **Rừng ngẫu nhiên, siêu tham số mặc định** (F1 CV 0,737 ± 0,026). Hồi quy logistic (0,707) và Boosting (0,731 mặc định) không lọt vào nhóm hòa. Boosting kém 0,006 nên vừa ngoài ngưỡng hòa.

Huấn luyện lại trên toàn bộ 952 dòng train rồi chấm test **một lần**:

| | F1 | Recall | Precision | ROC-AUC | Accuracy |
|---|---:|---:|---:|---:|---:|
| Rừng ngẫu nhiên (test, n=239) | **0,656** | 0,612 | 0,708 | 0,819 | 0,724 |
| Luôn đoán No (test) | 0,000 | 0,000 | 0,000 | 0,500 | 0,569 |

Ma trận nhầm lẫn (ngưỡng mặc định): thực tế No → đoán No 110, đoán Yes 26; thực tế Yes → đoán No 40, đoán Yes 63. Xem `p3_fig2_test.png`.

### Khoảng cách giữa CV và test
F1 test thấp hơn F1 CV 0,081 (0,656 so với 0,737); ROC-AUC thấp hơn 0,042 (0,819 so với 0,861). Độ lệch chuẩn giữa các fold của CV chỉ 0,026, nên chênh lệch này lớn hơn dao động thông thường giữa các fold. Chưa kiểm chứng nguyên nhân, các khả năng gồm: (i) tập test chỉ có 103 người `Yes`, nên F1 test dao động mạnh; (ii) chọn mô hình theo CV có chút lạc quan; (iii) lần chia test này ngẫu nhiên "khó" hơn. **Không điều chỉnh gì thêm sau khi thấy test**, và việc ước lượng khoảng tin cậy (bootstrap) trên test sẽ làm ở Giai đoạn 4.

Dù vậy, mô hình vẫn hơn rõ mô hình ngây thơ: accuracy 72,4% so với 56,9%, ROC-AUC 0,82 so với 0,50.

## 6. Giới hạn cần nói khi trình bày
- Nhãn là "đã từng nghỉ việc ở tổ chức trước" (hồi tưởng), các câu Q2–Q34 mô tả tổ chức đã rời. Mô hình **không dự đoán ai sẽ nghỉ**, và không chứng minh nguyên nhân.
- Mô hình chính loại Q7 nhưng vẫn giữ `Years_Experience` (Q6); cần xem lại ở Giai đoạn 4 xem còn thông tin nào "dính" định nghĩa nhãn không.
- Có 1 dòng test trùng hoàn toàn đặc trưng với một dòng train (đã ghi ở Giai đoạn 2); ảnh hưởng không đáng kể nhưng cần nhắc.
- Dữ liệu chỉ từ Ả Rập Xê Út (khảo sát trực tuyến), không suy rộng sang nơi khác.

## 7. Việc tiếp theo (Giai đoạn 4)
Bootstrap khoảng tin cậy cho chỉ số trên test; permutation importance (tính trên dữ liệu train/CV, không dùng test để chọn đặc trưng); phân tích ≥ 5 dự đoán sai tệ nhất; rà soát lại rò rỉ lần cuối (đặc biệt `Years_Experience`); đối chiếu lại các kết luận EDA của Giai đoạn 2 với độ quan trọng đặc trưng.
