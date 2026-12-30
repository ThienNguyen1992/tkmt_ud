# Feature Specification: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife

**Feature Branch**: `001-part1-problem-and-data`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Thực hiện Yêu cầu 1 (Phần 1: Bài toán và dữ liệu - 1.0 điểm) bằng cách khởi tạo notebook `23810017_DoAn.ipynb` từ đúng khung `doan_Ki1_2026-2027.ipynb`, điền thông tin Họ và tên: Nguyễn Phúc Thiện, MSSV: 23810017, Tên đề tài: \"Dự đoán ý định nghỉ việc của nhân viên dựa trên đặc điểm công việc, thu nhập, mức độ hài lòng và điều kiện làm việc từ dữ liệu khảo sát GSS bằng các mô hình học máy\", và hoàn thành trọn vẹn 3 nội dung của Phần 1: (1) Phát biểu rõ câu hỏi dự đoán phân lớp nhị phân trên nhãn `trynewjb` (1 = Có ý định chủ động tìm việc ở công ty khác trong 12 tháng tới gồm mã 1 \"very likely\" + mã 2 \"somewhat likely\"; 0 = Không gồm mã 3 \"not at all likely\"), nêu rõ người dùng kết quả là bộ phận Nhân sự (HR) để cải thiện điều kiện làm việc ở cấp nhóm/phòng ban chứ không quyết định lên từng cá nhân; (2) Trình bày nguồn dữ liệu thật General Social Survey (GSS) 1972-2024 Release 3a — mô-đun Quality of Worklife do NORC Đại học Chicago và NIOSH thực hiện (trích dẫn rõ link giới thiệu `https://gss.norc.org/quality-of-worklife.html` và trang tải Stata `https://gss.norc.org/get-the-data/stata.html`), giải thích vì NORC không cấp giấy phép mở kiểu CC BY để đăng lại tệp nên notebook BẮT BUỘC tự kiểm tra nếu máy chưa có `data/GSS_stata.zip` thì tự tạo thư mục `data/` và tự động tải tệp về từ link trực tiếp `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` (~45 MB), kiểm tra mã băm SHA-256 (`d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`), đọc tệp `GSS_stata/gss7224_r3a.dta` từ trong zip, gộp `wrkgovt1`/`wrkgovt2` năm 2022 vào `wrkgovt`, lọc 6 đợt khảo sát có QWL (2002, 2006, 2010, 2014, 2018, 2022), người có trả lời `trynewjb` (mã 1, 2, 3) và đi làm thuê (`wrkslf == 2`) để thu được đúng 8.025 dòng x 48 đặc trưng dự đoán, kèm bảng từ điển mô tả đầy đủ 48 đặc trưng (tên cột, ý nghĩa tiếng Việt, đơn vị/thang đo, loại biến); (3) Phân tích chống rò rỉ dữ liệu ở mức cột: chỉ rõ những cột nào đã biết tại thời điểm dự đoán (48 đặc trưng về đặc điểm công việc và cảm nhận QWL), những cột nào phải loại bỏ khỏi tập đặc trưng X và lý do (mã phiếu `id`, biến lọc `wrkslf`, trọng số khảo sát `wtssps`/`wtssnrps`, các cột phụ `wrkgovt1`/`wrkgovt2` sau khi đã gộp vào `wrkgovt`, cũng như không đưa các biến nhân khẩu nhạy cảm như chủng tộc/giới tính/nơi sinh nếu không thuộc 48 đặc trưng công việc), đồng thời khởi tạo file `23810017_NhatKyAI.md` ghi nhận quá trình làm Phần 1."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Thiết lập Báo cáo Khung & Phát biểu Bài toán Dự đoán Nhân sự (Priority: P1)

Giảng viên chấm bài và người quản lý Nhân sự (HR) mở tệp báo cáo chính `23810017_DoAn.ipynb` để nắm bắt ngay thông tin tác giả, tên đề tài, cấu trúc chuẩn 6 phần của đồ án, câu hỏi dự đoán phân lớp nhị phân trên biến `trynewjb`, cùng mục đích và giới hạn đạo đức khi ứng dụng kết quả vào quản trị nguồn nhân lực.

**Why this priority**: Đây là nền tảng định hướng cho toàn bộ đồ án; nếu định nghĩa sai nhãn mục tiêu (nhầm lẫn giữa ý định tìm việc mới với hành vi nghỉ việc thực tế) hoặc sai phạm vi ứng dụng HR (áp đặt lên cá nhân thay vì chính sách nhóm), toàn bộ các phần phân tích và mô hình hóa tiếp theo sẽ sai lệch về mặt học thuật và đạo đức.

**Independent Test**: Có thể kiểm tra độc lập bằng cách mở `23810017_DoAn.ipynb`, đối chiếu cấu trúc đề mục với tệp khung `doan_Ki1_2026-2027.ipynb` và xác minh phần mở đầu cùng mục 1.1 trình bày đầy đủ thông tin sinh viên, định nghĩa hai lớp `0`/`1` của `trynewjb` và nguyên tắc ứng dụng ở cấp chính sách nhóm/phòng ban.

**Acceptance Scenarios**:

1. **Given** tệp khung gốc `doan_Ki1_2026-2027.ipynb`, **When** khởi tạo tệp báo cáo `23810017_DoAn.ipynb`, **Then** báo cáo hiển thị chính xác `MSSV: 23810017`, `Họ và tên: Nguyễn Phúc Thiện`, tên đề tài đầy đủ bằng tiếng Việt, đồng thời giữ nguyên cấu trúc đề mục chuẩn của cả 6 phần và bảng Nhật ký AI.
2. **Given** nội dung mục phát biểu bài toán trong Phần 1, **When** người đọc tra cứu định nghĩa bài toán và nhãn mục tiêu, **Then** tài liệu nêu rõ bài toán phân lớp nhị phân dự đoán **ý định tự khai** chủ động tìm việc ở tổ chức khác trong 12 tháng tới (`trynewjb`: lớp `1` gộp mã `1` *"very likely"* và mã `2` *"somewhat likely"*; lớp `0` gồm mã `3` *"not at all likely"*), khẳng định đây không phải hành vi nghỉ việc thực tế và chỉ phục vụ bộ phận HR cải thiện điều kiện làm việc ở cấp nhóm/phòng ban, tuyệt đối không dùng để sàng lọc hay phán xét từng cá nhân.

---

### User Story 2 - Tự động Cung ứng, Xác thực Toàn vẹn & Trích xuất Tập Dữ liệu Chuẩn 8.025 × 48 (Priority: P1)

Giảng viên hoặc người phản biện chạy lại báo cáo trên một máy tính mới (có hoặc chưa có sẵn tệp dữ liệu cục bộ) để tự động tải/kiểm tra tệp dữ liệu gốc chính thức từ NORC, xác thực mã băm toàn vẹn, trích xuất và lọc đúng quần thể nghiên cứu gồm `8.025` người lao động làm thuê với `48` đặc trưng dự đoán, kèm bảng từ điển dữ liệu đầy đủ.

**Why this priority**: Đảm bảo tính tái lập độc lập 100% và tuân thủ nghiêm điều khoản sử dụng dữ liệu của NORC (không tự ý phát tán lại tệp gốc không có giấy phép mở), đồng thời xác lập chính xác tập dữ liệu chuẩn làm đầu vào cho mọi phần tiếp theo.

**Independent Test**: Có thể kiểm tra độc lập bằng cách thực thi Phần 1 từ đầu trong cả hai trạng thái (đã có hoặc chưa có `data/GSS_stata.zip`), xác nhận mã băm `SHA-256` khớp tuyệt đối và bảng dữ liệu đầu ra đạt đúng `8.025` dòng × `48` cột đặc trưng dự đoán (cộng cột nhãn nhị phân) kèm từ điển mô tả đủ 48 đặc trưng.

**Acceptance Scenarios**:

1. **Given** môi trường chạy chưa có sẵn tệp `data/GSS_stata.zip`, **When** thực thi quy trình nạp dữ liệu ở Phần 1, **Then** hệ thống tự động tạo thư mục `data/`, tải tệp nén gốc (~45 MB) từ đường dẫn chính thức `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` và đối chiếu khớp mã băm `SHA-256` bằng `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`.
2. **Given** môi trường chạy đã có sẵn tệp `data/GSS_stata.zip` hợp lệ, **When** thực thi quy trình nạp dữ liệu ở Phần 1, **Then** hệ thống không tải lại qua mạng mà kiểm tra trực tiếp mã băm `SHA-256` của tệp cục bộ trước khi đọc bảng dữ liệu `GSS_stata/gss7224_r3a.dta` bên trong tệp nén.
3. **Given** bảng dữ liệu gốc `GSS_stata/gss7224_r3a.dta`, **When** hợp nhất `wrkgovt1` và `wrkgovt2` (năm 2022) vào `wrkgovt` rồi lọc theo 6 đợt khảo sát có mô-đun QWL (`2002, 2006, 2010, 2014, 2018, 2022`), người có câu trả lời hợp lệ `trynewjb` (mã `1, 2, 3`) và người đi làm thuê (`wrkslf == 2`), **Then** tập dữ liệu nghiên cứu thu được có chính xác `8.025` dòng quan sát và `48` đặc trưng dự đoán, đi kèm nhận xét định lượng ngay bên dưới bảng kết quả và bảng từ điển mô tả trọn vẹn cả `48` đặc trưng (tên cột, ý nghĩa tiếng Việt, đơn vị/thang đo, loại biến).

---

### User Story 3 - Phân tích Thời điểm Biết Thông tin & Kiểm soát Chống Rò rỉ Dữ liệu ở Mức Cột (Priority: P2)

Người đánh giá chuyên môn kiểm tra mục phân tích đặc trưng trong Phần 1 để xác minh sinh viên hiểu rõ tại thời điểm dự đoán thực tế những thông tin nào đã khả dụng hợp lệ và những cột nào bắt buộc phải loại khỏi tập đặc trưng dự đoán `X` nhằm ngăn chặn rò rỉ dữ liệu, nhiễu siêu dữ liệu hoặc thiên kiến nhạy cảm.

**Why this priority**: Ngăn chặn rò rỉ dữ liệu từ bước chọn biến là yêu cầu bắt buộc tuyệt đối của Hiến pháp đồ án và là một trong ba tiêu chí chấm điểm trực tiếp của Phần 1 (1.0 điểm).

**Independent Test**: Có thể kiểm tra độc lập bằng cách đối chiếu danh sách cột được giữ lại làm đặc trưng dự đoán (`X`) và bảng/danh mục cột bị loại bỏ trong Phần 1, đảm bảo không có bất kỳ cột định danh, trọng số, biến lọc, cột gộp trùng, nhãn mục tiêu hay biến nhân khẩu nhạy cảm ngoài danh mục 48 biến công việc nào lọt vào `X`.

**Acceptance Scenarios**:

1. **Given** tập dữ liệu khảo sát sau trích xuất, **When** phân tích khả năng thu thập thông tin tại thời điểm dự đoán, **Then** báo cáo chỉ rõ toàn bộ `48` đặc trưng về đặc điểm công việc, thu nhập, lịch trình, thâm niên/học vấn/độ tuổi và cảm nhận QWL đều đã biết trước khi kết thúc chu kỳ 12 tháng dự báo.
2. **Given** các biến còn lại trong bộ khảo sát GSS, **When** thiết lập ma trận đặc trưng `X`, **Then** báo cáo giải thích rõ lý do loại bỏ từng nhóm cột: nhãn gốc `trynewjb` (và mọi biến hậu nghiệm hỏi lý do tìm việc), mã phiếu `id`, năm khảo sát `year` (chỉ dùng lọc đợt khảo sát), biến lọc hằng số `wrkslf`, trọng số khảo sát `wtssps`/`wtssnrps`, hai cột thành phần `wrkgovt1`/`wrkgovt2` đã gộp vào `wrkgovt`, cùng các biến nhân khẩu cá nhân nhạy cảm không thuộc 48 đặc trưng công việc (như giới tính, chủng tộc, tình trạng hôn nhân, nơi sinh, vùng địa lý).

---

### User Story 4 - Minh bạch Hóa Quá trình Sử dụng & Kiểm chứng AI cho Phần 1 (Priority: P3)

Giảng viên kiểm tra tệp `23810017_NhatKyAI.md` (và mục Nhật ký AI trong báo cáo) để đánh giá mức độ trung thực học thuật, hiểu biết của sinh viên về những hỗ trợ và sai sót tiềm ẩn của AI, cũng như bằng chứng sinh viên tự kiểm chứng độc lập các thông số dữ liệu của Phần 1.

**Why this priority**: Quy chế môn học quy định rõ mọi phần có sử dụng AI mà không khai báo và kiểm chứng trung thực chỉ được tối đa 50% số điểm của phần đó.

**Independent Test**: Có thể kiểm tra độc lập bằng cách đọc tệp `23810017_NhatKyAI.md` và đối chiếu các con số/thông tin kiểm chứng được ghi nhận cho Phần 1 với kết quả thực tế trong `23810017_DoAn.ipynb`.

**Acceptance Scenarios**:

1. **Given** quá trình hoàn thành Phần 1 có sự hỗ trợ của công cụ AI, **When** mở tệp `23810017_NhatKyAI.md` (và bảng Nhật ký AI cuối báo cáo), **Then** mục Phần 1 ghi nhận đầy đủ công cụ AI, cấp độ sử dụng, prompt chính, điểm AI làm đúng hoặc dễ nhầm lẫn, cùng phương pháp sinh viên tự kiểm chứng độc lập (mã băm `SHA-256`, quy tắc gộp `wrkgovt` năm 2022, kích thước đúng `8.025` dòng × `48` đặc trưng).

---

### Edge Cases

- **Tệp `data/GSS_stata.zip` tải dở dang hoặc bị hỏng/sai phiên bản**: Nếu tệp cục bộ tồn tại nhưng mã băm `SHA-256` không khớp với `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`, quy trình phải dừng ngay và thông báo lỗi kiểm tra toàn vẹn rõ ràng (hoặc hướng dẫn xóa tệp hỏng để tải lại sạch), tuyệt đối không âm thầm đọc dữ liệu sai phiên bản.
- **Mất kết nối mạng khi chưa có tệp dữ liệu cục bộ**: Nếu chưa có `data/GSS_stata.zip` và việc tải tự động từ máy chủ NORC thất bại do lỗi mạng hoặc tường lửa, báo cáo phải hiển thị thông báo lỗi tiếng Việt dễ hiểu kèm đường dẫn tải thủ công chính thức (`https://gss.norc.org/get-the-data/stata.html`) và vị trí đặt tệp (`data/GSS_stata.zip`).
- **Thay đổi cấu trúc biến khu vực làm việc năm 2022**: Trong đợt khảo sát năm 2022, biến `wrkgovt` truyền thống bị để trống và tách thành `wrkgovt1` / `wrkgovt2`; nếu không hợp nhất trước khi chọn đặc trưng, toàn bộ mẫu năm 2022 sẽ bị mất thông tin khu vực làm việc (nhà nước so với tư nhân).
- **Giá trị khuyết và mã đặc biệt trong khảo sát GSS**: Biến mục tiêu `trynewjb` và biến lọc `wrkslf` có các bản ghi không áp dụng hoặc không trả lời (*missing/inapplicable/don't know*); bộ lọc quần thể chỉ được giữ đúng các bản ghi có `trynewjb` thuộc `{1, 2, 3}` và `wrkslf == 2`, trong khi các giá trị thiếu bên trong `48` đặc trưng dự đoán phải được giữ nguyên trạng ở Phần 1 (chưa điền khuyết trên toàn tập để tuân thủ nghiêm nguyên tắc chống rò rỉ dữ liệu).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Báo cáo chính `23810017_DoAn.ipynb` BẮT BUỘC được khởi tạo dựa trên đúng cấu trúc đề mục của tệp khung `doan_Ki1_2026-2027.ipynb`, bảo toàn toàn bộ 6 phần chấm điểm và mục Nhật ký AI, đồng thời điền chính xác thông tin mở đầu: `MSSV: 23810017`, `Họ và tên: Nguyễn Phúc Thiện`, và `Tên đề tài: Dự đoán ý định nghỉ việc của nhân viên dựa trên đặc điểm công việc, thu nhập, mức độ hài lòng và điều kiện làm việc từ dữ liệu khảo sát GSS bằng các mô hình học máy`.
- **FR-002**: Phần 1 BẮT BUỘC phát biểu tường minh bài toán phân lớp nhị phân dự đoán biến mục tiêu dựa trên `trynewjb`: lớp `1` (*Có ý định chủ động tìm việc mới ở công ty/tổ chức khác trong 12 tháng tới* — gộp mã `1` *"very likely"* và mã `2` *"somewhat likely"*) và lớp `0` (*Không có ý định* — mã `3` *"not at all likely"*).
- **FR-003**: Phần 1 BẮT BUỘC khẳng định rõ `trynewjb` là **ý định tự khai** chứ không phải hành vi nghỉ việc thực tế, đồng thời xác định người dùng kết quả là bộ phận Nhân sự (HR) nhằm cải thiện chính sách và điều kiện làm việc ở cấp nhóm/phòng ban, tuyệt đối không dùng để đánh giá, sàng lọc hay ra quyết định nhân sự đối với từng cá nhân và không suy diễn quan hệ nhân quả.
- **FR-004**: Phần 1 BẮT BUỘC trình bày đầy đủ thông tin nguồn dữ liệu thật **General Social Survey (GSS) 1972–2024 Release 3a — mô-đun Quality of Worklife (QWL)** do **NORC tại Đại học Chicago** và **NIOSH** thực hiện, trích dẫn rõ liên kết giới thiệu mô-đun (`https://gss.norc.org/quality-of-worklife.html`), trang tải dữ liệu Stata (`https://gss.norc.org/get-the-data/stata.html`), thời gian thu thập 6 đợt khảo sát và lý do pháp lý/bản quyền (NORC không cấp giấy phép mở kiểu `CC BY` cho phép đăng lại tệp dữ liệu gốc).
- **FR-005**: Quy trình nạp dữ liệu trong Phần 1 BẮT BUỘC tự động kiểm tra sự tồn tại của `data/GSS_stata.zip`; nếu tệp chưa tồn tại thì tự tạo thư mục `data/` và tự động tải tệp nén (~45 MB) từ liên kết trực tiếp chính thức `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip`.
- **FR-006**: Trước khi trích xuất dữ liệu, quy trình BẮT BUỘC tính và kiểm chứng mã băm `SHA-256` của `data/GSS_stata.zip` khớp chính xác với giá trị chuẩn `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`, hiển thị kết quả đối chiếu rõ ràng trên báo cáo và dừng thực thi kèm thông báo lỗi nếu không khớp.
- **FR-007**: Quy trình trích xuất dữ liệu BẮT BUỘC đọc trực tiếp tệp `GSS_stata/gss7224_r3a.dta` từ bên trong `data/GSS_stata.zip`, hợp nhất giá trị hợp lệ từ `wrkgovt1` và `wrkgovt2` của đợt khảo sát năm 2022 vào biến `wrkgovt`, sau đó áp dụng bộ lọc 3 điều kiện: (a) năm khảo sát thuộc `{2002, 2006, 2010, 2014, 2018, 2022}`, (b) có câu trả lời `trynewjb` thuộc `{1, 2, 3}`, và (c) người lao động đi làm thuê (`wrkslf == 2`), để thu được tập dữ liệu nghiên cứu có kích thước chính xác **`8.025` dòng × `48` đặc trưng dự đoán** (cùng biến nhãn nhị phân).
- **FR-008**: Phần 1 BẮT BUỘC cung cấp bảng từ điển dữ liệu hoàn chỉnh cho toàn bộ **`48` đặc trưng dự đoán** (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`, `localnum`, `wrkhome`, `chngtme`, `mustwork`, `secondwk`, `laidoff`, `wrkstat`, `wrkgovt`, `wrktype`, `wrksched`, `satjob1`, `proudemp`, `trustman`, `respect`, `safehlth`, `learnnew`, `workfast`, `workdiff`, `overwork`, `knowwhat`, `jobsecok`, `fringeok`, `promteok`, `promtefr`, `opdevel`, `wkfreedm`, `supcares`, `suphelp`, `cowrkint`, `cowrkhlp`, `hlpequip`, `haveinfo`, `wrktime`, `manvsemp`, `wkpraise`, `fairearn`, `wkdecide`, `toofewwk`, `famwkoff`, `wkvsfam`, `stress`, `jobfind1`) và biến nhãn mục tiêu, nêu đủ 4 thuộc tính cho mỗi biến: **Tên cột**, **Ý nghĩa tiếng Việt**, **Đơn vị / Thang đo**, **Loại biến**.
- **FR-009**: Phần 1 BẮT BUỘC trình bày mục phân tích chống rò rỉ dữ liệu ở mức cột, phân định rạch ròi: (a) `48` đặc trưng công việc và cảm nhận QWL đã biết tại thời điểm dự đoán, và (b) danh sách các cột bắt buộc loại bỏ khỏi tập đặc trưng `X` kèm lý do cụ thể (nhãn gốc `trynewjb` và biến hậu nghiệm liên quan, mã định danh phiếu `id`, năm khảo sát `year` dùng lọc đợt, biến lọc hằng số `wrkslf`, trọng số khảo sát `wtssps`/`wtssnrps`, các cột phụ `wrkgovt1`/`wrkgovt2` sau khi đã gộp vào `wrkgovt`, và các biến nhân khẩu cá nhân nhạy cảm ngoài phạm vi 48 đặc trưng công việc như giới tính, chủng tộc, hôn nhân, nơi sinh, vùng miền).
- **FR-010**: Mọi bảng kết quả kiểm tra tệp, kích thước tập dữ liệu sau lọc, phân bố qua 6 đợt khảo sát và bảng từ điển dữ liệu trong Phần 1 BẮT BUỘC được trình bày bằng tiếng Việt rõ ràng và có đoạn nhận xét định lượng ngay bên dưới, tuyệt đối không thực hiện bất kỳ phép điền khuyết hay chuẩn hóa nào làm lộ thông tin phân phối trước khi tách tập kiểm tra ở Phần 3.
- **FR-011**: Tệp `23810017_NhatKyAI.md` BẮT BUỘC được khởi tạo (và đồng bộ thông tin cho hàng Phần 1 trong bảng Nhật ký AI của báo cáo), ghi nhận đầy đủ công cụ AI sử dụng, cấp độ dùng, prompt chính, đánh giá điểm đúng/sai của AI và bằng chứng tự kiểm chứng số liệu Phần 1.
- **FR-012**: Các đề mục khung của Phần 2, Phần 3, Phần 4, Phần 5 và Phần 6 trong `23810017_DoAn.ipynb` BẮT BUỘC được giữ nguyên vẹn, sạch sẽ và không bị xóa hay làm hỏng để sẵn sàng cho các yêu cầu tiếp theo.

### Key Entities *(include if feature involves data)*

- **Tệp Lưu trữ Khảo sát Gốc (`GSS_stata.zip` / `gss7224_r3a.dta`)**: Bộ dữ liệu tích lũy chính thức General Social Survey 1972–2024 Release 3a của NORC, được định danh toàn vẹn bởi mã băm `SHA-256` cố định `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`.
- **Mẫu Nghiên cứu Lao động Làm thuê QWL (`8.025` bản ghi)**: Tập hợp các người lao động đi làm thuê (`wrkslf == 2`) tham gia mô-đun Quality of Worklife trong 6 đợt khảo sát (`2002, 2006, 2010, 2014, 2018, 2022`) và có câu trả lời hợp lệ về ý định tìm việc mới (`trynewjb` mã `1, 2, 3`).
- **Biến Mục tiêu Ý định Đổi việc (`trynewjb` → Nhãn nhị phân `0`/`1`)**: Thuộc tính phản ánh mức độ tự đánh giá khả năng chủ động tìm việc mới ở tổ chức khác trong 12 tháng tới, được ánh xạ thành lớp `1` (*Có ý định*, ~41,2%) và lớp `0` (*Không có ý định*, ~58,8%).
- **Bộ 48 Đặc trưng Dự đoán Công việc & QWL**: Tập 48 thuộc tính đầu vào đã biết tại thời điểm dự đoán, chia thành các nhóm ngữ nghĩa gồm: thông tin nền tảng người lao động & thu nhập (`age`, `educ`, `realrinc`), khối lượng & đặc điểm hợp đồng/tổ chức (`hrs1`, `yearsjob`, `moredays`, `localnum`, `wrkhome`, `chngtme`, `mustwork`, `secondwk`, `laidoff`, `wrkstat`, `wrkgovt` đã hợp nhất 2022, `wrktype`, `wrksched`), và các thang đo cảm nhận chất lượng cuộc sống công việc QWL (`satjob1` đến `jobfind1`).
- **Danh mục Biến Loại trừ Chống Rò rỉ & Thiên kiến**: Tập các cột tồn tại trong nguồn khảo sát nhưng bị cấm đưa vào ma trận đặc trưng `X` (định danh `id`, đợt khảo sát `year`, biến lọc `wrkslf`, trọng số `wtssps`/`wtssnrps`, biến thành phần trùng lặp `wrkgovt1`/`wrkgovt2`, biến nhãn/hậu nghiệm `trynewjb`/`trynwjbr`, và các biến nhân khẩu nhạy cảm không thuộc 48 đặc trưng công việc).
- **Nhật ký Minh bạch AI (`23810017_NhatKyAI.md`)**: Hồ sơ đối chiếu học thuật lưu giữ lịch sử tương tác với AI, nhận diện lỗi phương pháp và bằng chứng tự kiểm chứng số liệu độc lập theo từng phần của đồ án.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Báo cáo `23810017_DoAn.ipynb` chạy lại hoàn chỉnh từ đầu đến hết Phần 1 không phát sinh bất kỳ lỗi nào (*0 lỗi thực thi*) trong thời gian dưới **60 giây** khi tệp `data/GSS_stata.zip` đã có sẵn cục bộ (không tính thời gian băng thông mạng lần đầu tải tệp ~45 MB nếu máy chưa có dữ liệu).
- **SC-002**: Quy trình xác thực và lọc dữ liệu từ tệp gốc chính thức của NORC tái tạo khớp **100%** mã băm `SHA-256` chuẩn và cho ra chính xác **`8.025` dòng quan sát × `48` đặc trưng dự đoán** (cùng phân phối hai lớp của nhãn mục tiêu khớp số liệu thực tế của bộ GSS QWL 2002–2022).
- **SC-003**: Bảng từ điển dữ liệu trong Phần 1 bao phủ đầy đủ **100% (`48/48`)** đặc trưng dự đoán và biến nhãn mục tiêu, mỗi biến đều có đủ 4 trường thông tin (tên cột, ý nghĩa tiếng Việt, đơn vị/thang đo, loại biến) không bỏ sót ô trống nào.
- **SC-004**: **0%** cột định danh (`id`), trọng số khảo sát (`wtssps`, `wtssnrps`), biến lọc (`wrkslf`), cột gộp trùng (`wrkgovt1`, `wrkgovt2`), biến mục tiêu gốc (`trynewjb`) hoặc biến nhân khẩu nhạy cảm ngoài danh mục xuất hiện trong tập `48` đặc trưng dự đoán `X`.
- **SC-005**: **100%** bảng số liệu và kết quả kiểm chứng quan trọng trong Phần 1 đều có đoạn thuyết minh nhận xét bằng tiếng Việt ngay bên dưới với con số trích dẫn khớp tuyệt đối với kết quả thực tế, đáp ứng trọn vẹn 3 tiêu chí chấm điểm của Phần 1 (1,0 điểm trên thang 10).
- **SC-006**: Tệp `23810017_NhatKyAI.md` và mục Nhật ký AI cho Phần 1 hoàn tất đầy đủ toàn bộ các cột yêu cầu của quy chế môn học (công cụ, cấp độ, prompt chính, điểm đúng/sai của AI, cách kiểm chứng độc lập).

## Assumptions

- Môi trường chạy báo cáo lần đầu (nếu chưa có sẵn tệp `data/GSS_stata.zip` trong thư mục dự án) có kết nối Internet thông suốt tới tên miền chính thức `gss.norc.org` để tải tệp nén ~45 MB; trong các lần chạy kế tiếp hoặc khi chấm bài kèm thư mục `data/`, hệ thống dùng ngay tệp cục bộ đã xác thực mã băm `SHA-256`.
- Hai biến `age` (độ tuổi lao động) và `educ` (số năm/bậc học vấn hoàn thành) được tính vào nhóm **48 đặc trưng dự đoán chuẩn** phản ánh vốn nhân lực và giai đoạn sự nghiệp theo đúng cấu trúc 48 biến của đề tài, trong khi các thuộc tính nhân khẩu cá nhân nhạy cảm khác (`sex`, `race`, `marital`, `born`, `region`) nằm ngoài tập 48 đặc trưng dự đoán `X`.
- Trong phạm vi Yêu cầu 1 (Phần 1), dữ liệu sau khi trích xuất và lọc đúng `8.025` dòng × `48` đặc trưng chỉ được kiểm tra kích thước, cấu trúc và mô tả từ điển biến; mọi thao tác xử lý làm sạch sâu, trực quan hóa khám phá hay tách tập huấn luyện/kiểm tra sẽ được thực hiện ở các phần tương ứng tiếp theo (Phần 2 và Phần 3) theo đúng trình tự Hiến pháp đồ án.
