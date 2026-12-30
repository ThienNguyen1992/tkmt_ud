# 05. Độ đo và ngưỡng báo động

## 1. Ma trận nhầm lẫn

So điều mô hình đoán với sự thật, ta có bốn trường hợp. Đây là kết quả thật trên 1.605 người của tập test, ở ngưỡng 1/3:

| | Đoán: không | Đoán: có ý định |
|---|---|---|
| **Thật: không** | 591 (đúng, TN) | 353 (**báo nhầm**, FP) |
| **Thật: có ý định** | 119 (**bỏ sót**, FN) | 542 (đúng, TP) |

Mọi độ đo ở mục 2 đều tính từ bốn con số này.

## 2. Bốn độ đo phụ thuộc ngưỡng

| Độ đo | Trả lời câu hỏi | Cách tính | Kết quả |
|---|---|---|---|
| **Độ chính xác** (accuracy) | Đoán đúng bao nhiêu trên tất cả mọi người? | (591 + 542) / 1605 | 70,6% |
| **Độ nhạy** (recall) | Trong số người muốn đi, tìm ra bao nhiêu? | 542 / (542 + 119) | 82,0% |
| **Độ chuẩn xác** (precision) | Trong số người bị báo động, bao nhiêu người đúng là muốn đi? | 542 / (542 + 353) | 60,6% |
| **F1** | Độ nhạy và độ chuẩn xác có cùng cao không? | 2 × 0,820 × 0,606 / (0,820 + 0,606) | 0,697 |

**Mẹo nhớ:** độ nhạy chia cho số người **thật sự** muốn đi, độ chuẩn xác chia cho số người **bị báo động**.

**Vì sao không chỉ nhìn độ chính xác?** Luôn đoán "không" đã đúng 58,8% mà độ nhạy bằng 0.

**Đánh đổi:** hạ ngưỡng thì báo động nhiều hơn. Độ nhạy tăng, còn độ chuẩn xác thường giảm.

## 3. AUC

**AUC là xác suất mô hình xếp một người muốn đi cao hơn một người không muốn đi**, khi lấy ngẫu nhiên mỗi loại một người.

**Ví dụ:** hai người muốn đi có xác suất 0,8 và 0,4. Ba người không muốn đi có 0,5; 0,2; 0,1. Có 2 × 3 = 6 cặp.

```text
0,8 lớn hơn cả 0,5; 0,2; 0,1        → đúng 3 cặp
0,4 lớn hơn 0,2; 0,1, nhỏ hơn 0,5   → đúng 2 cặp
AUC = 5/6 ≈ 0,83
```

Hai người bằng điểm thì tính nửa cặp.

* AUC = 0,5 là xếp như đoán mò; AUC = 1 là xếp đúng hoàn toàn.
* AUC không phụ thuộc vào ngưỡng, vì nó chỉ nhìn thứ tự.
* AUC **không phải** tỷ lệ đoán đúng. AUC 0,794 không có nghĩa là đoán đúng 79,4% số người.

**Trong bài:** AUC dùng để chọn mô hình (mục 3.4). Các độ đo phụ thuộc ngưỡng chỉ báo cáo kèm.

## 4. Ngưỡng suy ra từ chi phí

Mô hình đưa ra xác suất p, còn báo động hay không là do ngưỡng. Ngưỡng 0,5 chỉ hợp lý khi hai loại sai thiệt hại như nhau.

**Bài giả định** bỏ sót thiệt hại gấp 2 lần báo nhầm. Với một người có xác suất muốn đi là p:

```text
Không báo động: thiệt hại trung bình = 2 × p         (nếu người đó đi thật)
Báo động:       thiệt hại trung bình = 1 × (1 − p)   (nếu người đó không đi)

Báo động có lợi hơn khi  2p > 1 − p,  tức là  p > 1/3
```

**Thử số:**

* p = 0,4: không báo mất 0,8, báo mất 0,6, nên **báo**, dù p dưới 0,5.
* p = 0,2: không báo mất 0,4, báo mất 0,8, nên **không báo**.

**Tổng quát:** nếu bỏ sót đắt gấp r lần báo nhầm thì ngưỡng là `1 / (1 + r)`. Với r = 1 ngưỡng là 0,5; với r = 3 ngưỡng là 0,25.

**Chi phí trung bình mỗi người** trên tập test:

```text
(2 × số bỏ sót + 1 × số báo nhầm) / số người = (2 × 119 + 353) / 1605 = 0,368
```

| Cách làm | Chi phí mỗi người |
|---|---|
| Mô hình, ngưỡng 1/3 | **0,368** |
| Mô hình, ngưỡng 0,5 | 0,443 |
| Báo động tất cả | 0,588 |
| Không báo động ai | 0,824 |

## 5. Xác suất có đúng nghĩa không?

Ngưỡng 1/3 chỉ hợp lý nếu xác suất **đúng nghĩa**: trong số những người được cho xác suất khoảng 0,6, phải có khoảng 60% thật sự muốn đi. Tính chất này gọi là **hiệu chỉnh tốt** (calibration).

**Cách kiểm tra:** xếp người theo xác suất dự đoán, chia thành 8 nhóm đông bằng nhau, rồi so xác suất trung bình của mỗi nhóm với tỷ lệ muốn đi thật. Điểm càng gần đường chéo thì càng tốt.

**AUC cao chưa chắc xác suất đúng nghĩa.** Nếu chia đôi mọi xác suất, thứ tự không đổi nên AUC giữ nguyên, nhưng xác suất đã sai.

**Trong bài:** hình bên phải ở mục 3.5, các điểm nằm gần đường chéo.
