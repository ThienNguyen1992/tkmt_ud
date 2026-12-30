# Implementation Plan: Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc

**Branch**: `003-part3-ml-modeling` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Hoàn thiện mục **3. Mô hình học máy (2.5 điểm)** nối tiếp trong `23810017_DoAn.ipynb` (giữ nguyên 100% Phần 1–2 và bảo toàn khung trống Phần 4–6) cùng cập nhật Phần 3 trong `23810017_NhatKyAI.md`. Kế hoạch sử dụng `scikit-learn` (`ColumnTransformer`, `Pipeline`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `StratifiedKFold`, `cross_validate`, `GridSearchCV`, `RandomizedSearchCV`, `cross_val_predict`) để đóng gói quy trình tiền xử lý chống rò rỉ dữ liệu trên đúng phép tách khóa `6.420` train / `1.605` test (`random_state=42`); so sánh `DummyClassifier` với 3 họ mô hình (`LogisticRegression` dùng tham số `alpha` chuẩn `sklearn 1.10`, `RandomForestClassifier`, `HistGradientBoostingClassifier`) qua `5-fold StratifiedKFold CV`; tinh chỉnh siêu tham số gọn (< 90s toàn Phần 3) cho `LogisticRegression` và `HistGradientBoostingClassifier`; tối ưu ngưỡng xác suất theo chi phí HR (*False Negative* vs *False Positive*) trên dự đoán *out-of-fold* của tập train; chốt duy nhất 1 mô hình tốt nhất để chấm điểm **đúng một lần** trên tập test kèm biểu đồ **Confusion Matrix**, **ROC Curve**, **Calibration Curve** và lưu giữ biến (`best_model`, `best_threshold`, `y_prob_test`, `y_pred_test`) trong bộ nhớ cho Phần 4.

## Technical Context

**Language/Version**: Python 3.14.7 (môi trường `.venv` có sẵn trong dự án)

**Primary Dependencies**: `scikit-learn` (`1.10.0`), `numpy` (`2.5.5`), `pandas` (`3.1.2`), `matplotlib`, `seaborn` (chỉ vẽ đồ thị), cùng `nbformat`, `nbconvert`, `ipykernel`

**Storage**: Tái sử dụng trực tiếp các biến trong phiên chạy từ Phần 2 (`X_train`, `X_test`, `y_train`, `y_test`) và giữ lại trong RAM các biến đầu ra (`best_model`, `best_threshold`, `y_prob_test`, `y_pred_test`) cho Phần 4

**Testing**: Thực thi lại toàn bộ notebook từ Phần 1 đến hết Phần 3 (*Restart & Run All*) qua `nbconvert --execute`, kiểm chứng `0` lỗi, `0` cảnh báo (`FutureWarning`/`UndefinedMetricWarning`), tổng thời gian Phần 3 `< 90 giây`, và `X_test` chỉ được chấm điểm đúng 1 lần

**Target Platform**: Windows / Đa nền tảng Jupyter Notebook

**Project Type**: Báo cáo Khoa học Dữ liệu & Học máy trên Jupyter Notebook (`23810017_DoAn.ipynb` + `23810017_NhatKyAI.md`)

**Performance Goals**: Thời gian thực thi riêng Phần 3 dưới **60 giây** (ngưỡng mục tiêu `< 90 giây`), tổng thời gian từ đầu Phần 1 đến hết Phần 3 dưới **75 giây** (nằm gọn trong giới hạn `< 3 phút` toàn bài của Hiến pháp)

**Constraints**: Zero Data Leakage tuyệt đối (`fit` tiền xử lý và tìm ngưỡng chỉ trên `X_train`/CV/OOF; `X_test` chỉ đánh giá đúng 1 lần cuối Phần 3); không làm xáo trộn Phần 1–2 hay khung Phần 4–6; mọi bảng và biểu đồ phải có nhận xét tiếng Việt định lượng khớp 100% output thực tế

**Scale/Scope**: `6.420 × 48` tập huấn luyện (sau `OneHotEncoder` ~170+ đặc trưng), `1.605 × 48` tập kiểm tra; `5-fold StratifiedKFold`, `12` cấu hình `GridSearchCV` + `8` cấu hình `RandomizedSearchCV`, quét ngưỡng OOF và `3` biểu đồ đánh giá cuối

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc / Cổng Hiến pháp (`v1.0.0`) | Trạng thái | Đối chiếu Thiết kế Cụ thể |
|---|:---:|---|
| **I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)** | **PASS** | Kế thừa tập kiểm tra đã khóa từ Phần 2; mọi bước `SimpleImputer`, `StandardScaler`, `OneHotEncoder` đóng gói trong `ColumnTransformer` + `Pipeline`; mọi bước so sánh mô hình, tuning và chọn ngưỡng chỉ chạy trên `X_train`/OOF; `X_test` chỉ đánh giá đúng 1 lần ở cuối Phần 3. |
| **II. Tính tái lập & chất lượng thực thi — Reproducibility** | **PASS** | Cố định `random_state=42` ở mọi bộ phân tách, `StratifiedKFold`, `RandomizedSearchCV` và mọi mô hình; thời gian chạy Phần 3 ~`45–55s` (`<< 90s`), toàn bài `< 3 phút`, `0` lỗi và `0` cảnh báo. |
| **III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng** | **PASS** | Dùng `DummyClassifier` làm baseline cùng 3 mô hình dễ giải thích (`LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`); báo cáo `Mean ± Std` qua 5 folds; tinh chỉnh siêu tham số cho 2 mô hình tốt nhất; phân tích bất đối xứng FN vs FP và báo cáo đầy đủ `F1`, `Recall`, `Precision`, `ROC-AUC`, `Confusion Matrix`, `Calibration`. |
| **IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát** | **PASS** | Luôn dùng thuật ngữ *"ý định nghỉ việc/đổi việc"*, *"mối liên hệ thống kê"*, và định hướng ngưỡng HR phục vụ can thiệp chính sách ở cấp nhóm/phòng ban, không sàng lọc cá nhân. |
| **V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI** | **PASS** | Toàn bộ bảng đối chiếu CV, tuning, tối ưu ngưỡng OOF, bảng tổng hợp test và các biểu đồ (ngưỡng OOF, Confusion Matrix, ROC, Calibration) đều có Markdown nhận xét định lượng tiếng Việt ngay bên dưới khớp 100% output; cập nhật Nhật ký AI Phần 3 ở cả 2 tệp. |
| **Cổng Chất lượng 1, 2 & 3** | **PASS** | Phủ kín 5/5 tiêu chí chấm điểm Phần 3 (2,5 điểm) và chuẩn bị sẵn `best_model`, `y_prob_test`, `y_pred_test` cho Phần 4. |

## Project Structure

### Documentation (this feature)

```text
specs/003-part3-ml-modeling/
├── plan.md                                  # Kế hoạch triển khai kỹ thuật Phần 3
├── research.md                              # Nghiên cứu tối ưu không gian tuning & sklearn 1.10 Phase 0
├── data-model.md                            # Kiến trúc Pipeline, cấu hình mô hình & biến trạng thái Phase 1
├── quickstart.md                            # Hướng dẫn chạy & kiểm chứng Phần 3
├── contracts/
│   └── part3-deliverables-contract.md       # Hợp đồng cấu trúc Phần 3, biến đầu ra cho Phần 4 & Nhật ký AI
└── tasks.md                                 # Danh sách đầu việc chi tiết (tạo bởi /speckit.tasks)
```

### Source Code (repository root)

```text
do_an_speckit/
├── 23810017_DoAn.ipynb                      # Báo cáo chính: giữ nguyên Phần 1-2 & khung Phần 4-6, hoàn thiện Phần 3 + Nhật ký AI
├── 23810017_NhatKyAI.md                     # Cập nhật hàng Phần 3 và bằng chứng tự kiểm chứng số liệu mô hình
└── data/
    └── GSS_stata.zip                        # Nguồn dữ liệu gốc đã xác thực từ Phần 1
```

**Structure Decision**: Tiếp tục giữ cấu trúc tự chủ trên `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`, lưu kết quả mô hình tốt nhất trong bộ nhớ kernel để Phần 4 khai thác trực tiếp.

## Complexity Tracking

Không có vi phạm nào đối với [constitution.md](../../.specify/memory/constitution.md) (`0` violations).
