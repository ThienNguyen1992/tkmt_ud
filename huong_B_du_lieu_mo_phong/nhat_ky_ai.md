# Nhật ký sử dụng AI — Đồ án cuối kì (TKMT&UD)

Ghi chép quá trình sử dụng AI theo từng phần của đồ án để đảm bảo minh bạch, tự kiểm chứng mọi con số và giải thích được toàn bộ mã nguồn.

| Phần | Công cụ AI | Cấp độ đã dùng | Prompt chính (tóm tắt) | AI làm đúng / sai gì? | Bạn đã kiểm chứng thế nào? |
|---|---|---|---|---|---|
| 1 | Antigravity (Gemini) | Cấp độ 4–5 (hỗ trợ lập kế hoạch, viết script kiểm kê dữ liệu & kiểm tra thông tin nguồn) | Rà soát `de_tai.txt` đối chiếu yêu cầu đồ án, lập `PLAN.md`, viết `src/common.py` và `src/s1_data_audit.py` kiểm kê 24 cột từ `archive/train.csv` và `archive/test.csv`, tra cứu giấy phép Apache 2.0 trên Kaggle. | Đúng: phát hiện bộ dữ liệu là synthetic (cảnh báo xác nhận với thầy), phát hiện sớm `Employee ID` là khóa định danh cần loại và phát hiện bất thường logic ở `Years at Company` / `Company Tenure`. Lưu ý: đơn vị `Monthly Income` và `Distance from Home` không ghi tường minh trong CSV nên cần ghi chú rõ trong bảng mô tả. | Chạy trực tiếp `python -m src.s1_data_audit`, tự kiểm tra lại số dòng (`59.598` train, `14.900` test), số cột (`24`), kiểm tra không trùng `Employee ID`, không thiếu ô và đối chiếu thủ công mô tả trên trang Kaggle. |
| 1 (sửa theo góp ý) | Claude Code (Claude Opus 5.5) | Cấp độ 4–5 (viết lại đề tài, Phần 1, viết script kiểm tra) | Theo góp ý của thầy ("dữ liệu mô phỏng nên kết luận về yếu tố ảnh hưởng không phản ánh thực tế"), đổi vai trò đồ án: bỏ HR làm người dùng kết quả, thêm cảnh báo và bằng chứng dữ liệu mô phỏng. | Đúng: bác bỏ được giả thuyết `Company Tenure` tính theo tháng bằng số liệu; tìm thêm dấu hiệu lương không tăng theo `Job Level`. Cần tự kiểm tra: các "kỳ vọng ở dữ liệu thật" là hiểu biết chung, không phải số liệu đo được. | Chạy `python -m src.s2a_synthetic_signals`, đối chiếu từng con số với bảng `outputs/tables/p2a_synthetic_signals.csv`. |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
