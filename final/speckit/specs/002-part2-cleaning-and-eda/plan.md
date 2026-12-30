# Implementation Plan: Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)

**Branch**: `002-part2-cleaning-and-eda` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Mở rộng tiếp nối mục **2. Làm sạch và khám phá dữ liệu (1.5 điểm)** trong `23810017_DoAn.ipynb` (giữ nguyên 100% Phần 1 và bảo toàn khung trống Phần 3–6) cùng cập nhật Phần 2 trong `23810017_NhatKyAI.md`. Thiết kế kỹ thuật khóa kín tập kiểm tra `20%` (`1.605` mẫu) ngay cell đầu Phần 2 bằng `sklearn.model_selection.train_test_split(..., test_size=0.2, stratify=y_raw, random_state=42)`, sau đó thực hiện toàn bộ quy trình kiểm định chất lượng, làm sạch tất định (chuyển `4` ca `yearsjob > age - 14` trên tập train sang `NaN`, giữ nguyên `100%` mẫu thật có khuyết lẻ tẻ cho `Pipeline` Phần 3, xuất bảng đối chiếu trước – sau), thống kê mô tả biến định lượng/định tính và phân phối nhãn, cùng **4 biểu đồ trực quan tiếng Việt rõ nét có nhãn số liệu trực tiếp** trên đúng **`6.420` mẫu huấn luyện** bằng `pandas`, `numpy`, `matplotlib`, `seaborn`, thực thi hoàn chỉnh để trích chính xác 100% con số vào các ô Markdown nhận xét ngay bên dưới từng bảng và biểu đồ.

## Technical Context

**Language/Version**: Python 3.14.7 (môi trường `.venv` có sẵn trong dự án)

**Primary Dependencies**: `pandas` (3.1.2), `numpy` (2.5.5), `matplotlib`, `seaborn`, `scikit-learn` (`sklearn.model_selection.train_test_split`), cùng `nbformat`, `nbconvert`, `ipykernel` đã cài trong `.venv`

**Storage**: Đọc nối tiếp dữ liệu trong bộ nhớ (`X_raw`, `y_raw`, `df_qwl`) sinh từ Phần 1 (`data/GSS_stata.zip`); không ghi tệp dữ liệu trung gian ra đĩa

**Testing**: Thực thi lại toàn bộ notebook từ Phần 1 đến hết Phần 2 (*Restart & Run All*) qua `nbconvert --execute`, kết hợp các lệnh `assert` kiểm chứng kích thước tập train/test `(6420, 48)` / `(1605, 48)`, bất biến số dòng sau làm sạch, `0` lỗi và `4` hình ảnh đầu ra hợp lệ

**Target Platform**: Windows / Đa nền tảng Jupyter Notebook (VS Code, Antigravity, JupyterLab)

**Project Type**: Báo cáo Khoa học Dữ liệu trên Jupyter Notebook (`23810017_DoAn.ipynb` + `23810017_NhatKyAI.md`)

**Performance Goals**: Thời gian chạy toàn bộ Notebook từ đầu Phần 1 đến hết Phần 2 dưới **30 giây** (ngưỡng Hiến pháp toàn bài `< 3 phút`)

**Constraints**: Tuyệt đối không sửa đổi nội dung Phần 1 hay chạm trước vào khung Phần 3–6; cấm tuyệt đối dùng `X_test` hoặc `y_test` trong bất kỳ thống kê mô tả hoặc biểu đồ nào ở Phần 2; mọi bảng số liệu và biểu đồ đều phải có nhận xét định lượng tiếng Việt ngay bên dưới

**Scale/Scope**: Tập chuẩn `8.025 × 48` tách thành `6.420` mẫu huấn luyện (80% dùng cho toàn bộ làm sạch/EDA) và `1.605` mẫu kiểm tra (20% khóa kín); `1` bảng kiểm chứng làm sạch, `3` bảng tóm tắt thống kê & nhãn, và `4` biểu đồ đa khung trực quan

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc / Cổng Hiến pháp (`v1.0.0`) | Trạng thái | Đối chiếu Thiết kế Cụ thể |
|---|:---:|---|
| **I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)** | **PASS** | Tách khóa `X_test` (`1.605` mẫu, `20%`) ngay ở cell đầu tiên của Phần 2 với `stratify=y_raw, random_state=42`. Toàn bộ bảng thống kê, kiểm tra phân phối và 4 biểu đồ chỉ chạy trên `X_train` (`6.420` mẫu). Hàm làm sạch `clean_gss_features` chỉ dùng quy tắc tất định từng bản ghi (`yearsjob > age - 14 → NaN`), tuyệt đối không dùng giá trị thống kê mẫu và không điền khuyết sớm trước `Pipeline` Phần 3. |
| **II. Tính tái lập & chất lượng thực thi — Reproducibility** | **PASS** | Cố định `random_state=42`; in bảng đối chiếu trước – sau làm sạch rõ số dòng, số cột, tổng ô thiếu và dòng trùng lặp; giữ nguyên khung 6 phần của `doan_Ki1_2026-2027.ipynb`; chạy *Restart & Run All* 0 lỗi dưới 30 giây. |
| **III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng** | **PASS** | Phân tích chi tiết mức độ cân bằng lớp (`41,21%` vs `58,79%`) trên tập huấn luyện để tạo cơ sở biện luận cho việc chọn độ đo (`F1-score`, `Recall`, `Precision`, `ROC-AUC`) ở Phần 3. |
| **IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát** | **PASS** | Mọi nhận xét dưới 4 biểu đồ đều gọi đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* và chỉ kết luận *mối liên hệ thống kê*, không suy diễn nhân quả và không quy chụp cá nhân. |
| **V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI** | **PASS** | Trình bày 100% tiếng Việt; mọi bảng (kiểm tra ô thiếu, đối chiếu làm sạch, thống kê định lượng, thống kê định tính, phân phối lớp) và cả 4 biểu đồ đều có cell Markdown nhận xét định lượng ngay bên dưới khớp 100% output thực tế; đồng bộ hàng Phần 2 trong Nhật ký AI. |
| **Cổng Chất lượng 1, 2 & 3** | **PASS** | Đáp ứng đầy đủ 3 yêu cầu chấm điểm (1,5 điểm) của Phần 2 và kiểm chứng thực thi sạch trước khi bàn giao. |

## Project Structure

### Documentation (this feature)

```text
specs/002-part2-cleaning-and-eda/
├── plan.md                                  # Kế hoạch triển khai kỹ thuật Phần 2
├── research.md                              # Nghiên cứu kỹ thuật & quy tắc xử lý bất thường Phase 0
├── data-model.md                            # Mô hình dữ liệu phân tách train/test, làm sạch & 4 biểu đồ Phase 1
├── quickstart.md                            # Hướng dẫn chạy & kiểm chứng end-to-end Phần 2
├── contracts/
│   └── part2-deliverables-contract.md       # Hợp đồng cấu trúc Phần 2, trạng thái RAM & Nhật ký AI
└── tasks.md                                 # Danh sách đầu việc chi tiết (tạo bởi /speckit.tasks)
```

### Source Code (repository root)

```text
do_an_speckit/
├── 23810017_DoAn.ipynb                      # Báo cáo chính: giữ nguyên Phần 1 & khung Phần 3-6, hoàn thiện Phần 2 + Nhật ký AI
├── 23810017_NhatKyAI.md                     # Cập nhật hàng Phần 2 và bằng chứng tự kiểm chứng số liệu EDA
└── data/
    └── GSS_stata.zip                        # Nguồn dữ liệu gốc đã xác thực từ Phần 1
```

**Structure Decision**: Giữ nguyên cấu trúc phẳng tự chủ trên `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md` nhằm bảo đảm khả năng *Restart & Run All* liền mạch từ Phần 1 qua Phần 2 mà không phụ thuộc file script bên ngoài.

## Complexity Tracking

Không có vi phạm nào đối với [constitution.md](../../.specify/memory/constitution.md) (`0` violations).
