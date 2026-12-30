# 04. Các mô hình

Bài toán là **phân lớp nhị phân**: nhãn chỉ có 1 (có ý định) và 0 (không). Mỗi mô hình đưa ra một **xác suất**, sau đó so với ngưỡng để báo động hay không (tệp 05).

## 1. Hai mốc so sánh

* **Mô hình ngây thơ:** luôn đoán lớp đông nhất, ở đây là "không có ý định". Nó đúng 58,8% nhưng không tìm ra ai muốn đi. Mô hình nào không hơn nó thì vô ích.
* **Mô hình một câu hỏi:** hồi quy logistic chỉ dùng mức hài lòng chung. Đây là mốc khó hơn. Nếu mô hình đầy đủ không vượt được nó thì 47 cột còn lại là thừa.

## 2. Hồi quy logistic (mô hình được chọn)

**Ý tưởng:** cộng ảnh hưởng của từng cột thành một điểm số, rồi đổi điểm số đó thành xác suất.

```text
z = b0 + b1·x1 + b2·x2 + ... + b60·x60
p = 1 / (1 + e^(−z))
```

| z | −2 | 0 | 1 |
|---|---|---|---|
| p | 0,12 | 0,50 | 0,73 |

Điểm càng lớn thì xác suất càng gần 1, càng nhỏ thì càng gần 0. Tên có chữ "hồi quy" nhưng ở đây nó dùng để phân lớp.

**Hệ số nói gì?** Hệ số dương thì cột đó càng cao, xác suất muốn đi càng cao. Hệ số âm thì ngược lại. Cách đọc bằng tỷ số odds nằm ở tệp 07.

**Mô hình học thế nào?** Nó tìm các hệ số sao cho xác suất đưa ra khớp với nhãn thật nhất, đồng thời không để hệ số quá lớn:

```text
làm nhỏ nhất:  C × (tổng sai số) + ½ × (tổng bình phương các hệ số)
```

* Phần sau là **phạt L2** (còn gọi là regularization). Nó kéo các hệ số về gần 0, giúp mô hình bớt học theo nhiễu.
* **`C` nhỏ** thì phần sai số nhẹ đi, tức là phạt mạnh hơn, mô hình đơn giản hơn. Bài chọn `C = 0,0071`, nhỏ hơn nhiều so với mặc định là 1.

**Mạnh:** đơn giản, giải thích được, chạy nhanh. **Yếu:** chỉ cộng dồn ảnh hưởng, không tự nhận ra kiểu "chỉ khi vừa trẻ vừa lương thấp thì mới muốn đi".

> Bản scikit-learn đang cài (1.10) báo `C` sẽ được thay bằng `alpha = 1/C`. Đó là lý do ô code đầu tiên có dòng tắt cảnh báo `'C' was deprecated`. Ý nghĩa không đổi: `alpha` lớn là phạt mạnh.

## 3. Cây quyết định (nền của hai mô hình sau)

Cây là một chuỗi câu hỏi có/không. Ví dụ tự vẽ để minh họa, không phải cây thật trong bài:

```text
Mức hài lòng ≤ 2?
├─ có    → xác suất muốn đi cao
└─ không → Thâm niên ≤ 5 năm?
           ├─ có    → trung bình
           └─ không → thấp
```

Mỗi ô ở cuối gọi là một **lá**. Cây càng nhiều lá thì càng chi tiết, và càng dễ học quá kỹ. Bài không dùng một cây đơn lẻ, mà dùng hai cách kết hợp nhiều cây.

## 4. Rừng ngẫu nhiên

Dựng nhiều cây **độc lập**, rồi lấy trung bình xác suất của chúng. Để các cây khác nhau:

* mỗi cây học từ một mẫu rút có lặp lại từ tập train;
* mỗi lần tách, cây chỉ được chọn trong một nhóm cột ngẫu nhiên.

Mỗi cây sai một kiểu, lấy trung bình thì các lỗi bù trừ nhau bớt.

**Trong bài:** 300 cây, mỗi lá có ít nhất 5 người. Mô hình này không được tinh chỉnh trong bài; thử riêng 10 cấu hình thì cấu hình này vẫn cho AUC cao nhất.

## 5. Boosting

Dựng các cây **nối tiếp**, cây sau tập trung sửa phần sai còn lại của các cây trước. Kết quả là tổng của tất cả các cây.

* **Tốc độ học (`learning_rate`)**: mỗi cây chỉ được sửa một phần nhỏ. Tốc độ nhỏ thì cần nhiều cây hơn nhưng ít học quá kỹ hơn.
* `HistGradientBoosting` gom các giá trị của mỗi cột thành tối đa 255 khoảng trước khi tìm chỗ tách, nên chạy nhanh.

**Trong bài:** bản tinh chỉnh dùng 275 cây, mỗi cây tối đa 13 lá, tốc độ học 0,0181.

| | Rừng ngẫu nhiên | Boosting |
|---|---|---|
| Các cây | Độc lập | Nối tiếp, cây sau sửa cây trước |
| Kết hợp | Lấy trung bình | Cộng dồn |
| Từng cây thường | Lớn | Nhỏ |

## 6. Kết quả của các mô hình

Khi dùng cả 48 cột, AUC kiểm tra chéo của logistic là 0,809, rừng ngẫu nhiên 0,808, boosting 0,805 (đều chưa tinh chỉnh). Gần như ngang nhau.

**Vì sao mô hình phức tạp không thắng?** Quan hệ trong dữ liệu phần lớn đi một chiều, càng hài lòng càng ít muốn đi, nên cộng dồn là đủ. Câu trả lời khảo sát cũng nhiều nhiễu, mà mô hình phức tạp dễ học theo nhiễu. Đây là cách giải thích hợp lý, không phải điều bài đã chứng minh.
