# Kế hoạch thực hiện Đồ án cuối kì — Dự đoán khả năng nghỉ việc của nhân viên (`Employee Attrition`)

* **Môn học:** Thống kê máy tính và ứng dụng (ĐTTX Kì 1 2026–2027) — 30% điểm môn học
* **Đề tài:** [de_tai.txt](de_tai.txt)
* **Đề bài & khung chấm điểm:** [doan_Ki1_2026-2027 (3).ipynb](../doan_Ki1_2026-2027%20(3).ipynb)
* **Dữ liệu hiện có:**
  * `archive/train.csv`: 59.598 dòng × 24 cột (80%)
  * `archive/test.csv`: 14.900 dòng × 24 cột (20%)
  * Tổng: 74.498 dòng, 0 dòng trùng lặp, 0 ô thiếu (`NaN = 0`), 0 trùng `Employee ID` giữa train và test.
* **Nguyên tắc làm việc:** Chia nhỏ theo từng giai đoạn, viết code dạng module `.py` độc lập để chạy kiểm chứng từng bước (giống quy trình BT2–BT3), ghi **Nhật ký AI** song song sau mỗi giai đoạn, **cuối cùng mới tích hợp sạch sẽ vào notebook `MSSV_DoAn.ipynb`** và chạy *Restart & Run All*.

---

## 📌 Góp ý của thầy (cập nhật 10/12/2026)

> "Dữ liệu mô phỏng nên các kết luận về yếu tố ảnh hưởng không phản ánh thực tế. Em đổi sang bộ dữ liệu thật, hoặc giữ bộ này nhưng bỏ phần kết luận cho HR và nói rõ giới hạn."

Thư mục này là **hướng B**: giữ bộ dữ liệu mô phỏng, bỏ kết luận cho HR, nói rõ giới hạn. Các thay đổi so với kế hoạch gốc bên dưới nằm ở [PLAN_B_giu_du_lieu_mo_phong.md](PLAN_B_giu_du_lieu_mo_phong.md) và **được ưu tiên hơn** khi hai file mâu thuẫn (đặc biệt Task 1.2, 2.3, 4.2, 6.1). Hướng A nằm ở [../huong_A_du_lieu_that](../huong_A_du_lieu_that/PLAN_A_doi_du_lieu_that.md).

Đã làm theo hướng B:
- [x] Sửa `de_tai.txt` và Phần 1 trong `docs/giai_doan_1.md` (bỏ HR làm người dùng, thêm cảnh báo, thêm bằng chứng dữ liệu mô phỏng).
- [x] Thêm `src/s2a_synthetic_signals.py` (dấu hiệu dữ liệu mô phỏng, chỉ trên train), kết quả ở `outputs/tables/p2a_synthetic_signals.csv`.
- [ ] Reply thầy xác nhận đi theo hướng B.

---

## ⚠️ 3 Nguyên tắc & Rủi ro cần kiểm soát từ đầu

1. **Rủi ro dữ liệu mô phỏng (Synthetic) vs. yêu cầu "Dữ liệu thật" (Hạn đăng ký: 02/12/2026):**
   * Đề bài ghi *"dữ liệu thật, ghi rõ nguồn... Kaggle (ghi cả nguồn gốc ban đầu của dữ liệu)"*, trong khi bộ dữ liệu này là **dữ liệu mô phỏng (synthetic)**.
   * Khi reply topic đăng ký trên trang môn học, cần nêu rõ nguồn Kaggle và ghi chú đây là dữ liệu nhân sự mô phỏng để giảng viên xác nhận duyệt (tránh rủi ro bị từ chối sau khi đã code xong). Nên chuẩn bị sẵn 1 bộ dự phòng là dữ liệu thật nếu thầy yêu cầu đổi.
2. **Kỷ luật chống rò rỉ dữ liệu (Data Leakage Lock):**
   * `archive/test.csv` (14.900 dòng) là **tập kiểm tra giữ riêng (hold-out)**. Tuyệt đối **không** dùng `test.csv` trong toàn bộ Giai đoạn 2 (EDA, trực quan hóa) và Giai đoạn 3 (chọn đặc trưng, Cross-Validation, tuning). Chỉ dùng `test.csv` **đúng 1 lần** ở cuối Giai đoạn 3 (chấm điểm mô hình chọn) và Giai đoạn 4 (bootstrap CI, permutation importance, error analysis).
3. **Môi trường thư viện:**
   * Python 3.14 hiện đã có `numpy`, `pandas`, `matplotlib`, `seaborn`, `scipy`, **chưa cài `scikit-learn`**. Cần cài bổ sung `scikit-learn` trước khi vào Giai đoạn 3.

---

## Cấu trúc thư mục dự kiến (tách module trước, ghép `.ipynb` sau)

```text
do_an/
├── archive/
│   ├── train.csv                  # 59.598 dòng (chỉ dùng phần này để EDA, CV, tuning, train)
│   └── test.csv                   # 14.900 dòng (khóa, chỉ đánh giá 1 lần ở cuối)
├── src/
│   ├── common.py                  # Đọc dữ liệu, định nghĩa nhóm cột, ánh xạ thứ bậc, helper in bảng/kiểm chứng
│   ├── s1_data_audit.py           # Phần 1: kiểm tra cấu trúc 24 cột, đối chiếu rò rỉ & tính hợp lệ train/test
│   ├── s2_clean_eda.py            # Phần 2: kiểm chứng làm sạch, thống kê mô tả, phát hiện bất thường, xuất 4 biểu đồ
│   ├── s3_modeling.py             # Phần 3: Pipeline tiền xử lý, Dummy + 3 mô hình CV, Tuning, chấm Test 1 lần
│   ├── s4_verify_explain.py       # Phần 4: Bootstrap CI 95% trên Test, Permutation Importance, phân tích >=5 ca lỗi nặng
│   ├── s5_ai_compare.py           # Phần 5A: tự tính lại >=3 con số đối chiếu tác tử AI & kiểm tra lỗi của AI
│   └── build_notebook.py          # Giai đoạn 6: ghép code sạch + markdown nhận xét + Nhật ký AI vào MSSV_DoAn.ipynb
├── outputs/
│   ├── figures/                   # Lưu ảnh biểu đồ kiểm tra trước khi đưa vào notebook
│   ├── tables/                    # Lưu bảng CSV/JSON kết quả trung gian (CV, tuning, test metrics, 5 ca lỗi)
│   └── models/                    # (Tùy chọn) cache kết quả trung gian khi debug nhanh
├── nhat_ky_ai.md                  # Ghi chép prompt, cấp độ AI, lỗi sai & cách kiểm chứng ngay sau từng giai đoạn
├── PLAN.md                        # File kế hoạch này
└── MSSV_DoAn.ipynb                # Sản phẩm nộp cuối cùng (Restart & Run All không lỗi)
```

---

## Chi tiết từng Giai đoạn & Task

### Giai đoạn 0 — Đăng ký đề tài & Thiết lập môi trường
- [ ] **Task 0.1 — Đăng ký đề tài với giảng viên (Hạn: 02/12/2026)**
  * **Làm gì:** Soạn câu trả lời đăng ký trên trang môn học gồm: Tên đề tài, Câu hỏi dự đoán, Link Kaggle, nêu rõ dữ liệu mô phỏng (synthetic) để thầy duyệt; chuẩn bị 1 phương án dữ liệu thật dự phòng nếu cần.
  * **Hoàn thành khi:** Có nội dung đăng ký chuẩn chỉnh và xác nhận hướng dữ liệu.
- [ ] **Task 0.2 — Cài đặt thư viện & kiểm tra môi trường chạy**
  * **Làm gì:** Cài `scikit-learn` (và `nbformat`/`ipykernel` nếu cần cho script kiểm tra chạy notebook), xác nhận import thành công `numpy`, `pandas`, `matplotlib`, `seaborn`, `scipy`, `sklearn`.
  * **Hoàn thành khi:** Chạy lệnh kiểm tra phiên bản tất cả thư viện không báo lỗi.
- [x] **Task 0.3 — Khởi tạo `src/common.py` và `nhat_ky_ai.md`**
  * **Làm gì:** Định nghĩa đường dẫn chuẩn (`archive/train.csv`, `archive/test.csv`), hằng số cột ID (`Employee ID`), cột nhãn (`Attrition`), phân nhóm 22 đặc trưng (định lượng, nhị phân, danh nghĩa, thứ bậc) và `random_state=42`. Tạo sẵn bảng mẫu 6 phần trong `nhat_ky_ai.md`.
  * **Hoàn thành khi:** `src/common.py` import chạy ổn định và có bảng Nhật ký AI sẵn sàng ghi chép.

---

### Giai đoạn 1 — Phần 1: Bài toán và dữ liệu (1.0 điểm)
- [x] **Task 1.1 — Xây dựng `src/s1_data_audit.py` kiểm tra toàn diện dữ liệu nguồn**
  * **Làm gì:**
    * Kiểm tra kích thước `train.csv` (59.598 × 24) và `test.csv` (14.900 × 24), kiểm tra trùng cột, trùng dòng, trùng `Employee ID`, giá trị thiếu.
    * Xuất bảng 24 cột (tên cột, kiểu dữ liệu, min/max hoặc danh sách giá trị duy nhất, tỷ lệ thiếu).
  * **Hoàn thành khi:** Sinh được bảng kiểm kê 24 cột chuẩn xác từ dữ liệu thực tế.
- [x] **Task 1.2 — Hoàn thiện nội dung trình bày Phần 1 (Markdown + Bảng mô tả)**
  * **Làm gì:**
    * Trả lời đủ 3 ý chấm điểm của thầy: (1) Câu hỏi dự đoán, bài toán phân lớp nhị phân `Attrition` (`Stayed`/`Left`), ai dùng (HR) và dùng để làm gì (cảnh báo sớm, giữ chân nhân sự); (2) Nguồn Kaggle, giấy phép (license trên trang Kaggle), cách tạo dữ liệu mô phỏng, số dòng/cột, bảng mô tả đầy đủ 24 cột (tên, ý nghĩa, đơn vị, loại biến, cách mã hóa); (3) Rà soát rò rỉ dữ liệu ở mức cột: chỉ rõ `Employee ID` là định danh phải loại bỏ; phân tích các cột đặc trưng còn lại là thông tin sẵn có tại thời điểm đánh giá, không có cột hậu nghiệm.
  * **Hoàn thành khi:** Có file/đoạn text chuẩn Phần 1 kèm bảng kiểm kê đối chiếu khớp 100% với `s1_data_audit.py` (đã hoàn thành tại `docs/giai_doan_1.md`).

---

### Giai đoạn 2 — Phần 2: Làm sạch và khám phá dữ liệu (1.5 điểm)
*Lưu ý: Mọi phân tích, bảng, biểu đồ trong Giai đoạn 2 **chỉ thực hiện trên `train.csv` (59.598 dòng)** để giữ sạch tập `test.csv`.*

- [ ] **Task 2.1 — Kiểm tra chất lượng, giá trị lạ & bất thường logic (`src/s2_clean_eda.py`)**
  * **Làm gì:**
    * Kiểm tra lại `NaN`, chuỗi trống/khoảng trắng thừa, ký tự Unicode đặc biệt (ví dụ dấu `’` trong `Bachelor’s Degree`, `Master’s Degree`), dòng trùng lặp sau khi bỏ `Employee ID`.
    * Kiểm tra các quy luật logic HR để phát hiện **giá trị lạ của dữ liệu synthetic**:
      * `Years at Company >= Age` (hiện có 0 dòng) vs. `Years at Company > Age - 16` (19.050 dòng ~32% vào làm trước 16 tuổi!).
      * `Company Tenure` chạy từ 2 đến 128 và có 42.283 dòng `Company Tenure > Age` (phải giải thích rõ ý nghĩa có thể là tuổi đời công ty hoặc quy luật giả lập, không giả định đây là tuổi nghề cá nhân).
      * Kiểm tra xem `Employee ID` có tương quan với `Attrition` hay không (để chứng minh thêm lý do loại `Employee ID`).
    * Viết hàm làm sạch/chuẩn hóa dữ liệu (loại `Employee ID`, chuẩn hóa chuỗi nếu cần, mã hóa nhãn `Attrition`: `Stayed -> 0`, `Left -> 1`, giữ nguyên hay tạo cờ/ghi nhận các ca `Years at Company > Age - 16` chứ không xóa mù quáng 32% dữ liệu mà phải phân tích lý do).
    * **Kiểm chứng trước–sau:** In bảng so sánh số dòng, số cột, số ô thiếu, số dòng trùng, tỷ lệ nhãn trước và sau xử lý kèm `assert`.
  * **Hoàn thành khi:** Có bảng kiểm chứng trước–sau và tất cả `assert` làm sạch đều pass.
- [ ] **Task 2.2 — Tóm tắt thống kê các biến & phân phối nhãn**
  * **Làm gì:**
    * Tóm tắt biến định lượng (`Age`, `Years at Company`, `Monthly Income`, `Number of Promotions`, `Distance from Home`, `Number of Dependents`, `Company Tenure`): count, mean, std, min, Q1, median, Q3, max, số ngoại lệ theo IQR.
    * Tóm tắt tần suất các biến định tính và tỷ lệ lớp `Attrition` (`Stayed` 52,45% vs. `Left` 47,55% → dữ liệu **khá cân bằng**, không bị lệch cực đoan).
  * **Hoàn thành khi:** Xuất đầy đủ bảng thống kê mô tả + nhận xét.
- [ ] **Task 2.3 — Chọn & vẽ ít nhất 3–4 biểu đồ bám sát câu hỏi dự đoán**
  * **Làm gì:** Thiết kế 4 biểu đồ (tiêu đề nêu rõ kết luận, đủ nhãn trục và đơn vị, in kèm bảng số liệu gốc nằm dưới mỗi biểu đồ như chuẩn BT2):
    1. **Biểu đồ 1 (Nhãn & Điều kiện làm việc):** Tỷ lệ nghỉ việc (`Left %`) theo `Work-Life Balance`, `Job Satisfaction`, `Overtime`, `Remote Work` (bar chart có chú thích số liệu & khoảng cách chênh lệch).
    2. **Biểu đồ 2 (Nhãn & Thu nhập / Khoảng cách / Tuổi):** Phân phối `Monthly Income` và `Age` / `Distance from Home` giữa 2 nhóm `Stayed` vs. `Left` (boxplot / histogram chồng lớp có đường trung vị).
    3. **Biểu đồ 3 (Cơ hội phát triển & Ghi nhận):** Tỷ lệ nghỉ việc theo `Job Level`, `Number of Promotions`, `Leadership Opportunities`, `Innovation Opportunities`, `Employee Recognition`, `Company Reputation`.
    4. **Biểu đồ 4 (Tương tác đa biến / Định lượng):** Heatmap tỷ lệ nghỉ việc theo 2 yếu tố (ví dụ `Overtime × Work-Life Balance` hoặc `Job Level × Job Satisfaction`) hoặc ma trận tương quan các biến số.
  * **Hoàn thành khi:** Lưu 4 ảnh rõ nét vào `outputs/figures/`, không chồng chữ, mỗi biểu đồ có bảng số liệu + nhận xét ngắn trả lời câu hỏi HR.

---

### Giai đoạn 3 — Phần 3: Mô hình học máy (2.5 điểm)
- [ ] **Task 3.1 — Chốt chiến lược tách tập, chọn độ đo & chi phí sai sót (`src/s3_modeling.py`)**
  * **Làm gì:**
    * Khẳng định việc sử dụng `train.csv` (59.598 dòng) làm tập huấn luyện/CV và giữ `test.csv` (14.900 dòng) làm tập kiểm tra tách sẵn ngay từ đầu (hoặc kiểm tra nếu cần lý giải vì sao dùng split 80/20 có sẵn của nguồn).
    * Phân tích **loại sai nào đắt hơn trong bài toán HR**:
      * *False Negative (FN — dự đoán ở lại nhưng thực tế nghỉ)*: HR không kịp can thiệp, mất nhân sự, tốn chi phí tuyển dụng & đào tạo lại → **tổn thất lớn hơn**.
      * *False Positive (FP — dự đoán nghỉ nhưng thực tế ở lại)*: HR tốn thêm chi phí trao đổi/phúc lợi giữ chân nhầm người → tổn thất vừa phải.
      * Kết luận chọn **F1-score** (cân bằng Precision & Recall cho lớp `Left = 1`) và **Recall (lớp Left)** làm độ đo ưu tiên, theo dõi thêm **ROC-AUC** và **Accuracy**, kèm **Confusion Matrix**.
  * **Hoàn thành khi:** Đoạn lập luận chọn độ đo chặt chẽ, rõ ràng chi phí FP vs. FN.
- [ ] **Task 3.2 — Xây dựng `Pipeline` tiền xử lý chuẩn `scikit-learn`**
  * **Làm gì:**
    * Tạo `ColumnTransformer`:
      * Nhánh số (`7` cột định lượng): `SimpleImputer(strategy="median")` + `StandardScaler()`.
      * Nhánh thứ bậc (`8` cột có thứ tự rõ ràng như `Low < Medium < High < Very High`, `Entry < Mid < Senior`, ...): `SimpleImputer(strategy="most_frequent")` + `OrdinalEncoder(categories=...)`.
      * Nhánh danh nghĩa & nhị phân (`Job Role`, `Marital Status`, `Gender`, `Overtime`, `Remote Work`, `Leadership Opportunities`, `Innovation Opportunities`): `SimpleImputer(strategy="most_frequent")` + `OneHotEncoder(handle_unknown="ignore", drop="if_binary")`.
    * Kiểm tra kích thước ma trận đặc trưng sau biến đổi và xác nhận không mất thông tin, không rò rỉ `fit`.
  * **Hoàn thành khi:** `ColumnTransformer` chạy trơn tru trong `Pipeline` trên tập train.
- [ ] **Task 3.3 — So sánh Mô hình ngây thơ & ít nhất 3 mô hình khác nhau bằng Cross-Validation**
  * **Làm gì:** Chạy `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` trên `train.csv` cho:
    1. **Baseline (ngây thơ):** `DummyClassifier(strategy="most_frequent")` và/hoặc `DummyClassifier(strategy="stratified")`.
    2. **Mô hình 1 (Tuyến tính dễ giải thích):** `LogisticRegression(max_iter=1000, random_state=42)`.
    3. **Mô hình 2 (Cây / Bagging):** `RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)`.
    4. **Mô hình 3 (Boosting mạnh trên dữ liệu bảng):** `HistGradientBoostingClassifier(random_state=42)` (rất nhanh trên 60k dòng).
    * Ghi nhận bảng so sánh `F1`, `Recall`, `Precision`, `ROC-AUC`, `Accuracy` (gồm cả **mean ± std** qua 5 folds) và thời gian chạy.
  * **Hoàn thành khi:** Có bảng so sánh đầy đủ trên CV và chọn được mô hình ứng viên tốt nhất để tuning.
- [ ] **Task 3.4 — Tinh chỉnh siêu tham số (Hyperparameter Tuning)**
  * **Làm gì:** Dùng `RandomizedSearchCV` hoặc `GridSearchCV` (cv=5, scoring=`f1` hoặc `roc_auc`, `n_jobs=-1`) cho ít nhất 1–2 mô hình tốt nhất (ví dụ `HistGradientBoostingClassifier` với `learning_rate`, `max_leaf_nodes`, `max_depth`, `min_samples_leaf`, `l2_regularization`; hoặc `LogisticRegression` với `C`).
  * Kiểm soát tổng số tổ hợp vừa phải (10–20 tổ hợp) để thời gian chạy toàn bộ notebook dưới ~1–2 phút khi vấn đáp.
  * So sánh điểm CV trước và sau tuning.
  * **Hoàn thành khi:** Tìm được bộ siêu tham số tối ưu và lưu thông số vào `outputs/tables/`.
- [ ] **Task 3.5 — Đánh giá ĐÚNG 1 LẦN trên tập Test (`archive/test.csv`)**
  * **Làm gì:** Fit mô hình tốt nhất (và mô hình ngây thơ để đối chiếu) trên toàn bộ `train.csv`, dự đoán 1 lần duy nhất trên `test.csv`.
  * Báo cáo đầy đủ: `F1`, `Recall`, `Precision`, `ROC-AUC`, `Accuracy`, `Confusion Matrix`, kiểm tra độ chênh giữa CV train và Test (có bị overfit không?).
  * **Hoàn thành khi:** Có bảng kết quả test chính thức và ma trận nhầm lẫn.

---

### Giai đoạn 4 — Phần 4: Kiểm chứng và giải thích mô hình (1.5 điểm)
- [ ] **Task 4.1 — Kiểm chứng độ chắc chắn bằng Bootstrap CI 95% (`src/s4_verify_explain.py`)**
  * **Làm gì:**
    * Đối chiếu độ lệch chuẩn giữa các fold CV ở Phần 3.
    * Viết hàm bootstrap trên tập dự đoán của `test.csv` (lấy mẫu lại có hoàn lại `B = 2.000` lần với `np.random.default_rng(42)`) để tính **khoảng tin cậy 95%** cho `F1-score`, `Recall` và `ROC-AUC` trên tập kiểm tra.
  * **Hoàn thành khi:** Có bảng khoảng tin cậy 95% + nhận xét độ ổn định của kết quả.
- [ ] **Task 4.2 — Giải thích mô hình bằng Độ quan trọng hoán vị (Permutation Importance)**
  * **Làm gì:**
    * Chạy `permutation_importance` trên tập test (hoặc validation) với mô hình tốt nhất (`n_repeats=10`, `random_state=42`, `n_jobs=-1`, tính trên mức cột gốc trước `Pipeline` để dễ hiểu!).
    * Vẽ biểu đồ top 10–15 đặc trưng quan trọng nhất kèm thanh sai số (`std`).
    * Đối chiếu xem các biến quan trọng nhất có khớp với EDA ở Phần 2 và logic HR không.
  * **Hoàn thành khi:** Có bảng + biểu đồ Permutation Importance và phần đối chiếu ý nghĩa thực tế.
- [ ] **Task 4.3 — Phân tích lỗi sâu trên ít nhất 5 trường hợp sai nặng nhất**
  * **Làm gì:**
    * Tính xác suất dự đoán `y_prob = model.predict_proba(X_test)[:, 1]`.
    * Lọc ra ít nhất **5–10 trường hợp sai tự tin nhất**: ví dụ top ca **False Positive nặng nhất** (thực tế `Stayed = 0` nhưng mô hình đoán `P(Left)` rất cao) và top ca **False Negative nặng nhất** (thực tế `Left = 1` nhưng mô hình đoán `P(Left)` rất thấp).
    * In toàn bộ đặc trưng gốc của các ca này và giải thích nguyên nhân mô hình sai (ví dụ: nhân viên có profile rất tốt nhưng vẫn nghỉ vì yếu tố cá nhân ngoài dữ liệu, hoặc sự nhiễu ngẫu nhiên trong dữ liệu synthetic).
  * **Hoàn thành khi:** Có bảng chi tiết tối thiểu 5 ca sai kèm phân tích hợp lý cho từng ca.
- [ ] **Task 4.4 — Rà soát rò rỉ dữ liệu lần cuối**
  * **Làm gì:** Đánh giá xem điểm trên tập test có "quá đẹp" một cách đáng ngờ hay không, kiểm tra lại danh sách 22 đặc trưng đầu vào, xác nhận `Pipeline` chỉ `fit` trên tập train và `Employee ID` đã bị loại hoàn toàn.
  * **Hoàn thành khi:** Có mục kiểm tra & xác nhận không rò rỉ dữ liệu rõ ràng.

---

### Giai đoạn 5 — Phần 5: AI đương đại — Hướng 5A (1.5 điểm)
*(Chọn **5A** vì bộ dữ liệu không có cột văn bản tự do để làm 5B)*

- [ ] **Task 5.1 — Giao dữ liệu & câu hỏi cho một Tác tử AI phân tích dữ liệu**
  * **Làm gì:** Đưa `archive/train.csv` (và `archive/test.csv` hoặc chỉ rõ yêu cầu bài toán) kèm câu hỏi dự đoán `Attrition` cho một tác tử AI (ví dụ Data Science Agent của Gemini trong Google Colab hoặc công cụ phân tích dữ liệu khác). Lưu lại **ảnh chụp màn hình hoặc đường liên kết chia sẻ** kèm kết quả/code của tác tử AI.
  * **Hoàn thành khi:** Có đầy đủ bằng chứng (ảnh chụp/link) và ít nhất 3 con số cụ thể từ nhận xét/báo cáo của tác tử AI.
- [ ] **Task 5.2 — Tự tính kiểm chứng & phản biện kết quả AI (`src/s5_ai_compare.py`)**
  * **Làm gì:**
    * Chọn **ít nhất 3 con số** do tác tử AI đưa ra (ví dụ: tỷ lệ nghỉ việc toàn tập, một giá trị thống kê nhóm, điểm mô hình trên tập test của AI) và viết code Python tự tính lại để đối chiếu đúng/sai.
    * So sánh quy trình của AI với bài làm của mình: AI làm tốt hơn/kém hơn ở bước nào? Có mắc các lỗi đã học trên lớp không (ví dụ: đánh giá ngay trên tập train, quên loại `Employee ID`, quên `Pipeline` nên rò rỉ chuẩn hóa, quên so với mô hình ngây thơ, không phân tích sai lệch FP/FN)?
  * **Hoàn thành khi:** Code kiểm chứng chạy ra kết quả đối chiếu rõ ràng và có nhận xét phản biện sắc bén.

---

### Giai đoạn 6 — Phần 6: Kết luận, Tích hợp vào `.ipynb` & Chuẩn bị vấn đáp (0.5đ + 1.5đ)
- [ ] **Task 6.1 — Viết Phần 6: Kết luận cho người dùng HR (0.5 điểm)**
  * **Làm gì:**
    * Tóm tắt kết quả bằng ngôn ngữ dễ hiểu cho nhân sự (HR): mô hình dự đoán đạt mức nào so với đoán mò, HR nên dùng kết quả xác suất để phân nhóm ưu tiên phỏng vấn giữ chân ra sao chứ không thay thế hoàn toàn đánh giá con người.
    * Nêu rõ **giới hạn**: dữ liệu là **mô phỏng (synthetic)** nên quy luật có thể khác thực tế từng công ty Việt Nam hay từng ngành; chỉ là dữ liệu quan sát/giả lập cắt ngang nên **không được kết luận nhân quả** (ví dụ không kết luận chỉ tăng lương chắc chắn giảm nghỉ việc); còn thiếu yếu tố ngoài bảng (sếp trực tiếp, văn hóa nhóm, biến động thị trường).
    * Nêu hướng mở rộng nếu có thêm dữ liệu thật theo thời gian.
  * **Hoàn thành khi:** Phần 6 súc tích, thực tế, tránh mọi ngộ nhận nhân quả.
- [ ] **Task 6.2 — Tích hợp toàn bộ vào `MSSV_DoAn.ipynb` (`src/build_notebook.py`)**
  * **Làm gì:**
    * Copy khung từ [doan_Ki1_2026-2027 (3).ipynb](doan_Ki1_2026-2027%20(3).ipynb) sang `MSSV_DoAn.ipynb` (đặt đúng MSSV của bạn).
    * Điền thông tin cá nhân, tích hợp toàn bộ code sạch (có thể gọi helper hoặc nhúng code tự chạy độc lập 100% trong notebook để nộp chỉ cần file notebook + dữ liệu!) cùng toàn bộ bảng, biểu đồ và nhận xét vào đúng 6 phần.
    * Cập nhật đầy đủ bảng **Nhật ký AI** cho cả 6 phần (kèm bằng chứng ảnh chụp/link Phần 5A).
  * **Hoàn thành khi:** Notebook hoàn chỉnh về nội dung, trình bày gọn gàng, sạch lỗi chính tả.
- [ ] **Task 6.3 — Kiểm thử *Restart & Run All* & Luyện vấn đáp (1.5 điểm)**
  * **Làm gì:**
    * Chạy **Restart & Run All** trên `MSSV_DoAn.ipynb` từ đầu đến cuối: kiểm tra 0 lỗi, biểu đồ hiển thị đẹp, thời gian chạy toàn bộ notebook hợp lý (để lúc vấn đáp thầy yêu cầu sửa nhỏ và chạy lại không bị chờ lâu).
    * Kiểm tra lại gói nộp: `MSSV_DoAn.ipynb`, thư mục dữ liệu (hoặc code tải nếu quá lớn — hiện `archive` nén zip chỉ ~1.8 MB, giải nén ~9.5 MB rất gọn để nộp kèm!), file Nhật ký AI + ảnh chụp 5A.
    * Luyện bài trình bày **5 phút** ngay trên notebook và chuẩn bị câu trả lời nhanh cho các câu hỏi hay gặp (lý do chọn độ đo, ý nghĩa Permutation Importance, giải thích 1 ca dự đoán sai, cách tránh data leakage).
  * **Hoàn thành khi:** *Restart & Run All* pass 100% và bạn nắm chắc từng dòng code trong notebook.
