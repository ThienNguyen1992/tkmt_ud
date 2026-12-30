# Deliverable Contract: Phần 3 — Mô hình Học máy & Nhật ký AI

**Feature**: `003-part3-ml-modeling`
**Date**: 2026-12-25

## 1. Hợp đồng Cấu trúc Notebook (`23810017_DoAn.ipynb`)

1. **Bảo toàn Phần 1–2 & Khung Phần 4–6**:
   - Toàn bộ cells Phần 1 (`0..14`) và Phần 2 (`15..31`) giữ nguyên 100% nội dung và kết quả.
   - Toàn bộ đề mục và cell khung trống từ `## 4. Kiểm chứng và giải thích (1.5 điểm)` đến `*(Kết luận)*` giữ nguyên vẹn cho các chặng sau.
2. **Nội dung Bắt buộc trong Mục `## 3. Mô hình học máy (2.5 điểm)`**:
   - **Mục 3.1 — Xác nhận phân tách khóa kín & Pipeline tiền xử lý**: Xác nhận lại `X_train (6420, 48)` / `X_test (1605, 48)`, xây dựng `ColumnTransformer` (`median + StandardScaler` cho `6` biến định lượng; `most_frequent + OneHotEncoder(handle_unknown="ignore", sparse_output=False)` cho `42` biến phân loại & Likert QWL), kiểm tra biến đổi mẫu trên `X_train` không chạm `X_test`.
   - **Mục 3.2 — So sánh mô hình ngây thơ & 3 họ mô hình học máy (`5-fold StratifiedKFold CV`)**: Bảng `Mean ± Std` (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`) cho `DummyClassifier` (`most_frequent`, `stratified`), `LogisticRegression` (mặc định & `balanced`), `RandomForestClassifier`, `HistGradientBoostingClassifier` kèm nhận xét định lượng ngay bên dưới.
   - **Mục 3.3 — Tinh chỉnh siêu tham số trên tập huấn luyện**: Kết quả `GridSearchCV` (`LogisticRegression` dùng `alpha`) và `RandomizedSearchCV` (`HistGradientBoostingClassifier`), bảng đối chiếu trước – sau tinh chỉnh trên CV kèm nhận xét định lượng ngay bên dưới.
   - **Mục 3.4 — Biện luận độ đo HR & Tối ưu ngưỡng Out-of-Fold**: Phân tích chi phí bất đối xứng *False Negative* vs *False Positive*, vai trò `ROC-AUC`, `F1-score`, `Recall`, `Precision`, ma trận nhầm lẫn, biểu đồ đường cong `F1 / Recall / Precision` theo ngưỡng trên dự đoán *out-of-fold* của `X_train` và chốt `best_model` + `best_threshold` trước khi chạm tập test.
   - **Mục 3.5 — Đánh giá ĐÚNG MỘT LẦN trên tập kiểm tra**: `fit` `best_model` trên toàn bộ `X_train`, gọi `predict_proba(X_test)` đúng 1 lần duy nhất, xuất bảng đối chiếu CV vs Test, vẽ cụm 3 biểu đồ (**Confusion Matrix**, **ROC Curve**, **Calibration Curve**) sắc nét bằng tiếng Việt kèm nhận xét chi tiết ngay bên dưới.
3. **Mục `## Nhật ký AI`**:
   - Cập nhật hàng `3` trong bảng cuối notebook `23810017_DoAn.ipynb` và đồng bộ mục Phần 3 trong `23810017_NhatKyAI.md`.

## 2. Hợp đồng Trạng thái Biến cho Phần 4 (In-Memory State Contract)

Sau khi chạy hết các cell Phần 1 → Phần 3 trong kernel:
- `best_model`: `Pipeline` đã `fit` trên toàn bộ `X_train (6420, 48)`.
- `best_threshold`: `float` đã khóa từ dự đoán OOF trên `X_train`.
- `y_prob_test`, `y_pred_test`: mảng dự đoán kích thước `(1605,)` ứng với `X_test` và `y_test` để Phần 4 chạy thẳng Bootstrap 95%, Permutation Importance và phân tích sai số mà không cần chấm lại tập test.
