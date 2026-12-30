# Deliverable Contract: Phần 1 — Bài toán, Dữ liệu & Nhật ký AI

**Feature**: `001-part1-problem-and-data`
**Date**: 2026-12-25

## 1. Hợp đồng Cấu trúc Notebook (`23810017_DoAn.ipynb`)

Tệp `23810017_DoAn.ipynb` tại thư mục gốc dự án BẮT BUỘC bảo toàn thứ tự đề mục khung từ `doan_Ki1_2026-2027.ipynb`:

1. **Header & Thông tin sinh viên**:
   - Giữ tiêu đề `# Đồ án cuối kì - Học máy và AI trên dữ liệu thực`.
   - Cell thông tin định danh điền đầy đủ:
     - `MSSV: 23810017`
     - `Họ và tên: Nguyễn Phúc Thiện`
     - `Tên đề tài: Dự đoán ý định nghỉ việc của nhân viên dựa trên đặc điểm công việc, thu nhập, mức độ hài lòng và điều kiện làm việc từ dữ liệu khảo sát GSS bằng các mô hình học máy`
   - Giữ nguyên hai mục khung `## Mục tiêu`, `## Quy định` và cell import nền tảng (`numpy`, `pandas`, `matplotlib.pyplot`, cùng các thư viện chuẩn `io`, `os`, `zipfile`, `urllib.request`, `hashlib`).
2. **Phần 1 (`## 1. Bài toán và dữ liệu (1 điểm)`)** — Hoàn thiện & thực thi sẵn 100%:
   - **Mục 1.1 — Câu hỏi dự đoán & Đối tượng sử dụng kết quả**: Định nghĩa bài toán phân lớp nhị phân trên `trynewjb` (`1` = mã `1, 2`; `0` = mã `3`), nhấn mạnh bản chất *ý định tự khai* (không phải hành vi nghỉ việc thực tế), chỉ rõ bộ phận HR dùng ở cấp chính sách nhóm/phòng ban và không suy diễn nhân quả.
   - **Mục 1.2 — Nguồn dữ liệu, Điều khoản bản quyền, Nạp/Kiểm chứng dữ liệu & Từ điển 48 đặc trưng**:
     - Trích dẫn nguồn NORC GSS 1972–2024 Release 3a & NIOSH QWL (`https://gss.norc.org/quality-of-worklife.html`, `https://gss.norc.org/get-the-data/stata.html`) và giải thích điều khoản không tái phân phối kiểu `CC BY`.
     - Cell code tự kiểm tra/tải `data/GSS_stata.zip`, xác thực `assert hashlib.sha256` (`d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`), đọc `GSS_stata/gss7224_r3a.dta` trong bộ nhớ với `convert_categoricals=False`, gộp `wrkgovt1`/`wrkgovt2` (2022) vào `wrkgovt`, và xuất bảng phễu lọc `75.699 → 17.749 → 9.226 → 8.025` kèm phân bố 6 đợt khảo sát & phân bố 2 lớp nhãn mục tiêu.
     - Cell Markdown nhận xét định lượng ngay dưới kết quả nạp & phễu lọc.
     - Cell xuất bảng đặc tả đầy đủ `48` cột đặc trưng chia rõ `16` cột *Đặc điểm công việc* + `32` cột *Hài lòng/cảm nhận QWL* (Tên cột, Ý nghĩa tiếng Việt, Đơn vị/Thang đo, Loại biến, Số lượng/Tỷ lệ giá trị thiếu hiện trạng) kèm cell Markdown nhận xét định lượng ngay bên dưới.
   - **Mục 1.3 — Phân tích thời điểm biết thông tin & Chống rò rỉ dữ liệu ở mức cột**:
     - Giải trình rõ vì sao 48 đặc trưng công việc/QWL đã biết hợp lệ tại thời điểm dự đoán.
     - Bảng tổng hợp và kiểm chứng bằng code việc loại bỏ hoàn toàn `trynewjb`, `id`, `year`, `wrkslf`, `wtssps`, `wtssnrps`, `wrkgovt1`, `wrkgovt2` và các biến nhân khẩu nhạy cảm khỏi danh sách 48 đặc trưng dự đoán `FEATURE_COLS`.
3. **Các Phần 2 → 6 (`## 2.` đến `## 6.`)**:
   - Giữ nguyên toàn bộ tiêu đề và cell khung gốc của `doan_Ki1_2026-2027.ipynb`, không xóa, không sinh trước nội dung vượt phạm vi Yêu cầu 1.
4. **Mục `## Nhật ký AI`**:
   - Điền đầy đủ hàng `Phần 1` trong bảng Nhật ký AI ngay cuối `23810017_DoAn.ipynb` và tham chiếu tới tệp chi tiết `23810017_NhatKyAI.md`.

## 2. Hợp đồng Trạng thái Dữ liệu Đầu ra Cuối Phần 1 (In-Memory State Contract)

Sau khi chạy hết các cell Phần 1 trong kernel:
- `FEATURE_COLS`: `list[str]` độ dài đúng `48` (`16` biến đặc điểm công việc + `32` biến QWL), không trùng lặp.
- Bảng dữ liệu nghiên cứu sau lọc đạt đúng `8.025` dòng; ma trận đặc trưng thô `df_qwl[FEATURE_COLS]` có kích thước chính xác `(8025, 48)` và vector nhãn nhị phân `y` (hoặc cột nhãn `target`) có kích thước `(8025,)` chỉ gồm `{0, 1}` (`3.307` mẫu lớp `1`, `4.718` mẫu lớp `0`).
- **Cam kết Zero Data Leakage**: Không có bất kỳ giá trị thiếu (`NaN`) nào trong 48 cột đặc trưng bị điền khuyết, mã hóa hay chuẩn hóa ở Phần 1.

## 3. Hợp đồng Tệp Nhật ký Minh bạch AI (`23810017_NhatKyAI.md`)

Tệp `23810017_NhatKyAI.md` tại thư mục gốc dự án BẮT BUỘC bao gồm:
- Thông tin định danh đồ án (`Nguyễn Phúc Thiện` — `23810017`, tên đề tài).
- Bảng tổng hợp Nhật ký AI 6 cột theo đúng mẫu quy định của môn học (`Phần | Công cụ AI | Cấp độ đã dùng | Prompt chính (tóm tắt) | AI làm đúng / sai gì? | Bạn đã kiểm chứng thế nào?`), trong đó hàng **Phần 1** đã được ghi nhận đầy đủ và các hàng Phần 2–6 để sẵn khung chờ cập nhật ở các giai đoạn tiếp theo.
- Mục chi tiết kiểm chứng độc lập cho Phần 1 (đối chiếu mã băm `SHA-256`, kiểm chứng logic gộp `wrkgovt1`/`wrkgovt2` năm 2022 trên hệ mã số Stata, và kiểm chứng các mốc phễu lọc `75.699 → 17.749 → 9.226 → 8.025`).
