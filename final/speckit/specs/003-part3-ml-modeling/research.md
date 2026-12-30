# Phase 0 Research: Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc

**Feature**: `003-part3-ml-modeling`
**Date**: 2026-12-25
**Spec**: [spec.md](./spec.md)

## 1. Thiết kế Bộ Tiền xử lý Khép kín (`ColumnTransformer` + `Pipeline`) & Khả năng Tương thích `scikit-learn 1.10.0`

- **Decision**: Đóng gói toàn bộ khâu tiền xử lý trong hàm tạo `build_preprocessor()` trả về `ColumnTransformer`:
  - **Nhánh định lượng (`QUANT_COLS` — `6` biến: `age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`)**: `Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])`.
  - **Nhánh phân loại & thứ bậc Likert QWL (`CAT_COLS` — `42` biến còn lại)**: `Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))])`.
- **Rationale**:
  1. Bảo đảm **Zero Data Leakage**: Khi bọc trong `Pipeline([("pre", build_preprocessor()), ("clf", estimator)])`, `SimpleImputer`, `StandardScaler` và `OneHotEncoder` chỉ được `fit` trên tập huấn luyện của từng fold bên trong `cross_validate`, `GridSearchCV`/`RandomizedSearchCV`, `cross_val_predict` và lần `fit` cuối trên `X_train` (`6.420` mẫu).
  2. Tham số `sparse_output=False` xuất ma trận dày (dense) tương thích đồng nhất với cả `LogisticRegression`, `RandomForestClassifier` và `HistGradientBoostingClassifier` (yêu cầu đầu vào dense) với kích thước sau OHE hoàn toàn nhẹ (~`6.420 × ~170` cột).
  3. **Phát hiện quan trọng trên `scikit-learn 1.10.0`**: Tham số `C` của `LogisticRegression` bị đánh dấu *deprecated* từ bản `1.10` (phát sinh `FutureWarning` lặp lại nhiều lần khi chạy CV/GridSearch). Sử dụng tham số chính quy mới `alpha` (`alpha = 1 / C`) giúp triệt tiêu 100% cảnh báo đỏ mà vẫn cho kết quả toán học tương đương tuyệt đối.
  4. **Cảnh báo `UndefinedMetricWarning` ở `DummyClassifier(strategy="most_frequent")`**: Vì dự đoán toàn lớp `0`, `precision` của lớp `1` là `0/0`; sử dụng `make_scorer(precision_score, zero_division=0)` và `make_scorer(f1_score, zero_division=0)` giúp bảng CV sạch sẽ, không phát sinh cảnh báo.
- **Alternatives considered**:
  - *Dùng `OrdinalEncoder` riêng cho 32 biến Likert và `OneHotEncoder` cho biến định danh*: Bị loại bỏ vì yêu cầu Phần 3 chỉ định dùng `OneHotEncoder(handle_unknown="ignore")` cho biến phân loại và thứ bậc Likert QWL, đồng thời OHE giúp `LogisticRegression` nắm bắt được hiệu ứng phi tuyến mạnh ở các mức bất mãn cực đoan (như đã thấy ở Biểu đồ 1 Phần 2).

## 2. So sánh 5-Fold CV & Không gian Tìm kiếm Siêu tham số Gọn (< 90 giây)

- **Decision**:
  1. **Vòng so sánh cơ sở trên `X_train` (`6.420` mẫu) bằng `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`**:
     - `DummyClassifier(strategy="most_frequent")` & `DummyClassifier(strategy="stratified", random_state=42)`
     - `LogisticRegression(max_iter=1000, random_state=42)` (mặc định & `class_weight="balanced"`)
     - `RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)`
     - `HistGradientBoostingClassifier(random_state=42)`
     Xuất bảng `Mean ± Std` của 5 độ đo: `ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`.
  2. **Tinh chỉnh siêu tham số trên 2 mô hình dẫn đầu (`GridSearchCV` + `RandomizedSearchCV`, `cv=5`, `scoring={"roc_auc": "roc_auc", "f1": "f1"}`, `refit="roc_auc"`)**:
     - `LogisticRegression` (`GridSearchCV`, `12` cấu hình × `5` folds = `60` fits, ~`6` giây): `clf__alpha` ∈ `[0.2, 1.0, 2.0, 10.0, 20.0, 100.0]`, `clf__class_weight` ∈ `[None, "balanced"]`.
     - `HistGradientBoostingClassifier` (`RandomizedSearchCV`, `n_iter=8` × `5` folds = `40` fits, ~`29` giây): `clf__learning_rate` ∈ `[0.03, 0.05, 0.08, 0.1]`, `clf__max_leaf_nodes` ∈ `[15, 31, 63]`, `clf__min_samples_leaf` ∈ `[20, 40, 80]`, `clf__l2_regularization` ∈ `[0.0, 0.5, 1.0, 5.0]`, `clf__max_iter` ∈ `[100, 200]`.
- **Rationale**: Thử nghiệm thực tế trên `X_train` cho thấy toàn bộ bước CV cơ sở (~`11s`) + tinh chỉnh 2 mô hình (~`35s`) + quét ngưỡng OOF (~`5s`) tốn tổng cộng dưới **55 giây** (thấp hơn rất nhiều so với ngưỡng `< 90 giây` cho Phần 3 và `< 3 phút` toàn đồ án). Đặc biệt, sau tinh chỉnh, `HistGradientBoostingClassifier` tăng `ROC-AUC` từ `0,7996` lên `0,8065` và `LogisticRegression` (`alpha=20.0`) đạt `0,8034`, vượt trội hoàn toàn so với mốc ngây thơ (`0,5000`).
- **Alternatives considered**:
  - *Dùng `GridSearchCV` toàn phần trên `RandomForestClassifier` + `HistGradientBoostingClassifier`*: Bị loại bỏ vì số lượng tổ hợp lớn dễ đẩy thời gian chạy vượt quá 2–3 phút, vi phạm ràng buộc `< 90 giây` cho Phần 3.

## 3. Biện luận Độ đo HR & Tối ưu Ngưỡng Quyết định Out-of-Fold (Zero Leakage)

- **Decision**:
  - **Biện luận chi phí HR**: Trong bài toán cảnh báo sớm ý định nghỉ việc/đổi việc ở cấp nhóm/phòng ban, sai lầm *False Negative* (bỏ sót nhóm nhân sự đang có ý định rời đi, dẫn tới mất người và tốn chi phí tuyển dụng/đào tạo thay thế, gián đoạn dự án) đắt hơn nhiều so với *False Positive* (bộ phận HR đầu tư rà soát, cải thiện môi trường/chính sách phúc lợi cho nhóm vốn vẫn hài lòng — vốn mang lại lợi ích phụ tích cực cho văn hóa doanh nghiệp). Vì vậy không dùng `Accuracy` làm độ đo duy nhất (do `Dummy` đạt `58,79%` nhưng `Recall = 0`), mà dùng `ROC-AUC` để đánh giá năng lực xếp hạng tổng quát độc lập ngưỡng, kết hợp `F1-score` và `Recall` (đi kèm `Precision` và `Confusion Matrix`) làm độ đo quyết định chính.
  - **So sánh & chọn cặp (mô hình, ngưỡng) hoàn toàn trên OOF predictions của `X_train`**: Trên mô hình tốt nhất sau tinh chỉnh (và đối chiếu thêm với mô hình á quân tốt nhất nếu cần ở trạng thái không bị bóp méo xác suất bởi `class_weight="balanced"`), dùng `cross_val_predict(..., cv=cv, method="predict_proba")[:, 1]` trên `X_train` để quét ngưỡng `t ∈ [0.30, 0.65]` (bước `0.01`), chọn ngưỡng `best_threshold` tối đa hóa `F1-score` (khi đó `Recall` thường đạt ~`0,74–0,77` mà vẫn giữ `Precision` > `0,63`, cân bằng chi phí FN/FP hợp lý hơn ngưỡng mặc định `0,50`).
- **Rationale**: Tuân thủ tuyệt đối Nguyên tắc I & III của Hiến pháp: tách biệt hoàn toàn bước tìm mô hình + tìm ngưỡng trên tập huấn luyện (`OOF`) trước khi mở khóa tập kiểm tra đúng 1 lần duy nhất.
- **Alternatives considered**:
  - *Chọn ngưỡng tối ưu ngay trên đường cong ROC/PR của `X_test`*: Bị loại bỏ tuyệt đối vì đây là lỗi rò rỉ dữ liệu nghiêm trọng.

## 4. Đánh giá Duy nhất Một lần trên Tập Kiểm tra & Biến Lưu giữ cho Phần 4

- **Decision**: Sau khi chốt `best_model` (fit trên toàn bộ `X_train`, `y_train`) và `best_threshold` từ kết quả OOF, thực hiện dự đoán **ĐÚNG MỘT LẦN DUY NHẤT** trên `X_test`:
  - Lưu trực tiếp các biến trong phiên chạy: `best_model`, `best_model_name`, `best_threshold`, `y_prob_test`, `y_pred_test` (và `y_pred_test_default` ở ngưỡng `0,50` để đối chiếu minh bạch trong nhận xét nếu hữu ích) để Phần 4 tái sử dụng cho Bootstrap 95%, Permutation Importance và phân tích 5 ca sai số lớn nhất.
  - Vẽ cụm biểu đồ đánh giá tập kiểm tra gồm: (1) **Ma trận nhầm lẫn** (*Confusion Matrix* với số lượng & tỷ lệ %), (2) **Đường cong ROC** (hiển thị điểm vận hành tại ngưỡng đã chọn và `ROC-AUC`), và (3) **Đường cong Hiệu chuẩn xác suất** (*Calibration curve* kèm điểm Brier score) — cùng bảng tổng hợp đối chiếu CV (train) vs Test (`1.605` mẫu).
- **Rationale**: Đáp ứng trọn vẹn 5/5 tiêu chí chấm điểm của Phần 3 (2,5 điểm) và chuẩn bị cầu nối dữ liệu sạch sang Phần 4.
