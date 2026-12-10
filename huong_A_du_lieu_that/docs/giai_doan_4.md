# Báo cáo Giai đoạn 4 (hướng A) — Kiểm chứng và giải thích

**Phạm vi:** không đổi mô hình hay lựa chọn nào của Giai đoạn 3 (Rừng ngẫu nhiên, siêu tham số mặc định, 31 đặc trưng, bỏ Q7). Tập test đã được dùng ở Giai đoạn 3 nên ở đây chỉ **đo độ chắc chắn và phân tích lỗi**, không dùng để chọn lại gì.
Lệnh chạy: `python -m src.s4_verify` (khoảng 3 phút). Kết quả ở `outputs/tables/p4_*.csv` và `outputs/figures/p4_*.png`. Script tự kiểm tra rằng mô hình đã lưu và các chỉ số tính lại khớp đúng với Giai đoạn 3.

---

## 1. Kết quả chắc chắn đến đâu?

### 1.1. Bootstrap trên test (2.000 lần lấy mẫu lại 239 dòng)
| Chỉ số | Test | CI 95% | CV trên train | CV nằm trong CI? |
|---|---:|---|---:|:-:|
| F1 (lớp Yes) | 0,656 | 0,575 – 0,728 | 0,737 | Không |
| Recall | 0,612 | 0,514 – 0,705 | 0,713 | Không |
| Precision | 0,708 | 0,612 – 0,795 | 0,764 | Có |
| ROC-AUC | 0,819 | 0,763 – 0,870 | 0,861 | Có |
| Accuracy | 0,724 | 0,665 – 0,778 | 0,780 | Không (sát biên) |
| Accuracy hơn "luôn đoán No" | +0,155 | +0,079 – +0,226 | | |

- Khoảng tin cậy **rộng** (F1 rộng 0,15) vì test chỉ có 239 dòng, trong đó 103 người `Yes`. Một con số như "F1 = 0,656" chỉ nên đọc là "khoảng 0,58 đến 0,73".
- Mô hình **hơn mô hình ngây thơ một cách chắc chắn**: khoảng tin cậy của hiệu accuracy nằm hoàn toàn trên 0.
- Xem `p4_fig2_bootstrap_ci.png`.

### 1.2. Vì sao test thấp hơn CV (câu hỏi còn mở ở Giai đoạn 3)
Bootstrap chỉ đo dao động do **tập test nhỏ**, và trung bình CV nằm ngoài khoảng ở 3/5 chỉ số, nên chưa đủ để kết luận "chỉ là nhiễu". Ba kiểm tra bổ sung (không dùng để đổi mô hình):
| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| Phân biệt dòng train với dòng test chỉ bằng đặc trưng (Rừng ngẫu nhiên, CV) | AUC = 0,448 | Không phân biệt được: hai tập cùng phân phối, không có dịch chuyển dữ liệu |
| 40 lần chia 80/20 khác nhau trên cả 1.191 dòng, cùng mô hình | F1 trung bình 0,720 (độ lệch chuẩn 0,032; khoảng 5%–95%: 0,673–0,768); AUC trung bình 0,853 | F1 của một lần chia dao động khoảng ±0,05 |
| Vị trí của test hiện tại trong 40 lần chia đó | F1 0,656 thấp hơn hoặc bằng ở 3% số lần chia; AUC 0,819 ở 5% số lần | Lần chia này thuộc nhóm "khó" |

Kết luận có giới hạn: kết quả test thấp là **khớp với một lần chia hơi kém may** (cùng phân phối, F1 trung bình qua nhiều lần chia là 0,72, gần CV 0,737), chứ chưa có bằng chứng của rò rỉ hay lỗi pipeline. Lưu ý 40 lần chia chồng lấn nhau nên không độc lập, và đây chỉ là kiểm tra đối chiếu. Tập test được chia từ Giai đoạn 1 với `random_state=42` trước khi xem bất kỳ kết quả nào nên không có chuyện chọn lần chia; mình **không chia lại hay chỉnh gì** sau khi thấy test. Con số báo cáo cuối cùng vẫn là F1 test 0,656 (CI 0,575–0,728).

## 2. Mô hình dựa vào đâu? (độ quan trọng hoán vị)

Cách làm: với mỗi fold (5 fold trên train), huấn luyện trên phần train của fold rồi xáo trộn từng đặc trưng trong phần chưa thấy của fold đó (10 lần), đo mức giảm ROC-AUC. Đối chiếu thêm bằng mô hình cuối trên test. Xem `p4_fig1_do_quan_trong.png`.

| Hạng | Đặc trưng | Giảm AUC (train, ngoài-fold) | Độ lệch chuẩn giữa fold | Giảm AUC (test) |
|---:|---|---:|---:|---:|
| 1 | `Job_Opportunities` | 0,0774 | 0,0116 | 0,0640 |
| 2 | `Years_Experience` | 0,0429 | 0,0084 | 0,0414 |
| 3 | `Job_Stability` | 0,0097 | 0,0019 | 0,0081 |
| 4 | `JobTitle` | 0,0096 | 0,0056 | 0,0120 |
| 5 | `Get_ Deserved_Promotion` | 0,0091 | 0,0055 | 0,0003 |
| 6 | `Training_programs_ During_last_three_years` | 0,0069 | 0,0039 | 0,0137 |

- **Hai đặc trưng chi phối:** `Job_Opportunities` và `Years_Experience`; các đặc trưng còn lại đều dưới 0,01. Chỉ 4/31 đặc trưng có mức giảm lớn hơn 2 độ lệch chuẩn giữa các fold, nên **thứ hạng từ hạng 3 trở xuống không đáng tin**, chỉ nên nói "hai đặc trưng đầu quan trọng nhất".
- **Hợp lý với bài toán và với Giai đoạn 2?** `Job_Opportunities` ("khi đang làm có cơ hội việc làm ở tổ chức khác không") cũng là đặc trưng liên hệ mạnh nhất ở EDA (Cramér V 0,36; tỷ lệ Yes 62% so với 26%). Tương quan hạng giữa độ quan trọng hoán vị và Cramér V của 31 đặc trưng là ρ = 0,61 (p < 0,001); giữa importance trên train và trên test là ρ = 0,57. Hai nguồn bằng chứng khá nhất quán.
- **Chưa chứng minh được nguyên nhân:** người đã rời tổ chức có thể nhớ lại và kể về cơ hội việc làm khác khác với người chưa rời (thiên lệch hồi tưởng); đây là một khả năng, chưa kiểm chứng.
- **Giới hạn của phương pháp:** khi nhiều đặc trưng tương quan với nhau (nhóm câu hỏi hài lòng, ổn định, thăng tiến), xáo trộn một cột thì cột khác bù lại, nên độ quan trọng từng cột bị **đánh giá thấp**.

## 3. Phân tích lỗi (test)

Mô hình sai **66/239 dòng**: 40 bỏ sót người `Yes` (âm tính giả) và 26 báo nhầm `Yes` (dương tính giả). Bảng đầy đủ ở `p4_errors_all.csv`, 10 ca sai chắc chắn nhất ở `p4_worst_errors.csv`.

### 3.1. Năm ca sai chắc chắn nhất
| ID | Thực tế | Xác suất mô hình cho `Yes` | `Job_Opportunities` | `Years_Experience` | `Job_Stability` | Nghề (`JobTitle`) |
|---:|---|---:|---|---|---|---|
| 42 | Yes | 0,05 | No | 16–20 năm | Yes | teacher |
| 256 | Yes | 0,07 | No | < 5 năm | Yes | dentist |
| 939 | Yes | 0,08 | No | 5–10 năm | Yes | receptionist |
| 204 | Yes | 0,19 | No | 5–10 năm | No | teacher |
| 223 | Yes | 0,19 | No | 11–15 năm | Yes | warehouse officer |

Trong 10 ca sai nhất có 9 ca bỏ sót `Yes` và 1 ca báo nhầm (ID 322, kế toán, xác suất 0,78, thực tế `No`); cả 9 ca bỏ sót đều có `Job_Opportunities = No`.

### 3.2. Vì sao mô hình sai?
Dữ liệu cho thấy mô hình dùng `Job_Opportunities` như một "cổng" gần như quyết định:
| Nhóm trên test | Số dòng | Recall (bắt được `Yes`) | Số báo nhầm `Yes` |
|---|---:|---:|---:|
| `Job_Opportunities = No` | 115 (32 người Yes) | **0,22** (7/32) | 9/83 người No |
| `Job_Opportunities = Yes` | 124 (71 người Yes) | **0,79** (56/71) | 17/53 người No (32%) |

- 25/40 ca bỏ sót có `Job_Opportunities = No`, và 17/26 ca báo nhầm có `Job_Opportunities = Yes`. Ở train, 26% người trả lời "No" ở câu này vẫn là `Yes`, nhưng các đặc trưng còn lại không đủ tách riêng họ khỏi nhóm "No" thật sự: trong các ca sai nhất, họ trả lời giống người chưa từng nghỉ ở hai đặc trưng mạnh nhất.
- Dữ liệu **không ghi lý do** thật sự khiến những người này đã nghỉ việc (cột lý do duy nhất, `Health_Issues`, đã bị loại vì rò rỉ), nên không thể giải thích sâu hơn ở mức từng cá nhân. Phần giải thích trên chỉ dựa vào mẫu hình thống kê ở bảng, không phải suy đoán về người cụ thể.
- Hệ quả khi dùng: mô hình bỏ sót nhiều (recall 0,61), nên nếu coi bỏ sót đắt hơn báo nhầm thì ngưỡng 0,5 chưa phù hợp. Tuy vậy việc chỉnh ngưỡng **không** làm ở đây vì tập test đã được dùng; nếu muốn, phải chọn ngưỡng bằng CV trên train.

## 4. Rà soát rò rỉ dữ liệu

### 4.1. Danh sách đặc trưng và quy trình
- 31 đặc trưng đều là câu trả lời khảo sát (Q1 là nhãn; Q2–Q34 mô tả tổ chức đã rời, trừ `ID`). Đã loại `ID` (mã phiếu), `Health_Issues` (lý do nghỉ việc) và Q7 (xem Giai đoạn 3). Vì tất cả là câu trả lời hồi tưởng sau sự kiện, mô hình **mô tả quan hệ**, không phải công cụ dự báo trước khi ai đó nghỉ việc.
- Quy trình: test cố định từ trước, mọi bước học tham số (điền khuyết, chuẩn hóa, one-hot, chọn mô hình, tinh chỉnh) chỉ thấy dữ liệu train/fold; test dùng một lần ở Giai đoạn 3.

### 4.2. Các phép kiểm tra (đều chạy bằng code)
| Kiểm tra | Kết quả | Kết luận |
|---|---|---|
| Quét từng đặc trưng riêng lẻ (AUC kiểm tra chéo, hồi quy logistic) | Cao nhất `Job_Opportunities` 0,683, `JobTitle` 0,677, `Sector` 0,660; thấp nhất ≈ 0,48; riêng Q7 chỉ 0,635 | Không có đặc trưng nào tự "lộ" nhãn. Q7 chỉ gây rò rỉ khi **kết hợp** với Q6 (Giai đoạn 3) |
| Xáo trộn nhãn (Giai đoạn 3) | AUC 0,511 | Pipeline không có kênh rò rỉ ngầm |
| Dòng test trùng dòng train | 1 dòng. Bỏ dòng này: F1 0,653, AUC 0,817 (so với 0,656 và 0,819) | Ảnh hưởng không đáng kể |
| Train/test cùng phân phối | AUC phân biệt 0,448 | Không có dịch chuyển |
| "Có quá đẹp không?" | Test AUC 0,82, F1 0,66, accuracy 72% | Không. Mức này phù hợp với khảo sát nhỏ, nhiễu, nhãn hồi tưởng |

### 4.3. Bỏ hoặc thêm cột nghi vấn (Rừng ngẫu nhiên, CV 5×3 trên train)
| Cấu hình | Số cột | F1 | ROC-AUC | Accuracy |
|---|---:|---:|---:|---:|
| **Mô hình chính** | 31 | **0,737** | 0,861 | 0,780 |
| Bỏ thêm `Years_Experience` | 30 | 0,708 | 0,842 | 0,753 |
| Bỏ thêm `Years_Experience` và `Age` | 29 | 0,704 | 0,836 | 0,749 |
| Thêm Q7 | 32 | 0,759 | 0,887 | 0,798 |
| Thêm `Health_Issues` | 32 | 0,734 | 0,863 | 0,779 |

- **`Years_Experience` là điểm nghi vấn chính còn lại:** đứng hạng 2 về độ quan trọng; bỏ nó thì F1 giảm 0,029 và AUC giảm 0,019 (mô hình vẫn vượt xa mô hình ngây thơ). Ở train, tỷ lệ `Yes` theo số năm kinh nghiệm: dưới 5 năm 33%, 5–10 năm 53,5%, 11–15 năm 49%, 16–20 năm 39%, 21–25 năm 35% (các nhóm trên 25 năm chỉ có 11 người). Một cách giải thích có thể: người mới đi làm chưa có nhiều thời gian để đổi chỗ làm. Đây là **giả thuyết chưa kiểm chứng**. Vì Q6 liên quan trực tiếp đến định nghĩa nhãn ("đã từng làm ở tổ chức khác"), mình **giữ** nó trong mô hình chính nhưng báo cáo kèm kết quả khi bỏ nó (F1 0,708) và không diễn giải nó như nguyên nhân.
- **`Health_Issues`:** thêm vào gần như không đổi điểm (F1 0,734, AUC 0,863). Lý do loại nó là về ngữ nghĩa (đây là lý do nghỉ việc, chỉ có nghĩa với người đã nghỉ), không phải vì nó làm điểm vọt lên.
- **Q7:** thêm vào làm F1 tăng 0,022 và AUC tăng 0,026; giữ loại.

### 4.4. Kết luận rà soát
Không còn dấu hiệu rò rỉ rõ ràng trong mô hình chính. Hai điểm cần nói thẳng khi trình bày: (1) `Years_Experience` có thể còn dính định nghĩa nhãn, đã kiểm tra độ nhạy; (2) toàn bộ đặc trưng là hồi tưởng nên chỉ có thể kết luận về **mối liên hệ**.

## 5. Tóm tắt cho phần trình bày
- Số cuối cùng: F1 test 0,656 (CI 95% 0,575–0,728), ROC-AUC 0,819 (0,763–0,870), accuracy 72,4% hơn mốc ngây thơ 15,5 điểm phần trăm (7,9–22,6).
- Mô hình dựa chủ yếu vào `Job_Opportunities` và `Years_Experience`; khớp với EDA.
- Lỗi chủ yếu là bỏ sót người `Yes` trả lời "không có cơ hội việc làm khác" (recall 0,22 ở nhóm này).
- Chênh giữa CV và test được giải thích bằng một lần chia hơi kém may (kèm kiểm tra), không phải bằng rò rỉ; nhưng đó vẫn là kết luận có giới hạn.

## 6. Việc tiếp theo
Giai đoạn 5A: giao cho một AI agent làm cùng bài và đối chiếu ≥ 3 con số (người dùng cần cung cấp ảnh chụp hoặc liên kết phiên làm việc của AI). Giai đoạn 6: kết luận, nêu giới hạn, không khẳng định nhân quả. Sau đó ghép thành `MSSV_DoAn.ipynb`.
