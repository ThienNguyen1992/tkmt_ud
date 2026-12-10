# Plan B — Giữ bộ dữ liệu mô phỏng, bỏ kết luận cho HR, nói rõ giới hạn

> **Ý kiến của thầy:** "Dữ liệu mô phỏng nên các kết luận về yếu tố ảnh hưởng không phản ánh thực tế. Em đổi sang bộ dữ liệu thật, hoặc giữ bộ này nhưng bỏ phần kết luận cho HR và nói rõ giới hạn."
>
> Plan này đi theo hướng thứ hai: **giữ dữ liệu**. Hướng thứ nhất nằm ở [../huong_A_du_lieu_that/PLAN_A_doi_du_lieu_that.md](../huong_A_du_lieu_that/PLAN_A_doi_du_lieu_that.md).

**Ý chính:** đổi *vai trò* của đồ án. Không còn là "tìm yếu tố khiến nhân viên nghỉ việc để HR giữ chân", mà là **"xây dựng và đánh giá trung thực một quy trình học máy trên dữ liệu HR mô phỏng"**. Mọi phát hiện chỉ nói về **quy luật mà bộ sinh dữ liệu đã cài vào**, không nói về nhân viên thật.

Toàn bộ code Giai đoạn 1 giữ nguyên. Chỉ sửa câu chữ và cách diễn giải.

---

## B0. Xác nhận với thầy
- [ ] Reply ngắn: em chọn giữ bộ dữ liệu, bỏ kết luận cho HR, đóng khung đồ án là bài thực hành quy trình học máy trên dữ liệu mô phỏng và nêu rõ giới hạn.

---

## B1. Quy tắc viết áp dụng cho toàn bộ notebook

| Không viết | Viết thay bằng |
|---|---|
| "Làm thêm giờ khiến nhân viên nghỉ việc nhiều hơn" | "Trong dữ liệu mô phỏng, nhóm `Overtime = Yes` có tỷ lệ `Left` cao hơn X điểm %" |
| "Yếu tố ảnh hưởng lớn nhất đến quyết định nghỉ việc là ..." | "Đặc trưng mô hình dựa vào nhiều nhất trên dữ liệu này là ..." |
| "HR nên tăng lương / giảm làm thêm giờ để giữ chân" | *(bỏ hẳn)* |
| "Mô hình giúp HR cảnh báo sớm" | "Mô hình học lại được quy luật của bộ sinh dữ liệu đến mức ..." |

- Tiêu đề biểu đồ chỉ mô tả số liệu, có cụm "trong dữ liệu mô phỏng" khi cần.
- Đầu notebook đặt một khung cảnh báo: dữ liệu mô phỏng, không dùng để ra quyết định nhân sự.

---

## B2. Sửa từng phần

### Phần 1 — Bài toán và dữ liệu
- [ ] Sửa `de_tai.txt` và tên đề tài, ví dụ:
  > *Xây dựng và đánh giá mô hình học máy phân lớp khả năng nghỉ việc trên bộ dữ liệu nhân sự mô phỏng (Employee Attrition Classification Dataset).*
- [ ] Câu hỏi dự đoán giữ nguyên dạng phân lớp `Attrition`, nhưng **người dùng kết quả** đổi thành: người học/nhóm phân tích muốn thử nghiệm quy trình học máy trước khi có dữ liệu thật. Ghi rõ: **không** dùng cho quyết định nhân sự thật.
- [ ] Thêm mục "Bản chất dữ liệu": synthetic, không rõ cách sinh, không đại diện cho công ty/quốc gia/thời điểm nào.
- [ ] Sửa `docs/giai_doan_1.md` mục 2.1 (người dùng & mục đích) theo đúng ý trên.

### Phần 2 — Làm sạch & EDA
- [ ] Giữ toàn bộ kế hoạch kiểm tra trong PLAN.md (Task 2.1, 2.2).
- [ ] **Thêm mục "Dấu hiệu của dữ liệu mô phỏng"**, biến lời của thầy thành bằng chứng định lượng:
  - 19.050 dòng (~32%) có `Years at Company > Age - 16` (vào làm trước 16 tuổi).
  - 42.283 dòng có `Company Tenure > Age` (kiểm tra thêm giả thuyết đơn vị là tháng).
  - Kiểm tra phân phối có đều bất thường không, các đặc trưng có gần như độc lập với nhau không (ma trận tương quan gần 0), ví dụ `Age` và `Years at Company`, `Job Level` và `Monthly Income`.
- [ ] Biểu đồ: giữ 4 biểu đồ đã lên kế hoạch, nhưng nhận xét chỉ mô tả quan hệ trong dữ liệu, không khuyến nghị HR.

### Phần 3 — Mô hình
- [ ] Giữ nguyên (Pipeline, Dummy + 3 mô hình, CV, tuning, chấm test 1 lần).
- [ ] Phần chọn độ đo (FN đắt hơn FP) vẫn giữ, nhưng nói rõ đây là lập luận **giả định** cho bối cảnh HR nếu có dữ liệu thật.

### Phần 4 — Kiểm chứng & giải thích
- [ ] Bootstrap CI và rò rỉ dữ liệu: giữ nguyên.
- [ ] Permutation importance: đề bài hỏi "có hợp lý với hiểu biết về bài toán không?". Trả lời theo hướng: so với EDA Phần 2 thì nhất quán hay không; nếu một đặc trưng phi lý về mặt HR mà lại quan trọng, đó là **dấu vết của bộ sinh dữ liệu**, không phải phát hiện về nhân sự.
- [ ] Phân tích lỗi: giải thích các ca sai bằng nhiễu ngẫu nhiên mà bộ sinh cài vào, không suy diễn tâm lý nhân viên.

### Phần 5 — AI đương đại (5A)
- [ ] Giữ hướng 5A.
- [ ] **Thêm một tiêu chí phản biện:** tác tử AI có tự đưa ra khuyến nghị HR từ dữ liệu mô phỏng không, có nhận ra dữ liệu là synthetic không? Đây là đúng lỗi thầy vừa chỉ ra, nên là điểm phản biện mạnh.

### Phần 6 — Kết luận
- [ ] **Bỏ toàn bộ khuyến nghị cho HR.**
- [ ] Trả lời câu hỏi ban đầu cho người đọc không chuyên: mô hình học lại quy luật của dữ liệu tốt đến đâu so với đoán mò; **không nên dùng** để đánh giá nhân viên thật.
- [ ] **Giới hạn** (viết thành mục riêng, rõ ràng):
  - Dữ liệu mô phỏng, không rõ quy trình sinh, có bất thường logic (Phần 2), không đại diện cho ai.
  - Mọi độ đo chỉ đúng với bộ sinh dữ liệu này; không suy ra được độ chính xác trên công ty thật.
  - Dữ liệu cắt ngang, không có thời gian nên không kết luận nhân quả.
  - Có đặc trưng nhạy cảm (`Gender`, `Age`, `Marital Status`): nếu dùng thật phải xét công bằng.
- [ ] Hướng tiếp theo: lặp lại đúng quy trình này trên dữ liệu thật (có thể nêu các ứng viên trong Plan A), có chiều thời gian, đánh giá theo thời gian.

### Nhật ký AI
- [ ] Ghi lại góp ý của thầy và cách đã sửa.

---

## Rủi ro
- Phần 6 (0,5 điểm) và câu "có hợp lý với hiểu biết về bài toán không" ở Phần 4 sẽ mỏng hơn vì không được diễn giải theo HR thật. Bù lại bằng mục "Dấu hiệu dữ liệu mô phỏng" ở Phần 2 và phần phản biện AI ở Phần 5.
- Khi vấn đáp, dễ bị hỏi "vậy đồ án dùng để làm gì?". Chuẩn bị câu trả lời: kiểm chứng quy trình (pipeline, tránh rò rỉ, CV, bootstrap) trước khi áp lên dữ liệu thật, và chỉ ra được vì sao dữ liệu này không dùng để kết luận được.
