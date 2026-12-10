# Báo cáo Giai đoạn 2 (hướng A) — Làm sạch và khám phá dữ liệu

**Phạm vi:** chỉ dùng **tập train (952 dòng)**. Tập test (239 dòng) không được phân tích ở bất kỳ bảng hay biểu đồ nào dưới đây.
Lệnh chạy: `python -m src.s2_clean_eda` (kết quả ở `outputs/tables/p2_*.csv` và `outputs/figures/p2_*.png`).

---

## 1. Làm sạch và kiểm chứng trước–sau

### 1.1. Những gì phát hiện và xử lý
| Vấn đề | Cách xử lý | Vì sao |
|---|---|---|
| **19.938 ô** có khoảng trắng thừa (cách đầu/cuối, dấu cách không ngắt `\xa0`, cách đôi). Hậu quả: cùng một đáp án bị tính thành hai mức, ví dụ `' Married'` và `'Married'`. | Chuẩn hóa khoảng trắng mọi cột chữ. | Mô hình sẽ coi hai mức giống hệt là hai nhóm khác nhau. |
| 3 cột người trả lời **tự gõ** (`Sector`, `Department`, `JobTitle`) khác nhau về hoa/thường: `nurse` / `Nurse`, `it specialist` / `IT specialist`, `technical support` / `Technical support`. | Đưa về chữ thường (`casefold`). | Cùng một chức danh không được tách thành hai nhóm. |
| Lỗi gõ `Manger assistant` (44 phiếu). | Sửa thành `manager assistant` (bảng mã của tác giả ghi "Manager Assistant"). | Sửa lỗi chính tả đã rõ, không đoán ý. |
| `Health_Issues`, `ID` | Không xóa khỏi bảng, nhưng **không nằm trong 32 đặc trưng** (`FEATURE_COLS`); lý do ở Phần 1. | Chống rò rỉ. |

Phép làm sạch là **xác định, không học tham số từ dữ liệu**, nên dùng nguyên vẹn cho tập test ở Phần 3 mà không gây rò rỉ. Không xóa dòng nào, không điền ô thiếu (dữ liệu không có ô trống).

### 1.2. Kiểm chứng trước–sau (đều có `assert` trong code)
| Chỉ tiêu | Trước | Sau |
|---|---:|---:|
| Số dòng | 952 | 952 |
| Số cột | 35 | 35 |
| Ô trống | 0 | 0 |
| Ô có khoảng trắng thừa | 19.938 | **0** |
| Dòng trùng (bỏ ID) | 0 | 0 |
| Nhãn No / Yes | 540 / 412 | 540 / 412 |
| Tổng số mức của các cột chữ | 213 | **188** |

Số mức giảm ở các cột sau (các cột còn lại không đổi):

| Cột | Mức trước | Mức sau | Nguyên nhân |
|---|---:|---:|---|
| `Maritalstatus` | 4 | 3 | `' Married'` = `'Married'` |
| `Academic_degree` | 5 | 4 | `"Bachelor's"` có hai dạng khoảng trắng |
| `Years_Experience` | 10 | 7 | khoảng trắng và `\xa0` |
| `Sector` | 16 | 15 | `education sector` = `Education sector` |
| `Department` | 25 | 20 | khoảng trắng và hoa/thường |
| `JobTitle` | 74 | 60 | khoảng trắng, hoa/thường, lỗi gõ |

### 1.3. Dòng trùng
* Sau khi làm sạch, **không có dòng nào trùng** trong train (so cả 32 đặc trưng và `Health_Issues`).
* Có **1 dòng test trùng hệt một dòng train** (1/239 = 0,4%). Giữ nguyên cả hai: hai người khác nhau hoàn toàn có thể chọn cùng 33 đáp án định tính, và không được sửa tập test. Ảnh hưởng tới điểm test là không đáng kể; sẽ nhắc lại ở Phần 4.

### 1.4. Kiểm tra logic giữa các câu trả lời (chỉ báo cáo, không xóa)
| Kiểm tra | Số phiếu | Tỷ lệ |
|---|---:|---:|
| Kinh nghiệm ở tổ chức gần nhất > tổng kinh nghiệm (không thể xảy ra) | 0 | 0,0% |
| Bắt đầu đi làm trước 16 tuổi (suy từ khoảng tuổi và khoảng kinh nghiệm) | 6 | 0,6% |
| `OverTime = No` nhưng `Payment_Overtime` là Yes/No | 112 | 11,8% |
| `OverTime = Yes` nhưng `Payment_Overtime` = "không làm thêm giờ" | 16 | 1,7% |

Nhận xét: dữ liệu khảo sát này **nhất quán hơn nhiều** so với bộ mô phỏng đã bỏ (ở đó 32% bản ghi vào làm trước 16 tuổi). Chỗ đáng chú ý duy nhất là **128 phiếu (13,4%) mâu thuẫn giữa `OverTime` và `Payment_Overtime`**: người trả lời tự khai báo nên đáp án không khớp. Mình **giữ nguyên** cả hai cột, vì không biết đáp án nào đúng; `OverTime` hầu như không liên quan tới nhãn (xem mục 3) nên rủi ro thấp.

---

## 2. Tóm tắt các biến
* **Nhãn:** `No` 540 (56,72%), `Yes` 412 (43,28%). **Khá cân bằng**, không cần xử lý mất cân bằng; mô hình ngây thơ "luôn đoán No" sẽ đạt độ chính xác 56,7% (mốc cần vượt ở Phần 3).
* **Biến định lượng duy nhất `Allowances`** (số loại phụ cấp): trung bình 1,21, độ lệch chuẩn 1,17, từ 0 đến 4, trung vị 1, không có ngoại lệ theo IQR.
* **31 biến còn lại là định tính** (khoảng tuổi, khoảng lương, thang 3 mức, có/không): bảng tần suất và tỷ lệ nghỉ việc theo từng mức nằm ở `outputs/tables/p2_attrition_rate_by_level.csv` (kèm khoảng tin cậy Wilson 95%).

---

## 3. Đặc trưng nào liên quan tới nhãn?
Kiểm định chi bình phương giữa từng đặc trưng và nhãn, đo độ mạnh bằng Cramér's V, hiệu chỉnh p theo Benjamini–Hochberg vì làm 32 phép thử cùng lúc (`outputs/tables/p2_association.csv`). Mức độ: V ≈ 0,1 yếu, 0,2–0,3 vừa, > 0,3 khá mạnh.

* **24/32 đặc trưng có liên hệ có ý nghĩa** (BH < 0,05). Mạnh nhất: `Job_Opportunities` (V = 0,36), `JobTitle` (0,33), `Sector` (0,32), `Department` (0,28), `Years_experience_lastorganization` (0,27), `Job_Stability` (0,27), `Rewards&Wages_Satisfaction` (0,26).
* **8 đặc trưng không có liên hệ có ý nghĩa:** `Age`, `Payment_Overtime`, `Academic_degree`, `Maritalstatus`, `MonthlySalary`, `Business_Travel`, `Bonus`, `OverTime`.
* Số liên hệ có ý nghĩa nhiều như vậy có thể một phần do **khảo sát hồi tưởng** (người đã nghỉ việc có thể đánh giá tổ chức cũ tệ hơn sau khi nghỉ; chưa kiểm tra được với dữ liệu này). Vì vậy đây chỉ là **mối liên hệ, không chứng minh nguyên nhân**.
* `JobTitle`, `Department`, `Sector` được gộp các mức dưới 20 phiếu thành `other` và 4 cột khoảng được gộp mức thưa **chỉ trong kiểm định này**, để ô kỳ vọng đủ dày (không còn ô kỳ vọng < 5). Việc gộp mức cho mô hình sẽ làm riêng trong Pipeline ở Phần 3.

---

## 4. Các biểu đồ (chọn theo câu hỏi: "yếu tố công việc nào đi cùng việc nghỉ việc?")
Mỗi biểu đồ cho tỷ lệ `Attrition = Yes` theo từng mức, thanh sai số là khoảng tin cậy Wilson 95% (cần thiết vì nhiều nhóm chỉ vài chục người), đường cam là tỷ lệ chung 43,3%. Số liệu gốc nằm ở `outputs/tables/p2_fig*_table.csv`.

### Biểu đồ 1 — Cảm nhận và thái độ (`p2_fig1_cam_nhan.png`)
* Người **kém hài lòng** từng nghỉ việc **58%**, người **rất hài lòng** chỉ **25%**.
* Gắn bó tình cảm cao: 28% (so với 57% khi thấp); cảm thấy công việc ổn định: 29% (so với 56%); hài lòng thu nhập so với công sức: 29% (so với 56%).
* Khoảng tin cậy các nhóm đối lập không chồng lên nhau, nên chênh lệch rõ ràng.

### Biểu đồ 2 — Cơ hội và phát triển (`p2_fig2_co_hoi.png`)
* **Có cơ hội việc làm nơi khác: 62% đã nghỉ, so với 26%** khi không có. Đây là đặc trưng liên hệ mạnh nhất.
* Được thăng chức xứng đáng: 28% (so với 54% khi không). Đào tạo từ 7 chương trình trở lên: 15% (so với 50–52% khi 0–3 chương trình). Mức hỗ trợ cao: 26% (so với 53% khi thấp).

### Biểu đồ 3 — Lương và phúc lợi (`p2_fig3_luong_phuc_loi.png`)
* **Khoảng lương không phân biệt được người nghỉ việc** (p = 0,52; tỷ lệ 40–46% ở mọi khoảng lương).
* Nhưng **nhận 3–4 loại phụ cấp** thì chỉ 21% đã nghỉ, so với 47% khi nhận 0–2 loại.
* Thưởng năm không liên quan (45% so với 41%, p = 0,25). `MedicalInsurance` có chiều **ngược trực giác**: có bảo hiểm y tế lại nghỉ nhiều hơn (46% so với 37%). Đây chỉ là mối liên hệ; một giả thuyết (chưa kiểm tra) là nhóm có bảo hiểm tập trung ở những lĩnh vực nghỉ nhiều hơn (`Sector` liên hệ khá mạnh với nhãn). Chưa thể kết luận gì.

### Biểu đồ 4 — Kinh nghiệm và tuổi (`p2_fig4_kinh_nghiem.png`)
* Làm ở tổ chức gần nhất **dưới 5 năm: 53%** nghỉ; **từ 11 năm: 12%**.
* ⚠️ Không diễn giải cột này như một yếu tố "giữ chân": như đã nêu ở Phần 1, người chưa từng nghỉ chỉ có một tổ chức để kể, nên cột này gắn một phần với **định nghĩa của nhãn**. Phần 3 sẽ so sánh mô hình có và không có cột này.
* Tổng kinh nghiệm 5–10 năm có tỷ lệ cao nhất (53%); nhóm tuổi 41+ thấp hơn (32%), nhưng khoảng tin cậy rộng.

### Biểu đồ 5 — Cơ hội việc làm × mức hài lòng (`p2_fig5_ban_do_nhiet.png`)
* Ở **mọi mức hài lòng**, người có cơ hội việc làm khác nghỉ nhiều hơn (73% / 63% / 44% so với 45% / 22% / 12%).
* Hai yếu tố cộng gộp: kém hài lòng và có việc khác thì 73%; rất hài lòng và không có việc khác chỉ 12%.
* Mỗi yếu tố vẫn đi kèm chênh lệch riêng khi xét theo từng mức của yếu tố kia, nên khả năng mô hình dự đoán khá hơn đoán mò là có cơ sở (sẽ kiểm tra ở Phần 3, không phải kết luận ở đây).

---

## 5. Việc tiếp theo (Giai đoạn 3)
* Dùng `load_clean_split()` và `split_xy()` trong `src/s2_clean_eda.py` để lấy dữ liệu đã làm sạch (32 đặc trưng, nhãn 0/1).
* Pipeline: mã hóa thứ bậc theo `ORDINAL_CATEGORIES`, one-hot cho cột danh nghĩa với `min_frequency` để gộp `JobTitle`, `Department` hiếm (học từ train trong từng fold).
* Mốc so sánh: mô hình ngây thơ (độ chính xác 56,7%). Chạy mô hình có và không có `Years_experience_lastorganization`.
