# Feature Specification: Phần 5 (AI đương đại 5A), Phần 6 (Kết luận), Nhật ký AI & Ôn tập Vấn đáp

**Feature Branch**: `005-part5-6-ai-conclusion`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Thực hiện Yêu cầu 5 để hoàn thiện trọn vẹn Phần 5 (AI đương đại - 1.5 điểm), Phần 6 (Kết luận - 0.5 điểm), mục Nhật ký AI của `23810017_DoAn.ipynb` và bộ tài liệu ôn tập vấn đáp, sẵn sàng nộp bài: (1) Ở Phần 5 chọn Hướng 5A (Tác tử AI làm cùng bài toán): trình bày rõ bài kiểm nghiệm giao cùng bộ dữ liệu GSS và câu hỏi dự đoán cho một tác tử AI phân tích dữ liệu độc lập (ghi rõ prompt đã giao, tóm tắt cách tác tử AI tự xử lý dữ liệu/chọn mô hình và lưu tệp bằng chứng tóm tắt trong dự án), viết code Python TỰ TÍNH LẠI ĐỘC LẬP để kiểm chứng trực tiếp ít nhất 4 con số cụ thể mà tác tử AI báo cáo (ví dụ: kích thước mẫu và tỷ lệ lớp nhãn, thống kê đặc trưng, điểm đánh giá mô hình khi làm theo cách của tác tử vs khi sửa đúng quy trình), xuất bảng đối chiếu \"Con số tác tử AI báo cáo vs Con số tự tính lại vs Nhận xét\" và phân tích rõ tác tử AI làm tốt/nhanh ở đâu, mắc những lỗi phương pháp nào đã học trong môn (như tiền xử lý trước khi chia tách tập test, bỏ qua mô hình ngây thơ Dummy, chỉ dùng ngưỡng mặc định 0.5 mà không xét chi phí sai lầm HR, hoặc diễn giải nhân quả quá mức); (2) Ở Phần 6 (Kết luận): trả lời ngắn gọn, dễ hiểu câu hỏi ban đầu cho nhà quản lý HR không chuyên (mô hình hữu ích đến đâu, cách ứng dụng ở cấp nhóm/phòng ban và lưu ý an toàn), nêu rõ các giới hạn trung thực của dữ liệu khảo sát GSS tại Mỹ 2002-2022 (dữ liệu quan sát không suy ra nhân quả, nhãn `trynewjb` là ý định tự khai 12 tháng tới chứ không phải hành vi nghỉ việc thực tế), và đề xuất hướng mở rộng nếu có thêm dữ liệu nội bộ; (3) Điền hoàn chỉnh bảng Nhật ký AI cho cả 6 phần ngay cuối `23810017_DoAn.ipynb` đồng bộ với `23810017_NhatKyAI.md`, tạo tài liệu `ON_TAP_VAN_DAP.md` (kịch bản trình bày 5 phút + câu hỏi phản biện & tình huống sửa code trực tiếp khi vấn đáp 10 phút), và chạy kiểm định toàn bộ `23810017_DoAn.ipynb` từ đầu đến cuối (Restart & Run All) đảm bảo 0 lỗi."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Kiểm nghiệm & Kiểm chứng Độc lập Tác tử AI theo Hướng 5A (Priority: P1)

Giảng viên chấm bài và sinh viên xem **Phần 5 (AI đương đại — Hướng 5A)** trong `23810017_DoAn.ipynb` cùng tệp bằng chứng lưu trong dự án để kiểm tra toàn bộ thực nghiệm giao cùng bộ dữ liệu GSS QWL (`8.025` mẫu × `48` đặc trưng) và câu hỏi dự đoán ý định nghỉ việc/đổi việc cho một tác tử AI phân tích dữ liệu độc lập, đối chiếu ít nhất `4` con số tự tính lại với kết quả tác tử AI báo cáo và nhận diện đầy đủ ưu điểm lẫn lỗi phương pháp luận của AI.

**Why this priority**: Phần 5 chiếm `1,5/10` điểm và là yêu cầu bắt buộc về minh bạch khoa học khi dùng AI trong môn học: không chấp nhận trích dẫn thụ động kết quả từ AI mà phải có bằng chứng phiên giao việc, tự tính toán kiểm chứng ít nhất `3–4` con số độc lập và phản biện được sai sót phương pháp.

**Independent Test**: Mở Phần 5 của `23810017_DoAn.ipynb` và tệp bằng chứng lưu trong dự án; kiểm tra có đầy đủ prompt giao việc, tóm tắt quy trình làm việc của tác tử AI, bảng đối chiếu tối thiểu `4` cặp số liệu (báo cáo của AI vs tự tính lại từ dữ liệu/quy trình trong notebook) và đoạn phân tích lỗi phương pháp (rò rỉ tiền xử lý trước khi tách tập kiểm tra, thiếu mốc chuẩn ngây thơ, ngưỡng mặc định `0,5` chưa cân nhắc chi phí HR, diễn giải nhân quả quá mức).

**Acceptance Scenarios**:

1. **Given** bộ dữ liệu GSS QWL và kết quả chuẩn từ Phần 1–4 của đồ án, **When** trình bày thực nghiệm Hướng 5A trong Phần 5 và lưu tệp bằng chứng tóm tắt trong dự án, **Then** báo cáo ghi rõ ngữ cảnh giao việc, prompt hoàn chỉnh đã giao cho tác tử AI độc lập, tóm tắt quy trình tác tử AI đã thực hiện và lưu tệp bằng chứng kèm trích dẫn rõ ràng.
2. **Given** ít nhất `4` con số cụ thể mà tác tử AI báo cáo (gồm thống kê dữ liệu/mẫu, đặc trưng trọng yếu, hiệu năng khi chạy theo cách làm của AI và hiệu năng khi sửa đúng quy trình chống rò rỉ), **When** chạy đoạn kiểm chứng độc lập trên cùng dữ liệu trong Phần 5, **Then** notebook xuất bảng đối chiếu `"Con số tác tử AI báo cáo | Con số tự tính lại | Sai lệch | Nhận xét"` khớp `100%` với kết quả tính thực tế, kèm nhận xét rõ điểm mạnh/tốc độ của AI và chỉ đích danh các lỗi phương pháp luận đã học.

---

### User Story 2 - Kết luận Thực tiễn cho Nhà Quản lý Nhân sự & Trung thực Giới hạn (Priority: P1)

Nhà quản lý Nhân sự (HR) không chuyên và giảng viên đọc **Phần 6 (Kết luận)** ở cuối `23810017_DoAn.ipynb` để nhận câu trả lời súc tích, dễ hiểu cho câu hỏi đặt ra ở Phần 1: mô hình có giá trị tham khảo ở mức nào, nên triển khai ra sao ở cấp chính sách nhóm/phòng ban, những giới hạn không thể vượt qua của dữ liệu khảo sát quan sát và hướng mở rộng trong tương lai.

**Why this priority**: Phần 6 (`0,5` điểm) khép lại câu chuyện phân tích dữ liệu cho người dùng cuối, thể hiện năng lực chuyển hóa con số học máy thành khuyến nghị quản trị nhân sự có trách nhiệm và đạo đức dữ liệu.

**Independent Test**: Đọc toàn bộ Mục 6 trong `23810017_DoAn.ipynb`, đối chiếu với 3 yêu cầu của khung chuẩn (`doan_Ki1_2026-2027.ipynb`) và Hiến pháp (thuật ngữ *"ý định nghỉ việc/đổi việc"*, không suy diễn nhân quả, khuyến nghị cấp nhóm/phòng ban, không phán xét cá nhân).

**Acceptance Scenarios**:

1. **Given** toàn bộ kết quả định lượng và phân tích giải thích từ Phần 1 đến Phần 5, **When** hoàn thiện Mục 6 Kết luận, **Then** báo cáo trả lời trực diện cho nhà quản lý HR không chuyên bằng ngôn ngữ dễ hiểu về mức độ hữu ích, cách ứng dụng an toàn ở cấp phòng ban/chính sách, nêu trung thực giới hạn dữ liệu khảo sát GSS tại Mỹ 2002–2022 (`trynewjb` là ý định tự khai 12 tháng tới chứ không phải hành vi nghỉ việc thực tế, thiết kế quan sát cắt ngang lặp lại không kết luận nhân quả) và đề xuất hướng mở rộng bằng dữ liệu nội bộ theo dõi dọc.

---

### User Story 3 - Đồng bộ Nhật ký AI Toàn diện, Bộ Tài liệu Ôn tập Vấn đáp & Kiểm định Chạy toàn bộ Notebook (Priority: P1)

Sinh viên và giảng viên xem bảng **Nhật ký AI** hoàn chỉnh đủ `6` phần ở cuối `23810017_DoAn.ipynb` đồng bộ với `23810017_NhatKyAI.md`, sử dụng tài liệu `ON_TAP_VAN_DAP.md` để chuẩn bị trình bày 5 phút và phản biện + chỉnh sửa trực tiếp trong 10 phút vấn đáp, và xác nhận toàn bộ `23810017_DoAn.ipynb` chạy từ đầu đến cuối đạt `0` lỗi trong thời gian dưới `3` phút.

**Why this priority**: Nhật ký AI và trình bày vấn đáp chiếm `1,5/10` điểm, đồng thời kiểm định chạy lại sạch sẽ từ đầu đến cuối là điều kiện tiên quyết để đồ án sẵn sàng nộp bài và bảo vệ thành công.

**Independent Test**: Kiểm tra bảng Nhật ký AI cuối `23810017_DoAn.ipynb` khớp `6` hàng tương ứng trong `23810017_NhatKyAI.md`; mở `ON_TAP_VAN_DAP.md` kiểm tra có đủ kịch bản nói 5 phút, bộ câu hỏi phản biện theo từng phần kèm đáp án số liệu thật và kịch bản sửa đổi trực tiếp trong buổi vấn đáp; chạy toàn bộ `23810017_DoAn.ipynb` từ cell đầu đến cell cuối xác nhận `0` lỗi, `< 3` phút, không làm thay đổi nội dung Phần 1–4.

**Acceptance Scenarios**:

1. **Given** `23810017_DoAn.ipynb` đã hoàn tất Phần 1–6 và `23810017_NhatKyAI.md` đã ghi nhận các phần trước, **When** đồng bộ Nhật ký AI cho cả `6` phần ở hai nơi và chạy toàn bộ notebook từ trạng thái sạch, **Then** mọi cell từ Phần 1 đến hết Nhật ký AI thực thi thành công với `0` lỗi ngoại lệ trong tổng thời gian `< 3` phút, bảo toàn nguyên vẹn kết quả Phần 1–4, và bảng Nhật ký AI đủ `6` dòng khớp `100%` giữa Notebook và `23810017_NhatKyAI.md`.
2. **Given** toàn bộ số liệu đã được kiểm chứng trong `23810017_DoAn.ipynb`, **When** biên soạn `ON_TAP_VAN_DAP.md`, **Then** tài liệu cung cấp đầy đủ bài trình bày 5 phút bám đúng cấu trúc 6 phần cùng bộ câu hỏi vấn đáp phản biện và bài tập tình huống chỉnh sửa trực tiếp trong 10 phút bảo vệ dựa trên đúng các con số thực tế của đồ án.

---

### Edge Cases

- **Tái lập chính xác cả hai kịch bản trong Phần 5A (lỗi của tác tử AI vs quy trình chuẩn)**: Khi mô phỏng lại cách làm có rò rỉ dữ liệu hoặc ngưỡng mặc định của tác tử AI trong Phần 5 để tự tính kiểm chứng, cần cô lập tên biến riêng rẽ so với `best_model`, `y_prob_test`, `y_pred_test` của Phần 3–4 để tuyệt đối không làm biến đổi kết quả chính thức của đồ án.
- **Định lượng chênh lệch thực chất từ lỗi phương pháp ở Phần 5A**: Cần đảm bảo tác tử AI được mô phỏng phản ánh đúng hành vi phổ biến thực tế của AI phân tích dữ liệu (nhanh ở bước tóm tắt/thống kê mô tả nhưng hay mắc lỗi rò rỉ khi chuẩn hóa/chọn đặc trưng trước lúc chia tập test hoặc dùng ngưỡng mặc định `0,5` bỏ qua chi phí sai lầm), và đoạn tự tính kiểm chứng chứng minh rõ từng con số sai lệch lẫn lý do toán học.
- **Cẩn trọng khi cập nhật tế bào `## 5.` và `## 6.` trong notebook**: Chỉ thay thế phần nội dung giữ chỗ (`*(Trình bày)*` và ô code trống dưới Phần 5–6) và bảng `## Nhật ký AI`, giữ nguyên vẹn toàn bộ cấu trúc, mã nguồn, kết quả và nhận xét của Phần 1, Phần 2, Phần 3 và Phần 4.
- **Bảo đảm thời gian chạy tổng toàn bộ notebook (`< 3 phút`)**: Việc tái tính kiểm chứng các con số của tác tử AI ở Phần 5 phải gọn nhẹ (không lặp lại tìm kiếm lưới nặng nề) để tổng thời gian chạy lại toàn bộ `23810017_DoAn.ipynb` vẫn duy trì thoải mái dưới `3` phút (hiện khoảng `61` giây cho Phần 1–4).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Toàn bộ nội dung, mã nguồn, hình ảnh và kết quả đã kiểm chứng của Phần 1, Phần 2, Phần 3 và Phần 4 trong `23810017_DoAn.ipynb` BẮT BUỘC được giữ nguyên vẹn; chỉ điền nội dung vào Phần 5, Phần 6 và hàng Phần 5–6 của bảng Nhật ký AI.
- **FR-002**: Phần **5 — AI đương đại (Hướng 5A: Tác tử AI làm cùng bài toán)** BẮT BUỘC trình bày rõ bối cảnh giao cùng bộ dữ liệu GSS QWL (`8.025 × 48`) và câu hỏi dự đoán cho một tác tử AI phân tích dữ liệu độc lập, ghi rõ prompt giao việc, tóm tắt cách tác tử AI thực hiện, (gồm Prompt giao việc, tóm tắt đầu ra tác tử AI, log thực nghiệm) và lưu tệp bằng chứng tại `docs/bang_chung_tac_tu_5A.md`.
- **FR-003**: Phần 5 BẮT BUỘC có phần thực thi **tự tính lại độc lập** kiểm chứng ít nhất **4 con số cụ thể** do tác tử AI báo cáo (tỷ lệ mẫu/nhãn hoặc đặc trưng, hiệu năng khi chạy theo quy trình AI có lỗi so với quy trình chuẩn), trình bày bảng đối chiếu *"Con số tác tử AI báo cáo | Con số tự tính lại | Sai lệch | Nhận xét"* cùng phân tích ưu/nhược điểm và các lỗi phương pháp luận đã học (tiền xử lý trước khi tách tập kiểm tra, thiếu mốc chuẩn ngây thơ, ngưỡng mặc định `0,5` không xét chi phí HR, suy diễn nhân quả quá mức).
- **FR-004**: Phần **6 — Kết luận** BẮT BUỘC trả lời ngắn gọn, dễ hiểu cho nhà quản lý HR không chuyên (mức độ hữu ích của mô hình, cách ứng dụng ở cấp chính sách nhóm/phòng ban, lưu ý an toàn không áp dụng lên cá nhân), nêu đầy đủ giới hạn trung thực của dữ liệu khảo sát GSS tại Mỹ 2002–2022 (`trynewjb` là ý định tự khai 12 tháng tới, không suy ra nhân quả) và đề xuất hướng mở rộng thực tiễn.
- **FR-005**: Mục **Nhật ký AI** cuối `23810017_DoAn.ipynb` BẮT BUỘC được điền đầy đủ cả `6` phần (từ Phần 1 đến Phần 6) và đồng bộ nhất quán với `23810017_NhatKyAI.md` (bao gồm chi tiết kiểm chứng độc lập cho Phần 5 và Phần 6).
- **FR-006**: Tài liệu **`ON_TAP_VAN_DAP.md`** BẮT BUỘC được tạo tại thư mục gốc dự án gồm kịch bản trình bày **5 phút** theo đúng logic 6 phần của đồ án, kèm bộ câu hỏi phản biện và tình huống sửa trực tiếp trong **10 phút** vấn đáp, trích dẫn chính xác các số liệu thật của notebook.
- **FR-007**: `23810017_DoAn.ipynb` BẮT BUỘC chạy lại sạch sẽ từ đầu đến cuối (*Restart & Run All*) đạt **`0` lỗi ngoại lệ**, **`0` cảnh báo stderr trong output cell**, thời gian thực thi **`< 3` phút**, và mọi con số trong ô Markdown khớp `100%` với kết quả chạy thực tế.

### Key Entities *(include if feature involves data)*

- **Tệp bằng chứng 5A (`docs/bang_chung_tac_tu_5A.md`)**: Hồ sơ lưu lại prompt giao cho tác tử AI phân tích dữ liệu độc lập, tóm tắt đầu ra/con số tác tử AI báo cáo và nhật ký đối chiếu làm bằng chứng chấm điểm Phần 5A.
- **Bảng đối chiếu kiểm chứng Phần 5 (`BẢNG 5.1` & `BẢNG 5.2`)**: Tổng hợp ít nhất `4` cặp con số kiểm chứng độc lập giữa báo cáo của tác tử AI và kết quả tự tính lại trên dữ liệu thật + tóm tắt các lỗi phương pháp của AI.
- **Tài liệu ôn tập vấn đáp (`ON_TAP_VAN_DAP.md`)**: Kịch bản trình bày `5` phút và ngân hàng câu hỏi/tình huống sửa nhanh trong `10` phút vấn đáp.
- **Nhật ký AI đồng bộ (`23810017_DoAn.ipynb` & `23810017_NhatKyAI.md`)**: Bảng `6` phần đầy đủ công cụ, cấp độ, prompt chính, lỗi AI và bằng chứng kiểm chứng độc lập.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Phần 5 của `23810017_DoAn.ipynb` hoàn chỉnh theo Hướng 5A với tệp bằng chứng được lưu trong dự án và ít nhất `4` con số do tác tử AI báo cáo được tự tính lại kiểm chứng độc lập đạt mức khớp chính xác trong bảng đối chiếu.
- **SC-002**: Phần 6 của `23810017_DoAn.ipynb` trả lời trọn vẹn `3` ý trọng tâm cho nhà quản lý HR không chuyên và tuân thủ `100%` nguyên tắc trung thực dữ liệu quan sát (không suy diễn nhân quả, không phán xét cá nhân).
- **SC-003**: Bảng Nhật ký AI cuối `23810017_DoAn.ipynb` có đủ `6/6` phần đồng bộ thông tin với `23810017_NhatKyAI.md`.
- **SC-004**: Tài liệu `ON_TAP_VAN_DAP.md` hoàn chỉnh với đầy đủ kịch bản trình bày `5` phút và bộ câu hỏi/tình huống thực hành vấn đáp `10` phút gắn với số liệu thực tế của đồ án.
- **SC-005**: Toàn bộ `23810017_DoAn.ipynb` chạy lại tuần tự từ đầu đến cuối đạt `0` lỗi ngoại lệ trong tổng thời gian dưới `3` phút (`< 180` giây).

## Assumptions

- Việc giao bài cho tác tử AI phân tích dữ liệu độc lập theo Hướng 5A được thực hiện trên cùng tập dữ liệu GSS QWL (`8.025 × 48`) và cùng câu hỏi dự đoán phân lớp nhị phân `trynewjb`, đồng thời mọi kết quả kiểm chứng trong Phần 5 được tính lại trực tiếp bằng mã nguồn trên cùng máy chạy notebook để bảo đảm tính tái lập hoàn toàn khi giảng viên chạy *Restart & Run All*.
- Đường dẫn tệp bằng chứng Hướng 5A chuẩn hóa theo kế hoạch kỹ thuật là `docs/bang_chung_tac_tu_5A.md` đặt trong dự án bên cạnh `23810017_DoAn.ipynb`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md`. Việc thực nghiệm tác tử AI độc lập (không tiếp cận mã nguồn hay Hiến pháp của Phần 1–4) tạo ra các con số và lỗi phương pháp thật, đồng thời Phần 5 trong notebook tái lập kiểm chứng hoàn toàn bằng mã Python độc lập khi giảng viên chạy *Restart & Run All*.
- Khung tiêu đề và mô tả gốc của `## 5. AI đương đại (1.5 điểm)`, `## 6. Kết luận (0.5 điểm)` và `## Nhật ký AI` trong `23810017_DoAn.ipynb` được giữ nguyên, chỉ bổ sung nội dung trình bày, bảng biểu, mã nguồn kiểm chứng và hoàn thiện bảng Nhật ký AI `6` phần.
