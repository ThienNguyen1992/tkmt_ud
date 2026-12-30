# 08. AI đương đại và kết luận

## 1. Tác tử AI

**Chatbot thông thường** nhận câu hỏi và trả lời bằng chữ. **Tác tử AI** được giao một mục tiêu và có công cụ để tự làm, ví dụ viết và chạy code. Nó lặp lại một vòng:

```text
nghĩ bước tiếp theo → chạy công cụ → xem kết quả → sửa hoặc đi tiếp → ... → báo cáo
```

**Trong bài:** tác tử là một phiên riêng của Claude Code, chỉ nhận tệp dữ liệu, không thấy notebook. Nó dùng 10 lệnh trong khoảng 8 phút.

**Vì sao phải kiểm chứng?** Mô hình ngôn ngữ viết ra câu nghe hợp lý, nhưng câu hợp lý chưa chắc đúng. Cách chắc nhất là tự tính lại. Mục 5.1 tính lại 9 con số và cả 9 đều khớp.

**Khớp số chưa phải là cách làm tốt.** Còn phải xem nó dùng cột nào, chọn ngưỡng ra sao, có rò rỉ không và có so với mô hình ngây thơ không (mục 5.3).

## 2. Thêm cột theo từng bậc

**Câu hỏi:** mô hình của tác tử có AUC cao hơn là nhờ thuật toán hay nhờ có thêm cột?

**Cách làm:** giữ nguyên mô hình, chỉ thêm dần nhóm cột. Mỗi bậc chỉ đổi một thứ nên biết phần tăng đến từ đâu.

| Bộ cột | Số cột | AUC kiểm tra chéo | Tăng thêm |
|---|:---:|:---:|:---:|
| 48 cột của bài | 48 | 0,8096 | |
| Thêm các cột không nhạy cảm | 77 | 0,8111 | +0,0015 |
| Thêm riêng chủng tộc | 78 | 0,8149 | **+0,0038** |
| Thêm đủ 7 cột nhạy cảm | 84 | 0,8158 | +0,0009 |

Bậc tăng lớn nhất là khi thêm chủng tộc. Trên cùng 48 cột, mô hình của tác tử (0,8096) không hơn logistic của bài (0,8105).

## 3. Cột nhạy cảm

Chủng tộc, giới tính, hôn nhân và nơi sinh có thể giúp đoán đúng hơn một chút, nhưng dùng chúng để đánh giá nhân viên là phân biệt đối xử. **Đoán tốt hơn không có nghĩa là được phép dùng.**

**Bỏ cột nhạy cảm đã đủ chưa?** Chưa chắc. Cột khác có thể mang thông tin tương tự, ví dụ thâm niên đi cùng tuổi. Vì vậy bài vẫn kiểm tra lỗi riêng cho nam và nữ (tệp 07).

## 4. Mối liên hệ và nguyên nhân

Người hài lòng ít có ý định đi hơn. Từ đó **không** suy ra được "tăng hài lòng thì sẽ bớt người đi", vì còn những khả năng khác:

* **Chiều ngược lại:** đã muốn đi rồi nên nhìn công việc thấy chán.
* **Yếu tố thứ ba:** ví dụ sếp tệ vừa làm người ta kém hài lòng, vừa làm người ta muốn đi.
* **Cùng một buổi trả lời:** hôm đó tâm trạng xấu nên chấm thấp mọi câu.

**Dữ liệu quan sát** chỉ ghi lại điều đang có, như khảo sát này. **Thí nghiệm** chủ động thay đổi một thứ ở nhóm được chọn ngẫu nhiên rồi so với nhóm còn lại. Muốn nói về nguyên nhân thì cần thí nghiệm, hoặc phương pháp riêng mà bài này không dùng.

| Không nói | Nên nói |
|---|---|
| Hài lòng làm giảm nghỉ việc | Người hài lòng ít có ý định đi hơn |
| Mô hình tìm ra nguyên nhân nghỉ việc | Mô hình dựa nhiều nhất vào mức hài lòng |

## 5. Kết quả áp dụng được cho ai?

* **Ý định không phải hành vi.** Nhãn là điều người trả lời tự nói về 12 tháng tới. Có người nói sẽ đi rồi ở lại.
* **Tự khai.** Người trả lời có thể ngại nói thật về thu nhập hay về sếp.
* **Đúng người, đúng nơi, đúng lúc.** Dữ liệu là người đi làm thuê ở Mỹ, 2002–2022. Muốn dùng ở Việt Nam thì phải khảo sát và chấm lại.
* **Nhóm khác cá nhân.** Trong 10 người bị báo động có khoảng 4 người báo nhầm, nên không dùng để quyết định về từng người. Nhìn theo nhóm thì hợp lý hơn, nhưng dữ liệu không có phòng ban nên muốn dùng ở mức đó phải thử lại.
