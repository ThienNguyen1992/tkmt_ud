# Implementation Plan: Phần 4 — Kiểm chứng và Giải thích Mô hình

**Branch**: `004-part4-verification-and-explainability` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Hoàn thiện mục **4. Kiểm chứng và giải thích (1.5 điểm)** nối tiếp trong `23810017_DoAn.ipynb` (giữ nguyên 100% Phần 1–3 và khung trống Phần 5–6) cùng cập nhật Phần 4 trong `23810017_NhatKyAI.md`. Kế hoạch tái sử dụng trực tiếp mô hình đã chốt `best_model` (`HistGradientBoosting (tuned)`), ngưỡng `best_threshold` (`0,34`) và các mảng dự đoán `y_test`, `y_prob_test`, `y_pred_test` từ cuối Phần 3 để: (1) định lượng độ bất định bằng độ lệch chuẩn `5-fold CV` kết hợp `1.000` lần mô phỏng `Bootstrap` (`np.random.default_rng(42)`) cho khoảng tin cậy `95%` của `ROC-AUC`, `F1-score`, `Recall`, `Precision` kèm biểu đồ phân phối; (2) giải thích mô hình trên đúng `48` cột đặc trưng gốc bằng `sklearn.inspection.permutation_importance` (`n_repeats=10`, `random_state=42`, `scoring="roc_auc"`) kèm biểu đồ Top 15 có thanh độ lệch chuẩn và đối chiếu nghiệp vụ HR; (3) trích xuất và phân tích sâu `6` trường hợp dự đoán sai nặng nhất (`3` FP có `y_prob_test` cao nhất + `3` FN có `y_prob_test` thấp nhất); và (4) rà soát toàn diện quy trình chống rò rỉ dữ liệu chứng minh kết quả trung thực.

## Technical Context

**Language/Version**: Python 3.14.7 (môi trường `.venv` có sẵn trong dự án)

**Primary Dependencies**: `numpy` (`2.5.5`), `pandas` (`3.1.2`), `scikit-learn` (`sklearn.inspection.permutation_importance`), `matplotlib`, `seaborn`, cùng `nbformat`, `nbconvert`, `ipykernel`

**Storage**: Đọc nối tiếp trạng thái phiên chạy từ Phần 3 (`X_train`, `X_test`, `y_train`, `y_test`, `best_model`, `best_threshold`, `y_prob_test`, `y_pred_test`, `dict_df`, `cv_summary_df`, `hgb_search`); không lưu tệp trung gian ra đĩa

**Testing**: Thực thi toàn bộ notebook từ Phần 1 đến hết Phần 4 (*Restart & Run All*) qua `nbconvert --execute`, kiểm chứng `0` lỗi, `0` cảnh báo, tổng thời gian `< 150 giây`, và khớp 100% số liệu trong nhận xét Markdown

**Target Platform**: Windows / Đa nền tảng Jupyter Notebook

**Project Type**: Báo cáo Khoa học Dữ liệu & Học máy trên Jupyter Notebook (`23810017_DoAn.ipynb` + `23810017_NhatKyAI.md`)

**Performance Goals**: Thời gian chạy riêng Phần 4 dưới **30 giây**, tổng thời gian từ Phần 1 đến hết Phần 4 dưới **85 giây** (nằm gọn dưới ngưỡng `< 3 phút` toàn bài)

**Constraints**: Không huấn luyện lại hay tinh chỉnh thêm mô hình/ngưỡng trên `X_test`; mọi giải thích luôn dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* và *"mối liên hệ thống kê"*; bảo toàn Phần 1–3 và khung Phần 5–6

**Scale/Scope**: `1.000` lần Bootstrap trên `1.605` mẫu test; `48 × 10` lần hoán vị trên `best_model`; `6` hồ sơ phân tích sai số cực đoan; `1` bảng kiểm toán rò rỉ tổng thể và `2` cụm biểu đồ phân tích

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc / Cổng Hiến pháp (`v1.0.0`) | Trạng thái | Đối chiếu Thiết kế Cụ thể |
|---|:---:|---|
| **I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)** | **PASS** | Tái sử dụng mảng dự đoán `y_prob_test`, `y_pred_test` đã chốt một lần ở cuối Phần 3; không chỉnh sửa tham số mô hình hay ngưỡng quyết định; có mục riêng (Mục 4.4) kiểm toán lại toàn bộ danh sách 48 biến, chỉ số tách train/test và sự nhất quán CV vs Test. |
| **II. Tính tái lập & chất lượng thực thi — Reproducibility** | **PASS** | Cố định `np.random.default_rng(42)` cho Bootstrap 1.000 lần và `random_state=42` cho `permutation_importance(..., n_repeats=10)`; chạy *Restart & Run All* 0 lỗi dưới 90 giây (`<< 3 phút`). |
| **III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng** | **PASS** | Định lượng đầy đủ bất định (CV Std + Bootstrap 95% CI cho 4 độ đo), giải thích mô hình cây bằng `Permutation Importance` trên 48 biến gốc, và phân tích chi tiết 6 ca sai nặng nhất (`3` FP + `3` FN). |
| **IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát** | **PASS** | Phân tích yếu tố quan trọng chỉ kết luận *mối liên hệ thống kê*, dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"*, hồ sơ 6 ca lỗi ẩn danh (không PII), không phán xét cá nhân. |
| **V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI** | **PASS** | Mọi bảng số liệu (Bootstrap CI, Top 15 Permutation Importance, 6 ca sai nặng, Kiểm toán rò rỉ) và cả 2 biểu đồ đều có nhận xét định lượng tiếng Việt ngay bên dưới khớp 100% output; cập nhật Nhật ký AI Phần 4 ở cả 2 tệp. |
| **Cổng Chất lượng 1, 2 & 3** | **PASS** | Phủ kín 4/4 tiêu chí chấm điểm Phần 4 (1,5 điểm). |

## Project Structure

### Documentation (this feature)

```text
specs/004-part4-verification-and-explainability/
├── plan.md                                  # Kế hoạch triển khai kỹ thuật Phần 4
├── research.md                              # Thiết kế Bootstrap, Permutation Importance 48 biến & kiểm toán rò rỉ Phase 0
├── data-model.md                            # Mô hình dữ liệu kết quả kiểm chứng, Top 15 & 6 ca lỗi Phase 1
├── quickstart.md                            # Hướng dẫn chạy & kiểm chứng Phần 4
├── contracts/
│   └── part4-deliverables-contract.md       # Hợp đồng cấu trúc Phần 4 & Nhật ký AI
└── tasks.md                                 # Danh sách đầu việc chi tiết (tạo bởi /speckit.tasks)
```

### Source Code (repository root)

```text
do_an_speckit/
├── 23810017_DoAn.ipynb                      # Báo cáo chính: giữ nguyên Phần 1-3 & khung Phần 5-6, hoàn thiện Phần 4 + Nhật ký AI
├── 23810017_NhatKyAI.md                     # Cập nhật hàng Phần 4 và bằng chứng tự kiểm chứng số liệu
└── data/
    └── GSS_stata.zip                        # Nguồn dữ liệu gốc đã xác thực từ Phần 1
```

**Structure Decision**: Kế thừa trực tiếp trạng thái bộ nhớ từ Phần 3 ngay trên `23810017_DoAn.ipynb` để bảo đảm tính liền mạch khi giảng viên bấm *Restart & Run All*.

## Complexity Tracking

Không có vi phạm nào đối với [constitution.md](../../.specify/memory/constitution.md) (`0` violations).
