# Ôn vấn đáp & sửa code tại chỗ — Hướng A: Saudi Employee Attrition (Phân lớp)

> Đủ **2 việc thầy sẽ hỏi trong buổi vấn đáp (~10 phút)**:
> 1. **Hỏi đáp về cách làm** (mục A1–A2): dữ liệu, code/pipeline, mô hình, kiểm chứng, **cách dùng AI** (bám sát `nhat_ky_ai.md` và bằng chứng `docs/agent_5a/`).
> 2. **Yêu cầu sửa code trực tiếp** (mục A3): kiểu yêu cầu hay gặp, **sửa ở biến/ô nào**, đoạn code copy chạy ngay và kết quả đã chạy thử.
>
> **Nguyên tắc vàng khi trả lời:** nói đúng bản chất dữ liệu, **không nói quá phần mình tự làm** (khai trung thực dùng AI ở đâu, kiểm chứng lại thế nào), và **không chọn siêu tham số/ngưỡng trên tập test** rồi coi đó là kết quả chính.

---

## Tóm tắt nhanh

| Tiêu chí | Hướng A |
|---|---|
| **Notebook chính** | `huong_A_du_lieu_that/MSSV_DoAn.ipynb` |
| **Bài toán** | Phân lớp nhị phân (`No=0`, `Yes=1`) |
| **Quy mô sau lọc** | `1.191 × 35` (train 952 / test 239) |
| **Nhãn đo cái gì?** | **Hồi tưởng:** đã từng rời tổ chức trước chưa (`No` 56,8% / `Yes` 43,2%) |
| **Cách chia dữ liệu** | 80/20 phân tầng (`seed=42`) |
| **Mô hình được chọn** | Rừng ngẫu nhiên mặc định (31 đặc trưng, bỏ Q7 & `Health_Issues`) |
| **Độ đo chính** | **F1** (kèm AUC, Accuracy) |
| **Kết quả test** | F1 **0,656** (luôn đoán `Yes`: 0,602) \| AUC **0,819** \| Acc **72,4%** (luôn đoán `No`: 56,9%) |
| **Điểm ăn tiền nhất** | Chỉ ra **Q1 hồi tưởng**, **Q6−Q7 lộ nhãn (196/196 Yes)**, `Health_Issues` rò rỉ, so sánh bài báo gốc (90%) |
| **Thời gian chạy lại** | ~12 phút (`QUICK=True` còn ~2–3 phút) |

---

*(Chạy từ `huong_A_du_lieu_that/MSSV_DoAn.ipynb`. Trước khi vấn đáp nhớ chạy đầy đủ 1 lần để có file `outputs/nb_tuning_cache.json`, lúc vấn đáp đặt `QUICK = True` ở ô đầu để chạy nhanh ~2–3 phút. Tham khảo chi tiết thêm tại `huong_A_du_lieu_that/docs/van_dap.md`.)*

## A1. Khung trình bày 5 phút trên notebook

| Phút | Mở mục nào | Nói 1–2 câu + con số chính |
|---|---|---|
| 0–0,5 | Ô đầu & Phần 1 | Thầy góp ý dữ liệu mô phỏng → đổi sang bộ Saudi thật (`1.191 × 35`, CC BY 4.0); nhãn Q1 là **hồi tưởng** (*đã từng nghỉ ở công ty trước chưa*, 43,2% Yes). |
| 0,5–1,3 | Phần 2 | 19.938 ô bẩn khoảng trắng (trên train); `Job_Opportunities` có liên hệ mạnh nhất (62% vs 26%, Cramér V = 0,36). |
| 1,3–2,3 | Phần 3 (3.1 → 3.7) | **Rò rỉ Q6−Q7** (196/196 Yes trên train) → bỏ Q7 và `Health_Issues`. Pipeline 88 cột, CV lặp `5×3`. RF F1 CV **0,737**; test chấm 1 lần: F1 **0,656** (luôn đoán `Yes`: 0,602), AUC **0,819**, Acc **72,4%** (luôn đoán `No`: 56,9%). |
| 2,3–3,5 | Phần 4 (4.1 → 4.6) | Bootstrap CI F1 `0,575–0,728`. Accuracy hơn mốc một cách chắc chắn (8–23 điểm %), còn F1 hơn mốc luôn đoán `Yes` chỉ 0,054 và khoảng tin cậy **có chứa 0**. Test thấp hơn CV, hợp lý nhất là do lần chia kém may (40 lần chia lại: `0,720 ± 0,032`). Bài báo gốc báo 90%: việc họ giữ Q7 & `Health_Issues` chỉ giải thích được một phần. |
| 3,5–4,3 | Phần 5A | Giao CSV thô cho subagent mới; kiểm chứng **16/16** số khớp. AI tự bắt Q6−Q7 nhưng giữ `Health_Issues` vì thiếu bảng câu hỏi. |
| 4,3–5 | Phần 6 | Đoán đúng ~72/100 (mốc 57/100), bỏ sót ~4/10 người Yes; **không dùng cho quyết định cá nhân**, không kết luận nhân quả. |

## A2. Câu hỏi vấn đáp & gợi ý trả lời (Hướng A)

### Dữ liệu & Câu hỏi
1. **Vì sao em đổi bộ dữ liệu?**
   Thầy góp ý bộ Kaggle mô phỏng không phản ánh thực tế nên em đổi sang *Saudi Employee Attrition Dataset* (Mendeley Data, DOI `10.17632/6z2hty8php.1`, CC BY 4.0, Đại học King Abdulaziz, bài báo IJACSA 2025).
2. **Nhãn `Attrition` đo cái gì? Khác gì "dự đoán sẽ nghỉ việc"?**
   Câu Q1 hỏi *"Bạn đã từng rời một tổ chức trước công việc hiện tại chưa?"* (`Yes`: 515 người / 43,2%, `No`: 676 / 56,8%). Phần lớn câu Q2–Q34 hỏi về "tổ chức gần nhất bạn đã rời" → đây là khảo sát **hồi tưởng**, không phải theo dõi tương lai. Nên chỉ kết luận **mối liên hệ**, không nói "dự báo ai sẽ nghỉ" hay nhân quả. Câu hỏi cũng không phân biệt người tự xin nghỉ với người bị cho nghỉ.
   - *Hỏi vặn: "676 người chưa từng nghỉ thì kể về nơi nào?"* Nhiều khả năng là nơi đang làm, vì trên train mọi người trả lời `No` đều chọn cùng một khoảng năm cho Q6 và Q7. Đây là suy luận, tác giả không nói rõ.
3. **Vì sao bỏ `ID`, `Health_Issues` (Q31), và `Years_experience_lastorganization` (Q7)?**
   - `ID`: mã phiếu, nhưng trên train vẫn tương quan yếu với nhãn (Spearman ρ = −0,074, p = 0,022) — hiệu ứng thứ tự phiếu.
   - `Health_Issues` (Q31): câu hỏi về **lý do nghỉ việc**, chỉ có nghĩa với người đã nghỉ → rò rỉ ngữ nghĩa. (Thử thêm lại F1 chỉ 0,734 vs 0,737, bỏ vì nguyên tắc.)
   - `Q7` (kinh nghiệm ở tổ chức gần nhất): đi cặp với `Q6` (tổng kinh nghiệm) làm **lộ nhãn trực tiếp**: trên train **196/196 dòng `Q6 > Q7` đều là `Yes`**.
4. **Còn `Q6` (`Years_Experience`) sao vẫn giữ?**
   Đứng một mình Q6 không suy ra được nhãn. Tuy nhiên vẫn nghi ngờ một phần (đi làm càng lâu càng nhiều dịp đổi việc), nên em có báo độ nhạy: bỏ Q6 thì F1 CV giảm `0,737 → 0,708`, AUC giảm `0,861 → 0,842`.

### Làm sạch, EDA & Code / Pipeline
5. **Làm sạch những gì? Sao tách train/test trước?**
   - Bỏ khoảng trắng thừa (19.938 ô trên train), đưa 3 cột tự gõ (`Sector`, `Department`, `JobTitle`) về chữ thường, sửa lỗi chính tả `"manger assistant"` → tổng số mức giảm từ 213 còn 188.
   - Tách trước để tránh nhìn trộm nhãn test khi chọn cột/vẽ biểu đồ; các quy tắc làm sạch là xác định (không học tham số) nên áp cho test không gây rò rỉ.
6. **Giải thích `OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=10)` và sao dùng `Pipeline`?**
   Mức nào xuất hiện dưới 10 lần trong phần huấn luyện (và mức lạ ở test) bị gộp vào nhóm `"infrequent"` thay vì gây lỗi hay tạo quá nhiều cột nhiễu. Dùng `Pipeline` + `ColumnTransformer` (4 nhánh: số, thứ bậc, nhị phân, danh nghĩa → **88 cột**) để mọi bước đều `fit` lại riêng trong từng fold.
7. **Vì sao không có ô thiếu vẫn để `SimpleImputer`? Rừng ngẫu nhiên không cần chuẩn hóa sao vẫn chuẩn hóa?**
   Imputer để phòng dữ liệu mới có ô thiếu; chuẩn hóa dùng chung một bộ tiền xử lý cho cả 3 mô hình (Logistic cần chuẩn hóa) để so sánh công bằng — không hại mô hình cây.
8. **Vì sao chọn F1 làm độ đo chính, CV `RepeatedStratifiedKFold(5, 3)` và Nested CV?**
   - F1 cân bằng `recall` và `precision` của lớp `Yes` (43%), tránh ảo tưởng accuracy (luôn đoán `No` cũng đạt 56,9%). F1 cũng có điểm yếu: luôn đoán `Yes` đã được khoảng **0,60**, nên phải so F1 với mốc này chứ không phải với 0.
   - 952 dòng train là ít → lặp 3 lần × 5 fold cho điểm ổn định và có độ lệch chuẩn.
   - Điểm lúc tìm kiếm bị lạc quan (rừng ngẫu nhiên `0,744`), còn **Nested CV** trung thực hơn (`0,723`, so với bản mặc định `0,737`) → tinh chỉnh không giúp được rõ ràng, nên giữ bản mặc định.

### Kiểm chứng & So sánh bài báo gốc
9. **Test thấp hơn CV `0,081` (`0,656` vs `0,737`), có phải quá khớp và có chỉnh lại không?**
   **Không chỉnh lại.** Cách giải thích hợp lý nhất là lần chia này kém may, nhưng chưa thể khẳng định. Hai căn cứ: (1) mô hình phân biệt train/test chỉ có AUC **0,448**, tức là hai tập giống nhau; (2) chia lại 40 lần cho F1 TB `0,720 ± 0,032`, lần chia này nằm trong khoảng 3% thấp nhất.
   - **Đừng nói** "do tập test nhỏ nên dao động" là đủ: điểm CV nằm **ngoài** khoảng tin cậy bootstrap ở 3/5 chỉ số.
   - Nên nói thêm: seed 42 hơi may cho CV (trung bình 4 seed khoảng 0,73), nên khoảng cách thật nhỏ hơn 0,081 một chút.
10. **Rừng ngẫu nhiên thắng Boosting có vững không?**
    Nói thật: **không hẳn.** Với seed 42 và seed 0, rừng ngẫu nhiên hơn `0,006` và `0,0051`, chỉ vừa vượt mức hòa `0,005`. Với seed 1 và 2 thì hòa (`0,728/0,725` và `0,724/0,725`); nếu dùng hai seed này, quy tắc đã chọn boosting vì nó được xếp là đơn giản hơn. Hai mô hình ngang nhau, chọn mô hình nào thì kết luận cũng không đổi (mục 4.5).
11. **Tại sao bài báo gốc được 90% accuracy còn em chỉ 72,4%?**
    - Bài báo giữ cả **Q7** và **`Health_Issues`**, nhưng điều này **chỉ giải thích được một phần**: em thử giữ hai cột đó thì accuracy CV tăng 0,02–0,05, lên `0,80–0,82`, vẫn thấp hơn mức 0,89–0,90 của họ.
    - Phần còn lại **có thể** do cách đánh giá: họ chỉ chia 1 lần 80/20 và báo kết quả tốt nhất trong 7 tập đặc trưng, không nêu tập kiểm định riêng. Đây là **suy luận**, vì họ không công bố mã.
    - Bước loại ngoại lệ `|z| > 3` trên `Allowances` (0–4) em làm lại thì loại `0` dòng, trong khi bài báo mất 17 dòng và cả 17 đều là `Yes`.

### Cách dùng AI (theo `nhat_ky_ai.md`) & Phần 5A
12. **Phần nào AI làm, phần nào em làm?**
    Khai thật theo nhật ký: AI (Claude Code, trước đó có Antigravity) tìm dữ liệu, viết toàn bộ code (`src/s0..s5`, notebook) và lời văn. Ngày 23/12/2026, AI viết lại toàn bộ lời văn Phần 1–6 và thêm một ít code. Em chọn hướng theo góp ý của thầy, đọc lại và kiểm chứng.
    - **Chỉ kể những việc bạn đã làm thật.** Những việc nhật ký để người nộp làm: đọc bảng câu hỏi gốc (`Online Survey Questions.docx`), chạy lại notebook ở chế độ đầy đủ, so từng nhận xét với bảng hoặc biểu đồ, tự tính lại ít nhất 3 con số của tác tử.
13. **Em đã bắt được lỗi nào của AI?**
    - Ban đầu AI tưởng dữ liệu là CSV và nhãn là "nghỉ việc thật" theo mô tả của nguồn khác; đọc bảng câu hỏi gốc mới thấy là Excel và câu hỏi hồi tưởng.
    - Nháp báo cáo viết sai rằng tinh chỉnh làm tệ cả 3 mô hình (thực ra Logistic tăng nhẹ `0,703 → 0,707`).
    - Viết ngược so sánh mức giảm khi bỏ `Years_Experience` (`0,029`) vs thêm `Q7` (`0,022`).
    - Ghi lệch "±0,06" thay vì `±0,05`; `prob >= 0.5` lệch so với `predict()` ở 3 dòng có xác suất đúng bằng 0,5.
    - Tác tử 5A ghi "mọi số lấy từ `run_out.txt`" nhưng 4 tỷ lệ không có trong đó: chúng do `explore.py` in ra, chạy trên 1.191 dòng, trước khi bỏ 1 dòng trùng.
    - Bản cũ viết "đào tạo càng nhiều thì tỷ lệ từng nghỉ càng thấp". Thật ra nhóm không được đào tạo (50%) và nhóm 1–3 chương trình (52%) gần như nhau, tỷ lệ chỉ thấp hẳn từ 4 chương trình trở lên.
    - Bản cũ thiếu mốc luôn đoán `Yes` (F1 0,602), nên F1 0,656 trông ấn tượng hơn thực tế.
    - *Lỗi nào do AI tự rà ra khi được yêu cầu kiểm tra thì nói đúng như vậy, đừng nhận là tự mình phát hiện.*
14. **Phần 5A: em kiểm chứng tác tử AI thế nào? Hạn chế?**
    Giao CSV thô cho subagent khởi tạo mới (không thấy bài em, bằng chứng ở `docs/agent_5a/ban_ghi_tac_tu.md`). `final_analysis.py` đã được chạy lại, ra hệt `run_out.txt`, và **16 con số được tính lại bằng mã của bài → khớp 16/16** (`|lệch| ≤ 0,0015`). Tác tử giỏi hơn ở chỗ tự bắt Q6−Q7, bỏ cả hai cột, và chọn ngưỡng ngoài-fold `0,42` **trước khi** chấm test; kém hơn ở chỗ giữ `Health_Issues`, EDA trên cả test, chọn mô hình sai lời mình nói (RF `0,836` > Boosting `0,834`), không nhắc mốc luôn đoán `Yes` (F1 `0,604`, tác tử được `0,679`). Hạn chế: cùng họ mô hình Claude.

## A3. Danh sách yêu cầu sửa code tại chỗ (Hướng A)

*(Dán vào một ô code mới sau ô 3.7. Biến sẵn có: `X_train, y_train, X_test, y_test, FEATS, final_model, prob, pred, make_pipeline, make_models, cv_main, SCORING, metrics_of, RANDOM_STATE`. Chỉ chạy ô sửa, đừng chạy lại nested CV mất 8 phút!)*

| # | Thầy yêu cầu sửa gì? | Sửa / dán code gì? | Kết quả thật (đã kiểm) & câu chốt |
|---|---|---|---|
| **A1** | "Đổi ngưỡng dự đoán thành `0,3 / 0,4 / 0,5` xem sao?" | Xem code dưới (mục A3.1) | `0,3`: F1 `0,705`, Rec `0,893` \| `0,4`: F1 `0,725`, Rec `0,806` \| `0,5`: F1 `0,656`, Rec `0,621`. **Chốt:** chọn ngưỡng trên test là gian lận; phải chọn trên train! |
| **A2** | "Vậy chọn ngưỡng cho đúng cách (không nhìn test)?" | Dùng `cross_val_predict` trên `X_train` (mục A3.2) | Ngưỡng tốt nhất **`0,40`**, F1 ngoài-fold **`0,766`** (hơn `0,735` ở `0,5`). |
| **A3** | "Thêm mô hình cây quyết định (`DecisionTree`)" | `DecisionTreeClassifier(max_depth=4)` (mục A3.3) | F1 **`0,647 ± 0,051`**, AUC **`0,774`** — thua xa RF (`0,737`) và dao động hơn. |
| **A4** | "Bỏ `Job_Opportunities` rồi chạy lại CV" | `bot = [f for f in FEATS if f != "Job_Opportunities"]` (mục A3.4) | F1 `0,737 → 0,704`, AUC `0,861 → 0,830` (giảm nhưng không sụp vì biến khác bù). |
| **A5** | "Xem hệ số hồi quy Logistic" | Fit `LogisticRegression(max_iter=2000)` in `coef_` (mục A3.5) | `bin__Job_Opportunities` **`+0,885`**; hệ số lớn khác là nhóm chức danh nhỏ (không ổn định). |
| **A6** | "Đổi `random_state` của CV / chọn Boosting thay RF?" | Chạy `rs in (0, 1, 2, 42)` (mục A3.6) | Seed `0, 1, 2, 42` → RF `0,727/0,728/0,724/0,737` vs Boosting `0,722/0,725/0,725/0,731` (ngang nhau, chênh từ −0,001 đến 0,006). |
| **A7** | "Dự đoán thử 1 người rồi đổi `Job_Opportunities` từ Yes sang No" | `nguoi = X_test.iloc[[0]].copy()` (mục A3.7) | `0,587 → 0,393`. **Chốt:** không diễn giải là nhân quả. |
| **A8** | "Tính tay F1 từ ma trận nhầm lẫn" | `confusion_matrix(y_test, pred).ravel()` (mục A3.8) | `TN=110, FP=26, FN=40, TP=63` → `F1 = 126/192 = 0,656`. Mốc luôn đoán `Yes`: `2·103/(2·103+136) = 0,602`. |
| **A9** | "Thử dùng `predict_proba >= 0.5` xem lệch gì với `predict()`?" | So sánh `(prob >= 0.5).astype(int)` vs `pred` (mục A3.9) | Lệch **3 dòng**, cả 3 có `prob == 0.5` (RF `predict()` chọn lớp `No`, `>= 0.5` chọn `Yes`). |

```python
# A3.1 — Đổi ngưỡng trên test (chỉ minh họa)
for t in (0.3, 0.4, 0.5):
    print(t, {k: round(v, 3) for k, v in metrics_of(y_test, (prob >= t).astype(int), prob).items()})

# A3.2 — Chọn ngưỡng đúng cách trên train (out-of-fold)
from sklearn.model_selection import cross_val_predict
oof = cross_val_predict(make_pipeline(make_models()["Rừng ngẫu nhiên"], FEATS), X_train[FEATS], y_train,
                        cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), method="predict_proba", n_jobs=-1)[:, 1]
ths = np.arange(0.20, 0.71, 0.01)
f1s = [f1_score(y_train, (oof >= t).astype(int)) for t in ths]
print("Ngưỡng tốt nhất:", round(float(ths[int(np.argmax(f1s))]), 2), "| F1 OOF:", round(max(f1s), 3))

# A3.3 — Thêm DecisionTreeClassifier
from sklearn.tree import DecisionTreeClassifier
res = cross_validate(make_pipeline(DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE), FEATS),
                     X_train[FEATS], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
print({m: f"{res['test_'+m].mean():.3f} ± {res['test_'+m].std(ddof=1):.3f}" for m in ["f1", "roc_auc", "accuracy"]})

# A3.4 — Bỏ Job_Opportunities
bot = [f for f in FEATS if f != "Job_Opportunities"]
res = cross_validate(make_pipeline(make_models()["Rừng ngẫu nhiên"], bot), X_train[bot], y_train, cv=cv_main, scoring=SCORING, n_jobs=-1)
print({m: round(res["test_" + m].mean(), 3) for m in ["f1", "roc_auc", "accuracy"]})

# A3.5 — Xem hệ số Logistic
lr = make_pipeline(LogisticRegression(max_iter=2000), FEATS).fit(X_train[FEATS], y_train)
coef = pd.Series(lr.named_steps["clf"].coef_[0], index=lr.named_steps["prep"].get_feature_names_out()).sort_values()
print(coef.head(5).round(3)); print(coef.tail(5).round(3))

# A3.6 — Đổi seed CV & so RF vs Boosting
for rs in (0, 1, 2, 42):
    cvx = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=rs)
    print(rs, {n: round(cross_validate(make_pipeline(m, FEATS), X_train[FEATS], y_train, cv=cvx,
               scoring={"f1": SCORING["f1"]}, n_jobs=-1)["test_f1"].mean(), 3)
               for n, m in make_models().items() if "Dummy" not in type(m).__name__})

# A3.7 — Dự đoán 1 người & đổi 1 câu trả lời
nguoi = X_test.iloc[[0]].copy()
print("Gốc:", round(final_model.predict_proba(nguoi[FEATS])[0, 1], 3))
nguoi["Job_Opportunities"] = "No"
print("Đổi No:", round(final_model.predict_proba(nguoi[FEATS])[0, 1], 3))

# A3.8 — Tính tay F1 từ ma trận nhầm lẫn
tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
print(f"TN={tn}, FP={fp}, FN={fn}, TP={tp} | F1={2*tp/(2*tp+fp+fn):.3f} | Acc ngây thơ={(y_test==0).mean():.3f}")

# A3.9 — Kiểm tra chênh lệch predict() vs (prob >= 0.5)
diff_idx = np.where((prob >= 0.5).astype(int) != pred)[0]
print("Số dòng lệch:", len(diff_idx), "| prob dòng lệch:", prob[diff_idx])
```

---

## Checklist nhanh trước khi vào phòng vấn đáp

1. Điền MSSV và họ tên ở ô đầu, đổi tên file thành `<MSSV>_DoAn.ipynb` (thay `<MSSV>` bằng mã số sinh viên của bạn).
2. **Lưu ý chạy lại:** Chạy đầy đủ 1 lần trước buổi vấn đáp để có `outputs/nb_tuning_cache.json`, sau đó đặt `QUICK = True` ở ô đầu để *Restart & Run All* còn ~2–3 phút.
3. **Câu "cấm nói sai":** Không nói *"dự đoán nhân viên sẽ nghỉ"* cho **Hướng A** (phải nói *"đã từng nghỉ ở tổ chức trước — hồi tưởng"*). Luôn dùng *"mối liên hệ / đi cùng"*, không nói nhân quả.
4. **Mở sẵn bằng chứng AI:** `nhat_ky_ai.md` và `docs/agent_5a/ban_ghi_tac_tu.md`.
5. **Khi thầy yêu cầu sửa code:** tạo **một ô mới ở cuối notebook** rồi dán snippet chạy — không sửa đè làm hỏng kết quả chính đã báo cáo. Nếu thầy hỏi về ngưỡng hoặc đặc trưng thử trên `test`, luôn thêm 1 câu: *"Con số này chỉ để minh họa; nếu muốn chọn thật thì phải đánh giá bằng CV trên `train`."*
