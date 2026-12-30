# Ôn vấn đáp hướng D: dự đoán ý định nghỉ việc (GSS)

Buổi vấn đáp khoảng 10 phút, trực tuyến: bạn trình bày khoảng 5 phút ngay trên notebook, rồi trả lời câu hỏi. Thầy có thể hỏi code, lý do các lựa chọn, hoặc yêu cầu sửa nhỏ và chạy lại tại chỗ. Tài liệu này có bốn phần:

* **D1.** Bài nói 5 phút.
* **D2.** Câu hỏi và gợi ý trả lời. Học các câu có dấu ★ trước.
* **D3.** Các yêu cầu sửa code, kèm đoạn code đã chạy thử.
* **D4.** Ô code nào làm gì, thầy dễ chỉ vào dòng nào.

Chưa chắc khái niệm nào thì xem thư mục [ly_thuyet](ly_thuyet/README.md), có ví dụ nhỏ tính tay được.

**Ba nguyên tắc khi trả lời:**

1. Trả lời thẳng bằng một câu trước, rồi mới giải thích.
2. Nói thật phần nào AI làm, phần nào bạn tự kiểm tra.
3. Không biết thì nói "em chưa kiểm tra chỗ này", rồi nói sẽ kiểm tra bằng cách nào.

## Những con số cần nhớ

| Cần nhớ | Con số |
|---|---|
| Dữ liệu | **8.025** người, **48** đặc trưng, 6 đợt từ 2002 đến 2022 |
| Chia dữ liệu | train **6.420**, test **1.605** (80/20) |
| Tỷ lệ có ý định | **41,2%**, nên luôn đoán "không" đã đúng **58,8%** |
| Mô hình được chọn | hồi quy logistic, `C = 0,0071` |
| Kết quả trên test | AUC **0,794** (khoảng tin cậy 95%: **0,771–0,815**), độ chính xác **70,6%** |
| Ở ngưỡng 1/3 | tìm được **82%** người muốn đi; trong 10 người bị báo động có khoảng **4** người báo nhầm |
| Ba cột quan trọng nhất | mức hài lòng chung, thâm niên, tuổi |
| Đoán năm 2022 từ 2002–2018 | AUC **0,820** |
| Tác tử AI | khớp **9/9** con số; AUC test **0,800** so với 0,794, chưa chắc hơn thật |

---

## D1. Bài nói 5 phút

Cột phải là lời nói mẫu. Hãy đọc to, bấm giờ (tính cả lúc chuyển mục trên màn hình) và sửa theo cách nói của bạn. Mở sẵn notebook **đã chạy xong**, đừng chạy lại trong lúc trình bày.

| Mở chỗ nào | Nói gì |
|---|---|
| **Phần 1**, bảng nhãn ở 1.1 (45 giây) | "Em chào thầy. Đề tài của em là dự đoán một người đang đi làm thuê có ý định tìm việc ở công ty khác trong 12 tháng tới hay không. Lúc đầu em đăng ký một bộ dữ liệu trên Kaggle, thầy góp ý đó là dữ liệu mô phỏng, nên em đổi sang khảo sát thật GSS của Mỹ. Bài dùng 8.025 người trong sáu đợt khảo sát từ 2002 đến 2022, với 48 đặc trưng. Nhãn là ý định do người trả lời tự nói, chưa phải việc nghỉ đã xảy ra." |
| **Phần 2**, biểu đồ 2 (45 giây) | "Bài tách riêng 20% làm tập kiểm tra trước, rồi mới khám phá trên phần còn lại. Có 31% số người thiếu ít nhất một câu trả lời, nên bài không xóa mà để pipeline điền. Mức hài lòng chung tách hai nhóm rất rõ: trong nhóm rất không hài lòng có 87,5% muốn đi, còn nhóm rất hài lòng chỉ 22,3%. Người làm càng lâu cũng càng ít muốn đi." |
| **Phần 3**, bảng 3.3 rồi ma trận nhầm lẫn ở 3.5 (75 giây) | "Bài so mô hình ngây thơ, mô hình chỉ dùng một câu hài lòng, và ba mô hình học máy, bằng kiểm tra chéo 5 phần. Boosting có AUC cao nhất nhưng chỉ hơn hồi quy logistic khoảng 0,0003, coi như ngang nhau. Theo quy tắc đặt trước, bài chọn logistic vì đơn giản và giải thích được. Trên tập kiểm tra, AUC là 0,794. Bài giả định bỏ sót một người muốn đi đắt gấp đôi báo nhầm, từ đó tính ra ngưỡng báo động là một phần ba. Ở ngưỡng này, mô hình tìm được 82% số người muốn đi, đổi lại trong 10 người bị báo động có khoảng 4 người báo nhầm." |
| **Phần 4**, biểu đồ 4.2 rồi bảng 4.4 (60 giây) | "Khoảng tin cậy 95% của AUC là từ 0,771 đến 0,815. Mô hình dựa nhiều nhất vào mức hài lòng chung, rồi tới thâm niên và tuổi, khá hợp lý. Về lỗi, mô hình hay bỏ sót người từ 60 tuổi và người rất hài lòng, và hay báo nhầm người dưới 30. Để kiểm tra rò rỉ, bài cố ý thêm một cột lộ đáp án thì AUC nhảy lên 1, còn mô hình thật chỉ khoảng 0,81. Khi học từ 2002 đến 2018 rồi đoán năm 2022, AUC vẫn là 0,82." |
| **Phần 5**, bảng 5.2 (45 giây) | "Một tác tử AI được giao cùng bài toán. Bài tính lại 9 con số nó báo cáo, cả 9 đều khớp. Khi dựng lại mô hình của nó trên dữ liệu mới, AUC là 0,800, nhỉnh hơn bài này nhưng khoảng tin cậy của phần hơn có chứa số 0. Phần hơn khi kiểm tra chéo chủ yếu đến từ cột chủng tộc, là cột bài này cố ý không dùng." |
| **Phần 6** (30 giây) | "Kết luận: mô hình đoán khá tốt, dùng được để nhìn xu hướng theo nhóm, không nên dùng để quyết định về từng người. Đây là ý định tự khai, dữ liệu của Mỹ, và chỉ là mối liên hệ chứ không phải nguyên nhân. AI hỗ trợ phần lớn code và lời văn, em đã khai trong nhật ký. Em xin hết ạ." |

---

## D2. Câu hỏi và gợi ý trả lời

### Bài toán và dữ liệu

1. ★ **Em đã sửa gì theo góp ý của thầy?**
   Em đổi từ dữ liệu mô phỏng trên Kaggle sang khảo sát thật của NORC. Tên đề tài cũng ghi rõ là "ý định nghỉ việc", vì tệp này không cho biết ai đã nghỉ thật. Vì là dữ liệu thật nên bài giữ phần kết luận cho bộ phận nhân sự, kèm giới hạn.
   - *Hỏi thêm: "Đề tài và dữ liệu mới đã được duyệt chưa?"* **Bạn tự chuẩn bị câu trả lời thật:** hỏi thầy lúc nào, thầy trả lời ra sao.
2. ★ **Nhãn lấy từ đâu, sao gộp "có thể" với "rất có thể"?**
   Nhãn lấy từ câu `TRYNEWJB`: trong năm tới, khả năng bạn chủ động tìm việc ở công ty khác là bao nhiêu. "Rất có thể" có 1.448 người, "có thể" 1.859 người, gộp lại thành nhãn 1 (41,2%). "Không hề" có 4.718 người, là nhãn 0 (58,8%). Gộp vì cả hai nhóm đầu đều đang nghĩ đến chuyện đi, và nhân sự cần biết sớm. Nếu chỉ lấy "rất có thể" thì nhãn 1 chỉ còn 17,8% và AUC kiểm tra chéo là 0,797 (đoạn 2 ở mục D3).
3. ★ **Cảm nhận và ý định do cùng một người trả lời trong một buổi. Vậy có phải rò rỉ không?**
   Không phải lộ đáp án: câu cảm nhận hỏi về hiện tại, nhãn hỏi về 12 tháng tới, và công ty có thể có các câu này nếu làm khảo sát nội bộ. Nhưng đây là một giới hạn thật. Người đang chán việc có thể chấm thấp mọi câu, nên mối liên hệ đo được có thể mạnh hơn thực tế. Mục 1.3 và 4.4 đều nói điều này.
4. ★ **Vì sao bỏ chủng tộc, giới tính, hôn nhân, nơi sinh mà vẫn giữ tuổi?**
   Bốn thông tin đầu bị bỏ để không xếp loại nhân viên theo đặc điểm cá nhân. Giới tính chỉ dùng để kiểm tra mô hình có lệch giữa nam và nữ không. Tuổi cũng nhạy cảm; bài giữ lại và đo riêng: bỏ tuổi thì AUC kiểm tra chéo chỉ giảm từ 0,8105 xuống 0,8022. Vì vậy phần kết luận khuyên bỏ tuổi khi dùng thật.
5. **Cột `trynwjbr` là gì?**
   Là cột trùng lặp với nhãn trong tệp cũ: cùng một câu trả lời, chỉ đảo số 1 và 3. Nó **không** cho biết ai đã đổi việc thật. Đưa vào mô hình là lộ đáp án. Tệp mới đã bỏ cột này; mục 4.4 tạo lại để cho thấy rò rỉ trông thế nào (AUC thành 1,000).
6. **Vì sao chỉ lấy 6 năm và bỏ người tự kinh doanh?**
   Chỉ các năm 2002, 2006, 2010, 2014, 2018 và 2022 hỏi đủ cả nhãn lẫn phần cảm nhận. Năm 2004 và 2012 có câu nhãn nhưng không có câu hài lòng; năm 2016, 2021 và 2024 không có câu nhãn. Người tự kinh doanh thì "nghỉ để sang công ty khác" không có nghĩa. Số dòng qua từng bước: 75.699 → 17.749 → 9.226 → 8.025.
7. **Sao không nộp kèm tệp dữ liệu?**
   Trang NORC cho tải công khai nhưng không ghi giấy phép cho đăng lại. Đề cho phép nộp code tải dữ liệu khi tệp lớn (tệp này khoảng 45 MB). Code còn so mã băm SHA-256 để chắc chắn đúng tệp đã phân tích.
8. **Sao chuyển từ bản 2002–2014 sang bản 2002–2022?**
   Tệp cũ chỉ tới năm 2014, có 5.079 người. Tệp mới thêm hai đợt 2018 và 2022, tức thêm 58% số người và có dữ liệu sau đại dịch. 48 cột, quy tắc chọn mô hình và ngưỡng 1/3 giữ nguyên.
   - *Hỏi thêm: "Vậy tập kiểm tra có thật sự mới không?"* Không hoàn toàn. Trong 1.605 người test có 1.015 người thuộc các đợt 2002–2014, đã được phân tích ở bản cũ. Mô hình được học lại từ đầu nên không học từ người trong test, nhưng cách làm bài đã định hình trên các đợt đó. Mục 3.5 ghi rõ điều này.

### Làm sạch và khám phá

9. ★ **Ô thiếu xử lý thế nào? Sao không xóa?**
   Có 3.337 ô thiếu trên train, chỉ 1,08% số ô nhưng rải ở 31% số người. Thiếu nhiều nhất là thu nhập, 14,5%. Xóa thì mất gần một phần ba dữ liệu. Pipeline điền trung vị cho cột số và thứ bậc, giá trị hay gặp nhất cho cột định danh. Nếu huấn luyện chỉ trên người trả lời đủ, AUC kiểm tra chéo là 0,807, không tốt hơn 0,8105 (đoạn 12 ở mục D3).
   - *Hỏi thêm: "Sao thu nhập thiếu nhiều vậy?"* Tập train có 934 người thiếu. Theo cột `rincome` của tệp gốc, 56% là "không áp dụng" (80% trong số này mới vào việc dưới 1 năm), 30% từ chối trả lời, 10% nói không biết. Cột `rincome` không nằm trong 91 cột của bài, số này được tra riêng.
10. **Vì sao phải đảo thang `K - x`?**
    GSS thường ghi 1 cho mức cao nhất, ví dụ 1 là "rất hài lòng", nên dễ đọc ngược. Đảo lại thì số lớn luôn là nhiều hơn hoặc tốt hơn. Cột thứ bậc được dùng thẳng ở dạng 1, 2, 3, tức là giả định các mức cách đều nhau.
11. **Cột `wrkgovt` năm 2022 có gì đặc biệt?**
    Từ năm 2022, câu "làm cho nhà nước hay tư nhân" được tách thành hai câu có/không. Code chỉ gộp người trả lời rõ một bên. Còn 275 người để trống rồi điền trong pipeline; trong đó 226 người trả lời "không" ở cả hai câu.
12. **Sao không dùng trọng số khảo sát?**
    Bài có thử trên tập train: tỷ lệ có ý định là 42,0% khi có trọng số, 41,2% khi không. Chênh ít nên các phần sau không dùng, cho đơn giản. Nếu mục tiêu là ước lượng tỷ lệ cho cả nước Mỹ thì phải dùng.

### Mô hình

13. ★ **AUC là gì? Sao không chọn mô hình bằng độ chính xác?**
    Lấy ngẫu nhiên một người muốn đi và một người không, AUC là xác suất mô hình xếp người muốn đi cao hơn. Ở đây là khoảng 79%, đoán mò là 50%. Độ chính xác dễ gây hiểu nhầm: luôn đoán "không" đã đúng 58,8% mà không tìm ra ai cả. AUC cũng không phụ thuộc vào ngưỡng.
14. ★ **Vì sao ngưỡng là 1/3?**
    Giả định bỏ sót đắt gấp 2 lần báo nhầm. Gọi p là xác suất muốn đi. Không báo thì thiệt hại trung bình là 2p, báo thì là 1 − p. Báo có lợi hơn khi 2p > 1 − p, tức là p > 1/3. Ở ngưỡng 0,5, độ chính xác cao hơn một chút (72,7% so với 70,6%) nhưng chi phí là 0,443, cao hơn 0,368.
    - *Hỏi thêm: "Tỷ lệ 2:1 lấy ở đâu?"* Là giả định, do AI đề xuất, không lấy từ dữ liệu. Công ty khác có thể dùng tỷ lệ khác, khi đó ngưỡng = 1 / (1 + tỷ lệ): 1:1 là 0,5; 3:1 là 0,25; 4:1 là 0,2 (đoạn 1 ở mục D3).
    - *Hỏi thêm: "Sao không dò ngưỡng tốt nhất trên dữ liệu?"* Suy từ chi phí thì không sợ khớp theo nhiễu. Thử mọi ngưỡng bằng kiểm tra chéo trên tập train, 1/3 cho chi phí 0,3665 mỗi người, không ngưỡng nào trên lưới 0,05–0,95 thấp hơn (đoạn 16 ở mục D3).
    - *Hỏi thêm: "Nói chỉ dùng theo nhóm, sao lại báo động từng người?"* Ngưỡng dùng để đánh giá và so sánh mô hình. Khi áp dụng thật thì chỉ xem tỷ lệ theo nhóm, không lập danh sách từng nhân viên. Mục 3.4 có ghi điều này.
    - *Hỏi thêm: "Công thức này cần điều kiện gì?"* Cần xác suất đúng nghĩa. Biểu đồ ở mục 3.5 cho thấy xác suất dự đoán khá khớp với tỷ lệ thật, lệch nhiều nhất khoảng 6 điểm phần trăm ở khoảng giữa.
    - *Hỏi thêm: "Sao mô hình 1 câu hỏi ra kết quả giống hệt ở hai ngưỡng?"* Câu hài lòng chỉ có 4 mức nên mô hình chỉ đưa ra 4 xác suất: 0,922; 0,775; 0,501; 0,226. Nhóm "khá hài lòng" được 0,501, vượt cả 1/3 lẫn 0,5, nên danh sách báo động không đổi.
15. ★ **Boosting có AUC cao hơn, sao lại chọn logistic?**
    Boosting 0,8109, logistic 0,8105, chỉ hơn 0,0003 (tính từ số chưa làm tròn), nhỏ hơn nhiều so với một sai số chuẩn là 0,0062. Quy tắc đặt trước khi chấm test là ngang nhau thì chọn logistic, vì đơn giản và giải thích được. Rừng ngẫu nhiên (0,808) không được tinh chỉnh; thử riêng 10 cấu hình thì cấu hình đang dùng cho AUC cao nhất (đoạn 15 ở mục D3), nên không ảnh hưởng đến lựa chọn.
    - *Hỏi thêm: "Boosting có thật sự ngang logistic không?"* Boosting nhỉnh hơn rất ít. Thử 6 lần chia fold khác trên tập train, boosting đều cao hơn, trung bình 0,0017, vẫn dưới một sai số chuẩn. Theo quy tắc đã đặt, bài chọn logistic.
    - *Hỏi thêm: "Vì sao dò ngẫu nhiên, không thử hết?"* Boosting có 5 siêu tham số, mỗi cái 5 giá trị là 3.125 tổ hợp. Bài bốc 25 tổ hợp. Logistic chỉ có `C`, thử theo lưới cũng được.
    - *Hỏi thêm: "`C = 0,0071` có phải do may không?"* Không. Các `C` từ 0,004 đến 0,03 đều cho AUC khoảng 0,810.
    - *Hỏi thêm: "275 cây gần chạm trần 299, có cần tăng không?"* Không. Giữ các tham số khác, 400 cây được 0,8112 và 600 cây được 0,8106, gần như không đổi.
16. ★ **Pipeline để làm gì?**
    Pipeline gói các bước điền ô thiếu, chuẩn hóa, mã hóa one-hot và mô hình thành một khối. Trong mỗi lần kiểm tra chéo, cả khối chỉ học từ phần huấn luyện. Nếu tính trung vị trên toàn bộ dữ liệu trước rồi mới chia, phần dùng để chấm đã góp vào trung vị đó, tức là rò rỉ.
17. **`C` là gì? Vì sao phải chuẩn hóa?**
    `C` điều khiển mức phạt hệ số lớn: `C` càng nhỏ thì phạt càng mạnh, mô hình càng đơn giản. Mức phạt tính trên độ lớn của hệ số, nên các cột phải cùng thang. Thu nhập tới hàng chục nghìn, còn câu hài lòng chỉ từ 1 đến 4; không chuẩn hóa thì phạt không công bằng.
18. ★ **Test 0,794 thấp hơn kiểm tra chéo 0,8105. Mô hình có học quá kỹ không?**
    Không có dấu hiệu rõ. AUC trên chính tập train là 0,817, chỉ cao hơn kiểm tra chéo một chút. Năm phần kiểm tra chéo dao động từ 0,79 đến 0,83, nên 0,794 vẫn nằm trong khoảng đó. Khoảng tin cậy của test cũng chứa 0,8105 (đoạn 17 ở mục D3).
    - *Hỏi thêm: "Tập test có thật sự chỉ chấm một lần không?"* Mô hình cuối chỉ chấm một lần. Trước khi hoàn thiện bài từng có lượt chạy thử trên dữ liệu 2002–2014, trong đó có 1.015 người của tập test hiện tại. Bài khai báo việc này ở cuối mục 3.5.
    - *Hỏi thêm: "Hay do cách chia may rủi?"* Chia lại 5 lần với seed khác, AUC test từ 0,798 đến 0,812 (đoạn 10 ở mục D3). Vậy con số đã báo cáo không phải do may mắn, còn hơi thấp hơn.

### Kiểm chứng và giải thích

19. ★ **Khoảng tin cậy bootstrap tính thế nào?**
    Rút ngẫu nhiên có lặp lại 1.605 người từ tập test, tính lại AUC, làm 2.000 lần, rồi lấy khoảng giữa chứa 95% kết quả: 0,771 đến 0,815. Bài cũng tính phần hơn so với mô hình một câu hỏi: +0,100, từ 0,080 đến 0,120, không chứa 0, nên 47 cột còn lại có ích. Chi phí mỗi người là 0,368, từ 0,338 đến 0,398; cận trên vẫn thấp hơn báo động tất cả (0,588).
    - *Hỏi thêm: "GSS chọn người theo cụm địa lý, khoảng này có còn đúng không?"* Em đã thử rút lại theo cụm (727 cụm trong tập test): AUC từ 0,770 đến 0,816, gần như không đổi (đoạn 18 ở mục D3).
    - *Hỏi thêm: "Khoảng tin cậy này chưa nói được điều gì?"* Mô hình được giữ nguyên, chỉ nhóm người trong tập test được rút lại. Nó chưa cho biết kết quả dao động ra sao nếu huấn luyện lại trên mẫu khác; kiểm tra chéo cho thấy một phần, với độ lệch chuẩn giữa 5 fold khoảng 0,015. Nó cũng không nói gì về người lao động ngoài nước Mỹ.
    - *Hỏi thêm: "Nói ngắn gọn, kết quả chắc chắn đến đâu?"* Khá chắc chắn. AUC có thể dao động khoảng ±0,02 nếu đổi nhóm người trong tập test, nhưng vẫn hơn rõ đoán mò, hơn mô hình một câu hỏi và hơn cách báo động tất cả.
20. ★ **Mô hình dựa vào đâu? Đo thế nào?**
    Xáo trộn một cột rồi xem AUC giảm bao nhiêu. Giảm nhiều nhất là mức hài lòng chung (0,054), thâm niên (0,027) và tuổi (0,025). Chiều thì đọc từ tỷ số odds: hài lòng tăng một độ lệch chuẩn thì odds muốn đi còn 0,598 lần. Phép đo làm trên phần dữ liệu mô hình chưa học của tập train, không đụng tới test.
    - *Hỏi thêm: "Có hợp lý với hiểu biết về bài toán không?"* Có. Trong 12 cột quan trọng nhất, 10 cột có chiều đúng như lẽ thường: hài lòng, làm lâu, lớn tuổi, việc ổn định thì ít muốn đi; dễ tìm việc khác, từng bị cho nghỉ việc, quá nhiều việc thì muốn đi nhiều hơn. Hai cột ngược lẽ thường là đủ thời gian và đủ thông tin để làm việc, xem câu 21.
21. **"Đủ thời gian làm việc" có odds 1,129, tức là đủ thời gian thì muốn đi nhiều hơn à?**
    Không. Số liệu thô đi ngược lại: từ mức thấp đến cao, tỷ lệ muốn đi là 58%, 45%, 41%, 39%. Số liệu thô so mọi người với nhau, còn hệ số so những người giống nhau ở các cột khác. Nếu mô hình chỉ có câu này, tỷ số odds là 0,85, đúng chiều số liệu thô. Thêm mức hài lòng chung vào thì thành 1,08. Tức là mối liên hệ thô chủ yếu đến từ mức hài lòng: người đủ thời gian thường cũng hài lòng hơn. Vì vậy không diễn giải riêng nó. Câu "đủ thông tin để làm việc" (odds 1,085) cũng vậy: số liệu thô là 66%, 55%, 44%, 37%; đứng một mình thì odds dưới 1, thêm mức hài lòng chung vào thì về khoảng 1.
22. ★ **Mô hình sai ở những ai?**
    Trong 10 ca sai nặng nhất, 9 ca là người muốn đi nhưng mô hình đoán ở lại. Họ đều rất hài lòng, từ 48 đến 72 tuổi, làm từ 7 đến 35 năm, và 7 trong 9 người thấy không dễ tìm việc khác. Nhìn qua phiếu trả lời thì họ rất giống người muốn ở lại, nên mô hình đoán ở lại. Lý do riêng của họ thì bảng hỏi không có. Tính trong số người muốn đi, mô hình bỏ sót 59% ở nhóm từ 60 tuổi (nhóm này chỉ có 32 người muốn đi) và 48% ở nhóm rất hài lòng. Ngược lại, nó báo nhầm 69% người 18–29 tuổi không muốn đi. Nam và nữ gần như nhau.
    - *Hỏi thêm: "Mô hình có thiên lệch không?"* Theo giới tính thì không, theo tuổi thì có. Tỷ lệ muốn đi thật khác nhau (60% ở nhóm 18–29, 19% ở nhóm từ 60) mà bài dùng chung một ngưỡng, nên người trẻ hay bị báo nhầm, người lớn tuổi hay bị bỏ sót. Xác suất trung bình của từng nhóm vẫn sát thực tế.
    - *Hỏi thêm: "Giảm lệch bằng cách nào?"* Bỏ cột tuổi. Thử bằng kiểm tra chéo trên tập train, báo nhầm nhóm 18–29 giảm từ 75% xuống 58%, bỏ sót nhóm từ 60 giảm từ 54% xuống 34%, AUC chỉ giảm khoảng 0,008. Đổi lại, báo nhầm nhóm từ 60 tăng từ 15% lên 26%: các nhóm gần nhau hơn, không phải nhóm nào cũng tốt lên (đoạn 19 ở mục D3).
    - *Hỏi thêm: "Còn theo chủng tộc?"* Mô hình không dùng cột này. Trên tập test, báo nhầm là 35% ở người da trắng, 48% ở người da đen, 42% ở nhóm khác. Tỷ lệ muốn đi thật cũng khác nhau: 36%, 55% và 54% (đoạn 20 ở mục D3).
    - *Hỏi thêm: "Lỗi nào nhiều hơn?"* Báo nhầm: 353 trong 472 lỗi, tức 75%. Đó là cái giá của ngưỡng 1/3.
23. **Đại dịch có làm mô hình hỏng không?**
    Học từ 2002 đến 2018 rồi đoán năm 2022 được AUC 0,820, ngang khi học trộn các năm (0,819). Mô hình vẫn đoán tốt ở năm 2022, nhưng đây mới là phép thử trên một năm.
    - *Hỏi thêm: "Làm sao biết bài không bị rò rỉ?"* Em rà ba chỗ. Danh sách cột: không có nhãn hay bản đảo của nhãn, cột mạnh nhất đứng một mình chỉ đạt AUC 0,708. Dữ liệu: không ai có mặt ở cả train và test (đoạn 21 ở mục D3). Quy trình: tách test trước khi làm sạch, mọi bước xử lý nằm trong pipeline. Em cũng khai báo các lượt chạy thử trước đó ở cuối mục 3.5.

### Phần 5 và cách dùng AI

24. ★ **Phần nào AI làm, phần nào em làm?**
    Trả lời thật theo `nhat_ky_ai.md`:
    - Claude (Opus 5.6) tìm và kiểm tra dữ liệu, viết phần lớn code và lời văn, và chạy tác tử ở Phần 5.
    - Antigravity (Gemini) chuyển bài sang dữ liệu 2002–2022, viết lại mục 1.1 đến 1.3 và sửa nhỏ ô tải dữ liệu.
    - Phần của bạn: chọn đề tài, yêu cầu và duyệt từng phần, và **những việc kiểm chứng bạn đã làm thật**. Trước buổi vấn đáp hãy làm ít nhất 3 việc in đậm "Bạn" trong nhật ký để có cái kể.
    - *Hỏi thêm: "AI sai ở đâu?"* Câu `assert` đầu tiên quên tính ô thiếu nên notebook dừng. Một câu nháp viết "hài lòng làm giảm tỷ lệ muốn đi", nghe như nguyên nhân. Bản cập nhật dữ liệu viết mô hình "bền vững" dù mới thử một năm. Trước khi viết notebook, AI còn chạy thử hai mô hình trên toàn bộ dữ liệu 2002–2014, gồm cả người sau này vào test; mục 3.5 có khai.
25. ★ **AI làm tốt hơn hay kém hơn bài của em? Có mắc lỗi đã học không?** (bảng ở mục 5.3)
    **Tốt hơn:** AUC trên tập test cũ của nó là 0,812, bài này chấm trên đúng những người đó được 0,798; tinh chỉnh cả 3 mô hình; tính các tỷ lệ có trọng số khảo sát. **Ngang nhau:** cùng có khoảng tin cậy bootstrap và thử trên năm chưa học. **Kém hơn:** đưa thẳng chủng tộc, giới tính, hôn nhân vào mô hình; dùng ngưỡng 0,5 hoặc ngưỡng cho F1 cao nhất thay vì suy từ chi phí; chưa kiểm tra xác suất và sai lệch theo nhóm, nhưng có tự nêu ra trong báo cáo. Nó không đánh giá trên tập huấn luyện, không để rò rỉ và có so với mô hình ngây thơ. Lỗi nhẹ: đã xem kết quả test một lần rồi mới bỏ một cột, có tự khai.
26. ★ **AUC của tác tử cao hơn, sao em không dùng mô hình của nó?**
    Trên test mới, nó được 0,800 so với 0,794, nhưng khoảng tin cậy của phần hơn là từ −0,003 đến +0,016, có chứa 0. Chi phí của nó là 0,430 ở ngưỡng 0,5 và 0,393 ở ngưỡng 1/3, còn bài này là 0,368 ở ngưỡng 1/3. Khi cùng ngưỡng 1/3 thì phần rẻ hơn của bài chưa chắc có thật, vì khoảng tin cậy là từ −0,001 đến 0,049, có chứa 0 (đoạn 24 ở mục D3). Khi thêm cột từng bậc, AUC kiểm tra chéo đi từ 0,8096 (48 cột) lên 0,8111 (thêm 29 cột không nhạy cảm), 0,8149 (thêm chủng tộc) và 0,8158 (đủ 7 cột nhạy cảm). Bậc tăng lớn nhất là chủng tộc. Không đáng để chấm điểm nhân viên theo chủng tộc.
27. **Tác tử chạy trên dữ liệu cũ, sao còn so được?**
    Mục 5.1 kiểm tra 9 con số của nó trên đúng 5.079 người của các đợt 2002–2014. Mục 5.2 dựng lại cấu hình mô hình của nó rồi cho học và chấm trên cùng train và test với bài. Nó không tự chạy và không tinh chỉnh lại trên dữ liệu mới, nên có thể chịu thiệt một chút. Con số 0,812 trong báo cáo của nó thuộc tập test khác, không đặt cạnh 0,794 để so.
    - *Hỏi thêm: "Vậy so trên đúng tập test của nó thì sao?"* Trên cùng 1.016 người, mô hình của bài được 0,798, kém 0,014, khoảng tin cậy từ 0,001 đến 0,026 (đoạn 22 ở mục D3 tính con số 0,798). Khoảng tin cậy được tính riêng: chạy lại mã của tác tử để lấy xác suất của nó, rút lại 1.016 người này 2.000 lần, mỗi lần lấy hiệu hai AUC. Tức là trên dữ liệu cũ nó nhỉnh hơn một chút, nhưng nó dùng thêm 36 cột, trong đó có chủng tộc, giới tính, hôn nhân.

### Kết luận

28. ★ **Vậy tăng mức hài lòng thì sẽ bớt người nghỉ à? Công ty nên làm gì?**
    Bài không kết luận được điều đó. Dữ liệu chỉ hỏi mỗi người một lần và không có thí nghiệm, nên chỉ thấy mối liên hệ. Công ty có thể dùng kết quả để biết nên hỏi chuyện nhóm nào trước, rồi thử thay đổi ở một nhóm và so với nhóm khác.
29. **Dùng cho công ty Việt Nam được không?**
    Chưa. Dữ liệu là của Mỹ, từ 2002 đến 2022. Muốn dùng thì phải khảo sát ở Việt Nam với cùng câu hỏi rồi chấm lại mô hình.

---

## D3. Yêu cầu sửa code tại chỗ

**Cách làm an toàn:** chạy hết notebook từ trước, rồi dán đoạn code vào **một ô mới ở cuối**. Không sửa đè lên ô cũ. Nếu thử nghiệm trên tập test, nói thêm: *"Con số này chỉ để minh họa; muốn chọn thật thì phải so bằng kiểm tra chéo trên tập train."*

**Nếu thầy muốn sửa ngay trong bài** thì sửa ở đây, rồi chạy lại từ ô đó trở xuống (khoảng 2 phút):

| Muốn đổi | Sửa ở đâu | Cẩn thận |
|---|---|---|
| Tỷ lệ tập test | `test_size=.2` ở ô chia dữ liệu, mục 1.3 | Các con số trong lời văn sẽ không còn khớp |
| Seed | `RANDOM_STATE = 42` ở ô đầu | Bảng 5.1 có thể báo "LỆCH", vì số của tác tử tính với seed 42 |
| Ngưỡng | `THRESHOLD = 1 / 3` ở ô code đầu mục 3.3 | Hàm `cost` ở mục 3.5 vẫn nhân bỏ sót với 2, phải đổi cùng |
| Số fold | `StratifiedKFold(5, ...)` ở ô code đầu mục 3.3 | Sai số chuẩn ở mục 3.5 chia cho `np.sqrt(5)`, phải đổi cùng |
| Bỏ một cột | Dùng đoạn 3, thay `satjob1` bằng tên cột đó | Xóa thẳng trong `SPEC` có thể làm hỏng các ô có nhắc tên cột |

| # | Thầy yêu cầu | Kết quả đã chạy thử |
|---|---|---|
| 1 | Đổi tỷ lệ chi phí thành 1:1, 2:1, 3:1, 4:1 | Ngưỡng 0,50 / 0,33 / 0,25 / 0,20 cho recall 0,587 / 0,820 / 0,897 / 0,938 và độ chính xác 0,727 / 0,706 / 0,640 / 0,578. Bỏ sót càng đắt thì báo động càng nhiều. |
| 2 | Chỉ lấy "rất có thể" làm nhãn 1 | Nhãn 1 còn 17,8%, AUC kiểm tra chéo 0,797 |
| 3 | Bỏ `satjob1` | AUC kiểm tra chéo từ 0,8105 xuống 0,7947; giảm ít vì các câu cảm nhận khác bù lại |
| 4 | Thêm cây quyết định | AUC 0,758, F1 0,670; kém logistic rõ |
| 5 | Dùng `class_weight="balanced"` với ngưỡng 0,5 | AUC 0,811, recall 0,730, F1 0,696; gần giống việc hạ ngưỡng |
| 6 | Dự đoán một người, rồi đổi hài lòng từ 4 xuống 1 | Xác suất từ 0,180 lên 0,633. Đây là mô hình trả lời, không phải bằng chứng về nguyên nhân |
| 7 | Tính tay recall, precision, F1, chi phí | TN=591, FP=353, FN=119, TP=542 → recall 542/661 = 0,820; precision 542/895 = 0,606; F1 0,697; chi phí (2×119+353)/1605 = 0,368 |
| 8 | Đổi `C` của logistic | 0,001 → 0,8037; 0,0071 → 0,8105; 0,1 → 0,8093; 1 → 0,8088 |
| 9 | Xáo trộn nhãn để thử quy trình | AUC 0,488, ngang tung đồng xu, nên quy trình không có dấu hiệu rò rỉ. Phép thử này không bắt được một cột tự lộ đáp án |
| 10 | Chia lại dữ liệu với seed khác | Năm lần chia cho AUC test 0,812 / 0,807 / 0,805 / 0,801 / 0,798. Hơi lạc quan, vì `C` đã được chọn trên tập train cũ |
| 11 | Đổi thành 10 fold | AUC 0,8109, gần như không đổi |
| 12 | Xóa người có ô thiếu thay vì điền | Còn 4.446 trong 6.420 người để huấn luyện, AUC 0,8072 |
| 13 | Thêm KNN | AUC 0,775, F1 0,671; kém logistic |
| 14 | Vẽ thêm một biểu đồ, ví dụ theo ca làm | Ca ngày 38,5% muốn đi, ca chiều 51,6%, ca đêm 52,0% |
| 15 | Tinh chỉnh rừng ngẫu nhiên; xem lại lượt dò boosting (khoảng 1 phút) | 10 cấu hình rừng cho AUC từ 0,8017 đến 0,8080, cao nhất là cấu hình đang dùng. Boosting mặc định đổi 31 lá thành 13 lá: 0,8047 → 0,8100. Có 16/25 tổ hợp boosting kém cao nhất không quá một sai số chuẩn |
| 16 | Thử mọi ngưỡng báo động trên tập train | Tỷ lệ 2:1: ngưỡng 1/3 cho chi phí 0,3665, thấp hơn mọi ngưỡng trên lưới (thấp nhất 0,3684 ở 0,31). Trong 422 người được báo 0,33–0,38, có 33,6% muốn đi thật |
| 17 | Kiểm tra có học quá kỹ không | AUC trên train 0,8167; 5 fold từ 0,7905 đến 0,8299, trung bình 0,8105; test 0,7937 |
| 18 | Tính khoảng tin cậy theo cụm địa lý | 727 cụm; AUC từ 0,770 đến 0,816, gần như giống cách rút từng người |
| 19 | Bỏ cột tuổi có giảm lệch giữa các nhóm tuổi không | Trên tập train: báo nhầm nhóm 18–29 từ 74,6% xuống 57,8%; bỏ sót nhóm từ 60 từ 54,0% xuống 34,1%; AUC từ 0,810 xuống 0,802 |
| 20 | Sai số theo chủng tộc (chạy sau ô phân tích lỗi ở mục 4.3) | Báo nhầm: da trắng 35%, da đen 48%, khác 42% |
| 21 | Rà rò rỉ: từng cột đứng một mình, người trùng giữa train và test | Cột mạnh nhất là mức hài lòng chung, AUC 0,708; không ai trùng |
| 22 | Chấm mô hình của bài trên tập test cũ của tác tử (chạy sau ô ở mục 5.1) | 1.016 người, ngưỡng 0,5: AUC 0,798, độ chính xác 72,2%, recall 56,2%, F1 0,624 |
| 23 | Tinh chỉnh giúp tăng ở mấy fold; thay tuổi ở ca báo nhầm nặng nhất (chạy sau ô phân tích lỗi ở mục 4.3) | Boosting tăng ở 5/5 fold, logistic ở 4/5 fold. Thay tuổi từ 25 đến 80 thì xác suất giảm từ 0,955 xuống 0,827, vẫn vượt xa ngưỡng |
| 24 | Chi phí của mô hình tác tử ở hai ngưỡng (chạy sau ô ở mục 5.2) | Ngưỡng 0,5: 0,430; ngưỡng 1/3: 0,393. Hơn chi phí của bài ở ngưỡng 1/3 là 0,024, khoảng tin cậy từ −0,001 đến 0,049 |

```python
# D3.1 — Đổi tỷ lệ chi phí bỏ sót / báo nhầm
for ratio in [1, 2, 3, 4]:
    thr = 1 / (1 + ratio)
    k = (p_test >= thr).astype(int)
    c_val = (ratio * ((k == 0) & (y_test == 1)).sum() + ((k == 1) & (y_test == 0)).sum()) / len(y_test)
    print(f"cost {ratio}:1 (thr={thr:.2f}):", {m: round(v, 3) for m, v in scores(y_test, p_test, thr).items()}, "cost=", round(c_val, 3))

# D3.2 — Chỉ dùng mã 1 ("rất có thể") làm nhãn dương
y_strict = (raw["trynewjb"] == 1).astype(int)
aucs_s = [roc_auc_score(y_strict.loc[idx_train].iloc[b], clone(final).fit(X_train[FEATS].iloc[a], y_strict.loc[idx_train].iloc[a]).predict_proba(X_train[FEATS].iloc[b])[:, 1])
          for a, b in cv.split(X_train, y_strict.loc[idx_train])]
print(f"Tỷ lệ mã 1: {y_strict.loc[idx_train].mean():.1%} | CV AUC: {np.mean(aucs_s):.3f}")

# D3.3 — Bỏ satjob1
no_sat = [f for f in FEATS if f != "satjob1"]
print("Bỏ satjob1:", cv_eval(make_pipeline(clone(final[-1]), no_sat), no_sat).mean().round(4).to_dict())

# D3.4 — Thêm DecisionTreeClassifier
from sklearn.tree import DecisionTreeClassifier
print("DT(4):", cv_eval(make_pipeline(DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE), FEATS), FEATS).mean().round(3).to_dict())

# D3.5 — Logistic class_weight='balanced' ngưỡng 0.5
print("Balanced thr=0.5:", cv_eval(make_pipeline(LogisticRegression(C=0.0071, class_weight="balanced", max_iter=2000), FEATS), FEATS, thr=0.5).mean().round(3).to_dict())

# D3.6 — Dự đoán 1 người & đổi satjob1 4 -> 1
nguoi = X_test.loc[X_test["satjob1"] == 4].iloc[[0]].copy()
print("satjob1=4:", round(final.predict_proba(nguoi[FEATS])[0, 1], 3))
nguoi["satjob1"] = 1.0
print("satjob1=1:", round(final.predict_proba(nguoi[FEATS])[0, 1], 3))

# D3.7 — Tính tay từ ma trận nhầm lẫn ngưỡng 1/3
tn, fp, fn, tp = confusion_matrix(y_test, (p_test >= 1/3).astype(int)).ravel()
print(f"TN={tn}, FP={fp}, FN={fn}, TP={tp} | rec={tp/(tp+fn):.3f}, prec={tp/(tp+fp):.3f}, F1={2*tp/(2*tp+fp+fn):.3f}, cost={(2*fn+fp)/len(y_test):.3f}")

# D3.8 — Đổi C của Logistic
for C in [0.001, 0.0071, 0.1, 1.0]:
    print(f"C={C}: CV AUC={cv_eval(make_pipeline(LogisticRegression(C=C, max_iter=2000), FEATS), FEATS)['AUC'].mean():.4f}")

# D3.9 — Xáo trộn nhãn trên train
rng = np.random.default_rng(RANDOM_STATE)
y_sh = y_train.to_numpy()[rng.permutation(len(y_train))]
aucs_sh = [roc_auc_score(y_sh[b], clone(final).fit(X_train[FEATS].iloc[a], y_sh[a]).predict_proba(X_train[FEATS].iloc[b])[:, 1])
           for a, b in cv.split(X_train, y_sh)]
print("Xáo nhãn CV AUC:", round(np.mean(aucs_sh), 3))

# D3.10 — Chia lại dữ liệu với seed khác
for s in range(5):
    a, b = train_test_split(raw.index, test_size=.2, random_state=s, stratify=raw["year"].astype(int).astype(str) + "_" + y_all.astype(str))
    print(f"seed={s}: AUC test = {roc_auc_score(y_all[b], clone(final).fit(X.loc[a, FEATS], y_all[a]).predict_proba(X.loc[b, FEATS])[:, 1]):.3f}")

# D3.11 — Kiểm tra chéo 10 fold
from sklearn.model_selection import cross_val_score
a10 = cross_val_score(final, X_train[FEATS], y_train, cv=StratifiedKFold(10, shuffle=True, random_state=RANDOM_STATE), scoring="roc_auc")
print(f"10-fold: {a10.mean():.4f} ± {a10.std(ddof=1):.4f}")

# D3.12 — Huấn luyện chỉ trên người trả lời đủ (vẫn chấm trên mọi người của fold)
full = X_train[FEATS].notna().all(axis=1).to_numpy(); aucs = []
for a, b in cv.split(X_train, y_train):
    a = a[full[a]]
    aucs.append(roc_auc_score(y_train.iloc[b], clone(final).fit(X_train[FEATS].iloc[a], y_train.iloc[a]).predict_proba(X_train[FEATS].iloc[b])[:, 1]))
print(f"Còn {full.sum()} / {len(full)} người đủ mọi ô | CV AUC: {np.mean(aucs):.4f}")

# D3.13 — Thêm KNN
from sklearn.neighbors import KNeighborsClassifier
print("KNN(50):", cv_eval(make_pipeline(KNeighborsClassifier(50), FEATS), FEATS).mean().round(3).to_dict())

# D3.14 — Vẽ nhanh một biểu đồ mới: tỷ lệ có ý định theo ca làm
t_ca = y_train.groupby(X_train["wrksched"].map({1: "ngày", 2: "chiều", 3: "đêm", 4: "ca tách", 5: "thất thường", 6: "xoay ca"})).agg(["mean", "size"]).sort_values("mean")
t_ca["mean"].plot.barh(color=BLUE, title="Tỷ lệ có ý định đổi việc theo ca làm (train)"); plt.axvline(y_train.mean(), color="#444", ls="--"); plt.show()
print(t_ca.round(3))

# D3.15 — Tinh chỉnh rừng ngẫu nhiên và xem lại lượt dò boosting (khoảng 1 phút)
for mf in ["sqrt", .3]:
    for leaf in [1, 5, 10, 20, 40]:
        rf = RandomForestClassifier(300, min_samples_leaf=leaf, max_features=mf, n_jobs=-1, random_state=RANDOM_STATE)
        print(f"rừng: max_features={mf}, mỗi lá ít nhất {leaf} người -> AUC", round(cv_eval(make_pipeline(rf, ALL), ALL)["AUC"].mean(), 4))
for leaves in [31, 13, 5]:
    hgb = HistGradientBoostingClassifier(max_leaf_nodes=leaves, random_state=RANDOM_STATE)
    print(f"boosting mặc định, chỉ đổi số lá = {leaves} -> AUC", round(cv_eval(make_pipeline(hgb, ALL), ALL)["AUC"].mean(), 4))
auc25 = searches["Boosting"].cv_results_["mean_test_score"]
print("Tổ hợp boosting kém cao nhất không quá 1 sai số chuẩn:", (auc25 >= auc25.max() - se).sum(), "/", len(auc25))
print(pd.DataFrame(searches["Logistic"].cv_results_)[["param_model__C", "mean_test_score"]].astype(float).sort_values("param_model__C").round(4).to_string(index=False))

# D3.16 — Thử mọi ngưỡng trên tập train (p_mix là xác suất ngoài fold, tính ở mục 4.4)
def cost_cv(thr, ratio=2):
    return (ratio * ((p_mix < thr) & (y_train == 1)) + ((p_mix >= thr) & (y_train == 0))).mean()
for ratio in [1, 2, 3, 4]:
    best_thr = min(np.arange(.05, .96, .01), key=lambda thr: cost_cv(thr, ratio))
    print(f"{ratio}:1 | ngưỡng theo công thức {1 / (1 + ratio):.3f} -> chi phí {cost_cv(1 / (1 + ratio), ratio):.4f} | dò được {best_thr:.2f} -> {cost_cv(best_thr, ratio):.4f}")
near = (p_mix >= .33) & (p_mix < .38)
print("Được báo 0,33–0,38:", near.sum(), "người, tỷ lệ muốn đi thật", round(y_train[near].mean(), 3))

# D3.17 — Có học quá kỹ không: so AUC trên train, từng fold và test
print("Train:", round(roc_auc_score(y_train, final.predict_proba(X_train[FEATS])[:, 1]), 4))
print("5 fold:", cv_res[FINAL]["AUC"].round(4).tolist(), "| trung bình", round(cv_res[FINAL]["AUC"].mean(), 4))
print("Test:", round(roc_auc_score(y_test, p_test), 4))

# D3.18 — Bootstrap theo cụm địa lý: rút lại cả cụm thay vì từng người (nạp thêm vstrat, vpsu)
with zipfile.ZipFile(DATA_PATH) as z:
    cluster = pd.read_stata(io.BytesIO(z.read(DTA_MEMBER)), columns=["year", "id", "vstrat", "vpsu"], convert_categoricals=False)
who = raw.loc[y_test.index, ["year", "id"]].astype(int).merge(cluster.astype({"year": int, "id": int}), on=["year", "id"], how="left")
groups = list(who.groupby(["year", "vstrat", "vpsu"]).indices.values())
rng, label, auc_cluster = np.random.default_rng(RANDOM_STATE), y_test.to_numpy(), []
for _ in range(2000):
    i = np.concatenate([groups[j] for j in rng.integers(0, len(groups), len(groups))])
    auc_cluster.append(roc_auc_score(label[i], p_test[i]))
print(len(groups), "cụm | khoảng tin cậy 95% của AUC:", np.quantile(auc_cluster, [.025, .975]).round(3).tolist())

# D3.19 — Bỏ cột tuổi có giảm lệch giữa các nhóm tuổi không? (chỉ dùng tập train)
age_group = pd.cut(X_train["age"], [17, 29, 44, 59, 90], labels=["18–29", "30–44", "45–59", "Từ 60"])
for name, feats in {"Đủ cột": FEATS, "Bỏ cột tuổi": [c for c in FEATS if c != "age"]}.items():
    oof = cross_val_predict(make_pipeline(clone(final[-1]), feats), X_train[feats], y_train, cv=cv, method="predict_proba")[:, 1]
    alarm = pd.Series(oof >= THRESHOLD, index=X_train.index)
    print(name, "| AUC", round(roc_auc_score(y_train, oof), 3))
    print(pd.DataFrame({"Báo nhầm": alarm[y_train == 0].groupby(age_group, observed=True).mean(),
                        "Bỏ sót": 1 - alarm[y_train == 1].groupby(age_group, observed=True).mean()}).round(3))

# D3.20 — Sai số theo chủng tộc (chỉ để kiểm tra, mô hình không dùng cột này)
e["Chủng tộc"] = raw.loc[idx_test, "race"].map({1: "Da trắng", 2: "Da đen", 3: "Khác"})
print(e.groupby("Chủng tộc")[["Thật", "Đoán", "p"]].apply(seg).round(2).to_string())

# D3.21 — Rà rò rỉ: từng cột đứng một mình mạnh đến đâu, có ai trùng giữa train và test không
single = {}
for c in [c for c in FEATS if c not in ("wrkstat", "wrkgovt", "wrktype", "wrksched")]:
    ok = X_train[c].notna(); a = roc_auc_score(y_train[ok], X_train.loc[ok, c]); single[c] = max(a, 1 - a)
print("5 cột mạnh nhất khi đứng một mình:", pd.Series(single).nlargest(5).round(3).to_dict())
who = raw[["year", "id"]].astype(int).apply(tuple, axis=1)
print("Người có cả ở train và test:", len(set(who[X_train.index]) & set(who[X_test.index])))
print("Phiếu test giống hệt một phiếu train:", len(X_test[FEATS].drop_duplicates().merge(X_train[FEATS].drop_duplicates())))
print("Tỷ lệ muốn đi theo mức 'đủ thông tin', từ thấp đến cao:", y_train.groupby(X_train["haveinfo"]).mean().round(2).tolist())

# D3.22 — Chấm mô hình của bài trên đúng tập test cũ của tác tử (chạy sau ô ở mục 5.1)
model_old = clone(final).fit(X_old.loc[i_tr_old, FEATS], y_old.loc[i_tr_old])
p_old = model_old.predict_proba(X_old.loc[i_te_old, FEATS])[:, 1]
print(len(i_te_old), "người, ngưỡng 0,5:", {k: round(float(v), 3) for k, v in scores(y_old.loc[i_te_old], p_old, .5).items()})

# D3.23 — Tinh chỉnh giúp tăng ở mấy fold; thay tuổi ở ca báo nhầm nặng nhất (chạy sau ô phân tích lỗi ở mục 4.3)
for name in ["Boosting", "Logistic"]:
    gain = cv_res[(name + " (tinh chỉnh)", "Cả hai")]["AUC"] - cv_res[(name, "Cả hai")]["AUC"]
    print(name, "| AUC tăng ở", (gain > 0).sum(), "/ 5 fold:", gain.round(4).tolist())
worst = e[e["Thật"] == 0]["p"].idxmax()
print("Xác suất khi thay tuổi:", {a: round(float(final.predict_proba(X_test.loc[[worst], FEATS].assign(age=a))[0, 1]), 3) for a in [25, 40, 55, 70, 80]})

# D3.24 — Chi phí của mô hình tác tử ở hai ngưỡng (chạy sau ô ở mục 5.2)
k_ai = (p_ai >= THRESHOLD).astype(int); rng = np.random.default_rng(RANDOM_STATE); gap_cost = []
for _ in range(2000):
    i = rng.integers(0, len(t), len(t)); gap_cost.append(cost(k_ai[i], t[i]) - cost(k_test[i], t[i]))
print("Tác tử, ngưỡng 0,5:", round(cost((p_ai >= .5).astype(int)), 3), "| ngưỡng 1/3:", round(cost(k_ai), 3), "| bài này, ngưỡng 1/3:", round(cost(k_test), 3))
print("Tác tử tốn hơn ở cùng ngưỡng 1/3:", round(cost(k_ai) - cost(k_test), 3), "khoảng tin cậy 95%:", np.quantile(gap_cost, [.025, .975]).round(3).tolist())
```

---

## D4. Ô code nào làm gì

Bảng này chỉ nêu những dòng thầy dễ chỉ vào. Muốn hiểu từng dòng thì xem `giai_thich_tung_dong_D.ipynb`.

| Mục | Dòng dễ bị hỏi | Trả lời |
|---|---|---|
| 1.2 | `pd.read_stata(..., columns=NEED_COLS)` | Tệp gốc có 6.943 cột; chỉ đọc 91 cột cần dùng cho nhẹ bộ nhớ |
| 1.3 | `stratify=năm + "_" + nhãn` | Giữ tỷ lệ nhãn và tỷ lệ từng năm giống nhau ở train và test |
| 2.1 | `v.mask(v.isin(miss))` trong `clean()` | Đổi mã 8, 9, 98, 99 thành ô thiếu. Tệp mới không còn mã này, giữ lại để đề phòng |
| 2.1 | các dòng `assert` | Tự kiểm tra sau làm sạch: số dòng, số ô thiếu, thang đo, chiều đảo. Sai thì notebook dừng ngay |
| 3.3 | `ColumnTransformer` trong `make_pipeline` | Xử lý riêng hai loại cột: 44 cột số, thứ bậc, nhị phân và 4 cột định danh. Sau one-hot thành 60 cột |
| 3.3 | `handle_unknown="ignore"` | Gặp giá trị chưa từng thấy lúc huấn luyện thì cho toàn số 0, không báo lỗi |
| 3.3 | `clone(pipe).fit(...)` trong `cv_eval` | Mỗi fold dùng một bản mới chưa học gì, nên fold trước không ảnh hưởng fold sau |
| 3.3 | `loguniform(1e-3, 10)` | Thử `C` đều theo cấp số nhân, từ 0,001 đến 10, vì `C` thay đổi theo bậc |
| 3.5 | `FINAL = logit if auc[logit] >= auc[best] - se else best` | Quy tắc đặt trước: logistic kém không quá một sai số chuẩn thì chọn logistic |
| 4.1 | `rng.integers(0, len(t), len(t))` | Rút có lặp lại 1.605 người từ tập test cho mỗi vòng bootstrap |
| 4.2 | `W[cols] = V[cols].to_numpy()[rng.permutation(len(V))]` | Xáo thứ tự cột đó giữa các người, rồi đo AUC giảm bao nhiêu |
| 4.4 | `clone(final).fit(X_train[FEATS][~is22], ...)` | Học trên mọi năm trừ 2022, rồi đoán năm 2022 |
| 5.2 | `sets = {...}` | Bốn bộ cột tăng dần, để biết phần AUC hơn đến từ cột nào |

---

## Việc cần làm trước buổi vấn đáp

1. **Mở notebook, *Restart & Run All*, rồi lưu lại** (khoảng 2 phút, cần khoảng 2 GB RAM trống). Kiểm tra đủ bảng và 7 biểu đồ.
2. Đổi tên tệp nộp thành `23810017_DoAn.ipynb`.
3. Để sẵn `data/GSS_stata.zip` để không phụ thuộc mạng, và `data/stata_qwl.zip` để mục 5.1 in đủ dòng kiểm tra.
4. Mở sẵn `nhat_ky_ai.md` và `docs/agent_5a/ban_ghi_tac_tu.md`.
5. Nói thử bài 5 phút, bấm giờ. Tự dán và chạy ít nhất 3 đoạn code ở mục D3.
6. Tự làm và ghi lại ít nhất 3 việc in đậm "Bạn" trong nhật ký.

**Ba câu dễ nói sai:**

* Không nói "nghỉ việc", hãy nói "**có ý định** tìm việc khác trong 12 tháng tới".
* Không nói "hài lòng **làm giảm** nghỉ việc", hãy nói "người hài lòng **ít có** ý định đi hơn".
* Không nói tác tử AI đã chạy trên dữ liệu 2002–2022.
