# Deliverable Contract: Phần 5, Phần 6, Nhật ký AI & Ôn tập Vấn đáp

**Feature**: `005-part5-6-ai-conclusion` | **Date**: 2026-12-25

## 1. Hợp đồng Bảo toàn & Cấu trúc Notebook (`23810017_DoAn.ipynb`)

1. Toàn bộ các cell từ Cell `0` đến hết Phần 4 (`cells[:idx_part5_hdr]`) KHÔNG được phép thay đổi nội dung code, nội dung Markdown hay kết quả đã kiểm chứng.
2. Tiêu đề gốc `## 5. AI đương đại (1.5 điểm)`, `## 6. Kết luận (0.5 điểm)` và `## Nhật ký AI` phải giữ đúng tên đề mục theo [doan_Ki1_2026-2027.ipynb](../../doan_Ki1_2026-2027.ipynb).
3. Phần 5 phải nêu rõ Hướng **5A**, dẫn chiếu tệp bằng chứng [docs/bang_chung_tac_tu_5A.md](../../docs/bang_chung_tac_tu_5A.md), có ô code thực thi **tự tính lại độc lập** ít nhất `4` con số và xuất bảng đối chiếu + biểu đồ minh họa + nhận xét Markdown khớp `100%` số liệu.
4. Phần 6 trả lời trọn vẹn cả `3` ý của khung môn học (HR không chuyên, Giới hạn dữ liệu/mô hình, Hướng mở rộng) tuân thủ tuyệt đối Nguyên tắc IV của Hiến pháp.
5. Bảng `## Nhật ký AI` cuối Notebook hoàn thiện đủ `6` dòng (Phần 1 → Phần 6).

## 2. Hợp đồng Tệp Tài liệu Bổ trợ

- [docs/bang_chung_tac_tu_5A.md](../../docs/bang_chung_tac_tu_5A.md): Lưu nguyên vẹn prompt giao việc, mô tả cách làm và kết quả thô do tác tử AI độc lập xuất ra kèm bảng tóm tắt các con số báo cáo để đối chiếu trong Phần 5.
- [23810017_NhatKyAI.md](../../23810017_NhatKyAI.md): Hoàn thiện đủ hàng `5`, `6` và phần *Chi tiết kiểm chứng độc lập — Phần 5 & Phần 6*, đồng bộ với bảng Nhật ký AI trong Notebook.
- [ON_TAP_VAN_DAP.md](../../ON_TAP_VAN_DAP.md): Đủ 3 phần (Bài nói 5 phút, Ngân hàng phản biện 10 phút, Thực hành sửa code trực tiếp theo từng số cell thật của Notebook).

## 3. Hợp đồng Nghiệm thu Thực thi Cuối cùng

- Chạy lại toàn bộ Notebook từ Cell `0` đến Cell cuối (`nbconvert --execute`) phải đạt:
  - Mã thoát `0` (`0` exception across all code cells).
  - `0` cảnh báo `stderr` trong outputs của mọi code cell.
  - Tổng thời gian thực thi `< 180` giây (`< 3` phút).
  - Không còn chữ giữ chỗ `*(Trình bày)*` hay `placeholder`.
