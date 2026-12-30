# Data Model: Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc

**Feature**: `003-part3-ml-modeling`
**Date**: 2026-12-25
**Input State**: `X_train` (`(6420, 48)`), `X_test` (`(1605, 48)`), `y_train` (`(6420,)`), `y_test` (`(1605,)`) đã tách khóa và làm sạch tất định từ Phần 2.

## 1. Kiến trúc Bộ Tiền xử lý (`PreprocessingPipeline`)

| Nhánh biến | Danh sách cột (`48` biến) | Các bước trong `Pipeline` | Quy tắc Fit |
|---|---|---|---|
| `num` (Định lượng, `6` biến) | `age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays` | `SimpleImputer(strategy="median")` → `StandardScaler()` | Chỉ `fit` trên tập huấn luyện của từng fold CV và toàn bộ `X_train` khi chốt mô hình |
| `cat` (Định danh & Thứ bậc QWL, `42` biến) | `localnum`, `wrkhome`, `chngtme`, `mustwork`, `secondwk`, `laidoff`, `wrkstat`, `wrkgovt`, `wrktype`, `wrksched` + 32 biến Likert QWL | `SimpleImputer(strategy="most_frequent")` → `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` | Chỉ `fit` trên tập huấn luyện; không gian OHE tương thích cả mô hình tuyến tính và cây |

## 2. Danh mục Mô hình & Không gian Tinh chỉnh trên Tập Huấn luyện (`ModelSuiteConfig`)

- **Cross-Validation chuẩn**: `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` trên `(X_train, y_train)` (`6.420` mẫu).
- **Mô hình baseline & 3 họ học máy so sánh ban đầu**:
  1. `DummyClassifier(strategy="most_frequent")` và `DummyClassifier(strategy="stratified", random_state=42)`
  2. `LogisticRegression(max_iter=1000, random_state=42)` (mặc định và `class_weight="balanced"`)
  3. `RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)`
  4. `HistGradientBoostingClassifier(random_state=42)`
- **Không gian tinh chỉnh siêu tham số trên `X_train`**:
  - `LogisticRegression` (`GridSearchCV`, `12` tổ hợp): `clf__alpha ∈ [0.2, 1.0, 2.0, 10.0, 20.0, 100.0]`, `clf__class_weight ∈ [None, "balanced"]`.
  - `HistGradientBoostingClassifier` (`RandomizedSearchCV`, `n_iter=8`, `random_state=42`): `clf__learning_rate ∈ [0.03, 0.05, 0.08, 0.1]`, `clf__max_leaf_nodes ∈ [15, 31, 63]`, `clf__min_samples_leaf ∈ [20, 40, 80]`, `clf__l2_regularization ∈ [0.0, 0.5, 1.0, 5.0]`, `clf__max_iter ∈ [100, 200]`.

## 3. Thực thể Lựa chọn Ngưỡng Out-of-Fold & Đánh giá Tập Kiểm tra (`FinalTestArtifacts`)

| Biến phiên chạy (Kernel State) | Kiểu & Kích thước | Vai trò & Ràng buộc |
|---|---|---|
| `best_model` | `sklearn.pipeline.Pipeline` | Mô hình tốt nhất sau tinh chỉnh, được `fit` 1 lần trên toàn bộ `X_train` (`6.420` mẫu) |
| `best_model_name` | `str` | Tên định danh mô hình tốt nhất được chọn từ CV |
| `best_threshold` | `float` (trong `[0.30, 0.65]`) | Ngưỡng xác suất tối ưu `F1-score` xác định hoàn toàn trên dự đoán *out-of-fold* của `X_train` |
| `y_prob_test` | `np.ndarray` (`(1605,)`) | Xác suất dự đoán lớp `1` trên `X_test` (gọi `predict_proba` ĐÚNG 1 LẦN duy nhất) |
| `y_pred_test` | `np.ndarray` (`(1605,)`) | Nhãn dự đoán nhị phân `(y_prob_test >= best_threshold).astype(int)` lưu lại cho Phần 4 |
| `cv_summary_df`, `test_metrics_df` | `pd.DataFrame` | Bảng `Mean ± Std` qua 5 folds CV và bảng đối chiếu hiệu năng CV vs Test |
