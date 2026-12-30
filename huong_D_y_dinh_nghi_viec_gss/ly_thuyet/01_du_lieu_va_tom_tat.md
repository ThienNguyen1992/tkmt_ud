# 01. Dữ liệu và tóm tắt dữ liệu

## 1. Loại biến

Loại biến quyết định được phép tính gì trên cột đó.

| Loại | Là gì | Ví dụ trong bài | Số cột |
|---|---|---|---|
| **Định lượng** | Con số là số đo thật, cộng trừ có nghĩa | tuổi, thu nhập, giờ làm, thâm niên | 6 |
| **Thứ bậc** (định tính) | Các mức có thứ tự, nhưng khoảng cách giữa các mức không chắc bằng nhau | mức hài lòng từ 1 đến 4 | 35 |
| **Nhị phân** (định tính) | Chỉ có hai giá trị | có công việc thứ hai hay không | 3 |
| **Định danh** (định tính) | Các mức không có thứ tự | ca ngày, ca chiều, ca đêm | 4 |

**Điểm dễ sai:** máy tính lưu cả 48 cột ở dạng số, nhưng ở 42 cột định tính, con số chỉ là mã của câu trả lời. "Ca đêm = 3" không có nghĩa là gấp 3 lần "ca ngày = 1".

**Trong bài:** bảng ở mục 1.2. Loại biến cũng quyết định cách tiền xử lý ở tệp 03.

## 2. Ô thiếu

Ô thiếu là ô không có câu trả lời, vì người đó từ chối, không biết hoặc không được hỏi. Pandas ghi là `NaN`.

Có hai cách xử lý thường gặp:

* **Xóa dòng có ô thiếu:** đơn giản, nhưng mất dữ liệu. Nếu người thiếu khác với người trả lời đủ thì phần còn lại không còn đại diện.
* **Điền giá trị thay thế:** giữ được mọi người. Bài dùng cách này (xem tệp 03).

**Trong bài:** chỉ 1,08% số ô bị thiếu, nhưng chúng rải ở 31% số người. Xóa dòng sẽ mất gần một phần ba dữ liệu.

## 3. Đảo thang

Nhiều câu của GSS ghi 1 cho mức cao nhất, ví dụ 1 là "rất hài lòng". Đảo thang là lấy `K - x`, với K bằng mức lớn nhất cộng 1.

**Ví dụ:** thang 1 đến 4 thì K = 5. Mã gốc 1 (rất hài lòng) thành 5 − 1 = 4. Mã gốc 4 (rất không hài lòng) thành 5 − 4 = 1.

Phép này không làm mất thông tin, chỉ đổi chiều để số lớn luôn là nhiều hơn hoặc tốt hơn.

**Trong bài:** hàm `clean()` ở mục 2.1.

## 4. Trung bình, trung vị và phân phối lệch

* **Trung bình** là tổng chia cho số lượng. Nó bị kéo mạnh bởi vài giá trị rất lớn.
* **Trung vị** là giá trị đứng giữa khi xếp theo thứ tự. Nó ít bị ảnh hưởng.
* **Độ lệch chuẩn** cho biết các giá trị thường cách trung bình bao xa.

**Ví dụ:** năm người có thu nhập 10, 12, 15, 18, 95. Trung bình là 30, trung vị là 15. Bốn trong năm người thu nhập dưới trung bình.

Khi trung bình lớn hơn trung vị nhiều, phân phối thường **lệch phải**: đa số ở mức thấp, một số ít rất cao.

**Trong bài:** thu nhập có trung vị khoảng 18.476 USD, trung bình 25.153 USD, nên lệch phải (mục 2.2). Đây cũng là lý do điền ô thiếu bằng trung vị.

## 5. Tương quan hạng Spearman

Cho biết hai cột có cùng tăng, cùng giảm không. Thay vì dùng giá trị, nó dùng **thứ hạng**, nên không cần quan hệ là đường thẳng và ít bị giá trị quá lớn làm lệch. Kết quả từ −1 (ngược chiều hoàn toàn) đến 1 (cùng chiều hoàn toàn); gần 0 là không thấy xu hướng cùng tăng hay cùng giảm.

**Ví dụ:** bốn người có tuổi 22, 30, 41, 58 và thâm niên 1, 3, 2, 20.

```text
Hạng tuổi:       1, 2, 3, 4
Hạng thâm niên:  1, 3, 2, 4
Hiệu hạng d:     0, -1, 1, 0     → tổng d² = 2
Spearman = 1 − 6 × 2 / (4 × (4² − 1)) = 1 − 12/60 = 0,8
```

**Trong bài:** tuổi và thâm niên 0,45; tuổi và thu nhập 0,22 (mục 2.3).

## 6. Mẫu xác suất và trọng số khảo sát

**Mẫu xác suất** là mẫu được chọn ngẫu nhiên có thiết kế, không phải ai muốn thì trả lời. Nhờ vậy mẫu đại diện tốt hơn khảo sát tự nguyện.

**Trọng số** cho biết mỗi người trong mẫu đại diện cho bao nhiêu người ngoài đời. Nhóm bị chọn thiếu sẽ có trọng số lớn hơn.

**Ví dụ:** ba người trả lời Có, Không, Không, với trọng số 2, 1, 1. Không trọng số: 1/3 = 33%. Có trọng số: 2/(2+1+1) = 50%.

**Trong bài:** tỷ lệ có ý định là 42,0% khi có trọng số, 41,2% khi không (mục 2.2). Chênh ít nên các phần sau không dùng trọng số.

## 7. Chọn biểu đồ theo câu hỏi

| Câu hỏi | Biểu đồ trong bài | Vì sao |
|---|---|---|
| Tỷ lệ ba câu trả lời có đổi qua các năm không? | Thanh ngang xếp chồng (biểu đồ 1) | Ba phần cộng lại thành 100% |
| Tỷ lệ muốn đi khác nhau thế nào giữa các nhóm? | Cột (biểu đồ 2) | Dễ so độ cao giữa các nhóm |
| Câu nào tách hai nhóm rõ nhất? | Hai chấm nối bằng một đoạn (biểu đồ 3) | Độ dài đoạn nối chính là mức chênh |
| Xu hướng theo tuổi có còn khi tách theo mức hài lòng? | Hai đường (biểu đồ 4) | Trục ngang có thứ tự, dễ thấy xu hướng |

Tách theo mức hài lòng ở biểu đồ 4 là để xem tuổi còn liên quan với nhãn **bên trong** từng nhóm hay không.
