# Nhật ký sử dụng AI — Đồ án cuối kì (TKMT&UD) — hướng A (dữ liệu thật)

Ghi chép quá trình sử dụng AI theo từng phần của đồ án để đảm bảo minh bạch, tự kiểm chứng mọi con số và giải thích được toàn bộ mã nguồn.

| Phần | Công cụ AI | Cấp độ đã dùng | Prompt chính (tóm tắt) | AI làm đúng / sai gì? | Bạn đã kiểm chứng thế nào? |
|---|---|---|---|---|---|
| 1 (bộ dữ liệu cũ) | Antigravity (Gemini) | Cấp độ 4–5 | Lập kế hoạch, kiểm kê bộ Kaggle mô phỏng (xem thư mục hướng B). | Thầy góp ý dữ liệu mô phỏng không phản ánh thực tế, nên hướng A đổi dữ liệu. | — |
| 1 (đổi dữ liệu) | Claude Code (Claude Opus 5.5) | Cấp độ 4–5 (tìm dữ liệu thay thế, đọc bảng câu hỏi, viết script kiểm kê và tách tập) | Tìm bộ dữ liệu nghỉ việc thật thay bộ mô phỏng; đọc bảng câu hỏi khảo sát; viết `src/common.py`, `src/s0_convert_raw.py`, `src/s1_data_audit.py`; viết Phần 1. | Đúng: phát hiện nhãn là câu hỏi hồi tưởng "đã từng rời tổ chức trước chưa" (không phải "sẽ nghỉ"), phát hiện `Health_Issues` là lý do nghỉ việc nên rò rỉ, phát hiện ID tương quan với nhãn. Lưu ý: ban đầu AI tưởng dữ liệu có dạng CSV và nhãn là "nghỉ việc thật" theo mô tả thứ cấp, chỉ khi đọc bảng câu hỏi gốc mới thấy khác. | Kiểm tra SHA-256 tệp tải về khớp Mendeley; chạy `python -m src.s0_convert_raw` và `python -m src.s1_data_audit`; tự đọc lại `Online Survey Questions.docx` để đối chiếu ý nghĩa từng cột; đối chiếu 1.191 dòng, 43,2% Yes với mô tả trên Mendeley. |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
