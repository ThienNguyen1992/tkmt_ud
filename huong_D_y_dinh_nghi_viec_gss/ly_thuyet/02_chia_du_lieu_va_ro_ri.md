# 02. Chia dữ liệu và rò rỉ dữ liệu

## 1. Tập train và tập test

Mô hình có thể "thuộc bài" trên dữ liệu đã học. Muốn biết nó đoán người mới tốt đến đâu, phải chấm trên người nó chưa gặp.

* **Tập train:** dùng để khám phá, huấn luyện, so sánh và tinh chỉnh.
* **Tập test:** cất riêng từ đầu, chỉ chấm một lần ở cuối.

Nếu xem test nhiều lần rồi chọn cách cho điểm cao nhất, điểm đó sẽ đẹp hơn thực tế, vì ta đã chọn theo chính tập test.

**Trong bài:** train 6.420 người, test 1.605 người, tỷ lệ 80/20 (mục 1.3).

## 2. Phân tầng

Chia ngẫu nhiên có thể tình cờ dồn nhiều người muốn đi vào một bên. **Phân tầng** là chia riêng trong từng nhóm rồi ghép lại, để hai bên có tỷ lệ giống nhau.

**Ví dụ:** có 100 người, 40 người muốn đi. Chia 80/20 có phân tầng thì test có 20 người, trong đó đúng 8 người muốn đi.

**Trong bài:** phân tầng theo cặp (năm khảo sát, nhãn), tức 6 × 2 = 12 nhóm. Nhờ vậy cả tỷ lệ nhãn lẫn tỷ lệ từng năm gần như giống nhau ở train và test.

## 3. Kiểm tra chéo 5 phần

Để so sánh các mô hình mà không đụng tới test, bài chia tập train thành 5 phần (gọi là 5 fold):

```text
Lần 1: chấm trên phần 1, học từ phần 2, 3, 4, 5
Lần 2: chấm trên phần 2, học từ phần 1, 3, 4, 5
...
Lần 5: chấm trên phần 5, học từ phần 1, 2, 3, 4
```

Lấy trung bình 5 điểm. Mỗi người được chấm đúng một lần, bởi mô hình chưa học người đó. Độ lệch chuẩn của 5 điểm cho biết kết quả dao động nhiều hay ít.

**Ví dụ thật:** 5 điểm AUC của mô hình được chọn là 0,8150; 0,8021; 0,8299; 0,8151; 0,7905. Trung bình là 0,8105, độ lệch chuẩn khoảng 0,015.

**Trong bài:** `StratifiedKFold(5)` ở mục 3.3. Chữ "Stratified" nghĩa là các phần có tỷ lệ nhãn giống nhau. Mọi mô hình dùng chung một cách chia nên so sánh công bằng.

## 4. Học quá kỹ và học chưa đủ

* **Học quá kỹ (overfitting):** mô hình nhớ cả những chi tiết ngẫu nhiên của tập train. Dấu hiệu là điểm trên train cao hơn hẳn điểm trên người mới.
* **Học chưa đủ (underfitting):** mô hình quá đơn giản, điểm thấp ở cả hai nơi.

**Trong bài:** AUC trên chính tập train là 0,817, kiểm tra chéo 0,8105, test 0,794. Ba số khá gần nhau nên không có dấu hiệu học quá kỹ rõ rệt. (Số 0,817 không in trong notebook; chạy đoạn 17 ở mục D3 của `VAN_DAP_D.md` để tính lại.)

## 5. Rò rỉ dữ liệu

Rò rỉ là khi mô hình được dùng thông tin mà **lúc dự đoán thật sẽ không có**. Điểm sẽ rất đẹp nhưng vô dụng khi dùng thật. Có hai kiểu hay gặp:

| Kiểu | Ví dụ | Bài phòng thế nào |
|---|---|---|
| **Cột lộ đáp án** | Cột `trynwjbr` là chính câu nhãn, chỉ đảo số 1 và 3 | Không đưa vào; có dòng `assert` kiểm tra danh sách cột |
| **Quy trình để lộ** | Tính trung vị trên cả train lẫn test rồi mới chia | Tách test trước; mọi bước học từ dữ liệu đều nằm trong pipeline |

**Rò rỉ trông như thế nào?** Mục 4.4 cố ý thêm cột lộ đáp án: AUC nhảy lên 1,000. Mô hình thật chỉ khoảng 0,81, nên không "quá đẹp".

**Làm sạch có gây rò rỉ không?** Đảo thang và đổi mã thiếu thì không, vì chúng dựa vào bảng mã của GSS chứ không tính từ dữ liệu. Tính trung vị thì có thể, vì nó học từ dữ liệu.
