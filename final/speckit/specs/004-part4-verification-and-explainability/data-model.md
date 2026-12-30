# Data Model: Phần 4 — Kiểm chứng và Giải thích Mô hình

**Feature**: `004-part4-verification-and-explainability`
**Date**: 2026-12-25
**Input State**: `X_train` (`(6420, 48)`), `X_test` (`(1605, 48)`), `y_test` (`(1605,)`), `best_model`, `best_model_name`, `best_threshold`, `y_prob_test`, `y_pred_test`, `cv_summary_df`, `hgb_search` từ Phần 3.

## 1. Thực thể Định lượng Độ Bất định (`BootstrapUncertaintyReport`)

| Thuộc tính | Giá trị / Công thức | Ràng buộc |
|---|---|---|
| `n_bootstraps` | `1.000` | Số lần lấy mẫu lại có hoàn lại trên `1.605` mẫu tập kiểm tra |
| `random_state` | `42` (`np.random.default_rng(42)`) | Cố định theo Nguyên tắc II của Hiến pháp |
| `metrics` | `ROC-AUC`, `F1-score`, `Recall`, `Precision` | Tính khoảng tin cậy `95%` (`percentile 2,5% – 97,5%`) và ghép kèm `CV Mean ± Std` của `best_model` |

## 2. Thực thể Giải thích Đặc trưng (`PermutationImportance48`)

| Thuộc tính | Giá trị / Công thức | Ràng buộc |
|---|---|---|
| `estimator` | `best_model` (`Pipeline` hoàn chỉnh) | Phải gọi trên `Pipeline` để hoán vị gộp theo `48` biến gốc |
| `X_eval`, `y_eval` | `X_test` (`(1605, 48)`), `y_test` | Giữ đúng thứ tự `48` cột trong `FEATURE_COLS` |
| `scoring` | `"roc_auc"` | Đánh giá mức suy giảm xếp hạng xác suất tổng quát |
| `n_repeats`, `random_state` | `10`, `42` | Tạo `importances_mean` và `importances_std` cho toàn bộ `48` biến; trực quan hóa Top `15` |

## 3. Thực thể Hồ sơ Phân tích Sai số (`TopErrorCaseProfiles`)

- **Nhóm *False Positive* nặng nhất (`top_fp_df`)**: `3` bản ghi có `y_test == 0` với giá trị `y_prob_test` cao nhất (dự đoán rất chắc chắn có ý định đổi việc nhưng thực tế trả lời *"not at all likely"*).
- **Nhóm *False Negative* nặng nhất (`top_fn_df`)**: `3` bản ghi có `y_test == 1` với giá trị `y_prob_test` thấp nhất (dự đoán rất chắc chắn gắn bó nhưng thực tế trả lời có ý định tìm việc mới).
- **Cột hồ sơ hiển thị**: `Mã dòng (Test Index)`, `Loại sai (FP/FN)`, `Nhãn thật`, `Xác suất dự đoán P(y=1)`, cùng các đặc trưng trọng yếu nhất (lấy tự động theo Top đặc trưng quan trọng của Permutation Importance kết hợp các biến nền như `age`, `yearsjob`, `realrinc`, `satjob1`, `jobfind1`, `fairearn`, `jobsecok`, `stress`, `promteok`, `wkvsfam`), ẩn danh hoàn toàn không PII.

## 4. Thực thể Kiểm toán Rò rỉ Tổng thể (`EndToEndLeakageAudit`)

- Kiểm tra lại `len(FEATURE_COLS) == 48`, `set(FEATURE_COLS).isdisjoint(FORBIDDEN_COLS)`, `len(set(X_train.index) & set(X_test.index)) == 0`, chênh lệch `Test ROC-AUC - CV ROC-AUC`, và tổng hợp bảng kiểm chứng 5 tiêu chí từ Phần 1 → Phần 4.
