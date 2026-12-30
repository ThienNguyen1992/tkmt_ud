# Phase 0 Research: Phần 4 — Kiểm chứng và Giải thích Mô hình

**Feature**: `004-part4-verification-and-explainability`
**Date**: 2026-12-25
**Spec**: [spec.md](./spec.md)

## 1. Thiết kế Mô phỏng Bootstrap 1.000 Lần trên Kết quả Tập Kiểm tra

- **Decision**: Sử dụng `rng = np.random.default_rng(42)` để thực hiện `n_bootstraps = 1000` lần lấy mẫu lại có hoàn lại (`rng.integers(0, len(y_test), size=len(y_test))`) trực tiếp trên bộ ba mảng kết quả đã lưu từ cuối Phần 3 (`y_test`, `y_prob_test`, `y_pred_test` kích thước `1.605`), không huấn luyện lại và không thay đổi ngưỡng khóa `0,34`. Tại mỗi vòng lặp hợp lệ (có đủ 2 lớp `0` và `1`), tính 4 độ đo `ROC-AUC`, `F1-score`, `Recall`, `Precision`, sau đó trích khoảng tin cậy `95%` bằng phân vị `[2.5, 97.5]` (`np.percentile(..., [2.5, 97.5])`), đối chiếu cạnh độ lệch chuẩn 5-fold CV của mô hình chốt trên tập huấn luyện (`0,8065 ± 0,0124` ROC-AUC), và vẽ cụm `4` biểu đồ histogram phân phối Bootstrap kèm vạch trung bình và cận khoảng tin cậy 95%.
- **Rationale**: Tái sử dụng trực tiếp đầu ra đã chấm một lần ở cuối Phần 3 để định lượng sai số do chọn mẫu hữu hạn trên `1.605` mẫu kiểm tra với chi phí tính toán `< 2` giây và độ tái lập 100% nhờ `default_rng(42)`.
- **Alternatives considered**:
  - *Bootstrap bằng cách huấn luyện lại 1.000 mô hình trên tập train*: Bị loại bỏ vì tốn nhiều giờ chạy, vi phạm ràng buộc `< 3 phút` và không trả lời đúng câu hỏi *"độ bất định của các con số đo được trên tập kiểm tra"*.

## 2. Thiết kế `Permutation Importance` theo Đúng 48 Biến Gốc

- **Decision**: Gọi trực tiếp `sklearn.inspection.permutation_importance(best_model, X_test, y_test, scoring="roc_auc", n_repeats=10, random_state=42, n_jobs=-1)` trên đối tượng `Pipeline` hoàn chỉnh (`best_model`) với đầu vào `X_test` dạng `pd.DataFrame` có đúng `48` cột gốc. Sau đó ghép thêm tên/mô tả tiếng Việt từ từ điển biến Phần 1, xuất bảng xếp hạng Top 15 đặc trưng quan trọng nhất (`Mean ± Std`) và vẽ biểu đồ thanh ngang có thanh sai số (`xerr=std`), cuối cùng đối chiếu chặt chẽ tính hợp lý chuyên môn HR.
- **Rationale**:
  1. Khi truyền `Pipeline` hoàn chỉnh và `DataFrame` `48` cột gốc vào `permutation_importance`, mỗi lần hoán vị xáo trộn trọn vẹn một biến gốc trước khi đi qua `ColumnTransformer` (`OneHotEncoder`), nhờ đó điểm quan trọng được tính gộp đúng theo từng câu hỏi khảo sát gốc thay vì bị phân mảnh thành 174 cột One-Hot rời rạc.
  2. Dùng `scoring="roc_auc"` phản ánh trực tiếp mức suy giảm năng lực xếp hạng xác suất tổng quát của mô hình xác suất `HistGradientBoostingClassifier` mà không phụ thuộc điểm cắt đơn lẻ.
- **Alternatives considered**:
  - *Gọi `permutation_importance` trên ma trận 174 cột sau `OneHotEncoder`*: Bị loại bỏ vì làm xé lẻ mức độ ảnh hưởng của một biến (ví dụ `satjob1` bị tách làm 4 cột riêng), khó giải thích cho người quản lý HR không chuyên.

## 3. Chiến lược Phân tích Lỗi 6 Ca Nặng Nhất & Rà soát Rò rỉ Tổng thể

- **Decision**:
  - **Phân tích lỗi (`Mục 4.3`)**: Lọc trên tập kiểm tra `3` ca *False Positive* (`y_true == 0` nhưng `y_prob_test` cao nhất) và `3` ca *False Negative* (`y_true == 1` nhưng `y_prob_test` thấp nhất). Dùng mã dòng ẩn danh (`Test_Row_ID` = chỉ số gốc trên `df_qwl`), in bảng hồ sơ gọn gồm xác suất dự đoán, nhãn thật, và ~10–12 đặc trưng có độ quan trọng/ngữ nghĩa cao nhất (kèm nhãn tiếng Việt dễ đọc từ `ORDINAL_LABELS` và giữ nguyên chữ `NaN` nếu khuyết) để phân tích cụ thể nguyên nhân mô hình sai ở từng trường hợp.
  - **Rà soát rò rỉ dữ liệu (`Mục 4.4`)**: Xây dựng bảng kiểm toán tổng thể 5 hạng mục (danh sách `48` đặc trưng vs cột cấm; tách khóa `X_test` trước EDA; đóng gói `Pipeline` chỉ `fit` trên train; tinh chỉnh & tối ưu ngưỡng OOF chỉ trên train; đối chiếu tính nhất quán `CV ROC-AUC = 0,8065 ± 0,0124` vs `Test ROC-AUC = 0,8151` và lý giải vì sao kết quả không đạt `0,99` "quá đẹp" giả tạo trên dữ liệu thái độ khảo sát con người).
- **Rationale**: Hoàn thành trọn vẹn cả 4 yêu cầu chấm điểm Phần 4 (1,5 điểm) và chuẩn bị nền tảng vững chắc cho Phần 5 (AI đương đại) và Phần 6 (Kết luận).
