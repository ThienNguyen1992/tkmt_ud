# Phase 0 Research: Phần 5 (AI đương đại 5A), Phần 6 (Kết luận), Nhật ký AI & Ôn tập Vấn đáp

**Feature**: `005-part5-6-ai-conclusion` | **Date**: 2026-12-25

## 1. Chiến lược thực nghiệm Hướng 5A (Tác tử AI làm cùng bài toán)

- **Decision**: Thực nghiệm trực tiếp với một phiên tác tử AI phân tích dữ liệu độc lập (khởi chạy dưới dạng subagent cô lập, không đọc `23810017_DoAn.ipynb`, `.specify/` hay `23810017_NhatKyAI.md`), chỉ nhận đúng dữ liệu gốc `data/GSS_stata.zip` và câu hỏi bài toán dự đoán ý định nghỉ việc (`trynewjb`). Lưu toàn bộ prompt giao việc, quy trình tác tử tự chọn, mã lệnh tác tử viết, kết quả đầu ra và nhật ký lỗi vào `docs/bang_chung_tac_tu_5A.md`. Đồng thời, trong Mục 5 của `23810017_DoAn.ipynb`, viết mã Python tự tính lại độc lập để kiểm chứng tối thiểu `4` (khuyến nghị `5–6`) con số cụ thể tác tử AI đã báo cáo (từ số lượng mẫu/tỷ lệ nhãn đến thống kê đặc trưng và điểm số mô hình khi chạy cách làm của tác tử AI vs quy trình chuẩn chống rò rỉ), bảo đảm Notebook tái lập `100%` offline khi chấm bài.
- **Rationale**: Tuân thủ tuyệt đối Nguyên tắc V (*Trung thực AI & kiểm chứng độc lập*) và quy định của Hiến pháp: vừa có bằng chứng thực nghiệm thật (không bịa đặt số liệu), vừa cho phép chạy lại *Restart & Run All* mà không cần gọi API ngoài trong lúc thực thi Notebook.
- **Alternatives considered**:
  - *Chỉ ghi lý thuyết so sánh mà không chạy tác tử AI độc lập*: Rủi ro thiếu bằng chứng thực tế theo yêu cầu đề bài 5A.
  - *Gọi API LLM trực tiếp trong cell Notebook*: Vi phạm tính tái lập khi máy chấm bài không có API key và làm chậm thời gian chạy Notebook (`> 3` phút).

## 2. Cô lập trạng thái khi tái lập cách làm của tác tử AI trong Phần 5

- **Decision**: Toàn bộ mã kiểm chứng trong Phần 5 chỉ đọc trên bản sao (`df_raw`, `df_qwl`, `X_train`, `X_test`) với tên biến mang tiền tố `ai5a_*` (`ai5a_df`, `ai5a_model`, `ai5a_pipe`, ...), tuyệt đối không ghi đè bất kỳ biến nào của Phần 1–4 (`best_model`, `best_threshold`, `y_prob_test`, `y_pred_test`, `X_train`, `X_test`). Kết thúc Phần 5 có bước đối chiếu nhanh xác nhận `best_model` và các kết quả test Phần 3–4 vẫn nguyên vẹn.
- **Rationale**: Giữ đúng cam kết chống rò rỉ dữ liệu ở Phần 1–4 và bảo đảm tính nhất quán giữa các phần khi chạy từ đầu đến cuối.

## 3. Thiết kế nội dung Phần 6 (Kết luận) & Tài liệu Vấn đáp (`ON_TAP_VAN_DAP.md`)

- **Decision**:
  - **Phần 6 (Kết luận — 0,5 điểm)**: Cấu trúc đúng `3` tiểu mục tương ứng `3` gạch đầu dòng trong khung `doan_Ki1_2026-2027.ipynb`: (6.1) Trả lời cho nhà quản lý HR không chuyên (ngôn ngữ phổ thông, giải thích `ROC-AUC = 0,8151`, `Recall = 80,18%`, ứng dụng khoanh vùng nhóm/phòng ban có rủi ro biến động cao và quy tắc đạo đức không dùng lên cá nhân); (6.2) Giới hạn trung thực (dữ liệu khảo sát quan sát cắt ngang lặp lại tại Mỹ 2002–2022, không suy ra nhân quả; nhãn `trynewjb` là *ý định tự khai 12 tháng tới*, chưa phải hành vi nghỉ việc thực tế); (6.3) Hướng mở rộng thực tiễn nếu có thêm dữ liệu HR nội bộ theo dõi dọc.
  - **`ON_TAP_VAN_DAP.md`**: Bao gồm kịch bản trình bày **5 phút** (phân bổ đúng giây/ý cho cả 6 phần) + bộ câu hỏi phản biện cho buổi vấn đáp **10 phút** (rò rỉ dữ liệu, xử lý `wrkgovt` 2022, tại sao ngưỡng `0,34`, Permutation Importance vs tương quan, diễn giải 6 ca lỗi, đạo đức HR) + kịch bản thực hành sửa nhanh tham số/ngưỡng trên Notebook trực tiếp trước giảng viên.
- **Rationale**: Đáp ứng đồng thời barem 0,5 điểm Phần 6 và `1,5` điểm Trình bày & Vấn đáp.

## 4. Đồng bộ Nhật ký AI & Kiểm định chạy toàn bộ Notebook

- **Decision**: Điền đầy đủ hàng `5` và hàng `6` trong bảng Markdown `## Nhật ký AI` ở cuối `23810017_DoAn.ipynb` sao cho súc tích, chính xác và khớp 100% nội dung trong `23810017_NhatKyAI.md` (cộng bổ sung mục *Chi tiết kiểm chứng độc lập — Phần 5 & Phần 6* vào `23810017_NhatKyAI.md`). Kiểm định cuối bằng `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb`.
- **Rationale**: Bảo đảm tiêu chí *Restart & Run All* đạt `0` lỗi, `0` cảnh báo stderr trong output cell, tổng thời gian thực thi `< 3` phút (`< 180s`).
