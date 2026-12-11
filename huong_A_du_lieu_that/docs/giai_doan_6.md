# Báo cáo Giai đoạn 6 (hướng A) — Kết luận

Bản này viết cho **người dùng kết quả không chuyên** (ví dụ người làm nhân sự), đặt vào Phần 6 của notebook. Mọi con số lấy từ `docs/giai_doan_3.md` và `docs/giai_doan_4.md`.

---

## 1. Trả lời câu hỏi ban đầu

**Câu hỏi:** từ thông tin cá nhân và đánh giá tự khai báo về điều kiện làm việc ở tổ chức gần nhất, có đoán được một người lao động **đã từng nghỉ việc ở tổ chức trước** hay chưa?

**Trả lời: đoán được ở mức vừa phải, hơn hẳn đoán mò nhưng còn sai khá nhiều.**

| Trên 239 người chưa từng đưa vào quá trình xây dựng mô hình | Kết quả | Hiểu đơn giản |
|---|---|---|
| Đoán đúng | 72,4% (khoảng 66,5% đến 77,8%) | Cứ 100 người thì đoán đúng khoảng 72 |
| Nếu luôn đoán "chưa từng nghỉ" | 56,9% | Mốc để so sánh. Mô hình hơn mốc này 15,5 điểm phần trăm (khoảng 7,9 đến 22,6) |
| Trong số người **thật sự** đã từng nghỉ (103 người) | Bắt được 63 người (61%) | Bỏ sót gần 4 trong 10 người |
| Trong số người mô hình **báo** "đã từng nghỉ" (89 người) | Đúng 63 người (71%) | Khoảng 3 trong 10 lần báo là báo nhầm |

Chỉ số tổng hợp F1 là 0,656, nhưng vì chỉ có 239 người để thử nên con số này mơ hồ trong khoảng 0,58 đến 0,73.

**Mô hình chú ý nhất đến hai thông tin:** người đó có thấy có cơ hội việc làm ở tổ chức khác khi đang làm hay không (`Job_Opportunities`), và tổng số năm đi làm (`Years_Experience`). Các thông tin còn lại đóng góp rất ít. Điều này khớp với phần khám phá dữ liệu: trong dữ liệu huấn luyện, 62% người nói có cơ hội việc làm khác đã từng nghỉ, so với 26% ở người nói không có.

## 2. Có nên dùng không, cần lưu ý gì?

- **Không nên dùng để quyết định về từng người** (tuyển dụng, đánh giá, giữ chân hay sa thải). Mô hình sai khoảng 1 trong 4 người, và nhãn không có nghĩa "sẽ nghỉ việc" (xem mục 3).
- **Có thể dùng như một gợi ý thống kê cho nhóm**: những đặc điểm công việc nào hay đi cùng việc từng nghỉ việc (cơ hội việc làm ở nơi khác, ổn định công việc, thăng tiến, đào tạo). Đây là **mối liên hệ**, chưa phải nguyên nhân.
- Mô hình **hay bỏ sót** người đã từng nghỉ, đặc biệt ở những người nói không có cơ hội việc làm nơi khác (chỉ bắt được 7 trong 32 người, 22%). Nếu coi bỏ sót là tốn kém hơn báo nhầm thì cần chỉnh lại ngưỡng quyết định bằng kiểm tra chéo trên dữ liệu huấn luyện (chưa làm).

## 3. Giới hạn

**Về dữ liệu**
- **Nhãn là hồi tưởng.** Câu hỏi là "bạn đã từng rời một tổ chức trước công việc hiện tại chưa?"; các câu còn lại mô tả tổ chức gần nhất mà người đó **đã rời**. Mô hình vì thế không dự báo "ai sẽ nghỉ trong tương lai". Các đánh giá về hài lòng, cơ hội việc làm được trả lời sau sự kiện nên có thể bị chính việc đã nghỉ ảnh hưởng (chưa kiểm chứng).
- **Quan sát, không phải thí nghiệm.** Không ai được phân ngẫu nhiên vào điều kiện làm việc, nên không thể nói "tăng cơ hội việc làm/thăng tiến thì người ta ở lại hay đi". Mọi kết luận là về liên hệ.
- **Đại diện cho ai.** Khảo sát trực tuyến gửi tới 1.200 nhân viên các công ty tư nhân ở Ả Rập Xê Út, còn 1.191 phiếu; cách chọn người nhận và tỷ lệ trả lời không được nêu rõ. Thời điểm thu thập không ghi rõ (trước 03/2025). Không nên suy rộng sang nước khác hay khu vực nhà nước.
- **Cỡ mẫu nhỏ.** 952 người để huấn luyện và 239 người để thử, nên con số cuối cùng dao động nhiều.

**Về mô hình**
- Độ chính xác trên bộ thử thấp hơn kiểm tra chéo trên dữ liệu huấn luyện (F1 0,656 so với 0,737). Các kiểm tra bổ sung (hai tập cùng phân phối; chia lại 40 lần cho F1 trung bình 0,72) cho thấy khả năng lần chia này hơi kém may, nhưng đây là kết luận có giới hạn.
- Cột `Years_Experience` có thể còn dính với định nghĩa của nhãn; bỏ nó thì F1 giảm từ 0,737 xuống 0,708 (kiểm tra chéo). Cột Q7 (số năm ở tổ chức gần nhất) đã bị loại vì làm lộ nhãn.
- Chỉ dùng ngưỡng mặc định 0,5 và siêu tham số mặc định; tinh chỉnh không cải thiện được.
- Độ quan trọng hoán vị bị đánh giá thấp với các câu hỏi tương quan nhau, nên chỉ nên tin vào việc hai đặc trưng đầu nổi bật.

## 4. Nếu có thêm thời gian hoặc dữ liệu

1. **Dữ liệu theo dõi theo thời gian:** đo điều kiện làm việc của nhân viên **trước** khi họ nghỉ rồi theo dõi sau 6 hoặc 12 tháng. Đây mới là dữ liệu cho bài toán "ai sẽ nghỉ"; dữ liệu hiện tại thì không.
2. **Chọn ngưỡng quyết định** theo chi phí bỏ sót và báo nhầm do người dùng nêu, bằng kiểm tra chéo trên dữ liệu huấn luyện.
3. **Thêm dữ liệu** để khoảng tin cậy hẹp lại, và thử trên khảo sát ở nước hoặc ngành khác để biết mô hình có tổng quát hóa không.
4. **Kiểm chứng giả thuyết về `Years_Experience`** (người mới đi làm ít có dịp đổi việc) bằng dữ liệu có ghi số lần đổi việc hoặc thời điểm nghỉ.
5. **Thử mô hình giải thích được** (hồi quy logistic có điều chuẩn, cây quyết định nông) để người dùng đọc trực tiếp các hệ số, dù F1 thấp hơn một chút (0,707 so với 0,737 kiểm tra chéo).
