# 03. Tiền xử lý và pipeline

Các mô hình trong bài cần bảng toàn số và không có ô trống. Tiền xử lý là đưa dữ liệu về dạng đó.

## 1. Điền ô thiếu

| Loại cột | Điền bằng | Vì sao |
|---|---|---|
| Số, thứ bậc, nhị phân | **Trung vị** | Ít bị vài giá trị rất lớn kéo lệch |
| Định danh | **Giá trị hay gặp nhất** | Không thể lấy trung vị của "ca ngày" và "ca đêm" |

**Ví dụ:** một cột có 2, 3, trống, 4. Trung vị của các ô có giá trị là 3, nên ô trống thành 3.

**Giới hạn:** điền như vậy coi người không trả lời giống người ở giữa. Điều này có thể sai, ví dụ người thu nhập cao thường ngại nói thu nhập.

## 2. Chuẩn hóa

Đưa mọi cột về cùng thang: trung bình bằng 0, độ lệch chuẩn bằng 1.

```text
giá trị mới = (giá trị − trung bình) / độ lệch chuẩn
```

**Ví dụ:** cột có 1, 2, 3, 4. Trung bình 2,5, độ lệch chuẩn khoảng 1,12. Giá trị 4 thành (4 − 2,5) / 1,12 ≈ 1,34.

**Vì sao cần?** Thu nhập tới hàng chục nghìn, còn mức hài lòng chỉ từ 1 đến 4. Hồi quy logistic trong bài phạt hệ số lớn (tệp 04), nên các cột phải cùng thang thì mức phạt mới công bằng. Nhờ chuẩn hóa, các hệ số cũng so được với nhau: mỗi hệ số ứng với "tăng 1 độ lệch chuẩn".

Mô hình dạng cây gần như không cần bước này, vì cây chỉ hỏi "lớn hơn hay nhỏ hơn một mốc". Bài dùng chung một quy trình cho gọn.

## 3. Mã hóa one-hot

Biến một cột định danh thành nhiều cột 0/1, mỗi mức một cột.

| Tình trạng làm việc | toàn thời gian | bán thời gian | tạm vắng |
|---|:---:|:---:|:---:|
| 1 (toàn thời gian) | 1 | 0 | 0 |
| 2 (bán thời gian) | 0 | 1 | 0 |

**Vì sao cần?** Để nguyên 1, 2, 3 thì mô hình sẽ hiểu nhầm là có thứ tự và cách đều nhau.

**Trong bài:** 4 cột định danh thành 3 + 2 + 5 + 6 = 16 cột. Cộng 44 cột còn lại là **60 cột** đưa vào mô hình.

**Cột thứ bậc thì sao?** Bài dùng thẳng 1, 2, 3, 4. Cách này giữ được thứ tự và ít cột hơn, nhưng giả định các mức cách đều nhau.

## 4. Pipeline

Pipeline gói các bước tiền xử lý và mô hình thành **một khối**:

```text
cột số, thứ bậc, nhị phân → điền trung vị → chuẩn hóa ┐
                                                      ├→ mô hình → xác suất
cột định danh → điền giá trị hay gặp nhất → one-hot   ┘
```

* Khi **huấn luyện**, cả khối học từ phần train: trung vị, trung bình, độ lệch chuẩn, danh sách các mức, rồi tới hệ số của mô hình.
* Khi **dự đoán**, cả khối dùng lại những gì đã học, không tính lại trên dữ liệu mới.

**Vì sao quan trọng?** Trong kiểm tra chéo, mỗi lần chấm, trung vị chỉ được tính từ 4 phần huấn luyện. Phần để chấm không góp gì vào, nên không bị rò rỉ.

**Trong bài:** mục 3.2 giải thích, code là hàm `make_pipeline` ở đầu mục 3.3. `ColumnTransformer` là bộ phận chia cột về đúng nhánh xử lý.
