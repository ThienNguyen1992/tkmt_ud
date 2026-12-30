# 07. Kiểm chứng và giải thích mô hình

## 1. Khoảng tin cậy bằng bootstrap

**Câu hỏi:** AUC 0,794 tính trên 1.605 người. Nếu gặp 1.605 người khác, con số sẽ dao động cỡ nào?

Ta không có thêm người, nên coi tập test như đại diện cho đám đông và rút lại từ chính nó:

1. Rút ngẫu nhiên **có lặp lại** 1.605 người từ tập test. Có người được rút hai lần, có người không được rút.
2. Tính lại AUC.
3. Lặp lại 2.000 lần.
4. Bỏ 2,5% thấp nhất và 2,5% cao nhất. Phần còn lại là khoảng tin cậy 95%: **0,771 đến 0,815**.

**Vì sao phải có lặp lại?** Rút 1.605 người không lặp lại từ 1.605 người thì lần nào cũng ra đúng những người đó, AUC không đổi.

**Hiểu thế nào cho đúng?** Đây là khoảng giá trị hợp lý cho AUC thật. Con số 95% nói về **cách làm**: nếu lặp lại cả quá trình với nhiều mẫu khác nhau, khoảng 95% số khoảng tính được sẽ chứa AUC thật.

**So sánh hai mô hình:** mỗi lần rút, chấm cả hai trên **cùng** những người đó rồi lấy hiệu. Nếu khoảng tin cậy của hiệu không chứa 0 thì có cơ sở nói một bên tốt hơn.

| So sánh | Hiệu AUC | Khoảng tin cậy 95% | Kết luận |
|---|---|---|---|
| Mô hình chọn so với một câu hỏi | +0,100 | 0,080 đến 0,120 | Không chứa 0: hơn thật |
| Mô hình của tác tử so với bài này | +0,007 | −0,003 đến +0,016 | Có chứa 0: chưa đủ bằng chứng |

"Chưa đủ bằng chứng là khác nhau" **không** có nghĩa là "giống nhau".

**Giới hạn:** mô hình được giữ nguyên, chỉ nhóm người trong tập test được rút lại. Cách tính cũng coi mọi người độc lập, trong khi GSS chọn người theo cụm địa lý. Thử rút lại theo cụm thì khoảng gần như không đổi: 0,770 đến 0,816 (đoạn 18 ở mục D3 của `VAN_DAP_D.md`).

**Trong bài:** mục 4.1 và 5.2.

## 2. Độ quan trọng hoán vị

**Câu hỏi:** mô hình dựa vào cột nào nhiều nhất?

1. Tính AUC khi dữ liệu còn nguyên.
2. **Xáo trộn một cột** giữa các người, để cột đó không còn mang thông tin. Các cột khác giữ nguyên, mô hình không học lại.
3. Tính lại AUC. **AUC giảm càng nhiều thì mô hình càng dựa vào cột đó.**

**Trong bài (mục 4.2):** mức hài lòng chung giảm 0,054, thâm niên 0,027, tuổi 0,025. Phép đo làm trên phần chưa học của mỗi fold, xáo 5 lần rồi lấy trung bình, không đụng tới test.

**Xáo cả nhóm cột cùng lúc:** nhóm cảm nhận giảm 0,184, nhóm đặc điểm công việc giảm 0,102. Cần làm thêm bước này vì khi xáo từng cột, các cột giống nhau **che lấp nhau**: xáo một cột thì cột tương tự vẫn còn, nên AUC giảm ít.

**Đừng nhầm với kiểm định hoán vị** ở Bài tập 3. Cả hai đều xáo trộn, nhưng kiểm định hoán vị xáo để xem chênh lệch giữa hai nhóm có phải do ngẫu nhiên không, còn ở đây xáo để đo mô hình cần cột đó đến đâu.

## 3. Odds và tỷ số odds

**Odds** là xác suất có chia cho xác suất không: `odds = p / (1 − p)`.

| p | 0,2 | 0,5 | 0,8 |
|---|---|---|---|
| odds | 0,25 | 1 | 4 |

Trong hồi quy logistic, khi một cột tăng 1 độ lệch chuẩn và các cột khác giữ nguyên, odds được **nhân** với `e^(hệ số)`. Số nhân đó là **tỷ số odds**.

* Lớn hơn 1: cột càng cao thì odds muốn đi càng cao.
* Nhỏ hơn 1: cột càng cao thì odds muốn đi càng thấp.

**Ví dụ:** mức hài lòng có tỷ số odds 0,598. Một người đang có p = 0,5, tức odds = 1. Hài lòng tăng 1 độ lệch chuẩn thì odds còn 0,598, tức p = 0,598 / 1,598 ≈ 0,37.

**Điểm dễ sai:** 0,598 là nhân vào **odds**, không phải nhân vào xác suất. Ở ví dụ trên, xác suất giảm từ 0,50 xuống 0,37 chứ không phải xuống 0,30.

**Hai cách đo bổ sung cho nhau:** hoán vị cho biết cột quan trọng **bao nhiêu**, tỷ số odds cho biết ảnh hưởng theo **chiều nào**.

## 4. Đa cộng tuyến và hệ số ngược dấu

**Đa cộng tuyến** là khi nhiều cột mang thông tin gần giống nhau. Lúc đó mô hình vẫn đoán tốt, nhưng **hệ số của từng cột riêng lẻ khó tin**, có khi ngược dấu.

**Trong bài:** các câu cảm nhận hay đi cùng nhau, ví dụ "tin tưởng ban quản lý" và "được tôn trọng" có tương quan hạng 0,61. Vì vậy phải xáo cả nhóm cột như ở phần 2.

**Vì sao hệ số có thể ngược với số liệu thô?** Số liệu thô so mọi người với nhau. Hệ số thì so những người **giống nhau ở các cột còn lại**. Ví dụ với câu "đủ thời gian để làm việc":

| Cách xem | Kết quả |
|---|---|
| Số liệu thô, từ mức thấp đến cao | 58%, 45%, 41%, 39% muốn đi: càng đủ thời gian càng ít muốn đi |
| Mô hình chỉ có câu này | Tỷ số odds 0,85: cùng chiều với số liệu thô |
| Thêm mức hài lòng chung | Tỷ số odds 1,08: gần như hết ảnh hưởng, hơi ngược chiều |
| Mô hình đủ 48 cột | Tỷ số odds 1,129 |

Vậy mối liên hệ thô chủ yếu đến từ mức hài lòng: người đủ thời gian thường cũng hài lòng hơn. Bài không diễn giải riêng câu này. (Hai số 0,85 và 1,08 không in trong notebook, được tính riêng.)

## 5. Phân tích lỗi theo nhóm

Điểm chung cao vẫn có thể che việc mô hình sai nhiều ở một nhóm. Bài tính riêng cho từng nhóm:

```text
Tỷ lệ bỏ sót   = số bỏ sót / số người thật sự muốn đi       (= 1 − độ nhạy)
Tỷ lệ báo nhầm = số báo nhầm / số người thật sự không muốn đi
```

Trên cả tập test: bỏ sót 119/661 = 18%, báo nhầm 353/944 = 37%.

| Nhóm | Mô hình sai kiểu gì |
|---|---|
| Từ 60 tuổi | Bỏ sót 59% (chỉ có 32 người muốn đi nên con số này dao động nhiều) |
| Rất hài lòng | Bỏ sót 48% |
| 18–29 tuổi | Báo nhầm 69% |
| Nam và nữ | Gần như nhau: bỏ sót đều 18%, báo nhầm 36% và 38% |

**Vì sao các nhóm tuổi lệch nhau?** Tỷ lệ muốn đi thật là 60% ở nhóm 18–29 và 19% ở nhóm từ 60, nhưng cả hai dùng chung ngưỡng 1/3. Người trẻ dễ vượt ngưỡng nên hay bị báo nhầm; người lớn tuổi khó vượt nên hay bị bỏ sót. Xác suất có thể đúng nghĩa ở từng nhóm mà tỷ lệ lỗi vẫn khác nhau.

**Đừng nhầm** "báo nhầm 37%" với "trong 10 người bị báo động có 4 người báo nhầm". Số đầu chia cho những người không muốn đi (353/944). Số sau chia cho những người bị báo động (353/895 = 39%).

**Trong bài:** mục 4.3.

## 6. Thử theo thời gian

Chia ngẫu nhiên thì train và test đều có người của mọi năm. Khi dùng thật, mô hình học từ quá khứ và đoán tương lai. Nếu quan hệ giữa các cột và nhãn thay đổi theo thời gian, chia ngẫu nhiên sẽ cho điểm đẹp hơn thực tế.

**Cách thử:** học từ 2002–2018, rồi đoán năm 2022.

**Kết quả (mục 4.4):** AUC 0,820, ngang khi học trộn các năm (0,819). Mô hình vẫn đoán tốt ở năm 2022, nhưng đây mới là một năm, chưa bảo đảm cho những năm sau.
