# Plan A — Đổi sang bộ dữ liệu thật

> **Ý kiến của thầy:** "Dữ liệu mô phỏng nên các kết luận về yếu tố ảnh hưởng không phản ánh thực tế. Em đổi sang bộ dữ liệu thật, hoặc giữ bộ này nhưng bỏ phần kết luận cho HR và nói rõ giới hạn."
>
> Plan này đi theo hướng thứ nhất: **đổi dữ liệu**. Hướng thứ hai nằm ở [../huong_B_du_lieu_mo_phong/PLAN_B_giu_du_lieu_mo_phong.md](../huong_B_du_lieu_mo_phong/PLAN_B_giu_du_lieu_mo_phong.md).

**Vì sao đổi lúc này còn rẻ:** mới xong Giai đoạn 1, nên chỉ phải làm lại `src/common.py`, `src/s1_data_audit.py` và `docs/giai_doan_1.md`. Khung Giai đoạn 2–6 trong [../huong_B_du_lieu_mo_phong/PLAN.md](../huong_B_du_lieu_mo_phong/PLAN.md) vẫn dùng được, chỉ cần chỉnh theo mục A3 bên dưới.

---

## ✅ Tiến độ (10/12/2026)

- [x] **A0:** chọn ứng viên 1 (Saudi Employee Attrition Dataset). Đã xác minh trên Mendeley: giấy phép **CC BY 4.0**, 1.191 phiếu × 35 cột, 43,2% `Yes`. Dữ liệu là **Excel** (không phải CSV) kèm bảng câu hỏi và bảng mã hóa. Đã tải vào `data/raw/`, SHA-256 khớp.
- [x] **A2:** viết lại Giai đoạn 1: `de_tai.txt`, `src/common.py`, `src/s0_convert_raw.py`, `src/s1_data_audit.py`, `docs/giai_doan_1.md`, `nhat_ky_ai.md`. Đã tách tập test 239 dòng (`data/split_test_ids.csv`).
- [x] **Giai đoạn 2** (làm sạch và EDA, chỉ train): `src/s2_clean_eda.py`, `docs/giai_doan_2.md`, 5 biểu đồ ở `outputs/figures/p2_*.png`. Điểm chính: nhãn khá cân bằng (43,3% Yes, mốc ngây thơ 56,7%); `Job_Opportunities` liên hệ mạnh nhất; lương tháng không liên quan; 24/32 đặc trưng có liên hệ có ý nghĩa.
- [x] **Giai đoạn 3** (mô hình): `src/s3_modeling.py`, `docs/giai_doan_3.md`, `outputs/figures/p3_*.png`. Bỏ Q7 khỏi mô hình chính vì rò rỉ (196/196 dòng có Q6>Q7 đều là Yes). CV lặp 5×3: Rừng ngẫu nhiên F1 0,737, Boosting 0,731, Logistic 0,703, ngây thơ 0. Tinh chỉnh không cải thiện (nested CV). Chọn Rừng ngẫu nhiên mặc định; test (chấm một lần): F1 0,656, AUC 0,819, accuracy 72,4% (mốc 56,9%). F1 test thấp hơn CV 0,08, chưa rõ nguyên nhân.
- [x] **Giai đoạn 4** (kiểm chứng): `src/s4_verify.py`, `docs/giai_doan_4.md`, `outputs/figures/p4_*.png`. Bootstrap test: F1 0,656 (CI 0,575–0,728), AUC 0,819 (0,763–0,870). Importance: `Job_Opportunities` (0,077) và `Years_Experience` (0,043) chi phối, khớp EDA (ρ=0,61). Lỗi: 66/239 sai, recall chỉ 0,22 ở nhóm trả lời Job_Opportunities=No. Rò rỉ: không có dấu hiệu rõ; `Years_Experience` là điểm nghi vấn còn lại (bỏ nó F1 0,708). Test thấp hơn CV được giải thích bằng lần chia hơi kém may (40 lần chia lại: F1 0,72±0,03; train/test cùng phân phối), nêu rõ là kết luận có giới hạn.
- [x] **Giai đoạn 6** (kết luận): `docs/giai_doan_6.md`, viết cho người dùng không chuyên: đoán đúng 72% so với mốc 57%, bỏ sót khoảng 4/10 người, không dùng để quyết định cá nhân; nêu giới hạn (nhãn hồi tưởng, quan sát, cỡ mẫu nhỏ) và hướng làm tiếp.
- [x] **Giai đoạn 5A** (AI đương đại): đã giao dữ liệu thô cho một subagent, lưu bằng chứng ở `docs/agent_5a/`, tự tính lại 16 con số (khớp 16/16, `src/s5_verify_agent.py`), so sánh ở `docs/giai_doan_5a.md`. Tác tử tự bắt rò rỉ Q6−Q7; kém hơn ở khám phá bằng nhãn trên cả test, giữ `Health_Issues`, bootstrap chỉ cho AUC. Bằng chứng: bản ghi đầy đủ `docs/agent_5a/ban_ghi_tac_tu.md` (không có liên kết chia sẻ). Hạn chế: tác tử cùng họ Claude. Hướng 5B không áp dụng được (không có cột văn bản dài).
- [x] **Ghép notebook** `MSSV_DoAn.ipynb` (tự chứa, 6 phần + nhật ký AI, đã Restart & Run All không lỗi, khoảng 12 phút; số liệu khớp các báo cáo). **Còn lại:** điền MSSV, họ tên ở ô đầu và đổi tên tệp theo MSSV; nộp kèm `data/saudi_attrition_raw.csv`, `docs/agent_5a/`.
- [x] **Bổ sung sau khi chấm thử (11/12/2026):** mục 4.5 (độ vững khi đổi seed CV: rừng ngẫu nhiên và boosting tương đương; ngưỡng ngoài-fold 0,40, chỉ phân tích sau), mục 4.6 (so sánh với bài báo gốc: bài báo giữ Q7 và `Health_Issues`, bước loại ngoại lệ không tái tạo được), ý về doanh nghiệp Việt Nam ở 6.3, cờ `QUICK` để chạy nhanh, chỉ tắt cảnh báo `FutureWarning`/`DeprecationWarning`; thêm `docs/van_dap.md` (câu hỏi vấn đáp kèm trả lời, 9 đoạn mã sửa tại chỗ đã chạy thử).

### ⚠️ Phát hiện khi đọc bảng câu hỏi gốc (khác với giả định ban đầu)
1. **Nhãn không phải "sẽ nghỉ việc".** Câu Q1 là *"Bạn đã từng rời một tổ chức trước công việc hiện tại chưa?"*, còn Q2–Q34 hỏi về *tổ chức gần nhất bạn đã rời*. Đây là khảo sát **hồi tưởng**. Câu hỏi dự đoán đã được sửa cho đúng (xem `de_tai.txt`).
2. **`Health_Issues` (Q31) là lý do nghỉ việc**, nên đã loại vì rò rỉ.
3. **`ID` tương quan với nhãn** trên train (ρ = −0,074, p = 0,022), thêm lý do để loại.
4. **`Years_experience_lastorganization`** gắn một phần với định nghĩa nhãn (≥ 16 năm thì 100% `No`); Phần 3 phải chạy mô hình có và không có cột này.
5. **Dữ liệu rất bẩn về khoảng trắng** (24.980 ô), rất hợp cho Phần 2.

Nếu thầy thấy nhãn hồi tưởng không ổn, chuyển sang ứng viên 2 (Babushkin, nhãn là nghỉ việc thật nhưng giấy phép chưa rõ).

---

## 🧰 Nguồn dự phòng đã tải (10/12/2026)

Cả hai bộ cùng nguồn gốc: khảo sát giảng viên/nhân viên một trường đại học tư ở Indonesia (Abid, Fachrunnisa, Bakri và cộng sự), Mendeley Data, **CC BY 4.0**, cột và giá trị đều bằng tiếng Anh. Lưu ở `data/backup/` (thư mục `data/` không lên git).

| | Tệp | Quy mô | Nhãn |
|---|---|---|---|
| **B1** | [`gr394tdyw5`](https://data.mendeley.com/datasets/gr394tdyw5/1) → `indonesia_toi_A/Indonesian Academic employee turnover intention.csv` (139 KB) | 1.078 dòng × 17 cột, không ô trống, 36 dòng trùng, 39% `1` | `toi_turnover_intention` |
| **B2** | [`9mv23g8sy7`](https://data.mendeley.com/datasets/9mv23g8sy7/1) → `indonesia_toi_B/Final Primary_dataset_...csv` (73 KB) | 527 dòng × 21 cột, 17 dòng trùng, 38% `1` | `TOI (turnover intention)` |

**Điều cần biết trước khi dùng:**
1. **Nhãn là ý định nghỉ việc**, không phải nghỉ việc thật. Phải đổi câu hỏi dự đoán thành "dự đoán ý định nghỉ việc".
2. **B1 chứa B2**: 527 dòng đầu của B1 giống B2 (99,8% khớp các cột điểm), thêm 551 dòng mới. Các dòng thêm không trùng dòng nào của B2, nhưng **mô tả không nói rõ chúng là phiếu thật hay dữ liệu bổ sung**. B2 mang tên "Primary dataset" nên chắc chắn hơn về nguồn gốc. Cần hỏi hoặc đọc bài báo gốc trước khi dùng B1.
3. **B2 có rò rỉ nhãn:** `TOI` gần như suy ra được từ 3 câu "In last 3 months, ..." (trung bình > 2,67 thì 183/183 dòng là 1; ≤ 2,67 thì chỉ 18/344 là 1). Nếu dùng B2 phải **loại 3 cột này**. B1 đã không có chúng.
4. B2 bẩn hơn (có cột trống `Unnamed: 5`, tên cột lẫn tiếng Indonesia, giá trị viết hoa/thường không đồng nhất như `Masters ` / `Master's degree`), tốt cho Phần 2 nhưng tốn công làm sạch hơn.
5. Giá trị đều là điểm Likert 1–5 và khoảng, rất ít cột số; không có `ID`.

**Không dùng được / không nên dùng:**
- Bộ y tá Philippines (`8rpp747t8w`): chỉ có file mô tả biến `.docx`, **không có file dữ liệu**.
- Bộ Babushkin (`turnover.csv`): nguồn gốc và giấy phép chưa xác minh được.
- IBM HR Attrition: do chính IBM mô tả là hư cấu. TECHCO (OpenML 43551): dữ liệu mô phỏng từ dữ liệu thật.

**Kết luận:** Saudi vẫn là lựa chọn chính, vì có nhãn "đã từng nghỉ việc", nhiều biến và gần câu hỏi đề tài. Nếu thầy không chấp nhận, đổi sang **B2** (nguồn rõ nhất) hoặc B1 sau khi làm rõ 551 dòng thêm.

---

## A0. Chọn bộ dữ liệu thay thế

### Tiêu chí bắt buộc (theo đề bài)
- [x] Dữ liệu **thật** (khảo sát hoặc hồ sơ thật), có **nguồn gốc ban đầu** rõ ràng (bài báo, tổ chức thu thập), không chỉ là bản re-upload trên Kaggle.
- [x] Có giấy phép cho phép dùng (CC BY, CC0, ...).
- [x] Từ 300 dòng và 5 cột trở lên, có cột nhãn nghỉ việc.
- [x] Không chứa thông tin cá nhân định danh.
- [ ] Không phải bộ đã dùng trong môn học, và chưa có quá 2 sinh viên đăng ký. **(Tự xác nhận với lớp: AI không kiểm tra được.)**
- [x] **Biết nhãn đo cái gì:** nghỉ việc thật (*actual attrition*) hay chỉ là *ý định* nghỉ việc (*turnover intention*). Nếu là ý định thì phải sửa câu hỏi dự đoán cho đúng.

### Ứng viên (đã tìm sơ bộ, **còn phải mở trang gốc kiểm tra lại**)

| # | Bộ dữ liệu | Nguồn gốc | Quy mô (theo nguồn thứ cấp) | Nhãn | Ghi chú |
|---|---|---|---|---|---|
| 1 | **Saudi Employee Attrition Dataset** | Mendeley Data, DOI `10.17632/6z2hty8php.1` (2025), khảo sát trực tuyến nhân viên các công ty Ả Rập Xê Út; có bài báo đi kèm (Alqahtani và cộng sự, IJACSA 2025, ĐH King Abdulaziz) | Khoảng 1.200 người trả lời, 34 câu hỏi; sau khi bỏ phiếu thiếu còn khoảng 1.191 dòng, tỷ lệ nghỉ khoảng 43% | Attrition nhị phân | **Ứng viên ưu tiên**: gần với câu hỏi hiện tại nhất (hài lòng, điều kiện làm việc). Giấy phép được một nguồn thứ cấp ghi là CC BY 4.0, chưa xác minh. Một nghiên cứu khác báo AUC chỉ khoảng 0,60, tức khó dự đoán. Điều này **không xấu**: đề bài ưu tiên đánh giá trung thực. |
| 2 | **Employee Turnover (Babushkin)** | Dữ liệu thật của Edward Babushkin (Nga), các bản trên Kaggle là re-upload | 1.129 dòng × 16 cột | `event` (đã nghỉ hay chưa) và `stag` (thời gian làm việc) | Nhãn là nghỉ việc thật. Có thêm điểm tính cách (Big Five), ngành, nghề, giới tính của sếp, ... Vướng ở chỗ **nguồn gốc và giấy phép không rõ** trên Kaggle. Đây là dữ liệu sống còn: cần giải thích vì sao bỏ qua yếu tố thời gian `stag` hoặc đưa nó vào làm đặc trưng. |
| 3 | **Employee Turnover Intention (TOI) dataset** | Mendeley Data, DOI `10.17632/m7fprjt84z.2` (2026), giảng viên/nhân viên một trường tư ở Indonesia | Chưa rõ số dòng | **Ý định** nghỉ việc (0/1) | Nếu chọn bộ này phải đổi câu hỏi thành "dự đoán ý định nghỉ việc". Có giấy miễn trừ đạo đức nghiên cứu. |

**Tránh:** *IBM HR Analytics Employee Attrition* (1.470 dòng). Chính IBM mô tả đây là dữ liệu hư cấu, nên sẽ gặp lại đúng ý kiến của thầy.

### Việc cần làm
- [x] Mở trang Mendeley của ứng viên 1, đọc mô tả, giấy phép, bộ câu hỏi; tải 3 file CSV (raw / tree / non-tree), **chỉ dùng file raw**.
- [x] Kiểm tra nhanh: số dòng, số cột, tỷ lệ nhãn, ô thiếu, cột nào là nhãn và nhãn đo cái gì.
- [x] ~~Nếu ứng viên 1 không đạt thì chuyển sang ứng viên 2, rồi 3.~~ Không cần: ứng viên 1 đạt.

---

## A2. Làm lại Giai đoạn 1 với dữ liệu mới
- [x] Đặt dữ liệu vào thư mục mới (ví dụ `data/`), giữ `archive/` cũ ngoài đồ án hoặc xóa.
- [x] Cập nhật `de_tai.txt`.
- [x] Viết lại `src/common.py`: đường dẫn, `ID_COL` (nếu có), `TARGET_COL`, `TARGET_MAPPING`, các nhóm cột (số / nhị phân / danh nghĩa / thứ bậc, thang Likert 1–5), `COLUMN_SPECS` cho mọi cột.
- [x] Sửa `src/s1_data_audit.py`: bỏ phần so sánh train/test có sẵn (dữ liệu mới thường không chia sẵn), giữ phần kiểm kê cột và rà soát rò rỉ.
- [x] Viết lại `docs/giai_doan_1.md`, nêu rõ: ai trả lời khảo sát, thời điểm, cách lấy mẫu, dữ liệu tự khai báo.
- [x] **Rà soát rò rỉ kỹ hơn**: với dữ liệu khảo sát, có câu hỏi nào được hỏi *sau* khi đã nghỉ việc không (ví dụ "lý do rời công ty")? Nếu có thì phải loại.
- [x] Cập nhật dòng Phần 1 trong `nhat_ky_ai.md`, ghi lại việc đổi dữ liệu theo góp ý của thầy.

---

## A3. Thay đổi trong Giai đoạn 2–6 so với PLAN.md hiện tại

| Giai đoạn | Thay đổi |
|---|---|
| 2 — Làm sạch & EDA | Dữ liệu khảo sát thật thường có **ô thiếu, câu trả lời lạ, dòng trùng** nên Phần 2 (1,5 điểm) có nhiều thứ để xử lý và kiểm chứng trước–sau hơn. Bỏ các kiểm tra riêng của dữ liệu synthetic (`Company Tenure > Age`, ...). Biểu đồ chọn lại theo cột mới. |
| 3 — Mô hình | **Tự tách tập test trước tiên** (`train_test_split(test_size=0.2, stratify=y, random_state=42)`), lưu lại chỉ số dòng test và không đụng tới đến cuối. Với khoảng 1.000 dòng, dùng `RepeatedStratifiedKFold(5 fold × 3 lần)` để CV ổn định hơn. Pipeline phải có `SimpleImputer` thật sự cần thiết. Chọn mô hình nhỏ gọn hơn (Logistic Regression, Random Forest, Gradient Boosting), tuning nhanh. |
| 4 — Kiểm chứng | Bootstrap CI sẽ **rộng hơn nhiều** vì test chỉ khoảng 240 dòng, nên nhận xét điều này trung thực. Permutation importance lúc này **được phép đối chiếu với hiểu biết HR thật** và với bài báo gốc. Thêm so sánh kết quả của mình với kết quả trong bài báo. |
| 5 — AI đương đại | Giữ hướng 5A. Dữ liệu nhỏ, có ô thiếu nên dễ bắt lỗi AI hơn (điền thiếu trước khi tách tập, đánh giá trên tập huấn luyện, ...). |
| 6 — Kết luận | **Được giữ kết luận cho HR**, nhưng phải nói rõ giới hạn: chỉ đại diện cho người trả lời khảo sát trực tuyến ở một quốc gia, một thời điểm; dữ liệu tự khai báo; là dữ liệu quan sát nên **không kết luận nhân quả**; khó áp dụng nguyên xi cho doanh nghiệp Việt Nam. |

---

## Rủi ro
- Dữ liệu khó dự đoán (AUC thấp): chấp nhận được, miễn là so với mô hình ngây thơ và giải thích trung thực.
- Dữ liệu ít dòng thì kết quả dao động: dùng Repeated CV và bootstrap để nói rõ mức chắc chắn.
