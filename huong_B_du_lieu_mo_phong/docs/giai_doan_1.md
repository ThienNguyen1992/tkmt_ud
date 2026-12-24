# Báo cáo Giai đoạn 1 — Bài toán và dữ liệu

**Mục tiêu giai đoạn:** Thiết lập khung mã nguồn dùng chung, kiểm kê toàn diện bộ dữ liệu nguồn, lập bảng mô tả đủ 24 cột theo chuẩn của thầy và phân tích rò rỉ dữ liệu trước khi bước vào làm sạch/khám phá (Giai đoạn 2).

---

## 1. Các tệp đã tạo và vai trò

| Tệp | Vai trò |
|---|---|
| [`src/__init__.py`](../src/__init__.py) | Đánh dấu package `src` cho các module của đồ án. |
| [`src/common.py`](../src/common.py) | Lưu đường dẫn dữ liệu (`archive/train.csv`, `archive/test.csv`), hằng số cột ID/nhãn, phân nhóm 22 đặc trưng (7 định lượng, 5 nhị phân, 2 danh nghĩa, 8 thứ bậc với đúng thứ tự và ký tự Unicode `’`), từ điển mô tả `COLUMN_SPECS` và hàm kiểm tra lược đồ `validate_schema()`. |
| [`src/s1_data_audit.py`](../src/s1_data_audit.py) | Script tự động kiểm tra kích thước, dung lượng, trùng lặp, giá trị thiếu, độ rời rạc giữa `train.csv` và `test.csv`, xuất bảng mô tả 24 cột và kiểm chứng tương quan của `Employee ID` với nhãn `Attrition`. |
| [`nhat_ky_ai.md`](../nhat_ky_ai.md) | Bảng Nhật ký sử dụng AI được cập nhật ngay cho Phần 1. |
| [`outputs/tables/p1_dataset_summary.csv`](../outputs/tables/p1_dataset_summary.csv) | Bảng tóm tắt tổng quan hai tập train và test gốc. |
| [`outputs/tables/p1_column_inventory.csv`](../outputs/tables/p1_column_inventory.csv) | Bảng kiểm kê chi tiết cả 24 cột. |
| [`outputs/tables/p1_id_leakage_check.csv`](../outputs/tables/p1_id_leakage_check.csv) | Kết quả kiểm chứng rò rỉ cho cột `Employee ID`. |

---

## 2. Nội dung hoàn thiện cho Phần 1 của Đồ án

> ⚠️ **Cảnh báo (theo góp ý của thầy):** đây là **dữ liệu mô phỏng**. Mọi kết quả trong đồ án chỉ nói về quy luật mà bộ sinh dữ liệu đã cài vào, **không** dùng để kết luận yếu tố nào khiến nhân viên thật nghỉ việc và **không** dùng để ra quyết định nhân sự.

### 2.1. Câu hỏi dự đoán & đối tượng sử dụng
* **Câu hỏi dự đoán:** Từ 22 đặc trưng về công việc, thu nhập, điều kiện làm việc và mức độ hài lòng của một bản ghi nhân viên mô phỏng, mô hình học máy dự đoán nhãn **ở lại (`Stayed`)** hay **nghỉ việc (`Left`)** tốt đến đâu so với mô hình ngây thơ?
* **Loại bài toán:** Phân lớp nhị phân (`Attrition`: `Stayed = 0`, `Left = 1`).
* **Người dùng kết quả & mục đích:** người học hoặc nhóm phân tích muốn **thử nghiệm và kiểm chứng một quy trình học máy** (pipeline, kiểm tra chéo, tìm siêu tham số, bootstrap, chống rò rỉ dữ liệu) trên dữ liệu có cấu trúc giống hồ sơ nhân sự, trước khi áp dụng cho dữ liệu thật. Bộ phận Nhân sự **không phải** người dùng trực tiếp: kết quả không đủ căn cứ để đưa ra chính sách giữ chân nhân viên.

### 2.2. Nguồn gốc, giấy phép và quy mô dữ liệu
* **Nguồn gốc:** Kaggle — *Employee Attrition Classification Dataset* do *Stealth Technologies* công bố tại `https://www.kaggle.com/datasets/stealthtechnologies/employee-attrition-dataset`.
* **Giấy phép (License):** Apache 2.0 (theo thông tin công bố trên trang Kaggle của bộ dữ liệu).
* **Bản chất & thời điểm thu thập:** Đây là **dữ liệu mô phỏng (synthetic)** được tạo giả lập để phục vụ bài toán HR Analytics (dấu thời gian các tệp trong `archive.zip` là `11/06/2024`). Do không phải dữ liệu khảo sát nhân viên thật ngoài đời, bộ dữ liệu không chứa thông tin cá nhân thật. Nguồn **không công bố cách sinh dữ liệu**, nên dữ liệu không đại diện cho công ty, ngành, quốc gia hay thời điểm nào. Giảng viên đã góp ý: giữ bộ này thì bỏ kết luận cho HR và nói rõ giới hạn; đồ án đi theo hướng đó.
* **Bằng chứng định lượng cho thấy dữ liệu là mô phỏng** (chạy `python -m src.s2a_synthetic_signals`, chỉ trên `train.csv`, chi tiết ở Phần 2):
  * 19.050 bản ghi (32,0%) có `Years at Company > Age - 16`, tức bắt đầu làm ở công ty hiện tại trước 16 tuổi.
  * 42.283 bản ghi (70,9%) có `Company Tenure > Age`, dù trang Kaggle ghi cột này là tổng số **năm** làm trong ngành. Giả thuyết cột này thật ra tính theo tháng cũng bị bác bỏ (87,1% bản ghi có `Years at Company × 12 > Company Tenure`).
  * Lương không tăng theo cấp bậc: trung vị `Monthly Income` của Entry / Mid / Senior là 7.385 / 7.322 / 7.349 (Spearman ρ = −0,006).
  * `Age` và `Distance from Home` phân phối đều (kiểm định chi bình phương p = 0,423 và 0,772); số người phụ thuộc không khác nhau giữa người độc thân và đã kết hôn (1,65 so với 1,65).
* **Quy mô & hiện trạng tệp gốc** (trích từ kết quả chạy `python -m src.s1_data_audit`):
  * `archive/train.csv`: **59.598 dòng × 24 cột** (7.64 MB, chiếm 80,00%).
  * `archive/test.csv`: **14.900 dòng × 24 cột** (1.91 MB, chiếm 20,00%).
  * Tổng cộng: **74.498 dòng × 24 cột** (gồm 1 cột ID, 22 cột đặc trưng đầu vào và 1 cột nhãn `Attrition`).
  * Số dòng trùng lặp hoàn toàn: **0** trên `train.csv` và **0** trên `test.csv`.
  * Tổng số ô thiếu (`NaN`): **0** trên cả hai tập.
  * Số `Employee ID` giao nhau giữa `train.csv` và `test.csv`: **0** (hai tập tách rời hoàn toàn).

### 2.3. Bảng mô tả 24 cột (đối chiếu từ `train.csv`)

Ý nghĩa và đơn vị theo mô tả trên trang Kaggle; trang này không mô tả `Overtime` và `Number of Dependents`, nên hai cột đó suy từ tên cột.

| STT | Tên cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Loại biến | Có tại lúc dự đoán? | Giá trị / Phạm vi quan sát (Train) |
|---:|---|---|---|---|---|---|---|
| 1 | `Employee ID` | `int64` | Mã định danh duy nhất của nhân viên | Không có (ID) | Định danh (loại bỏ) | Có (nhưng là mã ID) | `1 .. 74,498` |
| 2 | `Age` | `int64` | Tuổi của nhân viên | Năm (tuổi) | Định lượng rời rạc | Có | `18 .. 59` |
| 3 | `Gender` | `str` | Giới tính | Không có | Định tính nhị phân | Có | `Male`, `Female` |
| 4 | `Years at Company` | `int64` | Số năm làm việc tại công ty hiện tại | Năm | Định lượng rời rạc | Có | `1 .. 51` |
| 5 | `Job Role` | `str` | Nhóm ngành / vai trò công việc | Không có | Định tính danh nghĩa | Có | `Technology`, `Healthcare`, `Education`, `Media`, `Finance` |
| 6 | `Monthly Income` | `int64` | Thu nhập hàng tháng | Đô la/tháng | Định lượng | Có | `1,316 .. 16,149` |
| 7 | `Work-Life Balance` | `str` | Mức độ cân bằng công việc – cuộc sống | Thang 4 mức | Định tính thứ bậc | Có | `Poor < Fair < Good < Excellent` |
| 8 | `Job Satisfaction` | `str` | Mức độ hài lòng công việc | Thang 4 mức | Định tính thứ bậc | Có | `Low < Medium < High < Very High` |
| 9 | `Performance Rating` | `str` | Đánh giá hiệu suất gần nhất | Thang 4 mức | Định tính thứ bậc | Có | `Low < Below Average < Average < High` |
| 10 | `Number of Promotions` | `int64` | Số lần được thăng chức | Lần | Định lượng rời rạc | Có | `0 .. 4` |
| 11 | `Overtime` | `str` | Có làm thêm giờ hay không | Không có | Định tính nhị phân | Có | `No`, `Yes` |
| 12 | `Distance from Home` | `int64` | Khoảng cách từ nhà đến nơi làm việc | Dặm | Định lượng rời rạc | Có | `1 .. 99` |
| 13 | `Education Level` | `str` | Trình độ học vấn cao nhất | Cấp bậc học vấn | Định tính thứ bậc | Có | `High School < Associate Degree < Bachelor’s Degree < Master’s Degree < PhD` |
| 14 | `Marital Status` | `str` | Tình trạng hôn nhân | Không có | Định tính danh nghĩa | Có | `Single`, `Married`, `Divorced` |
| 15 | `Number of Dependents` | `int64` | Số người phụ thuộc | Người | Định lượng rời rạc | Có | `0 .. 6` |
| 16 | `Job Level` | `str` | Cấp bậc công việc hiện tại | Cấp bậc | Định tính thứ bậc | Có | `Entry < Mid < Senior` |
| 17 | `Company Size` | `str` | Quy mô công ty | Nhóm quy mô | Định tính thứ bậc | Có | `Small < Medium < Large` |
| 18 | `Company Tenure` | `int64` | Tổng số năm làm trong ngành (theo nguồn; giá trị tới 128, vượt tuổi nhân viên) | Năm | Định lượng rời rạc | Có | `2 .. 128` |
| 19 | `Remote Work` | `str` | Có làm việc từ xa hay không | Không có | Định tính nhị phân | Có | `No`, `Yes` |
| 20 | `Leadership Opportunities` | `str` | Có cơ hội lãnh đạo hay không | Không có | Định tính nhị phân | Có | `No`, `Yes` |
| 21 | `Innovation Opportunities` | `str` | Có cơ hội đổi mới/sáng tạo hay không | Không có | Định tính nhị phân | Có | `No`, `Yes` |
| 22 | `Company Reputation` | `str` | Uy tín của công ty | Thang 4 mức | Định tính thứ bậc | Có | `Poor < Fair < Good < Excellent` |
| 23 | `Employee Recognition` | `str` | Mức độ ghi nhận nhân viên | Thang 4 mức | Định tính thứ bậc | Có | `Low < Medium < High < Very High` |
| 24 | `Attrition` | `str` | Nhân viên ở lại hay nghỉ việc (Nhãn) | Không có | Nhãn nhị phân | **Không** (mục tiêu dự đoán) | `Stayed` (`0`), `Left` (`1`) |

*(Lưu ý kỹ thuật nhỏ phát hiện khi kiểm tra dữ liệu thật: chuỗi `'Bachelor’s Degree'` và `'Master’s Degree'` sử dụng dấu nháy cong Unicode `’` thay vì `'`, đã lưu chính xác vào `ORDINAL_CATEGORIES` trong `src/common.py` để tránh mất giá trị khi mã hóa).*

### 2.4. Phân tích rò rỉ dữ liệu ở mức cột (Data Leakage Audit)
* **Các cột đã biết tại thời điểm dự đoán:** Toàn bộ **22 đặc trưng** từ nhân khẩu học (`Age`, `Gender`, `Marital Status`, `Number of Dependents`, `Education Level`), thông tin công việc & đãi ngộ (`Job Role`, `Job Level`, `Monthly Income`, `Years at Company`, `Number of Promotions`, `Overtime`, `Remote Work`, `Distance from Home`, `Company Size`, `Company Tenure`, `Leadership Opportunities`, `Innovation Opportunities`), đến đánh giá/khảo sát định kỳ (`Work-Life Balance`, `Job Satisfaction`, `Performance Rating`, `Company Reputation`, `Employee Recognition`) đều có thể thu thập **trước khi** nhân viên nghỉ việc.
* **Cột phải loại bỏ:**
  * `Employee ID`: là khóa định danh kỹ thuật, không có giá trị tổng quát hóa cho nhân viên mới trong tương lai nên **bắt buộc loại bỏ** khỏi tập đặc trưng. Kết quả kiểm chứng định lượng trên tập `train.csv` cho thấy `Employee ID` phân bố gần như đồng đều giữa hai lớp (`Left`: median `37.243,0`; `Stayed`: median `37.177,0`; hệ số tương quan Spearman $\rho = 0{,}002672$, $p = 0{,}514177$), không chứa tín hiệu rò rỉ thứ tự.
* **Không có cột hậu nghiệm:** Không có cột nào kiểu "lý do nghỉ việc" (*Exit Reason*), "ngày nghỉ việc" (*Termination Date*) hay "điểm phỏng vấn thôi việc" (*Exit Interview Score*) xuất hiện trong 24 cột.
* **Nguyên tắc bảo vệ tập kiểm tra:** Vì bộ dữ liệu đã chia sẵn `test.csv` (14.900 dòng), giai đoạn này chỉ kiểm tra lược đồ, ô thiếu và độ rời rạc ID trên `test.csv`; tuyệt đối không thống kê phân phối đặc trưng hay phân phối nhãn của `test.csv`.

---

## 3. Kết quả kiểm chứng thực thi

Lệnh đã chạy:
```powershell
python -m src.s1_data_audit
```

Kết quả đạt được:
* Khẳng định đúng cấu trúc 24 cột (`validate_schema` pass cho cả `train.csv` và `test.csv`).
* Khẳng định 0 ô thiếu, 0 dòng trùng lặp, 0 ID chồng chéo giữa `train.csv` (59.598 dòng) và `test.csv` (14.900 dòng).
* Xuất thành công 3 tệp bảng kiểm chứng vào `outputs/tables/`.

---

## 4. Việc cần làm ở Giai đoạn tiếp theo (Giai đoạn 2)
* Cài đặt `scikit-learn` (chuẩn bị cho Giai đoạn 3) nếu chưa cài.
* Chạy làm sạch & khám phá dữ liệu **chỉ trên `train.csv`**:
  * Kiểm chứng trước–sau làm sạch (số dòng, số ô thiếu, trùng lặp sau khi bỏ ID).
  * Phân tích sâu các bất thường logic của dữ liệu synthetic (`Years at Company > Age - 16`, `Company Tenure > Age`).
  * Tóm tắt phân phối nhãn `Attrition` và các biến; vẽ ít nhất 3–4 biểu đồ theo câu hỏi HR kèm bảng số liệu gốc và nhận xét.
