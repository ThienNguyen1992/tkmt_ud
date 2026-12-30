# Phase 1 Data Model: Phần 5A, Phần 6, Nhật ký AI & Ôn tập Vấn đáp

**Feature**: `005-part5-6-ai-conclusion` | **Date**: 2026-12-25

## 1. Hồ sơ Thực nghiệm Tác tử AI 5A (`docs/bang_chung_tac_tu_5A.md`)

- **Metadata phiên giao việc**:
  - Tên tác tử AI / Vai trò: Tác tử AI phân tích dữ liệu độc lập (cô lập không tiếp cận `.specify/`, Hiến pháp hay Phần 1–4 của đồ án).
  - Nguồn dữ liệu đầu vào: `data/GSS_stata.zip` (`GSS_stata/gss7224_r3a.dta`).
  - Prompt giao việc chuẩn: Yêu cầu đọc dữ liệu GSS QWL 6 đợt (2002, 2006, 2010, 2014, 2018, 2022), lọc người đi làm thuê (`wrkslf == 2`) có trả lời `trynewjb ∈ {1, 2, 3}`, tạo nhãn nhị phân, xây dựng mô hình dự đoán ý định nghỉ việc và báo cáo số liệu tổng quan + hiệu năng mô hình + nhận xét HR.
  - Đầu ra gốc & danh sách con số báo cáo: Lưu nguyên văn đầu ra và mã lệnh tác tử viết để đối chiếu công khai.

## 2. Cấu trúc Bảng Kiểm chứng Độc lập Phần 5A (`BẢNG 5.1` & `BẢNG 5.2`)

- **`BẢNG 5.1: Đối chiếu kiểm chứng các con số của tác tử AI (>= 4 con số độc lập)`**:
  - Cột: `STT | Hạng mục kiểm chứng | Con số tác tử AI báo cáo | Con số tự tính lại độc lập | Sai lệch | Nhận xét & Nguyên nhân`
  - Phủ các nhóm chỉ số:
    1. Quy mô mẫu hoặc tỷ lệ phân bố dữ liệu (ví dụ: tổng số dòng lọc, số năm 2022 xử lý `wrkgovt`, hoặc tỷ lệ nhãn dương `%`).
    2. Thống kê mô tả đặc trưng trọng yếu (ví dụ: tỷ lệ ý định nghỉ việc ở nhóm không hài lòng `satjob1` hoặc trung vị `age`/`yearsjob`).
    3. Hiệu năng mô hình theo quy trình của tác tử AI (chạy tái lập có kiểm soát lỗi phương pháp để xác thực tác tử tính đúng/sai con số báo cáo).
    4. Hiệu năng khi sửa lại theo đúng quy trình chuẩn chống rò rỉ & tối ưu ngưỡng HR (`HistGradientBoosting` Pipeline + `t = 0,34`).
- **`BẢNG 5.2: Đối chiếu phương pháp luận (Tác tử AI 5A vs Quy trình chuẩn Đồ án)`**:
  - So sánh có hệ thống theo từng khâu: (1) Xử lý biến đặc thù năm 2022 (`wrkgovt1`/`wrkgovt2`), (2) Tách train/test vs tiền xử lý chống rò rỉ, (3) Đối chiếu mô hình ngây thơ `DummyClassifier`, (4) Tối ưu ngưỡng quyết định theo chi phí sai lầm HR, (5) Đánh giá độ bất định (CV Std + Bootstrap 95%) và diễn giải nhân quả/đạo đức.
- **Biểu đồ 5.1 (Minh họa Phần 5A)**: Biểu đồ cột nhóm hoặc đối chiếu trực quan chỉ số giữa quy trình tác tử AI (ngưỡng mặc định / sai sót xử lý) và quy trình chuẩn của đồ án (kèm nhãn số liệu trực tiếp và nhận xét Markdown).

## 3. Cấu trúc Phần 6 — Kết luận (`## 6. Kết luận (0.5 điểm)`)

- **Mục 6.1**: Câu trả lời cho người dùng kết quả không chuyên (Bộ phận Nhân sự — HR): mô hình hữu ích tới đâu (`ROC-AUC = 0,8151`, phát hiện `80,18%` nhóm có ý định đổi việc), triển khai thực tế ra sao ở cấp chính sách nhóm/phòng ban, và lưu ý an toàn tuyệt đối không chấm điểm cá nhân.
- **Mục 6.2**: Giới hạn trung thực của dữ liệu và mô hình (khảo sát cắt ngang lặp lại 2002–2022 tại Mỹ, không suy ra quan hệ nhân quả; nhãn `trynewjb` phản ánh *ý định tự khai 12 tháng tới*, chưa phải hành vi nghỉ việc thực tế; sự khác biệt văn hóa – thị trường lao động ngoài nước Mỹ).
- **Mục 6.3**: Hướng mở rộng nếu có thêm dữ liệu nội bộ (dữ liệu dọc theo thời gian theo dõi hành vi nghỉ việc thực tế, biến tương tác quản trị cấp phòng ban, tái hiệu chỉnh trên dữ liệu doanh nghiệp Việt Nam).

## 4. Nhật ký AI Đồng bộ & Tài liệu Ôn tập Vấn đáp

- **Bảng `## Nhật ký AI` (`23810017_DoAn.ipynb` & `23810017_NhatKyAI.md`)**: Đủ `6` hàng (Phần 1 → Phần 6), đầy đủ 6 cột (`Phần | Công cụ AI | Cấp độ đã dùng | Prompt chính | AI làm đúng / sai gì? | Bạn đã kiểm chứng thế nào?`), cộng phần chi tiết kiểm chứng độc lập Phần 5–6 trong `23810017_NhatKyAI.md`.
- **`ON_TAP_VAN_DAP.md`**:
  - Phần A: Kịch bản trình bày **5 phút** (5 chặng 60s/chặng bám số liệu thật Phần 1–6).
  - Phần B: Bộ câu hỏi phản biện vấn đáp **10 phút** (phân nhóm: Thiết kế chống rò rỉ, Dữ liệu & EDA, Mô hình & Ngưỡng `0,34`, Bootstrap & Permutation Importance, Thực nghiệm AI 5A, Đạo đức HR).
  - Phần C: Các tình huống yêu cầu sửa code trực tiếp khi vấn đáp (ví dụ: đổi ngưỡng `0,34 → 0,40`, thay đổi tỷ lệ `test_size`, thêm mô hình `DecisionTree`, hoặc chạy lại 1 biểu đồ) kèm vị trí cell chính xác trong `23810017_DoAn.ipynb`.
