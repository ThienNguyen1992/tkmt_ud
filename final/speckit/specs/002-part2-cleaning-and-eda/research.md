# Phase 0 Research: Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)

**Feature**: `002-part2-cleaning-and-eda`
**Date**: 2026-12-25
**Spec**: [spec.md](./spec.md)

## 1. Tách khóa Tập Kiểm tra 20% ngay đầu Phần 2 (Chống rò rỉ từ bước EDA)

- **Decision**: Ngay ở cell code đầu tiên của Phần 2 trong `23810017_DoAn.ipynb`, gọi `train_test_split(X_raw, y_raw, test_size=0.2, stratify=y_raw, random_state=42)` để tách khóa `X_train_raw`, `X_test_raw`, `y_train`, `y_test` (tương ứng `6.420` mẫu huấn luyện / `1.605` mẫu kiểm tra), đồng thời tách `train_years = df_qwl.loc[X_train_raw.index, "year"]` chỉ phục vụ Biểu đồ 4 theo năm trên tập huấn luyện. Tập `X_test` và `y_test` không bao giờ được đọc, tóm tắt, tính phân vị hay vẽ biểu đồ trong toàn bộ Phần 2.
- **Rationale**: Mặc dù Hiến pháp đồ án yêu cầu tách tập kiểm tra muộn nhất ngay đầu Phần 3 trước khi tiền xử lý có tham số phân phối, việc khóa cứng tập kiểm tra `20%` (`1.605` mẫu) ngay từ đầu Phần 2 bảo đảm mức độ *Zero Data Leakage* cao hơn nữa: mọi quyết định trực quan, giả thuyết và ngưỡng quan sát đều hình thành hoàn toàn trên `6.420` mẫu huấn luyện (`41,21%` dương / `58,79%` âm), không bị ảnh hưởng bởi tập kiểm tra (`41,18%` dương / `58,82%` âm).
- **Alternatives considered**:
  - *Khám phá và vẽ biểu đồ trên toàn bộ 8.025 mẫu rồi mới tách train/test ở Phần 3*: Bị loại bỏ vì phân phối giá trị thiếu, trung vị và biểu đồ liên hệ với nhãn từ 1.605 mẫu test có thể gián tiếp rò rỉ sang quyết định tiền xử lý/chọn mô hình.

## 2. Chính sách Làm sạch Dữ liệu & Xử lý Bất thường Logic (`yearsjob`, `hrs1`, `age`, `realrinc`)

- **Decision**: Xây dựng hàm tất định từng dòng `clean_gss_features(df)` chỉ sử dụng quy tắc miền hợp lệ theo từng bản ghi (không phụ thuộc trung bình/trung vị/phân vị mẫu):
  1. **Kiểu dữ liệu & chuỗi danh mục**: Giữ cấu trúc số chuẩn (`float64`) cho toàn bộ 48 đặc trưng trong `X_train` và `X_test` truyền sang Phần 3 để tương thích trực tiếp với `ColumnTransformer`, đồng thời tạo khung dữ liệu khám phá `df_eda` trên tập train với bảng ánh xạ nhãn chuỗi tiếng Việt sạch sẽ (`str.strip()`, thứ tự `pd.Categorical` chuẩn theo bậc thang đo Likert/danh mục) cho mọi bảng tóm tắt và 4 biểu đồ.
  2. **Giá trị khuyết lẻ tẻ (`3.310 / 308.160` ô = `1,07%` trên train)**: **Giữ nguyên toàn bộ `6.420` dòng khảo sát thật**, không dùng `dropna()` vì nếu xóa mọi dòng có ít nhất 1 ô thiếu sẽ làm mất hàng nghìn mẫu (đặc biệt do `realrinc` thiếu ~`14,5%`) và gây thiên lệch chọn mẫu; toàn bộ `NaN` sẽ được `SimpleImputer` trong `Pipeline` ở Phần 3 điền khuyết khép kín trên tập huấn luyện.
  3. **Bất thường logic & giá trị biên**:
     - `yearsjob > age - 14`: Phát hiện `4` ca trên tập train (`6.420` mẫu) có số năm làm việc tại công việc hiện tại vượt quá tuổi trừ 14 (ví dụ lao động dưới 14 tuổi). Áp dụng quy tắc tất định đặt `yearsjob = np.nan` cho các ca phi lý này (để `Pipeline` Phần 3 điền khuyết), giúp giữ lại 100% số dòng mà loại bỏ sai số thâm niên phi lý.
     - `age == 89` (`1` ca trên train) & `hrs1 == 89` (`40` ca trên train): Đây là quy ước chặn trên (*top-coding* `89+`) của GSS, hoàn toàn hợp lệ nên giữ nguyên kèm giải thích.
     - `hrs1 == 0` (`12` ca trên train): Người trả lời có việc làm (`wrkstat` toàn thời gian/bán thời gian) nhưng tuần khảo sát trước không làm giờ nào (nghỉ phép/ốm/chờ ca), là giá trị thực tế hợp lệ nên giữ nguyên.
     - `realrinc` lệch phải mạnh (từ hàng trăm đến `> 234.000` USD cố định giá): Là biến thiên thu nhập thực tế (đã quy đổi cố định giá của GSS), giữ nguyên để đánh giá trung thực và có thể cân nhắc biến đổi/chuẩn hóa trong `Pipeline` Phần 3.
  4. **Dòng trùng lặp**: Kiểm tra `X_train.duplicated().sum()` (= `0` dòng trùng trên toàn bộ 48 đặc trưng), giải trình rõ không có dòng trùng lặp hoàn toàn nên không cần xóa bản ghi.
  5. **Bảng đối chiếu trước – sau làm sạch**: In đối chiếu `X_train_raw` (trước) và `X_train` (sau) qua 5 chỉ tiêu: Số dòng (`6.420 → 6.420`), Số cột đặc trưng (`48 → 48`), Tổng số ô thiếu (`3.310 → 3.314`), Số dòng trùng lặp (`0 → 0`), Số ca phi lý `yearsjob > age - 14` (`4 → 0`).
- **Rationale**: Tuân thủ nghiêm nguyên tắc vừa bảo toàn tính đại diện mẫu thật, vừa xử lý triệt để bất thường logic bằng quy tắc tất định không gây rò rỉ dữ liệu.
- **Alternatives considered**:
  - *Xóa các dòng thiếu hoặc xóa 4 dòng `yearsjob > age - 14`*: Bị loại bỏ vì làm hao hụt mẫu thật và dễ gây sai lệch phân phối.
  - *Điền khuyết ngay tại Phần 2 bằng median của `X_train`*: Bị loại bỏ vì Hiến pháp yêu cầu mọi phép điền khuyết dùng thống kê mẫu phải nằm trọn trong `Pipeline` ở Phần 3.

## 3. Thiết kế Thống kê Mô tả & 4 Biểu đồ Trực quan Tiếng Việt trên Tập Train

- **Decision**:
  - Thêm `import seaborn as sns` vào cell đầu Phần 2 (giữ nguyên cell import ở đầu notebook thuộc Phần 1 hoặc cấu hình theme `matplotlib`/`seaborn` sạch tại cell đầu Phần 2 với font hỗ trợ Unicode tiếng Việt trên Windows, `dpi=120`, bảng màu tương phản rõ thân thiện người đọc).
  - **Mục 2.2 (Tóm tắt thống kê trên 6.420 mẫu train)**:
    1. Bảng thống kê 6 biến định lượng (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`): `count`, `mean`, `std`, `min`, `25%`, `50%`, `75%`, `max` kèm nhận xét định lượng ngay bên dưới.
    2. Bảng thống kê 8 biến định tính/thứ bậc tiêu biểu (`satjob1`, `fairearn`, `stress`, `wkvsfam`, `promteok`, `jobfind1`, `wrkgovt`, `wrkstat`): số lượng hợp lệ, số thiếu, giá trị phổ biến nhất (*mode*), tần suất và tỷ lệ (%) kèm nhận xét ngay bên dưới.
    3. Bảng phân phối lớp nhãn mục tiêu `target` trên tập train (`3.774` mẫu `0` = `58,79%` vs `2.646` mẫu `1` = `41,21%`) kèm đánh giá mức độ cân bằng lớp (lệch nhẹ, thuận lợi cho phân lớp nhị phân nhưng vẫn cần ưu tiên `F1-score`, `Recall`, `Precision`, `ROC-AUC` theo bối cảnh HR ở Phần 3).
  - **Mục 2.3 (4 Biểu đồ khám phá câu hỏi nghiên cứu trên 6.420 mẫu train)**:
    1. **Biểu đồ 1** (2 subplot ngang): Tỷ lệ có ý định nghỉ việc/đổi việc (%) kèm nhãn số liệu (`%` và `n`) trực tiếp trên từng cột theo mức độ hài lòng công việc (`satjob1`) và cảm nhận công bằng thu nhập (`fairearn`).
    2. **Biểu đồ 2** (3 subplot ngang): So sánh phân phối độ tuổi (`age`), thâm niên (`yearsjob`) và thu nhập thực (`realrinc`) giữa 2 lớp nhãn (`0 — Không có ý định` vs `1 — Có ý định`) bằng biểu đồ mật độ/boxplot kèm đường và nhãn giá trị trung vị (`median`) trực tiếp trên hình.
    3. **Biểu đồ 3** (3 subplot ngang): Tỷ lệ có ý định nghỉ việc/đổi việc (%) có nhãn số liệu trực tiếp trên cột theo mức độ căng thẳng (`stress`), tần suất xung đột công việc – gia đình (`wkvsfam`) và cơ hội thăng tiến (`promteok`).
    4. **Biểu đồ 4** (2 subplot ngang): Diễn biến qua 6 đợt khảo sát `2002–2022` gồm (a) biểu đồ đường tỷ lệ có ý định đổi việc (%) theo từng năm có ghi nhãn `%` tại từng điểm mốc, và (b) biểu đồ cột/đường tỷ lệ có ý định đổi việc theo cảm nhận độ dễ tìm việc mới (`jobfind1`) và cơ cấu `jobfind1` qua các đợt.
- **Rationale**: Mọi con số ghi trong các ô Markdown nhận xét dưới từng bảng và từng biểu đồ được lấy trực tiếp từ kết quả thực thi thực tế của notebook trên `6.420` mẫu train, đảm bảo khớp 100%, nhất quán thuật ngữ *"ý định nghỉ việc/đổi việc"* và *"mối liên hệ thống kê"*.
- **Alternatives considered**:
  - *Vẽ heatmap tương quan toàn bộ 48 biến chung chung*: Bị loại bỏ vì rời rạc, khó đọc nhãn 48×48 và không trả lời trực diện câu hỏi nghiên cứu như 4 nhóm biểu đồ chuyên sâu được yêu cầu.
