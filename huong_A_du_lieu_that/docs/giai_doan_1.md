# Báo cáo Giai đoạn 1 (hướng A) — Bài toán và dữ liệu thật

**Bối cảnh:** theo góp ý của thầy ("dữ liệu mô phỏng nên các kết luận về yếu tố ảnh hưởng không phản ánh thực tế"), hướng A thay bộ Kaggle mô phỏng bằng một bộ **dữ liệu khảo sát thật** về nghỉ việc.

---

## 1. Các tệp và vai trò

| Tệp | Vai trò |
|---|---|
| `data/raw/Original Dataset of Employee Attrition.xlsx` | Tệp gốc tải từ Mendeley (SHA-256 khớp với Mendeley). |
| `data/raw/Online Survey Questions.docx` | Bảng câu hỏi khảo sát (tiếng Ả Rập và tiếng Anh), dùng để viết ý nghĩa từng cột. |
| `data/raw/Dataset Keys.docx` | Bảng mã hóa của tác giả (thứ tự các mức). |
| `data/saudi_attrition_raw.csv` | Bản CSV của tệp gốc, **không sửa giá trị nào** (`src/s0_convert_raw.py` kiểm tra lại). |
| `data/split_test_ids.csv` | Danh sách 239 ID của tập test, cố định từ Phần 1. |
| [`src/common.py`](../src/common.py) | Đường dẫn, nhóm biến, thứ tự mức thứ bậc, mô tả 35 cột (`COLUMN_SPECS`), hàm đọc dữ liệu và kiểm tra lược đồ. |
| [`src/s0_convert_raw.py`](../src/s0_convert_raw.py) | Kiểm tra SHA-256, chuyển Excel sang CSV. |
| [`src/s1_data_audit.py`](../src/s1_data_audit.py) | Kiểm kê, tách tập test, kiểm tra rò rỉ của `ID` (chỉ trên train). |
| `outputs/tables/p1_*.csv` | Bảng kết quả. |

Lệnh chạy:
```powershell
python -m src.s0_convert_raw
python -m src.s1_data_audit
```

---

## 2. Nội dung Phần 1 của đồ án

### 2.1. Câu hỏi dự đoán & người dùng kết quả
* **Ý nghĩa thật của nhãn** (câu Q1 của khảo sát): *"Bạn đã từng rời một tổ chức trước công việc hiện tại chưa?"*. Các câu Q2–Q34 hỏi về **tổ chức gần nhất mà người trả lời đã rời**. Vậy đây là khảo sát **hồi tưởng**, không phải theo dõi nhân viên theo thời gian.
* **Câu hỏi dự đoán:** Từ thông tin cá nhân và đánh giá tự khai báo về điều kiện làm việc ở tổ chức gần nhất (lương, phụ cấp, thăng chức, đào tạo, mức hỗ trợ, mức hài lòng, căng thẳng, cơ hội việc làm khác, ...), có dự đoán được một người lao động khu vực tư nhân Ả Rập Xê Út **đã từng nghỉ việc ở tổ chức trước** (`Attrition = Yes`) hay chưa (`No`)?
* **Loại bài toán:** phân lớp nhị phân (`No = 0`, `Yes = 1`).
* **Người dùng kết quả:** bộ phận Nhân sự và nhà nghiên cứu quản trị nhân lực ở khu vực tư nhân Ả Rập Xê Út, dùng để biết **những đặc điểm công việc nào đi cùng với việc nghỉ việc** và để sàng lọc tham khảo. Vì là dữ liệu quan sát, hồi tưởng, kết luận chỉ là **mối liên hệ, không phải nhân quả**.

### 2.2. Nguồn gốc, giấy phép, cách thu thập
* **Nguồn:** *Saudi Employee Attrition Dataset*, Mendeley Data, version 1, công bố 19/03/2025, DOI [10.17632/6z2hty8php.1](https://doi.org/10.17632/6z2hty8php.1).
* **Tác giả:** Haya Alqahtani, Hana Almagrabi, Amal Alharbi (King Abdulaziz University). Bài báo đi kèm: *Predicting Employee Attrition in the Saudi Private Sector* (IJACSA, tập 16, số 10, 2025).
* **Giấy phép:** CC BY 4.0 (được chia sẻ, sửa đổi khi ghi nguồn và ghi rõ đã thay đổi gì).
* **Cách thu thập:** khảo sát trực tuyến song ngữ Ả Rập–Anh, 34 câu hỏi đóng, gửi tới 1.200 nhân viên các công ty tư nhân Ả Rập Xê Út. Tệp gốc còn **1.191 phiếu**. Không có tên, email hay mã nhân viên: **không chứa thông tin cá nhân định danh**.
* **Thời gian thu thập:** nguồn không ghi rõ (trước 03/2025).

### 2.3. Quy mô và hiện trạng (kết quả `python -m src.s1_data_audit`)
* **1.191 dòng × 35 cột** (1 ID + 1 nhãn + 33 đặc trưng). Nhãn: 515 `Yes` / 676 `No` (43,2% `Yes`), **khá cân bằng**.
* 0 ô trống, 0 dòng trùng hoàn toàn; 1 dòng trùng khi bỏ ID (xử lý ở Phần 2).
* **24.980 ô có khoảng trắng thừa** (dấu cách đầu/cuối, dấu cách không ngắt `\xa0`, cách đôi). Hậu quả: cùng một giá trị bị đếm thành nhiều mức, ví dụ `Maritalstatus` có 4 mức thô (`' Married'` và `'Married'`) nhưng chỉ 3 mức thật; `Years_Experience` 10 mức thô, 7 mức thật; `JobTitle` 81 mức thô, 71 mức thật. Phần 2 sẽ làm sạch và kiểm chứng trước–sau.
* Hầu hết đặc trưng là **định tính** (khoảng tuổi, khoảng lương, thang 3 mức); chỉ `Allowances` là số.

### 2.4. Bảng mô tả 35 cột

| # | Cột | Câu | Ý nghĩa | Đơn vị | Loại biến | Biết lúc dự đoán? |
|---:|---|---|---|---|---|---|
| 1 | `ID` | — | Mã phiếu | — | Định danh | Loại |
| 2 | `Attrition` | Q1 | Đã từng rời tổ chức trước chưa (**nhãn**) | — | Nhãn nhị phân (`No`/`Yes`) | Không (mục tiêu) |
| 3 | `Gender` | Q2 | Giới tính | — | Nhị phân | Có |
| 4 | `Age` | Q3 | Nhóm tuổi: 21–30 < 31–40 < 41–50 < 51–60 | Khoảng 10 năm | Thứ bậc | Có |
| 5 | `Maritalstatus` | Q4 | Single / Married / Divorced | — | Danh nghĩa | Có |
| 6 | `Academic_degree` | Q5 | Diploma or secondary < Bachelor's < Master's < Ph.D | Cấp học | Thứ bậc | Có |
| 7 | `Years_Experience` | Q6 | Tổng năm kinh nghiệm (7 khoảng 5 năm) | Năm (khoảng) | Thứ bậc | Có |
| 8 | `Years_experience_lastorganization` | Q7 | Năm kinh nghiệm ở tổ chức gần nhất | Năm (khoảng) | Thứ bậc | Có, **cần thận trọng** (mục 2.5) |
| 9 | `Sector` | Q8 | Lĩnh vực (16 mức: y tế, giáo dục, tài chính, ...) | — | Danh nghĩa | Có |
| 10 | `Department` | Q9 | Phòng ban (23 mức) | — | Danh nghĩa | Có |
| 11 | `JobTitle` | Q10 | Chức danh (71 mức, trả lời tự do) | — | Danh nghĩa nhiều mức | Có |
| 12 | `MonthlySalary` | Q11 | Lương tháng gồm phụ cấp: < 5.000 ... ≥ 31.000 | SAR (7 khoảng) | Thứ bậc | Có |
| 13 | `Allowances` | Q12 | Số loại phụ cấp nhận được | 0–4 loại | Định lượng rời rạc | Có |
| 14 | `MedicalInsurance` | Q13 | Có bảo hiểm y tế | — | Nhị phân | Có |
| 15 | `Bonus` | Q14 | Có thưởng năm | — | Nhị phân | Có |
| 16 | `OverTime` | Q15 | Có làm thêm giờ | — | Nhị phân | Có |
| 17 | `Payment_Overtime` | Q16 | Làm thêm có được trả tiền (Yes / No / không làm thêm) | — | Danh nghĩa | Có |
| 18 | `Rewards&Wages_Satisfaction` | Q17 | Hài lòng thu nhập so với công sức | — | Nhị phân | Có |
| 19 | `Get_ Deserved_Promotion` | Q18 | Được thăng chức xứng đáng | — | Nhị phân | Có |
| 20 | `Training_programs_ During_last_three_years` | Q19 | Số chương trình đào tạo trong 3 năm: 0 < 1–3 < 4–6 < 7+ | Khoảng | Thứ bậc | Có |
| 21 | `Useful_Training_Programs` | Q20 | Đào tạo có hữu ích | — | Nhị phân | Có |
| 22 | `Business_Travel` | Q21 | Không < Hiếm khi < Thường xuyên đi công tác | Mức | Thứ bậc | Có |
| 23 | `Job_Support` | Q22 | Mức hỗ trợ để làm việc: Low < Medium < High | Thang 3 | Thứ bậc | Có |
| 24 | `Recognition` | Q23 | Được cấp trên ghi nhận | — | Nhị phân | Có |
| 25 | `Emotional_Commitment` | Q24 | Gắn bó tình cảm với tổ chức: Low < Medium < High | Thang 3 | Thứ bậc | Có |
| 26 | `Job_Engagement` | Q25 | Độ **khó** tham gia ra quyết định: Easy < Medium < Difficult | Thang 3 | Thứ bậc | Có |
| 27 | `Distance_to_work` | Q26 | Close < Medium < Far | Thang 3 | Thứ bậc | Có |
| 28 | `Work_Live_Balance` | Q27 | Độ **khó** cân bằng công việc–cuộc sống: Easy < Medium < Difficult | Thang 3 | Thứ bậc | Có |
| 29 | `Physical_Stress` | Q28 | Căng thẳng thể chất: No < Sometimes < Yes | Thang 3 | Thứ bậc | Có |
| 30 | `Psychological_Exhaustion` | Q29 | Kiệt sức tâm lý: No < Sometimes < Yes | Thang 3 | Thứ bậc | Có |
| 31 | `Job_Stability` | Q30 | Cảm thấy công việc ổn định | — | Nhị phân | Có |
| 32 | `Health_Issues` | Q31 | Vấn đề sức khỏe **buộc phải nghỉ việc** | — | Nhị phân | **Không, loại (rò rỉ)** |
| 33 | `Environment_Satisfaction` | Q32 | Hài lòng môi trường làm việc: Low < Medium < High | Thang 3 | Thứ bậc | Có |
| 34 | `Job_Satisfaction` | Q33 | Hài lòng chung: Not satisfied < Satisfied < Very satisfied | Thang 3 | Thứ bậc | Có |
| 35 | `Job_Opportunities` | Q34 | Có cơ hội việc làm ở tổ chức khác | — | Nhị phân | Có |

*Lưu ý:* `Job_Engagement` và `Work_Live_Balance` đo **độ khó**, nên mức cao là xấu, ngược chiều với các thang hài lòng.

### 2.5. Rò rỉ dữ liệu ở mức cột
* **`Health_Issues` (Q31) — loại.** Câu hỏi là "có vấn đề sức khỏe *buộc bạn phải nghỉ việc* không", tức là **lý do nghỉ việc**, chỉ biết sau khi đã nghỉ. Thêm nữa, trên tập train có 73 người trả lời `Attrition = No` (chưa từng nghỉ) nhưng vẫn chọn `Yes` ở câu này, nên câu trả lời không nhất quán.
* **`ID` — loại.** Là mã phiếu. Trên train, ID có tương quan yếu nhưng có ý nghĩa thống kê với nhãn (Spearman ρ = −0,074, p = 0,022; trung vị ID nhóm `No` là 687, nhóm `Yes` là 540). Có thể thứ tự thu phiếu gắn với kênh phát khảo sát: đây đúng là kiểu tín hiệu giả không được để mô hình học.
* **`Years_experience_lastorganization` (Q7) — giữ nhưng cần thận trọng.** Trên train, mọi người có từ 16 năm trở lên ở tổ chức gần nhất đều là `No` (43/43). Lý do hợp lý: người chưa từng nghỉ việc chỉ có thể mô tả tổ chức hiện tại, nơi họ đã làm cả sự nghiệp. Cột này một phần **gắn với định nghĩa của nhãn**; Phần 3 sẽ so sánh mô hình có và không có cột này.
  * **Cập nhật ở Giai đoạn 3:** đã đo trực tiếp và thấy Q7 kết hợp với Q6 làm lộ nhãn (196/196 dòng có Q6 > Q7 đều là `Yes`), nên Q7 **bị loại khỏi mô hình chính** (xem `docs/giai_doan_3.md`, mục 1).
* **Giới hạn chung của khảo sát hồi tưởng:** các đánh giá (hài lòng, căng thẳng, ...) được trả lời **sau khi** đã nghỉ việc, nên có thể bị ảnh hưởng bởi chính việc đã nghỉ (thiên lệch hồi tưởng). Với người chưa từng nghỉ, không rõ họ mô tả tổ chức nào (nhiều khả năng là tổ chức hiện tại). Sẽ nêu trong Phần 6.
* **Không có cột hậu nghiệm khác** (ngày nghỉ, điểm phỏng vấn thôi việc, ...).

### 2.6. Tách tập kiểm tra (làm ngay ở Phần 1)
* Dữ liệu không chia sẵn, nên tách **80/20 phân tầng theo nhãn**, `random_state = 42`: **train 952 dòng** (43,28% `Yes`), **test 239 dòng** (43,10% `Yes`).
* ID của tập test được lưu vào `data/split_test_ids.csv`; chạy lại script sẽ kiểm tra tập test không đổi.
* Từ Phần 2 trở đi, **mọi phân tích chỉ dùng train**; test chỉ dùng một lần ở cuối Phần 3 và trong Phần 4.

---

## 3. Việc tiếp theo (Giai đoạn 2)
* Làm sạch khoảng trắng, gộp mức trùng (`Married`/`' Married'`, ...), xử lý dòng trùng khi bỏ ID, gom `JobTitle` thành ít nhóm hơn; kiểm chứng trước–sau.
* Thống kê mô tả và biểu đồ **chỉ trên train**.
