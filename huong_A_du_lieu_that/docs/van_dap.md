# Chuẩn bị vấn đáp: câu hỏi và gợi ý trả lời

Mọi con số dưới đây đã được đối chiếu với `MSSV_DoAn.ipynb` (bản ngày 23/12/2026). Các đoạn mã ở **mục 8** được chạy lại cùng ngày trên trạng thái của notebook và kèm kết quả thật.

**Cách dùng:** đọc câu hỏi, tự trả lời trước rồi mới so với gợi ý. Không học thuộc lòng: thầy hỏi vặn thì phải giải thích được *tại sao*.

---

## 0. Bài trình bày khoảng 5 phút ngay trên notebook (khung gợi ý)

Theo đề: vấn đáp khoảng 10 phút, trong đó **trình bày khoảng 5 phút ngay trên notebook**, thời gian còn lại là hỏi đáp và có thể phải sửa mã. Bảng dưới là thứ tự cuộn notebook; mỗi dòng chỉ nói 1–2 câu, chỉ vào bảng hoặc biểu đồ tương ứng.

| Phút | Nội dung (mục trong notebook) | Con số chính |
|---|---|---|
| 0–0,5 | Ô đầu và Phần 1: vì sao đổi dữ liệu (góp ý của thầy); nhãn là câu hỏi **hồi tưởng** | 1.191 người, 43,2% Yes |
| 0,5–1,3 | Phần 2: biểu đồ 1 (tỷ lệ theo cơ hội việc làm), rồi 3.1 rò rỉ Q6−Q7 (phát hiện quan trọng nhất) | 62% so với 26%; 196/196 Yes |
| 1,3–2,3 | Phần 3: bảng kiểm tra chéo, quy tắc chọn đặt trước, test chấm một lần | RF F1 CV 0,737; test F1 0,656 (luôn đoán `Yes`: 0,602), accuracy 72,4% (luôn đoán `No`: 56,9%) |
| 2,3–3,5 | Phần 4: khoảng tin cậy bootstrap, độ quan trọng, vì sao test thấp hơn CV, so với bài báo gốc | CI F1 0,575–0,728; 90% (bài báo) so với 72% |
| 3,5–4,3 | Phần 5A: tác tử AI làm lại, mình kiểm chứng 16 số | 16/16 khớp; AI giữ `Health_Issues` |
| 4,3–5 | Phần 6: kết luận cho người không chuyên, giới hạn | Không dùng cho quyết định cá nhân |

---

## 1. Bài toán và dữ liệu

**1.1. Vì sao em đổi bộ dữ liệu?**
Thầy góp ý rằng dữ liệu mô phỏng cho kết luận không phản ánh thực tế. Em chuyển sang *Saudi Employee Attrition Dataset* (Mendeley Data, DOI 10.17632/6z2hty8php.1, giấy phép CC BY 4.0). Đây là khảo sát thật của nhóm tác giả ở Đại học King Abdulaziz, có bài báo đi kèm (IJACSA, 2025).

**1.2. Nhãn `Attrition` đo cái gì? Hệ quả là gì?**
Câu Q1 hỏi: *"Anh/chị đã từng rời một tổ chức trước công việc hiện tại chưa?"* Đây là câu hỏi **hồi tưởng**, và phần lớn câu Q2–Q34 hỏi về **tổ chức gần nhất mà người đó đã rời**. Với 676 người chưa từng nghỉ thì nhiều khả năng họ kể về nơi đang làm (trên train, ai trả lời `No` cũng chọn cùng một khoảng năm cho Q6 và Q7); đây là suy luận, tác giả không nói rõ. Có ba hệ quả:
- Mô hình **không dự báo** "ai sẽ nghỉ"; nó chỉ mô tả mối liên hệ giữa đặc điểm công việc và việc đã từng nghỉ.
- Câu trả lời được đưa ra sau sự kiện nên có thể bị chính việc đã nghỉ ảnh hưởng.
- Không được kết luận nhân quả.

**1.3. Ai dùng kết quả, để làm gì?**
Người làm nhân sự hoặc nghiên cứu, để biết những đặc điểm nào **hay đi cùng** việc từng nghỉ ở cấp nhóm. Không dùng để quyết định về từng người.

**1.4. Dữ liệu đại diện cho ai?**
Nhân viên khu vực tư nhân ở Ả Rập Xê Út trả lời khảo sát trực tuyến. Theo bài báo, họ thu được 1.200 phiếu, loại những người không làm ở khu vực tư nhân và còn 1.191 phiếu. Cách chọn người trả lời không được nêu rõ, nên không suy rộng sang nước khác (kể cả Việt Nam) hay khu vực nhà nước.

**1.5. Vì sao bỏ `ID`?**
`ID` là mã phiếu, không có ý nghĩa nghiệp vụ. Nhưng nó vẫn có liên hệ yếu với nhãn trên train (Spearman ρ = −0,074, p = 0,022), có lẽ do thứ tự thu phiếu. Giữ lại thì mô hình học thứ tự phiếu chứ không học đặc điểm công việc.

---

## 2. Làm sạch và EDA

**2.1. Em làm sạch những gì?**
- Bỏ khoảng trắng thừa: 19.938 ô trên train.
- Đưa 3 cột tự gõ (`Sector`, `Department`, `JobTitle`) về chữ thường.
- Sửa lỗi chính tả "manger assistant".
- Kết quả: tổng số mức của các cột chữ giảm từ 213 xuống 188 (ví dụ `JobTitle` từ 74 xuống 60).
- Không có ô thiếu và không có dòng trùng trong train. Có 1 dòng test trùng với 1 dòng train (xem 4.6).

**2.2. Vì sao tách train/test trước khi làm sạch và làm EDA?**
EDA trên cả tập test là "nhìn trộm đáp án": các quyết định chọn cột sẽ bị ảnh hưởng bởi nhãn của test. Các bước làm sạch của em chỉ là quy tắc cố định (không học tham số nào từ dữ liệu), nên áp dụng cho test cũng không rò rỉ.

**2.3. Kiểm tra logic tìm được gì?**
- Không phiếu nào có kinh nghiệm ở tổ chức gần nhất lớn hơn tổng kinh nghiệm.
- 6 phiếu (0,6%) suy ra bắt đầu đi làm trước 16 tuổi.
- 112 phiếu ghi không làm thêm giờ nhưng lại trả lời câu "có được trả tiền làm thêm giờ không".

Em chỉ báo cáo các trường hợp này, không xóa, vì khoảng tuổi và khoảng kinh nghiệm là khoảng thô nên có thể chỉ là sai số làm tròn.

**2.4. Vì sao dùng khoảng tin cậy Wilson?**
Tỷ lệ của nhóm nhỏ (ví dụ n = 136) có khoảng Wald không chính xác. Khoảng Wilson tốt hơn khi n nhỏ hoặc tỷ lệ gần 0 hay 1.

**2.5. Cramér V, chi bình phương và hiệu chỉnh BH để làm gì?**
- Hầu hết đặc trưng là biến phân loại, nên dùng kiểm định chi bình phương để xem có liên hệ với nhãn không.
- Cramér V đo độ mạnh của liên hệ trên thang 0–1.
- Vì kiểm định 32 lần, cần hiệu chỉnh Benjamini–Hochberg để kiểm soát tỷ lệ phát hiện sai. Kết quả: 24/32 đặc trưng có ý nghĩa, mạnh nhất là `Job_Opportunities` (V = 0,36).

**2.6. Đọc biểu đồ nhiệt thế nào?**
Ở mọi mức hài lòng, người có cơ hội việc làm nơi khác có tỷ lệ từng nghỉ cao hơn (73/63/44% so với 45/22/12%). Hai yếu tố cộng dồn. Mỗi ô có n từ 80 đến 270.

---

## 3. Mô hình

**3.1. Rò rỉ Q6−Q7 là gì? Vì sao bỏ Q7 mà giữ Q6?**
Q6 là tổng kinh nghiệm, Q7 là kinh nghiệm ở tổ chức gần nhất. Nếu Q6 lớn hơn Q7 (theo bậc) thì người đó **chắc chắn** đã làm ở hơn một tổ chức, tức là đã từng nghỉ, nên nhãn bị lộ. Trên train, 196/196 dòng như vậy đều là Yes.
- Bỏ Q7 thì cắt được đường lộ nhãn trực tiếp.
- Q6 một mình không suy ra được nhãn, nên em giữ nhưng có báo độ nhạy: bỏ Q6 thì F1 CV giảm từ 0,737 xuống 0,708.
- Q6 vẫn bị nghi một phần (đi làm càng lâu càng có nhiều dịp đổi việc). Đây là giới hạn đã ghi trong notebook.

**3.2. Vì sao bỏ `Health_Issues`?**
Đọc bảng câu hỏi gốc thì Q31 là **lý do nghỉ việc**: chỉ có nghĩa với người đã nghỉ, nên là rò rỉ về mặt ý nghĩa. Thử thêm lại thì F1 0,734 so với 0,737, gần như không đổi. Em bỏ vì nguyên tắc chứ không phải vì điểm số.

**3.3. Vì sao chọn F1 làm độ đo chính?**
Nhóm cần tìm là Yes (43%). Accuracy dễ gây ảo tưởng vì luôn đoán No cũng được 56,9%. F1 cân bằng giữa bỏ sót (recall) và báo nhầm (precision) của nhóm Yes. F1 cũng có điểm yếu: luôn đoán Yes đã được khoảng **0,60**, nên phải so F1 với mốc này chứ không phải với 0. Em báo kèm AUC (không phụ thuộc ngưỡng), accuracy, recall và precision.

**3.4. Dữ liệu lệch 43/57 có cần SMOTE hay `class_weight` không?**
Mức lệch nhẹ. CV cho thấy mô hình không bị kéo hết về No (recall CV khoảng 0,71). Nếu cần tăng recall thì chỉnh ngưỡng (mục 4.5 của notebook, xem 8.2) là cách đơn giản và minh bạch hơn. Bài báo gốc có dùng SMOTE (chỉ trên train, cách làm đúng), nhưng với 43/57 thì lợi ích nhỏ.

**3.5. Pipeline gồm những gì, vì sao phải dùng Pipeline?**
`ColumnTransformer` gồm bốn nhánh (thứ bậc và nhị phân là hai nhánh riêng nhưng xử lý như nhau):
- **Biến số:** điền trung vị, rồi chuẩn hóa.
- **Biến thứ bậc/nhị phân:** `OrdinalEncoder` với thứ tự khai báo tay, điền giá trị hay gặp nhất, rồi chuẩn hóa.
- **Biến danh nghĩa:** one-hot với `min_frequency=10`; mức hiếm và mức lạ ở test được gộp vào "infrequent".

Sau tiền xử lý có 88 cột. Dùng Pipeline để mọi thứ được **fit lại trong từng fold**, nhờ đó không có thông tin của fold kiểm tra lọt vào bước huấn luyện.

**3.6. Không có ô thiếu thì imputer để làm gì?**
Phòng khi dữ liệu mới có ô thiếu, và không tốn gì. Thầy có thể coi là thừa; em chấp nhận ý đó.

**3.7. Rừng ngẫu nhiên không cần chuẩn hóa, sao vẫn chuẩn hóa?**
Đúng là không cần, nhưng cũng không hại. Em dùng chung một bộ tiền xử lý cho cả ba mô hình (hồi quy logistic thì cần) để so sánh công bằng.

**3.8. Vì sao dùng `RepeatedStratifiedKFold(5, 3)`?**
952 dòng là ít, nên một lần chia 5 fold cho kết quả dao động. Lặp 3 lần (15 lần đánh giá) cho trung bình ổn định hơn và có độ lệch chuẩn. Phân tầng để mỗi fold giữ tỷ lệ 43/57.

**3.9. Kết quả CV ra sao?**
F1 ± độ lệch chuẩn:
- Luôn đoán No: 0,000.
- Đoán ngẫu nhiên theo tỷ lệ: 0,404.
- Luôn đoán Yes: 0,604.
- Hồi quy logistic: 0,703 ± 0,036.
- **Rừng ngẫu nhiên: 0,737 ± 0,026** (AUC 0,861).
- Boosting HGB: 0,731 ± 0,025.

**3.10. Kiểm tra xáo trộn nhãn để làm gì?**
Nếu pipeline có rò rỉ thì ngay cả với nhãn bị xáo trộn, mô hình vẫn đạt điểm cao. Kết quả là F1 0,327 và AUC 0,511, tức là ngang đoán mò, nên không thấy dấu hiệu rò rỉ trong quy trình. Phép thử này không bắt được một cột tự làm lộ đáp án như Q7; từng cột vẫn phải rà riêng.

**3.11. Nested CV là gì? Vì sao tinh chỉnh lại không giúp?**
- `RandomizedSearchCV` chọn siêu tham số có điểm cao nhất, nên điểm "tốt nhất khi tìm" bị lạc quan (đã chọn trên chính các fold đó).
- Nested CV đặt cả quá trình "tìm rồi fit" vào trong các fold ngoài, nên ước lượng trung thực hơn. Rừng ngẫu nhiên: lạc quan 0,744, nested 0,723, thấp hơn bản mặc định (0,737).
- Lý do: dữ liệu nhỏ, mặc định của rừng ngẫu nhiên vốn đã tốt, và tìm 20 cấu hình thì dễ khớp theo nhiễu.
- Hồi quy logistic có tăng nhẹ (0,703 lên 0,707). Mọi mức chênh, cả tăng lẫn giảm, đều nhỏ hơn dao động giữa các lần chấm, nên chỉ nói được là tinh chỉnh **không giúp rõ ràng**.

**3.12. Quy tắc chọn mô hình là gì? Có vững không?**
Quy tắc được đặt **trước khi xem test**: F1 CV cao nhất thắng; nếu chênh nhau ≤ 0,005 thì coi là hòa và chọn mô hình đơn giản hơn (logistic, rồi boosting, rồi rừng ngẫu nhiên).
- Với seed 42: rừng ngẫu nhiên 0,737, boosting 0,731, chênh 0,006, nên rừng ngẫu nhiên thắng.
- **Nói thật:** với seed 0, rừng ngẫu nhiên cũng chỉ hơn 0,0051, vừa vượt mức hòa. Với seed 1 và 2 thì hai mô hình hòa (0,728 so với 0,725; 0,724 so với 0,725); nếu dùng hai seed này, quy tắc đã chọn boosting.
- Kết luận: hai mô hình tương đương. Việc chọn mô hình nào không làm đổi kết luận. Notebook đã ghi điều này ở mục 4.5 (bảng 4 seed); xem thêm mục 8.9.

**3.13. Kết quả trên test?**
Chấm đúng một lần, n = 239:
- F1 0,656 (luôn đoán Yes được 0,602), recall 0,612, precision 0,708, AUC 0,819.
- Accuracy 0,724, so với 0,569 nếu luôn đoán No.
- Ma trận nhầm lẫn: TN 110, FP 26, FN 40, TP 63.

**3.14. Test thấp hơn CV 0,081. Em có tinh chỉnh lại sau khi thấy test không?**
**Không.** Phần 4 chỉ đo độ không chắc chắn và phân tích lỗi. Cách giải thích hợp lý nhất là lần chia này hơi kém may (xem 4.6), nhưng chưa thể khẳng định:
- Hai tập giống nhau: AUC phân biệt train/test là 0,448.
- Chia lại ngẫu nhiên 40 lần thì F1 trung bình 0,720; chỉ khoảng 3% số lần thấp bằng hoặc thấp hơn 0,656. Giới hạn: 40 lần chia dùng chung một bộ dữ liệu nên không độc lập với nhau.
- **Đừng nói** "do tập test nhỏ" là đủ: điểm CV nằm ngoài khoảng tin cậy bootstrap ở 3/5 chỉ số (F1, recall, accuracy).

**3.15. Vì sao dùng `predict()` mà không dùng `predict_proba >= 0.5`?**
Hai cách lệch nhau 3 dòng, cả 3 đều có xác suất đúng bằng 0,5. Rừng ngẫu nhiên gặp hòa thì `predict()` chọn lớp đầu tiên (No), còn `>= 0.5` chọn Yes. Em dùng `predict()` để thống nhất với cách tính trong CV. Lệch là recall 0,612 so với 0,621 (mục 8.1).

---

## 4. Kiểm chứng và giải thích

**4.1. Bootstrap làm thế nào? Nói lên điều gì?**
Lấy mẫu có hoàn lại 239 dòng test, 2.000 lần, tính lại chỉ số rồi lấy phân vị 2,5% và 97,5%.
- F1: 0,575–0,728. AUC: 0,763–0,870. Accuracy hơn luôn đoán No: +0,155 (0,079–0,226). Vậy **về accuracy và AUC, mô hình chắc chắn hơn đoán mò**.
- **Về F1 thì chưa chắc:** mô hình chỉ hơn mốc luôn đoán Yes 0,054, khoảng tin cậy từ −0,033 đến 0,138, có chứa 0.
- Giới hạn: bootstrap chỉ tính phần dao động do chọn tập test, chưa tính phần dao động do huấn luyện.

**4.2. Permutation importance là gì? Vì sao không dùng `feature_importances_` của rừng?**
Xáo trộn một cột rồi xem AUC giảm bao nhiêu. Em tính ngoài-fold trên train rồi đối chiếu trên test. Importance dựa trên độ giảm tạp chất (`feature_importances_`) thiên vị các cột có nhiều mức (như `JobTitle`) và được tính trên chính dữ liệu huấn luyện.

**4.3. Kết quả importance có hợp lý không?**
- `Job_Opportunities` làm AUC giảm 0,077 và `Years_Experience` 0,043; các cột khác dưới 0,01. Chỉ 4/31 đặc trưng vượt 2 độ lệch chuẩn.
- **Hợp lý:** có cơ hội việc làm nơi khác là động lực đổi việc kinh điển, và khớp với EDA (62% so với 26%). Kinh nghiệm dài thì có nhiều dịp đổi việc hơn.
- Nhất quán với Cramér V: Spearman ρ = 0,61 (p = 0,0003).
- **Hạn chế:** các câu hỏi tương quan nhau "chia" importance cho nhau, nên importance của từng câu bị đánh giá thấp. Chỉ tin vào việc hai đặc trưng đầu nổi bật.

**4.4. Năm ca sai nặng nhất là ai, vì sao sai?**
Sai 66/239 dòng (40 bỏ sót Yes, 26 báo nhầm). Trong 10 ca sai nặng nhất có 9 ca bỏ sót, và **cả 9 đều có `Job_Opportunities` = No**: mô hình dựa quá nhiều vào cột này. Recall ở nhóm No chỉ 7/32 (22%), ở nhóm Yes là 56/71 (79%).
- **Cái giá của việc bỏ Q7:** 4 trong 5 ca nặng nhất, và cả ID 935, có Q6 lớn hơn Q7. Giữ Q7 thì mô hình có thể đoán đúng họ, nhưng chỉ vì cột này làm lộ đáp án.
- Hơn một nửa số ca sai (36/66) là ca lưng chừng, xác suất từ 0,4 đến 0,6.
- Dữ liệu không có lý do nghỉ việc dùng được, nên không giải thích sâu hơn cho từng người.

**4.5. Có đặc trưng nào "quá tốt" không?**
Không. Dùng từng đặc trưng một mình thì AUC cao nhất là 0,683 (`Job_Opportunities`); không cột nào gần 1. Q7 một mình chỉ 0,635, vì nó lộ nhãn khi đi **cặp** với Q6 chứ không lộ khi đứng riêng. Đây là lý do phải kiểm tra theo định nghĩa câu hỏi chứ không chỉ nhìn từng cột.

**4.6. Kiểm tra rò rỉ còn làm gì nữa?**
- **Dòng trùng:** 1 dòng test trùng train; bỏ đi thì F1 0,653, gần như không đổi.
- **Phân biệt train/test:** huấn luyện mô hình đoán "dòng này thuộc train hay test". AUC 0,448, xấp xỉ 0,5, tức là không phân biệt được hai tập.
- **Chia lại 40 lần** (chỉ để tham khảo): F1 trung bình 0,720 ± 0,032. Lần chia của em ở đuôi 3% (F1) và 5% (AUC).

**4.7. So với bài báo gốc thì kết quả của em thấp hơn nhiều, vì sao?** (mục 4.6 của notebook)
Bài báo (Alqahtani và cộng sự, IJACSA 16(10), 2025) báo accuracy 90% và F1 85% (Voting Classifier); của em là 72,4% và 0,656. Chỉ giải thích chắc chắn được **một phần**:
- **Bài báo giữ các cột lộ nhãn:** Q7 và `Health_Issues` đều nằm trong tập đặc trưng họ chọn. Em thử giữ lại hai cột này thì accuracy kiểm tra chéo tăng 0,02–0,05 (rừng ngẫu nhiên 0,780 lên 0,800; boosting 0,772 lên 0,818), F1 tăng 0,02–0,06. Mức cao nhất là 0,82, vẫn thấp hơn 0,89–0,90 của bài báo.
- **Có thể do cách đánh giá:** bài báo chỉ chia 80/20 một lần, thử 7 tập đặc trưng cho mỗi mô hình và chỉ báo kết quả tốt nhất, không nêu tập kiểm định riêng. Nếu chọn trên chính tập test 235 dòng thì con số bị lạc quan. Điểm này là **suy luận**, chưa kiểm chứng được vì bài báo không công bố mã.
- **Mã hóa theo nhãn** (M-estimator) được mô tả trước bước tách tập; nếu fit trên toàn bộ dữ liệu thì cũng lộ nhãn.

Ngoài ra, bước loại ngoại lệ của bài báo không tái tạo được: \|z\| > 3 ở `Allowances` (giá trị 0–4) loại 0 dòng, nhưng bài báo còn 1.174 dòng, và 17 dòng bị mất đều là Yes. Điểm chung: cả hai đều thấy cơ hội việc làm là yếu tố nổi bật. Chức danh cũng đứng cao trong bài báo và ở Phần 2, dù mô hình của em ít dựa vào nó.

**4.8. Thầy hỏi: "Vậy em có thua bài báo không?"**
Con số của em thấp hơn, nhưng không so trực tiếp được vì cách đánh giá khác nhau: em bỏ các cột lộ nhãn và chấm test một lần với quy tắc chọn đặt trước. Một nghiên cứu khác trên cùng bộ dữ liệu (Alyousef và cộng sự, *Information*, 2025) báo AUC chỉ khoảng 0,60. Các con số trên cùng một bộ dữ liệu chênh nhau rất xa, nên điều quan trọng là quy trình đánh giá có trung thực không.

---

## 5. AI đương đại (5A)

**5.1. Vì sao chọn 5A mà không 5B?**
Dữ liệu không có cột văn bản dài để làm 5B; chỉ có 3 cột tự gõ ngắn.

**5.2. Tác tử là gì, bằng chứng ở đâu?**
Một subagent Claude mới, không thấy gì của em; chỉ nhận file CSV thô và câu hỏi nguyên văn. Bằng chứng nằm ở `docs/agent_5a/`: báo cáo, mã, `run_out.txt`. Mã của nó đã được chạy lại và ra kết quả giống hệt từng dòng.
- Bằng chứng chính là `docs/agent_5a/ban_ghi_tac_tu.md`: bản ghi đầy đủ (lời giao việc, 13 lệnh, kết quả từng lệnh, báo cáo cuối), xuất từ nhật ký của Claude Code. Không có liên kết chia sẻ vì tác tử chạy trong Claude Code; nếu thầy cần ảnh chụp, mở tệp này và chụp.
- **Hạn chế:** tác tử cùng họ mô hình với trợ lý em dùng.

**5.3. Kiểm chứng bao nhiêu số? Bằng cách nào?**
16 số, bằng mã của em (không dùng mã của tác tử), và 16/16 khớp với sai lệch ≤ 0,0015. Bốn tỷ lệ không có trong `run_out.txt` như báo cáo của tác tử nói; chúng do `explore.py` in ra, chạy trên 1.191 dòng, trước khi bỏ 1 dòng trùng.

**5.4. AI sai hoặc kém ở đâu?**
- Giữ `Health_Issues` (vì không có bảng câu hỏi gốc).
- Khám phá bằng nhãn trên toàn bộ dữ liệu, kể cả test.
- Tính importance chỉ trên test, và bootstrap chỉ cho AUC.
- Nói đã chọn mô hình "vì CV AUC cao nhất", nhưng rừng ngẫu nhiên (0,836) cao hơn boosting đã chọn (0,834).
- Không nhắc mốc luôn đoán Yes (F1 0,604), trong khi F1 của nó là 0,679.

**5.5. AI làm tốt hơn em ở đâu?**
- Tự phát hiện rò rỉ Q6−Q7 và bỏ cả hai cột, thận trọng hơn em.
- Chọn ngưỡng 0,42 từ dự đoán ngoài-fold trên train **trước khi** chấm test. Bài của em chỉ tìm hiểu ngưỡng (0,40) sau khi đã chấm, nên không dùng được.
- Nghĩ tới chiều ngược lại: người từng đổi việc có thể vì thế mà thấy mình dễ tìm việc.

**5.6. Kết quả của AI có tốt hơn không?**
Không so trực tiếp được (tập test khác, cột bỏ khác). AUC 0,792 so với 0,819 và hai khoảng tin cậy chồng nhau. AUC của em cao hơn có thể vì còn giữ Q6: bỏ Q6 thì AUC CV còn 0,842, gần với 0,834 của tác tử. Ngược lại, F1 (0,679) và recall (73,8%) của tác tử cao hơn, có thể vì nó dùng ngưỡng thấp hơn (0,42).

---

## 6. Kết luận

**6.1. Nói cho người không chuyên: mô hình tốt đến đâu?**
Cứ 100 người thì đoán đúng khoảng 72 người, trong khi đoán bừa "chưa từng nghỉ" đúng 57 người. Trong số người thật sự đã từng nghỉ, mô hình bắt được khoảng 6 trên 10.

**6.2. HR có dùng được không?**
- Không dùng để quyết định về từng người: sai hơn 1/4 (66/239), và nhãn không có nghĩa là "sẽ nghỉ".
- Dùng được như gợi ý ở cấp nhóm: cơ hội việc làm nơi khác, sự ổn định, thăng tiến và đào tạo hay đi cùng việc từng nghỉ.

**6.3. Có thể nói "tăng đào tạo thì giảm nghỉ việc" không?**
**Không.** Đây là dữ liệu quan sát và hồi tưởng, không có phân nhóm ngẫu nhiên. Chiều ngược cũng có thể đúng: người định nghỉ thì ít tham gia đào tạo, hoặc nhớ và đánh giá tổ chức cũ tệ hơn.

**6.4. Nếu có thêm thời gian?**
- Dữ liệu theo dõi theo thời gian (đo trước, theo dõi 6–12 tháng sau).
- Chọn ngưỡng theo chi phí bỏ sót và báo nhầm.
- Thêm dữ liệu để khoảng tin cậy hẹp lại.
- Kiểm chứng giả thuyết về `Years_Experience`.
- Dùng mô hình dễ giải thích hơn.

---

## 7. Câu hỏi về việc dùng AI (trả lời trung thực theo `nhat_ky_ai.md`)

**7.1. Phần nào AI làm, phần nào em làm?**
Trả lời theo đúng bảng nhật ký AI. AI viết toàn bộ mã và lời văn (lời văn được AI viết lại ngày 23/12/2026); em chọn hướng theo góp ý của thầy, đọc lại và kiểm chứng.
- **Chỉ kể những việc bạn đã làm thật.** Những việc nhật ký để người nộp làm: đọc bảng câu hỏi gốc, chạy lại notebook, so nhận xét với bảng, tự tính lại vài con số của tác tử.
- **Đừng nói quá phần mình làm:** thầy sẽ thử bằng câu hỏi sửa mã tại chỗ (mục 8).

**7.2. Em đã bắt được lỗi nào của AI?**
Các lỗi đã ghi trong nhật ký (lỗi nào do AI tự rà ra thì nói đúng như vậy):
- Nhận xét viết sai rằng tinh chỉnh làm cả ba mô hình tệ hơn (thực ra logistic tăng nhẹ).
- Viết ngược câu so sánh mức giảm khi bỏ `Years_Experience` và khi thêm Q7.
- Ghi "±0,06" thay vì ±0,05.
- `prob >= 0.5` cho kết quả lệch so với `predict()` (3 dòng có xác suất đúng bằng 0,5).
- Tác tử 5A nói mọi con số lấy từ `run_out.txt`, nhưng 4 tỷ lệ là do `explore.py` in ra.

**7.3. Giải thích dòng `OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10)`.**
Mức nào xuất hiện dưới 10 lần trong dữ liệu fit sẽ được gộp vào nhóm "infrequent". Mức lạ xuất hiện ở test (chưa thấy khi fit) cũng được xếp vào nhóm đó thay vì gây lỗi.

---

## 8. Sửa mã tại chỗ (đã chạy thử; dán vào một ô mới sau ô 3.7)

Biến có sẵn trong notebook: `X_train`, `y_train`, `X_test`, `y_test`, `FEATS`, `final_model`, `prob`, `pred`, `make_pipeline`, `make_models`, `cv_main`, `SCORING`, `metrics_of`, `RANDOM_STATE`.

**Lưu ý chung:** chạy lại toàn bộ notebook mất khoảng 12 phút, chủ yếu ở ô nested CV (3.5). Khi vấn đáp, chỉ chạy lại ô cần sửa.

### 8.1. "Đổi ngưỡng thành 0,4 xem sao" (chỉ minh họa trên test; notebook đã có phiên bản đúng cách ở mục 4.5)
```python
for t in (0.3, 0.4, 0.5):
    m = metrics_of(y_test, (prob >= t).astype(int), prob)
    print(t, {k: round(v, 3) for k, v in m.items()})
```
Kết quả:

| Ngưỡng | F1 | Recall | Precision | Accuracy |
|---|---|---|---|---|
| 0,3 | 0,705 | 0,893 | 0,582 | 0,678 |
| 0,4 | 0,725 | 0,806 | 0,659 | 0,736 |
| 0,5 | 0,656 | 0,621 | 0,696 | 0,720 |

**Phải nói thêm:** chọn ngưỡng dựa trên test là gian lận. Cách đúng là chọn trên train (mục 8.2). Số ở ngưỡng 0,5 lệch nhẹ so với bảng chính vì 3 dòng có xác suất đúng bằng 0,5 (câu 3.15).

### 8.2. "Chọn ngưỡng cho đúng cách"
```python
from sklearn.model_selection import cross_val_predict
oof = cross_val_predict(make_pipeline(make_models()["Rừng ngẫu nhiên"], FEATS), X_train[FEATS], y_train,
                        cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), method="predict_proba", n_jobs=-1)[:, 1]
ths = np.arange(0.20, 0.71, 0.01)
f1s = [f1_score(y_train, (oof >= t).astype(int)) for t in ths]
print("ngưỡng tốt nhất:", round(float(ths[int(np.argmax(f1s))]), 2), "| F1 ngoài-fold:", round(max(f1s), 3))
```
Kết quả: ngưỡng tốt nhất là **0,40**, với F1 ngoài-fold 0,766 (so với 0,735 ở ngưỡng 0,5).
- Nếu ngưỡng này được chọn **trước khi xem test**, F1 test sẽ là 0,725.
- Vì em đã xem test rồi, con số 0,725 chỉ được báo như phân tích sau, không thay cho kết quả chính.

### 8.3. "Thêm mô hình cây quyết định"
```python
from sklearn.tree import DecisionTreeClassifier
res = cross_validate(make_pipeline(DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE), FEATS),
                     X_train[FEATS], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
print({m: f"{res['test_'+m].mean():.3f} ± {res['test_'+m].std(ddof=1):.3f}" for m in ["f1", "roc_auc", "accuracy"]})
```
Kết quả: F1 0,647 ± 0,051, AUC 0,774. Thấp hơn rừng ngẫu nhiên (0,737) và dao động hơn. Một cây đơn lẻ có phương sai cao; rừng lấy trung bình nhiều cây nên ổn định hơn.

### 8.4. "Bỏ `Job_Opportunities` rồi chạy lại"
```python
bot = [f for f in FEATS if f != "Job_Opportunities"]
res = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"], bot), X_train[bot], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
print({m: round(res['test_'+m].mean(), 3) for m in ["f1", "roc_auc", "accuracy"]})
```
Kết quả: F1 0,704, AUC 0,830, so với 0,737 và 0,861. Giảm rõ nhưng không sụp, vì các câu tương quan (ổn định công việc, thăng tiến) bù một phần. Điều này khớp với nhận xét ở câu 4.3.

### 8.5. "Xem hệ số hồi quy logistic"
```python
lr = make_pipeline(LogisticRegression(max_iter=2000), FEATS).fit(X_train[FEATS], y_train)
coef = pd.Series(lr.named_steps["clf"].coef_[0], index=lr.named_steps["prep"].get_feature_names_out()).sort_values()
print(coef.head(5).round(3)); print(coef.tail(5).round(3))
```
Kết quả: `bin__Job_Opportunities` +0,885 (có cơ hội nơi khác thì tăng log-odds của Yes). Các hệ số lớn nhất còn lại hầu hết thuộc về từng chức danh hoặc lĩnh vực one-hot, ví dụ `JobTitle_teacher` −1,38 và `JobTitle_hiring specialist` +1,23.
- **Lưu ý:** hệ số one-hot của nhóm nhỏ không ổn định, đừng diễn giải từng nghề.

### 8.6. "Đổi `random_state` của CV"
```python
for rs in (0, 1, 2):
    r = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"], FEATS), X_train[FEATS], y_train,
                       cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=rs), scoring={"f1": SCORING["f1"]}, n_jobs=-1)
    print(rs, round(r["test_f1"].mean(), 3))
```
Kết quả: 0,727 / 0,728 / 0,724 (seed 42 cho 0,737). Seed 42 rơi vào đầu trên; F1 CV "thật" của rừng ngẫu nhiên vào khoảng 0,73. Như vậy khoảng cách test − CV thực tế nhỏ hơn 0,081 một chút.

### 8.7. "Dự đoán cho một người và đổi một câu trả lời"
```python
nguoi = X_test.iloc[[0]].copy()
print(final_model.predict_proba(nguoi[FEATS])[0, 1])
nguoi["Job_Opportunities"] = "No"
print(final_model.predict_proba(nguoi[FEATS])[0, 1])
```
Kết quả: 0,587, giảm còn 0,393 khi đổi `Job_Opportunities` từ Yes sang No.
- **Không** được nói "nếu người này không có cơ hội việc làm thì sẽ không nghỉ". Đó là kết luận nhân quả.

### 8.8. "Tính tay F1 từ ma trận nhầm lẫn"
```python
tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
print(tn, fp, fn, tp, 2*tp/(2*tp+fp+fn), (y_test == 0).mean())
```
Kết quả: 110, 26, 40, 63. F1 = 2·63 / (2·63 + 26 + 40) = 126/192 = **0,656**. Accuracy của mô hình ngây thơ là 0,569.

### 8.9. "Nếu chọn boosting thay rừng thì sao?" (độ vững của việc chọn mô hình)
```python
for rs in (0, 1, 2, 42):
    cvx = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=rs)
    print(rs, {n: round(cross_validate(make_pipeline(m, FEATS), X_train[FEATS], y_train, cv=cvx,
               scoring={"f1": SCORING["f1"]}, n_jobs=-1)["test_f1"].mean(), 3)
               for n, m in make_models().items() if "Dummy" not in type(m).__name__})
```
Kết quả F1 (logistic / rừng / boosting):

| Seed | Logistic | Rừng ngẫu nhiên | Boosting |
|---|---|---|---|
| 0 | 0,698 | 0,727 | 0,722 |
| 1 | 0,709 | 0,728 | 0,725 |
| 2 | 0,708 | 0,724 | 0,725 |
| 42 | 0,703 | 0,737 | 0,731 |

Rừng ngẫu nhiên và boosting tương đương; logistic luôn thấp hơn khoảng 0,02–0,03.

---

## 9. Câu hỏi bẫy hay gặp

| Câu hỏi | Ý chính để trả lời |
|---|---|
| "Accuracy 72% mà chỉ hơn mốc ngây thơ 15 điểm, có đáng không?" | Đáng, vì khoảng tin cậy của mức chênh (0,079–0,226) không chứa 0. Nhưng "vừa phải" là đúng: về F1, mô hình chưa chắc hơn mốc luôn đoán Yes (câu 4.1) |
| "Sao không dùng deep learning?" | 952 dòng dữ liệu bảng; mô hình cây là lựa chọn chuẩn cho dữ liệu bảng nhỏ |
| "Sao CV cao mà test thấp, có phải quá khớp không?" | Câu 3.14. Mô hình được chọn theo quy tắc đặt trước, chỉ từ 6 ứng viên; chia lại 40 lần thì F1 trung bình 0,720. Hợp lý nhất là lần chia kém may, nhưng chưa khẳng định được |
| "Em có xem test nhiều lần không?" | Chấm một lần, ở mục 3.7; mọi lựa chọn đều được cố định trước đó. Phần 4 chỉ dùng lại test để đo khoảng tin cậy, phân tích lỗi và minh họa ngưỡng |
| "Tỷ lệ 62% so với 26% có phải nhân quả không?" | Không (câu 6.3) |
| "Bài báo được 90%, sao em chỉ 72%?" | Câu 4.7: bài báo giữ cột lộ nhãn, chọn cấu hình tốt nhất trên một lần chia; em thử giữ cột lộ nhãn thì accuracy CV lên 0,80–0,82, tức là chỉ giải thích được một phần |
| "File chạy bao lâu?" | Khoảng 12 phút, chủ yếu ở nested CV (khoảng 8 phút). Đặt `QUICK = True` ở ô đầu thì ô 3.5 đọc kết quả tinh chỉnh đã lưu (`outputs/nb_tuning_cache.json`), còn khoảng 2–3 phút. **Nhớ chạy đầy đủ một lần trước buổi vấn đáp** để có tệp lưu |
| "Sao lại tắt cảnh báo?" | Chỉ tắt `FutureWarning` và `DeprecationWarning` (thư viện báo sắp đổi API, không ảnh hưởng kết quả); các cảnh báo khác vẫn hiện |
