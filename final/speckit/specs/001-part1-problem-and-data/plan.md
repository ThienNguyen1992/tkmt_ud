# Implementation Plan: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife

**Branch**: `001-part1-problem-and-data` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit.plan` command; its definition describes the execution workflow.

## Summary

Khởi tạo báo cáo chính `23810017_DoAn.ipynb` từ đúng tệp khung `doan_Ki1_2026-2027.ipynb` (Sinh viên: Nguyễn Phúc Thiện — MSSV: `23810017`, bảo toàn nguyên vẹn toàn bộ đề mục Phần 1 đến Phần 6 và Nhật ký AI) cùng tệp `23810017_NhatKyAI.md`, hoàn thiện và thực thi sẵn trọn vẹn **Phần 1: Bài toán và dữ liệu (1,0 điểm)**. Giải pháp kỹ thuật sử dụng Python trong `.venv` để nạp dữ liệu độc lập hoàn toàn với các tệp CSV phụ: tự động kiểm tra/tải `data/GSS_stata.zip` từ máy chủ NORC qua `urllib.request.Request` (`User-Agent: Mozilla/5.0`), đối chiếu `assert hashlib.sha256` (`d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`), đọc trực tiếp `GSS_stata/gss7224_r3a.dta` trong bộ nhớ bằng `zipfile.ZipFile` + `io.BytesIO` + `pd.read_stata(..., columns=LOAD_COLS, convert_categoricals=False)`, hợp nhất `wrkgovt1`/`wrkgovt2` (2022) vào `wrkgovt`, xuất bảng phễu lọc `75.699 → 17.749 → 9.226 → 8.025`, bảng từ điển `48` đặc trưng (`16` Đặc điểm công việc + `32` Hài lòng/cảm nhận QWL) và bảng phân tích loại bỏ biến chống rò rỉ dữ liệu kèm nhận xét định lượng tiếng Việt dưới mọi bảng kết quả.

## Technical Context

**Language/Version**: Python 3.14.7 (môi trường ảo `.venv` có sẵn tại thư mục gốc dự án)

**Primary Dependencies**: Thư viện chuẩn Python (`io`, `os`, `zipfile`, `urllib.request`, `hashlib`) kết hợp ngăn xếp khoa học dữ liệu chuẩn (`numpy`, `pandas`, `matplotlib`) và công cụ thực thi kiểm chứng Jupyter (`nbformat`, `nbclient`, `nbconvert`, `ipykernel`) cài đặt trong `.venv`

**Storage**: Tệp nén dữ liệu khảo sát gốc cục bộ `data/GSS_stata.zip` (~45 MB, chứa `GSS_stata/gss7224_r3a.dta` đọc trực tiếp trên RAM qua `io.BytesIO`; không sinh tệp CSV hay tệp `.dta` giải nén trung gian)

**Testing**: Thực thi lại toàn bộ notebook từ trạng thái sạch (*Restart & Run All*) qua `nbconvert --execute` trên `.venv` kết hợp các lệnh `assert` kiểm chứng mã băm `SHA-256`, các mốc phễu lọc (`75.699 → 17.749 → 9.226 → 8.025`), kích thước `(8025, 48)` và sự vắng mặt 100% của các cột rò rỉ trong `FEATURE_COLS`

**Target Platform**: Windows / Đa nền tảng chạy Jupyter Notebook chuẩn (VS Code, Antigravity, JupyterLab)

**Project Type**: Báo cáo Khoa học Dữ liệu & Học máy thực nghiệm trên Jupyter Notebook (`23810017_DoAn.ipynb` + `23810017_NhatKyAI.md`)

**Performance Goals**: Thời gian chạy toàn bộ Phần 1 dưới **15 giây** (mục tiêu đặc tả `< 60 giây`, mục tiêu toàn đồ án `< 3 phút`) khi đã có sẵn `data/GSS_stata.zip` cục bộ, tiêu thụ bộ nhớ đỉnh `< 300 MB` nhờ chỉ nạp đúng danh sách cột cần thiết (`columns=LOAD_COLS`)

**Constraints**: Độc lập hoàn toàn với các tệp CSV phụ trong `data/`; tuyệt đối không thực hiện bất kỳ thao tác điền khuyết, mã hóa hay chuẩn hóa nào trên dữ liệu ở Phần 1 trước khi tách tập kiểm tra ở Phần 3; giữ nguyên các đề mục khung Phần 2 → Phần 6 của `doan_Ki1_2026-2027.ipynb`; trình bày 100% bằng tiếng Việt có nhận xét định lượng ngay dưới mọi bảng số liệu

**Scale/Scope**: Bộ dữ liệu tích lũy GSS 1972–2024 Release 3a (`75.699` dòng × `6.943` cột gốc) rút trích qua phễu 4 bước thành mẫu nghiên cứu `8.025` người lao động làm thuê × `48` đặc trưng dự đoán (`16` đặc điểm công việc + `32` cảm nhận QWL) và `1` biến mục tiêu nhị phân

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Đánh giá trước Nghiên cứu (Pre-Phase 0) & Tái xác nhận sau Thiết kế (Post-Phase 1)

| Nguyên tắc / Cổng Hiến pháp (`v1.0.0`) | Trạng thái | Đối chiếu Thiết kế Cụ thể |
|---|:---:|---|
| **I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)** | **PASS** | Phần 1 chỉ nạp, hợp nhất `wrkgovt` theo quy tắc tất định từng dòng và lọc quần thể (`8.025` dòng), giữ nguyên 100% giá trị `NaN` chưa điền khuyết/chuẩn hóa trước khi tách `test set` ở đầu Phần 3. Loại bỏ triệt để `id`, `year`, `wrkslf`, `wtssps`, `wtssnrps`, `wrkgovt1`, `wrkgovt2`, `trynewjb`/`trynwjbr` và các biến nhân khẩu nhạy cảm khỏi `FEATURE_COLS` (48 biến). |
| **II. Tính tái lập & chất lượng thực thi — Reproducibility** | **PASS** | Khởi tạo `23810017_DoAn.ipynb` đúng khung 6 phần + Nhật ký AI của `doan_Ki1_2026-2027.ipynb`. Tự động kiểm tra/tải `data/GSS_stata.zip` từ nguồn chính thức NORC, kiểm tra `assert hashlib.sha256`, không chứa PII, chạy lại từ đầu 0 lỗi trong vài giây (`<< 3 phút`). |
| **III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng** | **PASS** | Không áp dụng huấn luyện mô hình ở Phần 1; cấu trúc dữ liệu số `convert_categoricals=False` và phân nhóm rõ biến định lượng / thứ bậc / định danh trong [data-model.md](./data-model.md) chuẩn bị sẵn đầu vào sạch cho `Pipeline` ở Phần 3. |
| **IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát** | **PASS** | Mục 1.1 quy định bắt buộc định nghĩa `trynewjb` là *ý định tự khai* tìm việc mới trong 12 tháng tới (không phải hành vi nghỉ việc thực tế), chỉ xét mối liên hệ thống kê trên dữ liệu khảo sát quan sát cắt ngang Mỹ 2002–2022 và giới hạn ứng dụng HR ở cấp chính sách nhóm/phòng ban. |
| **V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI** | **PASS** | Toàn bộ nội dung bằng tiếng Việt; mọi bảng kết quả (kiểm chứng tệp/SHA-256, phễu lọc `75.699 → 8.025` & phân bố lớp, từ điển 48 biến `16 + 32`, bảng cột loại bỏ) đều có cell Markdown nhận xét định lượng ngay bên dưới; đồng thời khởi tạo `23810017_NhatKyAI.md` và cập nhật hàng Phần 1 ở bảng Nhật ký AI cuối notebook. |
| **Cổng Chất lượng 1, 2 & 3** | **PASS** | Thiết kế phủ kín 100% yêu cầu barem 1,0 điểm của Phần 1 và quy định bước kiểm thử thực thi `nbconvert --execute` đối chiếu khớp 100% con số giữa code output và Markdown trong [quickstart.md](./quickstart.md). |

## Project Structure

### Documentation (this feature)

```text
specs/001-part1-problem-and-data/
├── plan.md                                  # Kế hoạch triển khai kỹ thuật (tệp này)
├── research.md                              # Kết quả nghiên cứu kỹ thuật Phase 0
├── data-model.md                            # Mô hình dữ liệu, phễu lọc & từ điển 48 biến Phase 1
├── quickstart.md                            # Hướng dẫn chạy kiểm chứng end-to-end Phase 1
├── contracts/
│   └── part1-deliverables-contract.md       # Hợp đồng cấu trúc Notebook, trạng thái dữ liệu & Nhật ký AI
└── tasks.md                                 # Danh sách đầu việc chi tiết (sẽ tạo bởi lệnh /speckit.tasks)
```

### Source Code (repository root)

```text
do_an_speckit/
├── doan_Ki1_2026-2027.ipynb                 # Tệp khung đề bài gốc (chỉ đọc để lấy cấu trúc chuẩn, không chỉnh sửa)
├── 23810017_DoAn.ipynb                      # Sản phẩm chính: Notebook báo cáo đã hoàn thiện & chạy sẵn Phần 1
├── 23810017_NhatKyAI.md                     # Sản phẩm kèm theo: Nhật ký AI chi tiết & bằng chứng kiểm chứng Phần 1
├── data/
│   └── GSS_stata.zip                        # Tệp dữ liệu khảo sát gốc NORC GSS 1972-2024 R3a (tự tải nếu thiếu)
├── .venv/                                   # Môi trường ảo Python 3.14.7 thực thi và kiểm chứng Notebook
└── .specify/                                # Cấu hình quản trị Spec Kit & Hiến pháp đồ án (constitution.md)
```

**Structure Decision**: Giữ kiến trúc dự án phẳng tại thư mục gốc theo đúng quy định nộp bài của môn học (`MSSV_DoAn.ipynb`, `MSSV_NhatKyAI.md` và thư mục `data/` chứa tệp gốc `GSS_stata.zip`), không tách mã nguồn nghiệp vụ ra các module `.py` rời bên ngoài để đảm bảo `23810017_DoAn.ipynb` hoàn toàn tự chủ khi giảng viên mở chấm và chạy *Restart & Run All*.

## Complexity Tracking

Không có bất kỳ vi phạm nào đối với [constitution.md](../../.specify/memory/constitution.md) cần biện luận ngoại lệ (`0` violations).
