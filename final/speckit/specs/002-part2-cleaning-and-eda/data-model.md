# Data Model: Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)

**Feature**: `002-part2-cleaning-and-eda`
**Date**: 2026-12-25
**Input State**: `X_raw` (`(8025, 48)`), `y_raw` (`(8025,)`), `df_qwl` (chứa thêm `year` để trực quan hóa xu hướng theo đợt) từ cuối Phần 1.

## 1. Phân chia Khóa Kín Tập Kiểm tra (`LockedTrainTestSplit`)

| Biến / Thực thể | Kích thước | Quy tắc tạo lập | Chính sách truy cập trong Phần 2 |
|---|---|---|---|
| `X_train_raw`, `y_train` | `(6420, 48)`, `(6420,)` | `train_test_split(X_raw, y_raw, test_size=0.2, stratify=y_raw, random_state=42)` | **Mở cho làm sạch & EDA**: nguồn duy nhất cho mọi bảng thống kê mô tả, tỷ lệ lớp và 4 biểu đồ. |
| `X_test_raw`, `y_test` | `(1605, 48)`, `(1605,)` | Tập giữ lại `20%` từ cùng lệnh chia phân tầng | **KHÓA KÍN TUYỆT ĐỐI**: chỉ áp dụng hàm làm sạch tất định từng dòng `clean_gss_features` để đồng bộ cấu trúc cho Phần 3; cấm mọi thao tác đọc/thống kê/vẽ hình trong Phần 2. |
| `train_years` | `(6420,)` | `df_qwl.loc[X_train_raw.index, "year"].astype(int)` | Chỉ dùng để vẽ Biểu đồ 4 (xu hướng 2002–2022 trên tập train); tuyệt đối không đưa vào `X_train` hay `X_test`. |

## 2. Quy tắc Làm sạch & Đối chiếu Kiểm chứng (`CleaningAuditPolicy`)

### 2.1. Hàm làm sạch tất định theo từng bản ghi (`clean_gss_features`)

- **Quy tắc bất thường logic `yearsjob`**: Với các bản ghi có `age` và `yearsjob` đều không khuyết, nếu `yearsjob > age - 14` thì đặt `yearsjob = np.nan` (do không hợp lý về tuổi lao động tối thiểu, chuyển thành giá trị khuyết để bộ điền khuyết trong `Pipeline` Phần 3 xử lý an toàn trên tập huấn luyện).
- **Bảo toàn giá trị biên hợp lệ của GSS**:
  - `age == 89` và `hrs1 == 89`: giữ nguyên (đây là mã chặn trên *top-code* `89+` chuẩn của GSS).
  - `hrs1 == 0`: giữ nguyên (phản ánh người lao động đang có việc nhưng tuần trước khảo sát không làm giờ nào).
  - `realrinc`: giữ nguyên toàn bộ các giá trị dương thực tế (kể cả nhóm thu nhập cao top-coded).
- **Bảo toàn dòng có khuyết lẻ tẻ**: Không xóa bất kỳ dòng nào có `NaN` (`0` dòng bị loại bỏ).
- **Chuẩn hóa nhãn khám phá (`df_eda`)**: Trên một bản sao riêng từ `X_train`, ánh xạ mã số Stata sang nhãn chuỗi tiếng Việt ngắn gọn, sạch khoảng trắng và định nghĩa rõ thứ tự bậc (`pd.Categorical(..., ordered=True)`) cho bảng tóm tắt định tính và 4 biểu đồ; bản gốc `X_train` và `X_test` giữ nguyên kiểu số `float64` sạch để đưa vào `ColumnTransformer` ở Phần 3.

### 2.2. Các chỉ tiêu bắt buộc của Bảng Đối chiếu Trước – Sau Làm sạch (`X_train`)

| Chỉ tiêu kiểm chứng | Trước làm sạch (`X_train_raw`) | Sau làm sạch (`X_train`) | Ghi chú kiểm chứng |
|---|---:|---:|---|
| Số dòng (mẫu huấn luyện) | `6.420` | `6.420` | Giữ `100%` mẫu thật, không xóa dòng khuyết lẻ tẻ |
| Số cột đặc trưng | `48` | `48` | Bảo toàn trọn vẹn 48 đặc trưng từ Phần 1 |
| Tổng số ô thiếu (`NaN`) | `3.310` | `3.314` | Tăng `+4` ô do chuyển `4` ca phi lý `yearsjob > age - 14` sang `NaN` |
| Số dòng trùng lặp hoàn toàn | `0` | `0` | Không có bản ghi trùng hoàn toàn trên 48 đặc trưng |
| Số ca bất thường `yearsjob > age - 14` | `4` | `0` | Đã xử lý triệt để bất thường thâm niên phi lý |

## 3. Thực thể Thống kê Mô tả & Phân phối Lớp (`EDASummaryTables`)

- **Nhóm biến định lượng (`QUANT_COLS` — 6 biến)**: `age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays` → Xuất bảng `count`, `missing`, `mean`, `std`, `min`, `25%`, `50%`, `75%`, `max` trên `X_train`.
- **Nhóm biến định tính / thứ bậc tiêu biểu (`CAT_SUMMARY_COLS` — 8 biến)**: `satjob1`, `fairearn`, `stress`, `wkvsfam`, `promteok`, `jobfind1`, `wrkgovt`, `wrkstat` → Xuất bảng số lượng hợp lệ, số thiếu, giá trị phổ biến nhất (*mode*), tần suất và tỷ lệ `%` trên `X_train`.
- **Phân phối nhãn mục tiêu trên tập huấn luyện (`y_train`, `n = 6.420`)**:
  - Lớp `0` (*Không có ý định đổi việc*): `3.774` mẫu (`58,79%`).
  - Lớp `1` (*Có ý định đổi việc*): `2.646` mẫu (`41,21%`).

## 4. Đặc tả 4 Biểu đồ Khám phá Câu hỏi Nghiên cứu (`EDAVisualizations`)

| Biểu đồ | Biến sử dụng (chỉ trên `6.420` mẫu train) | Loại biểu đồ & Yêu cầu hiển thị | Câu hỏi nghiên cứu trả lời |
|---|---|---|---|
| **Biểu đồ 1** | `satjob1`, `fairearn`, `target` | 2 biểu đồ cột ngang/đứng song song thể hiện tỷ lệ có ý định đổi việc (`%`) theo từng bậc hài lòng & công bằng thu nhập; gắn nhãn `%` và `(n=...)` trực tiếp trên cột | Mức độ bất mãn công việc và cảm nhận thu nhập không công bằng liên hệ thế nào với ý định đổi việc? |
| **Biểu đồ 2** | `age`, `yearsjob`, `realrinc`, `target` | 3 biểu đồ phân phối (KDE/histogram + boxplot hoặc violin/boxplot) so sánh 2 lớp `y = 0` và `y = 1`; gắn đường/nhãn giá trị trung vị (`median`) rõ ràng | Nhóm có ý định đổi việc khác biệt thế nào về tuổi, thâm niên và thu nhập thực so với nhóm ở lại? |
| **Biểu đồ 3** | `stress`, `wkvsfam`, `promteok`, `target` | 3 biểu đồ cột theo thứ tự bậc Likert thể hiện tỷ lệ có ý định đổi việc (`%`) kèm nhãn số liệu trực tiếp trên cột | Căng thẳng công việc, xung đột công việc – gia đình và cơ hội thăng tiến liên hệ thế nào với ý định đổi việc? |
| **Biểu đồ 4** | `train_years`, `jobfind1`, `target` | 2 subplot song song: (a) Biểu đồ đường diễn biến tỷ lệ có ý định đổi việc (`%`) qua 6 đợt `2002–2022` kèm nhãn `%`; (b) Tỷ lệ có ý định đổi việc theo cảm nhận độ dễ tìm việc mới (`jobfind1`) và/hoặc theo năm | Xu hướng ý định đổi việc biến động ra sao qua 20 năm (2002–2022) và yếu tố cơ hội thị trường (`jobfind1`) liên hệ thế nào? |
