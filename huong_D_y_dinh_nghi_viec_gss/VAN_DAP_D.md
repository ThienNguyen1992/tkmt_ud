# Ôn vấn đáp & sửa code tại chỗ — Hướng D: GSS Quality of Worklife (Phân lớp)

> Đủ **2 việc thầy sẽ hỏi trong buổi vấn đáp (~10 phút)**:
> 1. **Hỏi đáp về cách làm** (mục D1–D2): dữ liệu, code/pipeline, mô hình, kiểm chứng, **cách dùng AI** (bám sát `nhat_ky_ai.md` và bằng chứng `docs/agent_5a/`).
> 2. **Yêu cầu sửa code trực tiếp** (mục D3): kiểu yêu cầu hay gặp, **sửa ở biến/ô nào**, đoạn code copy chạy ngay và kết quả đã chạy thử.
>
> **Nguyên tắc vàng khi trả lời:** nói đúng bản chất dữ liệu, **không nói quá phần mình tự làm** (khai trung thực dùng AI ở đâu, kiểm chứng lại thế nào), và **không chọn siêu tham số/ngưỡng trên tập test** rồi coi đó là kết quả chính.

---

## Tóm tắt nhanh

| Tiêu chí | Hướng D |
|---|---|
| **Notebook chính** | `huong_D_y_dinh_nghi_viec_gss/MSSV_DoAn.ipynb` |
| **Bài toán** | Phân lớp nhị phân (`0/1`) |
| **Quy mô sau lọc** | `75.699 × 6.943` → `8.025 × 48` (train 6.420 / test 1.605) |
| **Nhãn đo cái gì?** | **Ý định tự khai** 12 tháng tới (`1+2 -> 1` 41,2% / `3 -> 0` 58,8%) |
| **Cách chia dữ liệu** | 80/20 phân tầng theo `(năm, nhãn)` (`seed=42`) |
| **Mô hình được chọn** | `LogisticRegression(C=0.0071)` (48 đặc trưng, bỏ cột nhạy cảm) |
| **Độ đo chính** | **AUC** (kèm chi phí ở ngưỡng `1/3`) |
| **Kết quả test** | AUC **0,794** \| F1 **0,697** \| Acc **70,6%** (mốc 58,8%) \| chi phí **0,368** |
| **Điểm ăn tiền nhất** | Dữ liệu thật tới **2022**, **học 2002–2018 đoán được năm 2022** (AUC `0,820`), **ngưỡng chi phí `1/3`**, cho thấy **phần AUC hơn của tác tử AI chủ yếu đến từ cột chủng tộc** |
| **Thời gian chạy lại** | ~2 phút |

---

*(Chạy từ `huong_D_y_dinh_nghi_viec_gss/MSSV_DoAn.ipynb`, toàn bộ chạy lại mất ~2 phút.)*

## D1. Khung trình bày 5 phút trên notebook

| Phút | Mở mục nào | Nói 1–2 câu + con số chính |
|---|---|---|
| 0–0,5 | Ô đầu & Phần 1 | Dữ liệu thật GSS của NORC (Mỹ), lọc 6 đợt có phần QWL (`2002, 2006, 2010, 2014, 2018, 2022`) → **8.025 người đi làm thuê × 48 đặc trưng**; không đăng lại tệp (kèm code tự tải). Nhãn `trynewjb` gộp mã `1+2 -> 1` (**41,2%**), mã `3 -> 0` (**58,8%**) — là **ý định**, chưa phải nghỉ thật. |
| 0,5–1,3 | Phần 2 (2.1 → 2.3) | **3.337 ô thiếu** (1,08% số ô) nhưng rải trên **31% số người**, nên để pipeline điền chứ không xóa dòng; đảo thang `K - x` cho cùng chiều. `satjob1` tách mạnh nhất (87,5% vs 22,3%), sau đó là thâm niên, tự hào về nơi làm việc, việc làm ổn định. |
| 1,3–2,3 | Phần 3 (3.1 → 3.5) | Ngưỡng **`1/3`** suy ra từ giả định bỏ sót đắt gấp 2 báo nhầm. Mốc 1 câu hài lòng (`0,708`) gần ngang 16 cột đặc điểm công việc (`0,712`); dùng cả 48 cột lên `0,809`. Boosting tinh chỉnh cao nhất (`0,8109`) nhưng **Logistic tinh chỉnh (`C=0,0071`)** chỉ kém `0,0004`, dưới 1 sai số chuẩn (`0,0062`), nên **theo quy tắc đặt trước chọn Logistic**: test AUC **0,794**, F1 **0,697**, recall **82,0%**, chi phí **0,368** (vs `0,443` ở `0,5`). |
| 2,3–3,5 | Phần 4 (4.1 → 4.4) | Bootstrap AUC `0,771–0,815` (hơn mốc 1 câu `+0,100`). Xáo cả nhóm cảm nhận giảm `0,184` (gần gấp đôi đặc điểm công việc `0,102`). Bỏ `age` chỉ giảm `0,8105 → 0,8022`. Cố ý thêm bản đảo của nhãn → `1,000` (rò rỉ trông như thế nào); **học 2002–2018 đoán 2022 đạt `0,820`**. |
| 3,5–4,3 | Phần 5A | Tác tử chạy trên bản cũ 2002–2014: kiểm chứng **9/9** số. Dựng lại mô hình của nó trên dữ liệu mới: AUC test `0,800` so với `0,794`; CI chênh `[-0,003; +0,016]` có chứa 0, chi phí cao hơn (`0,393` vs `0,368`). **Phần hơn khi kiểm tra chéo chủ yếu đến từ cột chủng tộc.** |
| 4,3–5 | Phần 6 | Dùng ở mức **nhóm**, **không** chấm điểm cá nhân (báo nhầm 4/10 người bị gắn cờ). Dữ liệu không có phòng ban nên muốn dùng ở mức đó phải thử lại; khi dùng thật nên bỏ cột tuổi. Giới hạn: ý định tự khai, nước Mỹ 2002–2022, mỗi người hỏi một lần. |

## D2. Câu hỏi vấn đáp & gợi ý trả lời (Hướng D)

### Dữ liệu & Câu hỏi
1. **Nhãn `TRYNEWJB` gốc có những giá trị nào, sao gộp `1, 1, 0`?**
   Mã `1` (*Very likely* — 1.448 người, `18,0%`), mã `2` (*Somewhat likely* — 1.859 người, `23,2%`) → gộp thành **`1`** (`3.307` người, `41,2%`); mã `3` (*Not at all likely* — 4.718 người, `58,8%`) → **`0`**. Gộp vậy cân đối lớp và bắt cả nhóm đang cân nhắc tìm việc mới. Nếu chỉ lấy mã `1` thì lớp dương trên train chỉ còn `17,8%` (xem D3.2).
2. **Vì sao không đăng kèm file `GSS_stata.zip` mà viết code tự tải?**
   Trang NORC cho tải công khai nhưng **không ghi giấy phép mở** kiểu CC BY (chỉ yêu cầu trích dẫn). Đề cho phép kèm code tải dữ liệu. Code còn so mã băm SHA-256 để chắc chắn đúng tệp đã phân tích.
3. **Vì sao bỏ người tự kinh doanh (`wrkslf != 2`) và chỉ lấy 6 năm?**
   Người tự làm chủ không có khái niệm "nghỉ việc sang chủ khác". Chỉ 6 năm `2002, 2006, 2010, 2014, 2018, 2022` hỏi đủ cả câu nhãn và phần QWL: năm 2004 và 2012 có câu nhãn nhưng không có câu hài lòng; năm 2016, 2021 và 2024 không có câu nhãn. Số dòng qua từng bước lọc: `75.699 → 17.749 → 9.226 → 8.025`.
4. **Sao chuyển từ bản 2002–2014 sang bản 2002–2022?**
   Lúc đầu bài dùng tệp QWL riêng của NORC, chỉ tới năm 2014 (5.079 người). Bản GSS mới có thêm đợt 2018 và 2022, nên số người tăng 58% và có dữ liệu sau đại dịch. 48 cột, quy tắc chọn mô hình và ngưỡng `1/3` giữ nguyên như bản cũ, không chọn lại cho hợp dữ liệu mới. AUC test là `0,794`, bản cũ là `0,798`: tập test đã khác nên không so thẳng được, và chênh lệch này nhỏ hơn nhiều so với khoảng tin cậy.
   - *Hỏi vặn: "Tập test mới có thật sự mới không?"* Không hoàn toàn. Trong 1.605 người test có 1.015 người thuộc các đợt 2002–2014, trong đó 336 người từng ở tập train của bản cũ và 679 người từng ở tập test của bản cũ. Mô hình bản mới được học lại từ đầu nên không bị rò rỉ, nhưng cách làm bài đã được định hình trên chính những đợt này.
5. **Sao bỏ các cột chủng tộc, giới tính, hôn nhân, nơi sinh? Còn `trynwjbr` là gì?**
   Các cột nhân khẩu học nhạy cảm gây phân biệt đối xử nếu đưa vào chấm điểm nhân viên; `sex` chỉ giữ ngoài để kiểm tra công bằng (mục 4.3). `trynwjbr` là bản đảo ngược của chính nhãn (`4 - trynewjb`), có trong tệp cũ; bản mới đã bỏ cột này. Mục 4.4 cố ý tạo lại nó để cho thấy rò rỉ trông như thế nào: AUC lên `1,000`.

### Làm sạch, EDA, Mô hình & Code
6. **Ô thiếu được xử lý thế nào?**
   Bản GSS mới ghi "không biết / từ chối / không áp dụng" bằng mã khuyết của Stata, pandas đọc thành `NaN`, nên `isna()` đếm được ngay: **3.337 ô** trên train (1,08%), nhiều nhất là thu nhập (14,5%). Không xóa dòng vì mất tới **31%** số người; pipeline điền bằng trung vị hoặc giá trị hay gặp nhất, tính riêng trong từng fold.
   - *Cái bẫy ở tệp cũ:* tệp 1972–2014 ghi ô thiếu bằng số (`8, 9, 98, 99, 0, -1`) nên `isna()` ra `0`. Nếu không lọc, mã `9` ở câu hài lòng (thang gốc: `1` = rất hài lòng, `4` = rất không hài lòng) sẽ bị đọc là còn tệ hơn cả "rất không hài lòng". Hàm `clean()` vẫn giữ bước chặn các mã này để đề phòng, nhưng ở tệp mới không còn mã nào.
7. **Cột `wrkgovt` năm 2022 có gì đặc biệt?**
   Từ năm 2022, câu "làm cho nhà nước hay tư nhân" được tách thành hai câu có/không (`wrkgovt1`, `wrkgovt2`). Code chỉ gộp người trả lời rõ ràng một trong hai. Còn 275 người thì để trống rồi điền trong pipeline, phần lớn (226 người) trả lời "không" ở cả hai câu.
8. **Vì sao đảo thang `K - x` trong `clean()`?**
   Thang gốc GSS thường ghi `1` = tốt nhất. Đảo lại để **số lớn = nhiều hơn / tốt hơn** giúp đọc biểu đồ và tỷ số odds ở mục 4.2 không bị ngược dấu.
9. **Vì sao chọn ngưỡng `1/3` mà không chọn `0,5`?**
   Giả định **bỏ sót** người sắp nghỉ đắt gấp `2` lần **báo nhầm** (`C_FN / C_FP = 2`). Ngưỡng tối ưu lý thuyết Bayes là `1 / (1 + 2) = 1/3 ≈ 0,333` — suy thẳng từ chi phí, **không dò trên dữ liệu**. Ở ngưỡng `0,5`, accuracy nhỉnh hơn (`72,7%` vs `70,6%`) nhưng chi phí lại đắt hơn hẳn (`0,443` vs `0,368`).
10. **Boosting có AUC cao hơn, sao lại chọn Logistic?**
    Boosting tinh chỉnh đạt `0,8109`, Logistic tinh chỉnh `0,8105`: chỉ kém `0,0004`, nhỏ hơn nhiều so với một sai số chuẩn (`0,0062`), tức là coi như ngang nhau. Quy tắc đặt trước khi chấm test là: ngang nhau thì chọn Logistic, vì đơn giản và giải thích được. Mô hình phức tạp không thắng vì quan hệ trong dữ liệu phần lớn đi một chiều ("càng hài lòng càng ít muốn đi") và nhiều nhiễu. Cũng nên nói rừng ngẫu nhiên (`0,808`) không được tinh chỉnh nên chịu thiệt một chút.
11. **Độ quan trọng `wrktime` ("đủ thời gian") có odds `1,129 > 1`, ngược EDA — sao vậy?**
    Vì nó tương quan chặt với `overwork` và `satjob1`; hệ số hồi quy là tác động *khi giữ cố định mọi cột khác* (đa cộng tuyến), nên không diễn giải riêng một cột đơn lẻ. Số liệu thô từ mức thấp đến cao là 58%, 45%, 41%, 39% có ý định, tức là càng đủ thời gian thì càng ít muốn đi.
12. **Có cần kiểm tra theo thời gian không? Đại dịch có làm mô hình hỏng không?**
    Đã làm ở mục 4.4, trên tập train: học từ `2002–2018` đoán năm `2022` được AUC **`0,820`**, ngang học trộn các năm (`0,819`). Vậy mô hình vẫn đoán tốt ở năm 2022, nhưng đây mới là phép thử trên một năm. Trên tập test, AUC từng năm nằm trong khoảng `0,75` (2010) đến `0,82` (2006), năm 2022 là `0,80`.

### Cách dùng AI (theo `nhat_ky_ai.md`) & Phần 5A
13. **Phần nào AI làm, phần nào em làm?**
    AI (Claude Opus 5.6) tìm dữ liệu (loại 4 bộ Kaggle vì là dữ liệu mô phỏng hoặc có dấu hiệu rõ là mô phỏng), viết toàn bộ code, nhận xét và chạy subagent 5A; ngày 23/12/2026 viết lại toàn bộ lời văn. Cùng ngày, một AI khác (Antigravity, dùng Gemini) sửa lại mục 1.1 và chuyển notebook sang dữ liệu 2002–2022. Tỷ lệ chi phí 2:1 cũng là giả định do AI đề xuất. Chỉ kể những việc kiểm chứng bạn đã làm thật (các mục in đậm "Bạn" trong nhật ký). **Khai báo trung thực:** trước khi viết notebook có chạy thử 2 mô hình mặc định + tương quan trên toàn bộ dữ liệu 2002–2014, gồm cả những người sau này vào tập test. Lỗi AI đã sửa: `assert` ban đầu quên trừ ô thiếu; câu nháp viết "hài lòng làm giảm tỷ lệ muốn đi" nghe như nhân quả.
14. **Tác tử 5A chạy trên dữ liệu cũ, sao còn so được?**
    Phải nói rõ hai phần. **Mục 5.1** kiểm chứng 9 con số tác tử báo trên đúng 5.079 người của các đợt 2002–2014: khớp cả 9. **Mục 5.2** dựng lại đúng cấu hình mô hình của tác tử rồi cho học và chấm trên dữ liệu mới, cùng tập train và tập test với bài. Tác tử không tự chạy trên dữ liệu 2002–2022, nên con số AUC test `0,812` trong báo cáo gốc của nó không đặt cạnh `0,794` để so được.
15. **Điểm hay nhất ở Phần 5A?**
    Thêm cột theo từng bậc vào mô hình của tác tử, đo bằng AUC kiểm tra chéo: **48 cột: `0,8096` → 77 cột không nhạy cảm: `0,8111` → 78 cột, thêm riêng chủng tộc: `0,8149` → 84 cột, đủ 7 cột nhạy cảm: `0,8158`** (Logistic của bài: `0,8105`). Bậc tăng lớn nhất là khi thêm chủng tộc, nên **phần hơn chủ yếu đến từ các cột nhạy cảm**. Trên test, AUC là `0,800` so với `0,794`, CI bootstrap của chênh lệch `[-0,003; +0,016]` chứa 0, và ở ngưỡng `1/3` chi phí của nó là `0,393` so với `0,368`. Không đáng để chấm điểm nhân viên theo chủng tộc.
16. **AI làm tốt hơn hay kém hơn em ở đâu? Nó có mắc lỗi đã học không?** (bảng ở mục 5.3)
    **Tốt hơn:** tinh chỉnh cả 3 mô hình (bài chỉ 2) và tính thêm các tỷ lệ có trọng số khảo sát. **Kém hơn:** đưa thẳng chủng tộc, giới tính, hôn nhân vào mô hình; dùng ngưỡng `0,5` hoặc ngưỡng cho F1 cao nhất thay vì suy từ chi phí; không kiểm tra xác suất và sai lệch theo nhóm (có nói rõ). **Ba lỗi đã học** (đánh giá trên tập huấn luyện, rò rỉ dữ liệu, không so với mô hình ngây thơ): không mắc lỗi nào. Lỗi nhẹ: đã xem kết quả test một lần rồi mới bỏ một cột, có tự khai báo.
    - *Hỏi vặn: "So như vậy đã công bằng chưa?"* Chưa hẳn. Mô hình ở mục 5.2 dùng lại cấu hình tác tử chọn trên dữ liệu cũ, không tinh chỉnh lại trên dữ liệu mới. Tác tử cũng dùng cùng mô hình AI với trợ lý viết bài, nên hai bên giống nhau không phải là bằng chứng độc lập.

## D3. Danh sách yêu cầu sửa code tại chỗ (Hướng D)

*(Dán vào một ô code mới ở cuối notebook `MSSV_DoAn.ipynb`. Biến sẵn có: `raw, idx_train, idx_test, X_train, X_test, y_train, y_test, FEATS, final, p_test, cv, make_pipeline, scores, cv_eval, RANDOM_STATE`.)*

| # | Thầy yêu cầu sửa gì? | Sửa / dán code gì? | Kết quả thật (đã kiểm) & câu chốt |
|---|---|---|---|
| **D1** | "Đổi tỷ lệ chi phí bỏ sót/báo nhầm thành `1:1, 2:1, 3:1, 4:1`" | Loop `ratio in [1,2,3,4]`, `thr = 1/(1+ratio)` (mục D3.1) | `1:1` (`0,50`): Rec `0,587`, Acc `0,727` \| `2:1` (`0,33`): Rec `0,820`, cost `0,368` \| `3:1` (`0,25`): Rec `0,897` \| `4:1` (`0,20`): Rec `0,938`. |
| **D2** | "Nếu KHÔNG gộp mã 2, chỉ lấy mã 1 (*rất có thể*) làm nhãn `1`?" | `y_strict = (raw["trynewjb"] == 1).astype(int)` (mục D3.2) | Lớp dương tụt còn **`17,8%`**, CV AUC **`0,797`** (thấp hơn `0,8105`). |
| **D3** | "Bỏ `satjob1` xem mô hình còn đoán được không?" | `no_sat = [f for f in FEATS if f != "satjob1"]` (mục D3.3) | CV AUC `0,8105 → 0,7947` (giảm nhẹ vì 31 câu cảm nhận khác bù lại). |
| **D4** | "Thêm mô hình `DecisionTreeClassifier`" | `DecisionTreeClassifier(max_depth=4)` (mục D3.4) | CV AUC **`0,758`**, F1 **`0,670`** (thua xa Logistic `0,8105`). |
| **D5** | "Thử `class_weight='balanced'` với ngưỡng `0,5`" | `LogisticRegression(C=0.0071, class_weight="balanced")` (mục D3.5) | CV AUC **`0,811`**, Acc **`0,738`**, Rec **`0,730`**, F1 **`0,696`** (tương đương chỉnh ngưỡng). |
| **D6** | "Dự đoán 1 người và đổi `satjob1` từ 4 xuống 1" | Lấy 1 người `satjob1==4`, đổi `1.0` (mục D3.6) | Xác suất nhảy **`0,180 → 0,633`** (~3,5 lần!). Nhắc lại: không phải kết luận nhân quả. |
| **D7** | "Tính tay Recall, Precision, F1, chi phí từ ma trận nhầm lẫn" | `confusion_matrix(y_test, (p_test>=1/3).astype(int))` (mục D3.7) | `TN=591, FP=353, FN=119, TP=542` → Rec `0,820`, Prec `0,606`, F1 `0,697`, cost `(2·119+353)/1605 = 0,368`. |
| **D8** | "Thử đổi hệ số phạt `C` của Logistic (`0.001, 0.0071, 0.1, 1.0`)" | Loop `C` chấm CV AUC (mục D3.8) | `0.001`: `0,8037` \| **`0.0071`**: **`0,8105`** \| `0.1`: `0,8093` \| `1.0`: `0,8088` (phạt quá mạnh bị underfit, quá yếu hơi overfit). |
| **D9** | "Thử xáo trộn nhãn (`sanity check`) kiểm tra rò rỉ" | Xáo `y_train` rồi chạy CV (mục D3.9) | CV AUC **`0,488`** (ngang tung đồng xu → quy trình không có dấu hiệu rò rỉ; phép thử này không bắt được một cột tự lộ đáp án như `trynwjbr`). |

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
```

---

## Checklist nhanh trước khi vào phòng vấn đáp

1. Điền MSSV và họ tên ở ô đầu, đổi tên file thành `<MSSV>_DoAn.ipynb` (thay `<MSSV>` bằng mã số sinh viên của bạn).
2. **Lưu ý chạy lại:** Chạy lại từ đầu mất ~2 phút. Kiểm tra đã có sẵn `data/GSS_stata.zip` (~45 MB) để không phụ thuộc mạng khi vấn đáp, và `data/stata_qwl.zip` để mục 5.1 in được dòng kiểm tra `trynwjbr`. Bước đọc tệp cần khoảng 2 GB RAM trống.
3. **Câu "cấm nói sai":** Không nói *"nghỉ việc thật"* cho **Hướng D** (phải nói *"ý định tìm việc trong 12 tháng tới"*); không nói tác tử AI đã chạy trên dữ liệu 2002–2022; không nói *"hài lòng làm giảm nghỉ việc"* (luôn nói *"mối liên hệ"*).
4. **Mở sẵn bằng chứng AI:** `nhat_ky_ai.md` và `docs/agent_5a/ban_ghi_tac_tu.md`.
5. **Khi thầy yêu cầu sửa code:** tạo **một ô mới ở cuối notebook** rồi dán snippet chạy — không sửa đè làm hỏng kết quả chính đã báo cáo. Nếu thầy hỏi về ngưỡng hoặc đặc trưng thử trên `test`, luôn thêm 1 câu: *"Con số này chỉ để minh họa; nếu muốn chọn thật thì phải đánh giá bằng CV trên `train`."*
