# 06. Tinh chỉnh và chọn mô hình

## 1. Tham số và siêu tham số

* **Tham số** là thứ mô hình **tự học** từ dữ liệu, ví dụ các hệ số của hồi quy logistic.
* **Siêu tham số** là thứ ta **phải đặt trước** khi huấn luyện, ví dụ mức phạt `C`, số cây, số lá tối đa.

Đặt siêu tham số không tốt thì mô hình học quá kỹ hoặc học chưa đủ.

## 2. Tìm kiếm ngẫu nhiên

`RandomizedSearchCV` làm ba việc:

1. Rút ngẫu nhiên một số tổ hợp siêu tham số.
2. Chấm mỗi tổ hợp bằng kiểm tra chéo 5 phần.
3. Giữ tổ hợp có AUC trung bình cao nhất, rồi học lại trên cả tập train.

**Trong bài:** 15 tổ hợp cho logistic, tức 15 × 5 = 75 lần huấn luyện; 25 tổ hợp cho boosting, tức 125 lần. Boosting có 5 siêu tham số. Nếu thử hết mọi tổ hợp, mỗi cái chỉ 4 mức, đã là 4⁵ = 1.024 tổ hợp, nên rút ngẫu nhiên tiết kiệm hơn nhiều.

**Vì sao điểm sau tinh chỉnh hơi lạc quan?** Ta đã chọn tổ hợp cao nhất trên chính các phần dùng để chấm, nên một phần điểm cao là nhờ may. Vì vậy con số báo cáo phải lấy từ tập test.

## 3. Rút theo cấp số nhân

`C` được thử từ 0,001 đến 10. Nếu rút đều theo cách thường, khoảng 90% số lần sẽ rơi vào đoạn từ 1 đến 10, gần như không thử giá trị nhỏ.

`loguniform(0,001; 10)` chia đều theo **bậc**: 0,001–0,01; 0,01–0,1; 0,1–1; 1–10 có cơ hội như nhau, mỗi đoạn 25%. Cách này hợp với những con số mà gấp 10 lần mới tạo ra khác biệt đáng kể.

## 4. Quy tắc một sai số chuẩn

**Vấn đề:** boosting được 0,8109, logistic được 0,8105. Chênh khoảng 0,0003 (tính từ số chưa làm tròn) có thật không, hay chỉ do cách chia 5 phần?

**Sai số chuẩn** cho biết điểm trung bình có thể dao động cỡ nào:

```text
sai số chuẩn = độ lệch chuẩn của 5 điểm / √5
```

Với boosting tinh chỉnh, sai số chuẩn là 0,0062.

**Quy tắc:** mô hình đơn giản hơn mà kém mô hình tốt nhất không quá một sai số chuẩn thì chọn mô hình đơn giản.

```text
Mốc phải đạt: 0,8109 − 0,0062 = 0,8047
Logistic:     0,8105 ≥ 0,8047  → chọn logistic
```

**Vì sao phải đặt quy tắc trước khi chấm test?** Để không thể chọn mô hình theo kết quả test rồi mới nghĩ ra lý do.

**Lưu ý:** sai số chuẩn này chỉ là ước lượng gần đúng, vì 5 lần huấn luyện dùng chung nhiều dữ liệu nên không độc lập với nhau. Ở đây chênh lệch nhỏ hơn sai số chuẩn khoảng 15 lần nên kết luận không đổi.

**Trong bài:** mục 3.3 (tinh chỉnh) và mục 3.5 (quy tắc chọn).
