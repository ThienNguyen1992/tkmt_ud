# Feature Specification: Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)

**Feature Branch**: `002-part2-cleaning-and-eda`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Thực hiện Yêu cầu 2 (Phần 2: Làm sạch và khám phá dữ liệu - 1.5 điểm) bổ sung tiếp nối vào mục 2 của `23810017_DoAn.ipynb` (tuyệt đối giữ nguyên Phần 1 đã hoàn thành). Để chống rò rỉ dữ liệu từ bước khám phá, phải tách khóa trước tập kiểm tra 20% (`stratify=y`, `random_state=42`) để mọi thống kê đặc trưng chuyên sâu và biểu đồ liên hệ với nhãn chỉ thực hiện trên tập huấn luyện 80% (6.420 mẫu), hoàn thành đủ 3 yêu cầu của Phần 2: (1) Kiểm tra kiểu dữ liệu, số lượng và tỷ lệ ô thiếu theo từng cột, giá trị lạ/bất thường logic (tuổi `age`, giờ làm `hrs1`, thu nhập thực `realrinc`, thâm niên `yearsjob` so với tuổi) và dòng trùng lặp; giải thích rõ cách xử lý và vì sao (giữ nguyên các mẫu khảo sát thật có khuyết lẻ tẻ để xử lý bằng Pipeline ở Phần 3 thay vì xóa làm lệch mẫu, chuẩn hóa chuỗi danh mục sạch sẽ), bắt buộc in bảng đối chiếu kiểm chứng trước và sau xử lý (số dòng, số cột đặc trưng, tổng ô thiếu, dòng trùng); (2) Lập bảng tóm tắt thống kê các biến định lượng và định tính tiêu biểu, thống kê phân phối nhãn `trynewjb` (~41,2% Có ý định vs ~58,8% Không có ý định) và nhận xét mức độ cân bằng lớp; (3) Vẽ ít nhất 4 biểu đồ trực quan chọn đúng theo câu hỏi nghiên cứu trên tập train (Biểu đồ 1: tỷ lệ ý định nghỉ việc theo mức độ hài lòng công việc `satjob1` và công bằng thu nhập `fairearn`; Biểu đồ 2: phân phối độ tuổi `age`, thâm niên `yearsjob` và thu nhập thực `realrinc` theo 2 lớp nhãn; Biểu đồ 3: tỷ lệ ý định nghỉ việc theo mức độ căng thẳng `stress`, xung đột công việc-gia đình `wkvsfam` và cơ hội thăng tiến `promteok`; Biểu đồ 4: xu hướng ý định nghỉ việc và độ dễ tìm việc mới `jobfind1` qua 6 đợt khảo sát 2002-2022), mỗi bảng và biểu đồ đều có đoạn Markdown nhận xét định lượng ngay bên dưới."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Tách khóa Tập Kiểm tra 20% & Kiểm định Làm sạch Dữ liệu Có Đối chiếu (Priority: P1)

Giảng viên chấm bài và người làm mô hình kiểm tra đầu Phần 2 trong `23810017_DoAn.ipynb` để xác nhận tập kiểm tra `20%` (`1.605` mẫu) đã được tách khóa ngay trước mọi bước khám phá có dùng thông tin phân phối dữ liệu, đồng thời kiểm chứng bảng đối chiếu chất lượng dữ liệu trước và sau xử lý làm sạch (kiểu dữ liệu, ô thiếu từng cột, bất thường logic và dòng trùng lặp) trên tập chuẩn `8.025` mẫu (trong đó mọi thống kê phân phối chuyên sâu chỉ tính trên `6.420` mẫu huấn luyện).

**Why this priority**: Tuân thủ nghiêm nguyên tắc *Zero Data Leakage* của Hiến pháp đồ án ngay từ khâu khám phá dữ liệu, đồng thời cung cấp bằng chứng định lượng minh bạch chứng minh dữ liệu đã sạch và hợp lệ trước khi thống kê mô tả hay trực quan hóa.

**Independent Test**: Chạy nối tiếp từ Phần 1 sang các cell đầu Phần 2 để xác nhận Phần 1 không thay đổi, tập huấn luyện có đúng `6.420` mẫu và tập kiểm tra giữ nguyên tỷ lệ phân tầng (`20%` = `1.605` mẫu), bảng kiểm tra kiểu dữ liệu/ô thiếu/bất thường logic (`age`, `hrs1`, `realrinc`, `yearsjob` so với `age`) và bảng đối chiếu trước – sau làm sạch hiển thị đầy đủ kèm nhận xét tiếng Việt.

**Acceptance Scenarios**:

1. **Given** dữ liệu thô đầu ra cuối Phần 1 (`8.025` mẫu × `48` đặc trưng cùng nhãn nhị phân), **When** bắt đầu Phần 2, **Then** hệ thống thực hiện tách khóa phân tầng cố định (`80%` huấn luyện = `6.420` mẫu; `20%` kiểm tra = `1.605` mẫu, hạt giống `42`) và bảo toàn tập kiểm tra hoàn toàn tách biệt khỏi mọi bước thống kê khám phá phía sau.
2. **Given** tập dữ liệu cần kiểm định chất lượng, **When** kiểm tra kiểu dữ liệu, số lượng và tỷ lệ ô thiếu theo từng cột, các bất thường logic (`age`, `hrs1`, `realrinc`, kiểm tra tính hợp lý giữa `yearsjob` với `age`) và dòng trùng lặp, **Then** báo cáo giải thích rõ quyết định giữ nguyên các mẫu khảo sát thật có khuyết lẻ tẻ (không xóa hàng gây lệch mẫu, để xử lý bằng quy trình khép kín trên tập huấn luyện ở Phần 3), xử lý/đánh dấu minh bạch nếu có bất thường logic hoặc khoảng trắng/nhãn danh mục không đồng nhất, và hiển thị bảng đối chiếu kiểm chứng trước – sau xử lý (số dòng, số cột đặc trưng, tổng số ô thiếu, số dòng trùng) kèm nhận xét định lượng ngay bên dưới.

---

### User Story 2 - Tóm tắt Thống kê Đặc trưng & Phân tích Cân bằng Lớp trên Tập Huấn luyện (Priority: P1)

Người đọc chuyên môn xem bảng tóm tắt thống kê các biến định lượng và biến thứ bậc/định danh tiêu biểu cùng phân phối nhãn mục tiêu trên tập huấn luyện `6.420` mẫu để nắm được bức tranh tổng quan về lực lượng lao động làm thuê trong mẫu huấn luyện và mức độ cân bằng giữa hai nhóm ý định đổi việc.

**Why this priority**: Cung cấp cơ sở số liệu mô tả tin cậy (trung bình, trung vị, tứ phân vị, tần suất nhóm và tỷ lệ hai lớp ~`41,2%` / `58,8%`) trước khi đặt giả thuyết trực quan hóa và lựa chọn độ đo đánh giá ở Phần 3.

**Independent Test**: Kiểm tra hai bảng tóm tắt (biến định lượng và biến định tính/thứ bậc tiêu biểu) cùng bảng phân phối nhãn `trynewjb` trên đúng `6.420` mẫu huấn luyện, đảm bảo mỗi bảng đều có nhận xét định lượng bằng tiếng Việt nêu rõ ý nghĩa thực tế và đánh giá mức độ cân bằng lớp.

**Acceptance Scenarios**:

1. **Given** tập huấn luyện `6.420` mẫu (tuyệt đối không chạm vào `1.605` mẫu kiểm tra), **When** lập bảng tóm tắt thống kê cho nhóm biến định lượng (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`) và các biến định tính/thứ bậc tiêu biểu (`satjob1`, `fairearn`, `stress`, `wkvsfam`, `promteok`, `jobfind1`, `wrkgovt`, `wrkstat`), **Then** các bảng hiển thị đầy đủ chỉ số trung tâm, độ phân tán và phân bố tần suất phổ biến kèm nhận xét định lượng tiếng Việt ngay bên dưới.
2. **Given** vector nhãn mục tiêu trên tập huấn luyện, **When** thống kê phân phối hai lớp, **Then** kết quả thể hiện tỷ lệ xấp xỉ `41,2%` Có ý định đổi việc và `58,8%` Không có ý định đổi việc, kèm nhận xét đây là bài toán lệch nhẹ (*moderately imbalanced* / gần cân bằng), đủ dữ liệu lớp dương nhưng vẫn cần chú ý độ đo `F1-score`, `Recall`, `Precision` thay vì chỉ dùng `Accuracy`.

---

### User Story 3 - Khám phá Trực quan 4 Biểu đồ Gắn Trực tiếp với Câu hỏi Nghiên cứu (Priority: P1)

Người quản lý Nhân sự (HR) và giảng viên xem tối thiểu 4 biểu đồ trực quan được thiết kế riêng theo câu hỏi dự đoán ý định đổi việc trên tập huấn luyện `6.420` mẫu để quan sát các mối liên hệ nổi bật giữa điều kiện làm việc, thu nhập, áp lực công việc, cơ hội thị trường và ý định tìm việc mới.

**Why this priority**: Đây là trọng tâm của Phần 2 (1,5 điểm) theo chuẩn môn học (*"Ít nhất 3 biểu đồ chọn theo câu hỏi, mỗi biểu đồ có nhận xét: nhãn liên quan thế nào với các đặc trưng?"*) và đặt nền tảng diễn giải nghiệp vụ cho Phần 4 và Phần 6.

**Independent Test**: Kiểm tra notebook đã thực thi cho thấy đủ 4 biểu đồ rõ ràng, dễ đọc (tiêu đề tiếng Việt, nhãn trục đầy đủ, hiển thị con số/tỷ lệ trực tiếp hoặc chú thích rõ), tất cả đều vẽ trên tập huấn luyện `6.420` mẫu và ngay bên dưới mỗi biểu đồ đều có đoạn nhận xét định lượng khớp chính xác số liệu.

**Acceptance Scenarios**:

1. **Given** tập huấn luyện `6.420` mẫu, **When** vẽ **Biểu đồ 1**, **Then** biểu đồ thể hiện rõ tỷ lệ có ý định đổi việc theo từng mức độ hài lòng công việc (`satjob1`) và cảm nhận công bằng thu nhập (`fairearn`), kèm nhận xét định lượng ngay bên dưới chỉ ra mức chênh lệch tỷ lệ giữa nhóm hài lòng/hưởng lương công bằng với nhóm bất mãn/cảm thấy bị trả thấp hơn xứng đáng.
2. **Given** tập huấn luyện `6.420` mẫu, **When** vẽ **Biểu đồ 2**, **Then** biểu đồ so sánh phân phối độ tuổi (`age`), thâm niên (`yearsjob`) và thu nhập thực (`realrinc`) giữa hai nhóm nhãn (`y = 0` và `y = 1`), kèm nhận xét định lượng về độ lệch phân phối và sự khác biệt trung vị giữa hai nhóm.
3. **Given** tập huấn luyện `6.420` mẫu, **When** vẽ **Biểu đồ 3**, **Then** biểu đồ thể hiện tỷ lệ có ý định đổi việc theo mức độ căng thẳng (`stress`), xung đột công việc – gia đình (`wkvsfam`) và cơ hội thăng tiến (`promteok`), kèm nhận xét định lượng về xu hướng tăng giảm tỷ lệ ý định đổi việc theo từng yếu tố.
4. **Given** tập huấn luyện `6.420` mẫu (kèm thông tin năm khảo sát của tập huấn luyện), **When** vẽ **Biểu đồ 4**, **Then** biểu đồ thể hiện diễn biến tỷ lệ ý định nghỉ việc/đổi việc và mức độ dễ tìm việc tương đương (`jobfind1`) qua 6 đợt khảo sát `2002–2022`, kèm nhận xét định lượng về biến động theo chu kỳ kinh tế/thị trường lao động và luôn dùng đúng thuật ngữ *"mối liên hệ thống kê"* và *"ý định đổi việc"*.

---

### User Story 4 - Bảo toàn Phần 1, Khung Phần 3–6 & Cập nhật Nhật ký AI Phần 2 (Priority: P2)

Giảng viên kiểm tra tính liên tục và minh bạch của `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md` để bảo đảm Phần 1 không bị xáo trộn, các khung Phần 3–6 còn nguyên vẹn sẵn sàng cho chặng kế tiếp, và quá trình thực hiện Phần 2 được khai báo đầy đủ trong Nhật ký AI.

**Why this priority**: Đảm bảo tính nhất quán theo từng chặng của đồ án và tuân thủ quy chế khai báo AI (không khai báo chỉ được tối đa 50% điểm của phần đó).

**Independent Test**: So sánh cấu trúc cell của Phần 1 và Phần 3–6 trước và sau khi bổ sung Phần 2, đồng thời kiểm tra hàng Phần 2 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` và trong `23810017_NhatKyAI.md`.

**Acceptance Scenarios**:

1. **Given** bản `23810017_DoAn.ipynb` đã hoàn tất Phần 1, **When** bổ sung toàn bộ nội dung Phần 2, **Then** toàn bộ các cell của Phần 1 giữ nguyên nội dung và kết quả, các cell khung của Phần 3–6 giữ nguyên sạch sẽ, và hàng Phần 2 trong bảng Nhật ký AI (cùng mục chi tiết trong `23810017_NhatKyAI.md`) ghi nhận đầy đủ công cụ, cấp độ, prompt chính, điểm đúng/sai của AI và cách tự kiểm chứng độc lập các con số của Phần 2.

---

### Edge Cases

- **Xử lý bất thường logic `yearsjob` so với `age` hoặc giá trị biên trên (`89+`)**: Trong dữ liệu khảo sát GSS, `age` và `hrs1` được chặn trên ở mức `89` (nghĩa là `89` tuổi trở lên hoặc `89` giờ/tuần trở lên), còn `yearsjob` có thể gặp sai số nhập liệu hoặc làm tròn khiến `yearsjob > age - 14` (người lao động có thâm niên dài hơn số năm hợp lý kể từ tuổi lao động tối thiểu) hoặc `realrinc` phân phối lệch phải mạnh với một số giá trị rất cao (top-coding). Quy trình kiểm tra phải phát hiện, thống kê số lượng cụ thể và giải thích rõ cách xử lý hợp lý (ví dụ: không xóa thô bạo các ca biên hợp lệ như `89+` giờ/tuần hay thu nhập top-coded mà ghi nhận rõ đặc trưng phân phối, và chỉ xử lý/cảnh báo nếu có bản ghi phi lý nghiêm trọng `yearsjob > age`).
- **Dòng trùng lặp trên không gian 48 đặc trưng vs trùng theo mã phiếu**: Một số bản ghi ở các đợt khảo sát khác nhau có thể có trùng giá trị ở một vài biến hoặc ở tập con đặc trưng; cần kiểm tra trùng lặp hoàn toàn trên toàn bộ `48` đặc trưng (cộng `year` và `target`) và kiểm tra trùng theo `(year, id)` để khẳng định chính xác số lượng bản ghi trùng thực chất trước và sau xử lý.
- **Chuẩn hóa chuỗi danh mục sạch sẽ mà không làm hỏng mã số học máy**: Dữ liệu đọc ở Phần 1 đang ở dạng mã số Stata (`convert_categoricals=False`). Khi trực quan hóa và tóm tắt thống kê biến định tính/thứ bậc ở Phần 2, cần ánh xạ sang nhãn chuỗi tiếng Việt/tiếng Anh sạch sẽ (loại bỏ khoảng trắng thừa nếu có, thống nhất chữ hoa/thường và thứ tự bậc Likert hợp lý) phục vụ bảng và biểu đồ dễ đọc, đồng thời giữ nguyên cấu trúc biến gốc sạch để truyền tiếp cho `Pipeline` ở Phần 3.
- **Ngăn rò rỉ khi vẽ Biểu đồ 4 theo năm `2002–2022`**: Biến `year` đã bị loại khỏi ma trận đặc trưng `X` ở Phần 1 nhưng vẫn tồn tại trong bảng dữ liệu gốc `df_qwl`. Khi vẽ Biểu đồ 4 theo 6 đợt khảo sát, chỉ được dùng cột `year` của tập huấn luyện `80%` để trực quan hóa xu hướng, tuyệt đối không đưa `year` trở lại làm đặc trưng dự đoán `X`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Toàn bộ nội dung và kết quả Phần 1 cùng các khung đề mục Phần 3, Phần 4, Phần 5, Phần 6 trong `23810017_DoAn.ipynb` BẮT BUỘC được giữ nguyên vẹn, sạch sẽ; mọi nội dung mới chỉ được bổ sung vào đúng mục `## 2. Làm sạch và khám phá dữ liệu (1.5 điểm)` và hàng Phần 2 của bảng Nhật ký AI.
- **FR-002**: Ngay ở bước đầu tiên của Phần 2, quy trình BẮT BUỘC thực hiện tách khóa phân tầng tập kiểm tra `20%` (`stratify=y`, `random_state=42`) tạo ra tập huấn luyện `80%` (`6.420` mẫu) và tập kiểm tra `20%` (`1.605` mẫu), lưu giữ chỉ số/tập phân chia cố định này để dùng lại nhất quán ở Phần 3 và cấm tuyệt đối mọi thao tác thống kê mô tả, kiểm tra phân phối hay vẽ biểu đồ sử dụng tập kiểm tra trong suốt Phần 2.
- **FR-003**: Mục **2.1 — Kiểm tra và làm sạch dữ liệu** BẮT BUỘC kiểm tra đầy đủ 4 khía cạnh: (a) kiểu dữ liệu của 48 đặc trưng và nhãn, (b) số lượng và tỷ lệ ô thiếu theo từng cột, (c) giá trị lạ và bất thường logic (`age`, `hrs1`, `realrinc`, và quan hệ `yearsjob` so với `age`), và (d) dòng trùng lặp hoàn toàn.
- **FR-004**: Báo cáo BẮT BUỘC giải trình rõ chiến lược xử lý và lý do: giữ nguyên các mẫu khảo sát thật có khuyết lẻ tẻ (`NaN`) để xử lý bằng bộ điền khuyết bên trong quy trình chuẩn ở Phần 3 thay vì xóa dòng làm méo phân phối và hao hụt mẫu; chuẩn hóa bảng ánh xạ chuỗi danh mục/thang đo sạch sẽ, nhất quán thứ tự cho bước khám phá; và xử lý rõ ràng (kèm giải trình) các bất thường logic nếu phát hiện.
- **FR-005**: Mục 2.1 BẮT BUỘC hiển thị **bảng đối chiếu kiểm chứng trước và sau khi làm sạch** gồm tối thiểu 4 chỉ tiêu: **Số dòng**, **Số cột đặc trưng**, **Tổng số ô thiếu**, **Số dòng trùng lặp**, kèm đoạn Markdown nhận xét định lượng ngay bên dưới bảng.
- **FR-006**: Mục **2.2 — Tóm tắt thống kê và phân phối nhãn** BẮT BUỘC thực hiện trên tập huấn luyện `80%` (`6.420` mẫu), xuất bảng tóm tắt thống kê mô tả cho toàn bộ các biến định lượng (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`) và bảng tóm tắt cho các biến định tính/thứ bậc tiêu biểu, cùng bảng thống kê phân phối nhãn mục tiêu `trynewjb` (~`41,2%` Có ý định vs ~`58,8%` Không có ý định) và nhận xét định lượng về mức độ cân bằng lớp ngay bên dưới mỗi bảng.
- **FR-007**: Mục **2.3 — Trực quan hóa khám phá gắn với câu hỏi dự đoán** BẮT BUỘC thực hiện hoàn toàn trên tập huấn luyện `80%` (`6.420` mẫu), vẽ đầy đủ ít nhất **4 biểu đồ** rõ ràng bằng tiếng Việt:
  - **Biểu đồ 1**: Tỷ lệ ý định nghỉ việc/đổi việc theo mức độ hài lòng công việc (`satjob1`) và cảm nhận công bằng thu nhập (`fairearn`).
  - **Biểu đồ 2**: Phân phối độ tuổi (`age`), thâm niên (`yearsjob`) và thu nhập thực (`realrinc`) theo 2 lớp nhãn mục tiêu (`0` và `1`).
  - **Biểu đồ 3**: Tỷ lệ ý định nghỉ việc/đổi việc theo mức độ căng thẳng (`stress`), xung đột công việc – gia đình (`wkvsfam`) và cơ hội thăng tiến (`promteok`).
  - **Biểu đồ 4**: Xu hướng tỷ lệ ý định nghỉ việc/đổi việc và mức độ dễ tìm việc mới (`jobfind1`) qua 6 đợt khảo sát `2002–2022`.
- **FR-008**: MỌI bảng số liệu và biểu đồ trong Phần 2 BẮT BUỘC có đoạn Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới, trích dẫn đúng con số thực tế từ output chạy code trên tập huấn luyện, chỉ dừng ở kết luận *mối liên hệ thống kê* (tuyệt đối không khẳng định nhân quả) và dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"*.
- **FR-009**: Hàng Phần 2 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` và mục Phần 2 trong `23810017_NhatKyAI.md` BẮT BUỘC được cập nhật đầy đủ công cụ, cấp độ, prompt chính, điểm đúng/sai của AI và kết quả tự kiểm chứng độc lập các số liệu của Phần 2.

### Key Entities *(include if feature involves data)*

- **Tập Huấn luyện Khám phá (`TrainSet` — `6.420` mẫu, `80%`) & Tập Kiểm tra Khóa kín (`TestSet` — `1.605` mẫu, `20%`)**: Hai tập con phân tầng tách từ `8.025` mẫu ở Phần 1 với `random_state = 42`, trong đó chỉ `TrainSet` được phép tham gia vào mọi tính toán thống kê mô tả và biểu đồ khám phá của Phần 2.
- **Báo cáo Kiểm chứng Làm sạch (`CleaningAuditReport`)**: Bảng đối chiếu trạng thái trước – sau xử lý làm sạch (số dòng, số cột đặc trưng, tổng số ô thiếu, số dòng trùng lặp) cùng bảng kiểm tra chi tiết từng cột và nhật ký kiểm tra bất thường logic (`age`, `hrs1`, `realrinc`, `yearsjob` so với `age`).
- **Bộ Bảng Thống kê Mô tả & Phân phối Lớp (`EDASummaryTables`)**: Các bảng tóm tắt phân bố biến định lượng, biến định tính/thứ bậc tiêu biểu và phân phối hai lớp nhãn `0`/`1` tính riêng trên `6.420` mẫu huấn luyện.
- **Bộ 4 Biểu đồ Khám phá Câu hỏi Dự đoán (`EDAVisualizations`)**: 4 hình trực quan liên kết trực tiếp các yếu tố hài lòng (`satjob1`), công bằng thu nhập (`fairearn`), nhân lực – thu nhập (`age`, `yearsjob`, `realrinc`), áp lực – thăng tiến (`stress`, `wkvsfam`, `promteok`) và bối cảnh thị trường qua 6 đợt (`2002–2022`, `jobfind1`) với tỷ lệ có ý định đổi việc trên tập huấn luyện.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Tập kiểm tra (`1.605` mẫu, `20%`) được tách khóa trước khi tính toán bất kỳ thống kê khám phá hay vẽ biểu đồ nào; **100%** bảng tóm tắt và cả **4** biểu đồ khám phá ở Phần 2 đều tính trên đúng **`6.420` mẫu huấn luyện**.
- **SC-002**: Bảng đối chiếu trước và sau xử lý làm sạch thể hiện đầy đủ 4 chỉ tiêu kiểm chứng (số dòng, số cột đặc trưng, tổng ô thiếu, dòng trùng lặp), bảo toàn được tối thiểu **99% mẫu khảo sát thật** (không xóa bỏ các dòng khuyết lẻ tẻ), và đảm bảo `0` bất thường logic nghiêm trọng chưa được giải trình.
- **SC-003**: Toàn bộ `4/4` biểu đồ trực quan đạt chuẩn trình bày báo cáo (tiêu đề, chú thích trục, đơn vị/tỷ lệ tiếng Việt rõ ràng, không đè chữ) và **100%** bảng số liệu cùng biểu đồ đều có đoạn nhận xét định lượng ngay bên dưới khớp chính xác với con số output thực tế.
- **SC-004**: Thực thi lại toàn bộ notebook `23810017_DoAn.ipynb` từ đầu đến hết Phần 2 (*Restart & Run All*) đạt **0 lỗi** trong thời gian dưới **30 giây**, đồng thời giữ nguyên vẹn Phần 1 và các khung Phần 3–6.
- **SC-005**: Mục Nhật ký AI cho Phần 2 trong cả `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md` được điền đầy đủ 6 cột quy định kèm bằng chứng kiểm chứng độc lập.

## Assumptions

- Việc kiểm tra kiểu dữ liệu, dòng trùng lặp và bất thường logic tất định theo từng ô (`yearsjob > age - 14`, giá trị ngoài miền mã Stata) là phép kiểm tra cấu trúc bản ghi không sử dụng tham số phân phối mẫu; dù vậy, để an toàn tối đa trước rò rỉ dữ liệu, mọi phân tích ngưỡng phân bố (như phân vị thu nhập, trung bình/trung vị, tỷ lệ theo nhóm và các biểu đồ) đều chỉ được thực hiện sau khi đã tách riêng tập kiểm tra `20%` (`6.420` mẫu train).
- Các biến thang đo Likert trong GSS có thể được ánh xạ từ mã số Stata sang nhãn chữ ngắn gọn bằng tiếng Việt (giữ đúng thứ tự bậc) trong một bản sao tạm dùng cho trực quan hóa và thống kê khám phá ở Phần 2, trong khi `X_train` và `X_test` truyền sang Phần 3 vẫn giữ cấu trúc sạch nhất quán để đưa vào `ColumnTransformer` / `Pipeline`.
