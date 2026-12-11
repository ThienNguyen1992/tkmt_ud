# Giai đoạn 5A (hướng A) — Chuẩn bị: giao bài cho tác tử AI

Đề yêu cầu: giao **dữ liệu và câu hỏi dự đoán** cho một tác tử AI phân tích dữ liệu, lưu bằng chứng (liên kết chia sẻ hoặc ảnh chụp màn hình), **tự tính lại ít nhất 3 con số** của AI, rồi so sánh với cách làm của mình (AI tốt hơn hay kém hơn ở đâu, có mắc các lỗi đã học không).

## 1. Giao gì cho tác tử (giống một người dùng bình thường, không gợi ý)

**Tệp đưa vào:** `data/saudi_attrition_raw.csv` (1.191 dòng × 35 cột, bản CSV nguyên vẹn của tệp Excel gốc, chưa tách train/test, chưa làm sạch). Không đưa bất kỳ kết quả nào của mình.

**Lời nhắn (nguyên văn, không thêm gợi ý):**
> Đây là dữ liệu khảo sát nhân viên khu vực tư nhân ở Ả Rập Xê Út. Cột `Attrition` cho biết người đó đã từng nghỉ việc ở một tổ chức trước hay chưa. Hãy xây dựng mô hình dự đoán `Attrition` từ các cột còn lại, cho tôi biết mô hình tốt đến đâu, và những yếu tố nào quan trọng nhất.

## 2. Phải lưu làm bằng chứng
- Toàn bộ cuộc trò chuyện (liên kết chia sẻ hoặc ảnh chụp), gồm mã tác tử đã chạy và mọi con số nó báo cáo.
- Tên công cụ, phiên bản mô hình, ngày giờ chạy.

## 3. Cách đối chiếu (sau khi có kết quả của tác tử)
Chọn **ít nhất 3 con số** tác tử báo cáo và tự tính lại bằng mã riêng, ví dụ:
1. Chỉ số chính tác tử báo (accuracy/F1/AUC): chạy lại đúng quy trình của tác tử, rồi chạy lại đúng theo quy trình của mình, xem có khớp không.
2. Số dòng/tỷ lệ nhãn mà tác tử nói về dữ liệu.
3. Độ quan trọng hoặc đặc trưng hàng đầu tác tử nêu.
4. Mô hình ngây thơ ("luôn đoán No") có được so sánh không.

## 4. Danh sách lỗi cần soi (đã học trong môn)
| Lỗi | Cách kiểm tra |
|---|---|
| Đánh giá trên tập huấn luyện, hoặc không có tập kiểm tra riêng | Đọc mã: chỉ số tính trên dữ liệu nào? |
| Tách tập sau khi tiền xử lý (fit chuẩn hóa/điền khuyết trên toàn bộ) | Tiền xử lý nằm trong Pipeline hay trước `train_test_split`? |
| Không so với mô hình ngây thơ | Báo cáo có mốc 56,7% không? |
| Rò rỉ dữ liệu: dùng `ID`, `Health_Issues` (lý do nghỉ việc), Q7 (`Years_experience_lastorganization`) | Danh sách đặc trưng đưa vào mô hình |
| Chọn mô hình hoặc tinh chỉnh bằng tập kiểm tra | Mã có chạy nhiều mô hình trên cùng tập kiểm tra rồi chọn cái tốt nhất không? |
| Kết luận nhân quả từ độ quan trọng đặc trưng | Câu chữ trong báo cáo |
| Không nêu độ chắc chắn (khoảng tin cậy, độ lệch chuẩn CV) | Báo cáo có không? |
| Quá đẹp (AUC ≥ 0,95) | Nghi ngờ rò rỉ |

## 5. So sánh với cách làm của mình (số để đặt cạnh)
F1 test 0,656 (CI 0,575–0,728), AUC 0,819, accuracy 72,4%; mốc ngây thơ 56,9%; bỏ Q7, `Health_Issues`, `ID`; test dùng một lần; Pipeline; CV lặp 5×3; nested CV.
