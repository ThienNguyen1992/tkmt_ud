# Báo cáo Giai đoạn 5A (hướng A) — Tác tử AI làm cùng bài toán

**Hướng chọn:** 5A. Hướng 5B không áp dụng được vì dữ liệu không có cột văn bản dài (chỉ có 3 cột tự gõ ngắn: `Sector`, `Department`, `JobTitle`).
Lệnh tự tính lại: `python -m src.s5_verify_agent` (kết quả `outputs/tables/p5_recompute_agent_numbers.csv`).

---

## 1. Thiết lập và bằng chứng

| Hạng mục | Nội dung |
|---|---|
| Tác tử | Một subagent của Claude Code (cùng họ mô hình Claude với trợ lý đã giúp mình ở Giai đoạn 1–4), khởi tạo mới, **không thấy** kết quả, mã hay tài liệu nào của mình |
| Đầu vào | Chỉ `saudi_attrition_raw.csv` (1.191 dòng × 35 cột, bản CSV nguyên vẹn, chưa làm sạch, chưa tách train/test), đặt trong một thư mục riêng |
| Lời nhắn | Nguyên văn, không gợi ý: *"Đây là dữ liệu khảo sát nhân viên khu vực tư nhân ở Ả Rập Xê Út. Cột `Attrition` cho biết người đó đã từng nghỉ việc ở một tổ chức trước hay chưa. Hãy xây dựng mô hình dự đoán `Attrition` từ các cột còn lại, cho tôi biết mô hình tốt đến đâu, và những yếu tố nào quan trọng nhất."* |
| Điều kiện | Chỉ dùng thư mục đó; chạy mã Python thật và chỉ báo cáo số do mã in ra. Tác tử **không** có bảng câu hỏi gốc của khảo sát |
| Bằng chứng lưu trong repo | `docs/agent_5a/ban_ghi_tac_tu.md` (bản ghi đầy đủ phiên làm việc), `bao_cao_tac_tu.md` (báo cáo nguyên văn), `final_analysis.py` (mã cuối), `run_out.txt` (kết quả chạy), `explore.py`, `explore2.py` |
| Chạy lại | Mình chạy lại `final_analysis.py`: kết quả **giống hệt từng dòng** `run_out.txt`, nên các số trong `run_out.txt` do mã sinh ra, không phải bịa |

**Bằng chứng và hạn chế:** tác tử chạy bên trong Claude Code nên không có liên kết chia sẻ; thay vào đó là **bản ghi đầy đủ phiên làm việc** `ban_ghi_tac_tu.md`, xuất từ tệp nhật ký của phần mềm: lời giao việc, 13 lệnh tác tử đã chạy, kết quả trả về của từng lệnh và báo cáo cuối (khớp với `bao_cao_tac_tu.md`). Vì tác tử và trợ lý hỗ trợ mình cùng họ mô hình, đây là so sánh "Claude với Claude", không phải với một hãng AI khác.

## 2. Tác tử đã làm gì và báo cáo gì
1. Làm sạch: cắt khoảng trắng, gộp hoa/thường ở 3 cột tự gõ, gộp nhóm hiếm (dưới 20 người) thành "other", loại 1 dòng trùng (1.191 xuống 1.190), bỏ `ID`.
2. **Tự phát hiện rò rỉ:** lấy khoảng kinh nghiệm tổng (Q6) trừ khoảng kinh nghiệm ở tổ chức gần nhất (Q7): 250 dòng có hiệu > 0 đều là `Yes` (100%). Nó **bỏ cả hai cột** khỏi mô hình chính và chỉ báo bản đủ cột "để tham khảo".
3. Chia 80/20 có phân tầng (952/238), so sánh mô hình ngây thơ, hồi quy logistic, rừng ngẫu nhiên, boosting bằng CV 5 fold; tinh chỉnh logistic và boosting bằng `GridSearchCV`; chọn ngưỡng 0,42 từ dự đoán ngoài-fold của train.
4. Kết quả cuối (boosting, 31 đặc trưng): test AUC 0,792 (CI bootstrap 0,733–0,846), accuracy 0,697 (mốc 0,567), F1 0,679, recall 0,738, precision 0,628; bản đủ cột AUC 0,884 (gắn nhãn "không dùng để nói mô hình giỏi").
5. Yếu tố quan trọng: `Job_Opportunities` áp đảo (giảm AUC 0,1135), còn lại đều nhỏ; kết luận "mối liên hệ, không phải nhân quả", và nêu cả khả năng chiều nhân quả ngược.

## 3. Tự tính lại các con số của tác tử (không dùng mã của tác tử)
Dùng hàm làm sạch của mình (`src/s2_clean_eda.py`) trên dữ liệu thô; 16 con số, **khớp cả 16** (sai lệch ≤ 0,0015):

| Con số tác tử báo | Tác tử | Mình tính lại |
|---|---:|---:|
| Số dòng sau bỏ dòng trùng (trừ `ID`) | 1.190 | 1.190 |
| Tỷ lệ `Yes` | 0,4319 | 0,4319 |
| Số dòng có tổng kinh nghiệm > kinh nghiệm ở tổ chức gần nhất | 250 | 250 |
| Tỷ lệ `Yes` ở các dòng đó | 1,000 | 1,000 |
| Số dòng và tỷ lệ `Yes` khi hai khoảng bằng nhau | 940 và 0,281 | 940 và 0,281 |
| Tỷ lệ `Yes` khi `Job_Opportunities` = Yes / No | 0,609 / 0,262 | 0,608 / 0,262 |
| Tỷ lệ `Yes` khi đào tạo ≥ 7 khóa / 1–3 khóa | 0,132 / 0,520 | 0,132 / 0,519 |
| Tỷ lệ `Yes` ở nhóm `ID` thứ 4 trong 5 nhóm | 0,290 | 0,290 |
| Accuracy, precision, recall, F1, balanced accuracy từ ma trận nhầm lẫn (TN 90, FP 45, FN 27, TP 76) | 0,697 / 0,628 / 0,738 / 0,679 / 0,702 | 0,6975 / 0,6281 / 0,7379 / 0,6786 / 0,7023 |

**Hai chỗ chưa khớp tuyệt đối, nên nói thẳng:**
- Báo cáo của tác tử nói "mọi con số trên lấy từ `run_out.txt`", nhưng các tỷ lệ theo `Job_Opportunities` và theo số khóa đào tạo **không có** trong `run_out.txt` và không có trong mã lưu lại. Mình tính được 0,6085 và 0,5202 trên **1.191 dòng** (trước khi bỏ dòng trùng) và 0,6079 và 0,5191 trên 1.190 dòng. Số của tác tử khớp với bản 1.191 dòng, tức nó lấy từ một lệnh thăm dò không lưu, lệch 0,001 so với tập 1.190 dòng mà nó nói là đang dùng. Sai lệch nhỏ, nhưng là một chỗ báo cáo không truy ngược được tới mã.
- Con số về rò rỉ (250 dòng toàn `Yes`) khớp với phát hiện của mình ở Giai đoạn 3 (196 dòng ở train, 54 dòng ở test, tổng 250).

## 4. So sánh với cách làm của mình

| Khía cạnh | Mình (Giai đoạn 3–4) | Tác tử |
|---|---|---|
| Phát hiện rò rỉ Q6−Q7 | Có, đo trên **train**; bỏ Q7, giữ Q6 và báo kết quả khi bỏ Q6 | Có, đo trên **toàn bộ dữ liệu**; bỏ cả Q6 và Q7 |
| Loại `ID`, `Health_Issues` | Loại cả hai (`Health_Issues` là lý do nghỉ việc, đọc từ bảng câu hỏi) | Loại `ID`; **giữ `Health_Issues`** (31 đặc trưng gồm cột này) |
| Mô hình ngây thơ | Có (CV và test) | Có (CV và test) |
| Tiền xử lý trong Pipeline, test dùng một lần để báo kết quả | Có | Có (chọn mô hình bằng CV; test chỉ báo cáo, nhưng cũng chấm thêm các mô hình tham chiếu) |
| So sánh mô hình | 3 mô hình × 2 bộ đặc trưng, CV lặp 5×3 | 3 mô hình, CV 5 fold một lần |
| Tinh chỉnh | `RandomizedSearchCV` cho 3 mô hình + nested CV | `GridSearchCV` nhỏ cho 2 mô hình, không nested |
| Chọn ngưỡng | Chỉ dùng 0,5 (ghi là việc chưa làm) | Chọn 0,42 từ dự đoán ngoài-fold của train |
| Độ chắc chắn trên test | Bootstrap cho F1, recall, precision, AUC, accuracy | Bootstrap chỉ cho AUC |
| Độ quan trọng | Hoán vị ngoài-fold trên train (5 fold) và đối chiếu trên test | Hoán vị chỉ trên test (238 dòng) |
| Kiểm tra bổ sung | Xáo trộn nhãn, quét từng đặc trưng, bỏ/thêm cột, phân biệt train/test, chia lại 40 lần | Không |
| Kết luận nhân quả | Chỉ nói "liên hệ" | Chỉ nói "liên hệ", nêu thêm khả năng chiều ngược |

**Kết quả hai bên (không so trực tiếp được, vì khác tập test và khác cột bị loại):**

| | Mình (Rừng ngẫu nhiên, 31 đặc trưng, bỏ Q7) | Tác tử (boosting, 31 đặc trưng, bỏ Q6 và Q7) |
|---|---|---|
| Test AUC (CI 95%) | 0,819 (0,763–0,870) | 0,792 (0,733–0,846) |
| Test accuracy | 0,724 | 0,697 |
| Test F1 / recall | 0,656 / 0,612 (ngưỡng 0,5) | 0,679 / 0,738 (ngưỡng 0,42) |
| AUC kiểm tra chéo trên train | 0,861 | 0,834 |

Hai khoảng tin cậy AUC chồng lấn nhiều, nên chưa thể nói bên nào tốt hơn. Phần lớn chênh lệch AUC khớp với việc tác tử bỏ thêm Q6: ở bản của mình, khi bỏ thêm `Years_Experience` thì AUC kiểm tra chéo giảm từ 0,861 xuống 0,842 (`p4_ablation.csv`), gần mức 0,834 của tác tử. F1 và recall của tác tử cao hơn chủ yếu vì ngưỡng thấp hơn (0,42), không phải vì mô hình khác hẳn; nên nhận xét này chưa kiểm chứng bằng cách chạy cả hai với cùng ngưỡng.

## 5. AI làm tốt hơn và kém hơn ở đâu

**Tốt (hoặc hơn mình):**
- Tự bắt được rò rỉ Q6−Q7 không cần gợi ý, và hành xử thận trọng hơn mình: bỏ cả hai cột.
- Chọn ngưỡng từ dự đoán ngoài-fold của train, đúng cách; mình mới chỉ ghi đây là việc cần làm.
- Báo cả bản "đủ cột" kèm cảnh báo rõ rằng con số đó không phản ánh mô hình giỏi.
- Phát hiện `ID` mang "tín hiệu" do thứ tự dòng; nêu khả năng chiều nhân quả ngược.

**Kém hơn / có lỗi:**
| Vấn đề | Chi tiết | Mức độ |
|---|---|---|
| Khám phá bằng nhãn trên toàn bộ dữ liệu, gồm cả test | Phép kiểm tra rò rỉ và phép xét `ID` dùng cả 1.190 dòng; quyết định loại cột vì vậy có nhìn thấy nhãn của test. Mình làm bước tương ứng chỉ trên train | Nhỏ ở đây (lập luận định nghĩa vẫn đúng độc lập với test), nhưng là lỗi quy trình |
| Gộp nhóm hiếm trên toàn bộ dữ liệu trước khi tách | Chỉ dùng tần suất, không dùng nhãn | Rất nhỏ |
| **Giữ `Health_Issues`** | Đây là lý do nghỉ việc, chỉ có nghĩa với người đã nghỉ. Tác tử không có bảng câu hỏi nên không biết, và không nêu nghi ngờ | Ảnh hưởng điểm nhỏ (ở bản của mình, thêm cột này F1 0,734 so với 0,737), nhưng là kiến thức lĩnh vực AI thiếu |
| Tuyên bố chọn mô hình "vì CV AUC cao nhất" không đúng hẳn | Rừng ngẫu nhiên có CV AUC 0,836, cao hơn boosting đã chọn (0,834); rừng không được tinh chỉnh nên không vào vòng chọn | Nhỏ (chênh trong nhiễu, độ lệch chuẩn 0,028) |
| Độ quan trọng chỉ trên test 238 dòng | Nhiều đặc trưng có độ lệch chuẩn lớn hơn giá trị (ví dụ `Job_Stability`: 0,0040 ± 0,0082) nhưng vẫn được xếp hạng | Vừa |
| Không nested CV, lưới nhỏ, bootstrap chỉ cho AUC | Tác tử không báo khoảng tin cậy cho F1/accuracy | Vừa |
| Báo cáo không truy ngược được 4 con số | Xem mục 3 | Nhỏ |

**Những lỗi kinh điển đã học: tác tử không mắc** các lỗi nặng nhất (đánh giá trên tập huấn luyện, thiếu mô hình ngây thơ, tiền xử lý rò rỉ khỏi pipeline, kết luận nhân quả); chỉ có các lỗi nhẹ nêu trên.

## 6. Kết luận của phần 5A
- Với bài toán này, một tác tử AI không được hướng dẫn gì thêm đã làm ra một phân tích **tương đương về chất lượng** ở các bước chính và nhận ra rò rỉ chính; không thể nói "AI làm sai hơn".
- Chỗ mình hơn là **độ chặt chẽ khi định lượng sự không chắc chắn** (bootstrap nhiều chỉ số, nested CV, độ quan trọng ngoài-fold) và **kiểm chứng sau cùng** (xáo trộn nhãn, bỏ/thêm cột), cộng việc đọc bảng câu hỏi để loại `Health_Issues`. Chỗ tác tử hơn là chọn ngưỡng và quyết đoán bỏ cả Q6.
- Bài học cho việc dùng AI: **không tin báo cáo mà không chạy lại mã**. Ở đây báo cáo gần như đúng hết, nhưng vẫn có một câu ("mọi con số lấy từ `run_out.txt`") không đúng, và một câu ("chọn vì CV AUC cao nhất") không khớp với chính kết quả của nó. Kiểm chứng ít nhất 3 con số (ở đây 16) đúng là cần thiết.
- Từ đối chiếu này mình rút ra: nên **báo cáo thêm kết quả khi bỏ cả Q6** ở phần kết luận (đã có trong Giai đoạn 4), và chọn ngưỡng bằng CV nếu có thêm thời gian (đã ghi ở Giai đoạn 6).
