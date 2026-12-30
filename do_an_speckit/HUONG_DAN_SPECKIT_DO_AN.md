# Kịch bản Full Lệnh Copy-Paste Spec Kit cho Đồ án (Gemini CLI)

> [!NOTE]
> - Toàn bộ lệnh dưới đây đã được **gộp thành 1 dòng duy nhất cho mỗi khung lệnh** để khi bạn bấm nút **Copy** rồi `Ctrl + V` vào Terminal (Gemini CLI) sẽ **không bao giờ bị tự bấm Enter ngắt giữa chừng**.
> - Cách làm duy nhất của bạn: **Copy đúng thứ tự từ Lệnh 01 → Lệnh 33**, dán vào Gemini CLI, bấm `Enter`, **đợi AI chạy xong hoàn toàn** mới copy lệnh kế tiếp.
> - Hiện tại thư mục `.specify/` vẫn **chưa đụng gì cả** — dành nguyên 100% để bạn tự bấm chạy.

---

## Bước 0: Mở Terminal PowerShell & Khởi động Gemini CLI

1. *(Chỉ chạy 1 lần nếu máy bạn chưa cài lệnh `gemini`)*:
```powershell
npm install -g @google/gemini-cli
```

2. Di chuyển vào thư mục `do_an_speckit` và bật Gemini CLI:
```powershell
cd C:\Users\ad\Documents\working\university\TKMT_UD\do_an\do_an_speckit
gemini
```
*(Mẹo: Nếu không muốn cài global, có thể gõ `npx @google/gemini-cli` để mở ngay).*

---

## KHỞI TẠO LUẬT CHUNG TOÀN ĐỒ ÁN (Chỉ chạy 1 lần đầu tiên)

### Lệnh 01 — Đặt luật chung (`/speckit.constitution`)
```text
/speckit.constitution Thiết lập bộ nguyên tắc bắt buộc (Constitution) cho đồ án môn Thống kê máy tính và ứng dụng (bài toán Học máy & AI trên dữ liệu khảo sát thực tế GSS Quality of Worklife của sinh viên Nguyễn Phúc Thiện - MSSV 23810017): (1) Chống rò rỉ dữ liệu tuyệt đối: phải tách khóa tập kiểm tra (test set 20%, stratify theo nhãn, random_state=42) trước mọi bước khám phá mối liên hệ sâu, điền khuyết, mã hóa hay chuẩn hóa; mọi phép biến đổi dữ liệu bắt buộc đóng gói trong scikit-learn Pipeline / ColumnTransformer và chỉ fit trên tập train; tập test chỉ được chấm điểm ĐÚNG MỘT LẦN DUY NHẤT ở cuối Phần 3 và dùng để hậu kiểm ở Phần 4, tuyệt đối không dùng test set để chọn biến, chọn mô hình hay tuning; loại bỏ khỏi tập đặc trưng các cột định danh, biến lọc đối tượng, trọng số khảo sát (id, wrkslf, wtssps, wtssnrps) và các cột thành phần năm 2022 đã gộp vào wrkgovt (wrkgovt1, wrkgovt2). (2) Tính tái lập, tự động tải dữ liệu & bảo toàn tiến độ: sản phẩm chính là Jupyter Notebook `23810017_DoAn.ipynb` bám sát đúng cấu trúc đề mục của `doan_Ki1_2026-2027.ipynb`; làm cuốn chiếu từng phần, phần sau chỉ bổ sung tiếp nối mà tuyệt đối không xóa hỏng kết quả phần trước; cố định `random_state=42` ở toàn bộ quy trình; tuân thủ điều khoản bản quyền NORC GSS (không nộp lại tệp dữ liệu thô kèm bài, nên notebook BẮT BUỘC có đoạn code kiểm tra nếu chưa có tệp `data/GSS_stata.zip` thì tự tạo thư mục `data/` và tải trực tiếp từ link chính thức `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip`, kiểm tra mã băm SHA-256 `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe` và đọc trực tiếp `GSS_stata/gss7224_r3a.dta` từ zip trong bộ nhớ mà không phụ thuộc vào file CSV tạo sẵn, để khi giảng viên mở một mình file `.ipynb` trên máy trống không có thư mục `data/` bấm Restart & Run All vẫn tự tải dữ liệu và chạy từ đầu đến cuối 0 lỗi). (3) Mô hình đơn giản, đánh giá trung thực & có kiểm chứng: bắt buộc có DummyClassifier làm baseline ngây thơ và ít nhất 3 mô hình học máy dễ giải thích (LogisticRegression, RandomForestClassifier, HistGradientBoostingClassifier), so sánh bằng Stratified 5-Fold Cross-Validation trên tập train, tinh chỉnh siêu tham số cho ít nhất 1 mô hình, chọn độ đo theo chi phí sai lầm HR, ước lượng khoảng tin cậy Bootstrap 95%, giải thích bằng Permutation Importance ở mức cột gốc và phân tích ít nhất 5 ca dự đoán sai nặng nhất. (4) Trung thực khoa học & đạo đức dữ liệu quan sát: nhãn `trynewjb` là ý định tự khai tìm việc mới trong 12 tháng tới chứ không phải hành vi đã nghỉ việc thực tế; dữ liệu GSS là khảo sát quan sát cắt ngang lặp lại tại Mỹ (2002-2022) nên chỉ kết luận về mối liên hệ thống kê, tuyệt đối không khẳng định nhân quả; khuyến nghị cho HR chỉ áp dụng ở cấp chính sách nhóm/phòng ban, không phán xét cá nhân. (5) Trình bày chuẩn báo cáo trực tiếp trên Notebook bằng tiếng Việt rõ ràng: mọi bảng số liệu, biểu đồ và kết quả quan trọng đều phải có ô Markdown nhận xét ngay bên dưới với con số khớp 100% output thực tế của code; cập nhật song song Nhật ký AI (`23810017_NhatKyAI.md`) qua từng phần và tự tính lại bằng code để kiểm chứng ít nhất 3 con số độc lập ở Phần 5.
```

---

## LẦN 1 / 5 — YÊU CẦU 1: Phần 1 — Bài toán, Dữ liệu GSS & Kiểm soát rò rỉ mức cột (1.0 điểm)

### Lệnh 02 — Đặc tả Yêu cầu 1 (`/speckit.specify`)
```text
/speckit.specify Thực hiện Yêu cầu 1 (Phần 1: Bài toán và dữ liệu - 1.0 điểm) bằng cách khởi tạo notebook `23810017_DoAn.ipynb` từ đúng khung `doan_Ki1_2026-2027.ipynb`, điền thông tin Họ và tên: Nguyễn Phúc Thiện, MSSV: 23810017, Tên đề tài: "Dự đoán ý định nghỉ việc của nhân viên dựa trên đặc điểm công việc, thu nhập, mức độ hài lòng và điều kiện làm việc từ dữ liệu khảo sát GSS bằng các mô hình học máy", và hoàn thành trọn vẹn 3 nội dung của Phần 1: (1) Phát biểu rõ câu hỏi dự đoán phân lớp nhị phân trên nhãn `trynewjb` (1 = Có ý định chủ động tìm việc ở công ty khác trong 12 tháng tới gồm mã 1 "very likely" + mã 2 "somewhat likely"; 0 = Không gồm mã 3 "not at all likely"), nêu rõ người dùng kết quả là bộ phận Nhân sự (HR) để cải thiện điều kiện làm việc ở cấp nhóm/phòng ban chứ không quyết định lên từng cá nhân; (2) Trình bày nguồn dữ liệu thật General Social Survey (GSS) 1972-2024 Release 3a — mô-đun Quality of Worklife do NORC Đại học Chicago và NIOSH thực hiện (trích dẫn rõ link giới thiệu `https://gss.norc.org/quality-of-worklife.html` và trang tải Stata `https://gss.norc.org/get-the-data/stata.html`), giải thích vì NORC không cấp giấy phép mở kiểu CC BY để đăng lại tệp nên notebook BẮT BUỘC tự kiểm tra nếu máy chưa có `data/GSS_stata.zip` thì tự tạo thư mục `data/` và tự động tải tệp về từ link trực tiếp `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` (~45 MB), kiểm tra mã băm SHA-256 (`d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`), đọc tệp `GSS_stata/gss7224_r3a.dta` từ trong zip, gộp `wrkgovt1`/`wrkgovt2` năm 2022 vào `wrkgovt`, lọc 6 đợt khảo sát có QWL (2002, 2006, 2010, 2014, 2018, 2022), người có trả lời `trynewjb` (mã 1, 2, 3) và đi làm thuê (`wrkslf == 2`) để thu được đúng 8.025 dòng x 48 đặc trưng dự đoán, kèm bảng từ điển mô tả đầy đủ 48 đặc trưng (tên cột, ý nghĩa tiếng Việt, đơn vị/thang đo, loại biến); (3) Phân tích chống rò rỉ dữ liệu ở mức cột: chỉ rõ những cột nào đã biết tại thời điểm dự đoán (48 đặc trưng về đặc điểm công việc và cảm nhận QWL), những cột nào phải loại bỏ khỏi tập đặc trưng X và lý do (mã phiếu `id`, biến lọc `wrkslf`, trọng số khảo sát `wtssps`/`wtssnrps`, các cột phụ `wrkgovt1`/`wrkgovt2` sau khi đã gộp vào `wrkgovt`, cũng như không đưa các biến nhân khẩu nhạy cảm như chủng tộc/giới tính/nơi sinh nếu không thuộc 48 đặc trưng công việc), đồng thời khởi tạo file `23810017_NhatKyAI.md` ghi nhận quá trình làm Phần 1.
```

### Lệnh 03 — Làm rõ đặc tả Yêu cầu 1 (`/speckit.clarify`)
*(Nếu AI hỏi vài câu trắc nghiệm A/B/C, bạn gõ đáp án trả lời; nếu AI báo đặc tả đã rõ thì qua thẳng Lệnh 04).*
```text
/speckit.clarify
```

### Lệnh 04 — Lập kế hoạch kỹ thuật Yêu cầu 1 (`/speckit.plan`)
```text
/speckit.plan Sử dụng Python trong môi trường `.venv` có sẵn (`numpy`, `pandas`, `matplotlib`, `io`, `os`, `zipfile`, `urllib.request`, `hashlib`). Tạo notebook `23810017_DoAn.ipynb` giữ nguyên toàn bộ đề mục gốc từ Phần 1 đến Phần 6 và Nhật ký AI của `doan_Ki1_2026-2027.ipynb`. Thiết kế code nạp dữ liệu Phần 1 độc lập hoàn toàn với các file CSV phụ: khai báo `DATA_PATH = "data/GSS_stata.zip"`, `DATA_URL = "https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip"`, `DATA_SHA256 = "d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe"`, `DTA_MEMBER = "GSS_stata/gss7224_r3a.dta"`; nếu `not os.path.exists(DATA_PATH)` thì tự tạo thư mục `data` và tải tệp bằng `urllib.request.Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})` (nếu đã có sẵn `data/GSS_stata.zip` thì bỏ qua tải và chạy tức thì), đối chiếu `assert hashlib.sha256`, chỉ nạp các cột cần thiết bằng `pd.read_stata(..., convert_categoricals=False)` ngay trong bộ nhớ từ `zipfile.ZipFile`, in bảng phễu lọc số dòng qua từng bước (`75.699 -> 17.749 -> 9.226 -> 8.025`), xuất bảng đặc tả 48 cột đặc trưng (16 cột Đặc điểm công việc + 32 cột Hài lòng/cảm nhận QWL), thực thi sẵn các cell Phần 1 và ghi nhận Phần 1 vào `23810017_NhatKyAI.md`.
```

### Lệnh 05 — Chia task Yêu cầu 1 (`/speckit.tasks`)
```text
/speckit.tasks Chia nhỏ kế hoạch Yêu cầu 1 thành danh sách task tuần tự rõ ràng gồm: lập trình cơ chế kiểm tra tồn tại tệp & tự động tải `data/GSS_stata.zip` từ `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` kèm xác thực SHA-256, đọc `GSS_stata/gss7224_r3a.dta` và lọc phễu ra đúng 8.025 người đi làm thuê qua 6 đợt khảo sát, xây dựng bảng đặc tả & từ điển 48 đặc trưng, viết thuyết minh đầy đủ 3 mục của Phần 1 trong `23810017_DoAn.ipynb`, chạy thực thi kiểm chứng output của các cell Phần 1 và cập nhật Phần 1 vào `23810017_NhatKyAI.md`.
```

### Lệnh 06 — Kiểm tra chéo Yêu cầu 1 (`/speckit.analyze`)
```text
/speckit.analyze
```

### Lệnh 07 — Thực thi code Yêu cầu 1 (`/speckit.implement`)
```text
/speckit.implement Thực thi toàn bộ các task của Yêu cầu 1, chạy code thực tế trên dữ liệu GSS trong thư mục `data/` để mọi con số trong ô Markdown của Phần 1 trên `23810017_DoAn.ipynb` khớp chính xác 100% với output của code, đồng thời giữ nguyên khung trống sạch sẽ của các Phần 2, 3, 4, 5, 6 cho các chặng tiếp theo.
```

---

## LẦN 2 / 5 — YÊU CẦU 2: Phần 2 — Làm sạch, Tóm tắt biến & Trực quan hóa EDA (1.5 điểm)

### Lệnh 08 — Đặc tả Yêu cầu 2 (`/speckit.specify`)
```text
/speckit.specify Thực hiện Yêu cầu 2 (Phần 2: Làm sạch và khám phá dữ liệu - 1.5 điểm) bổ sung tiếp nối vào mục 2 của `23810017_DoAn.ipynb` (tuyệt đối giữ nguyên Phần 1 đã hoàn thành). Để chống rò rỉ dữ liệu từ bước khám phá, phải tách khóa trước tập kiểm tra 20% (`stratify=y`, `random_state=42`) để mọi thống kê đặc trưng chuyên sâu và biểu đồ liên hệ với nhãn chỉ thực hiện trên tập huấn luyện 80% (6.420 mẫu), hoàn thành đủ 3 yêu cầu của Phần 2: (1) Kiểm tra kiểu dữ liệu, số lượng và tỷ lệ ô thiếu theo từng cột, giá trị lạ/bất thường logic (tuổi `age`, giờ làm `hrs1`, thu nhập thực `realrinc`, thâm niên `yearsjob` so với tuổi) và dòng trùng lặp; giải thích rõ cách xử lý và vì sao (giữ nguyên các mẫu khảo sát thật có khuyết lẻ tẻ để xử lý bằng Pipeline ở Phần 3 thay vì xóa làm lệch mẫu, chuẩn hóa chuỗi danh mục sạch sẽ), bắt buộc in bảng đối chiếu kiểm chứng trước và sau xử lý (số dòng, số cột đặc trưng, tổng ô thiếu, dòng trùng); (2) Lập bảng tóm tắt thống kê các biến định lượng và định tính tiêu biểu, thống kê phân phối nhãn `trynewjb` (~41,2% Có ý định vs ~58,8% Không có ý định) và nhận xét mức độ cân bằng lớp; (3) Vẽ ít nhất 4 biểu đồ trực quan chọn đúng theo câu hỏi nghiên cứu trên tập train (Biểu đồ 1: tỷ lệ ý định nghỉ việc theo mức độ hài lòng công việc `satjob1` và công bằng thu nhập `fairearn`; Biểu đồ 2: phân phối độ tuổi `age`, thâm niên `yearsjob` và thu nhập thực `realrinc` theo 2 lớp nhãn; Biểu đồ 3: tỷ lệ ý định nghỉ việc theo mức độ căng thẳng `stress`, xung đột công việc-gia đình `wkvsfam` và cơ hội thăng tiến `promteok`; Biểu đồ 4: xu hướng ý định nghỉ việc và độ dễ tìm việc mới `jobfind1` qua 6 đợt khảo sát 2002-2022), mỗi bảng và biểu đồ đều có đoạn Markdown nhận xét định lượng ngay bên dưới.
```

### Lệnh 09 — Làm rõ đặc tả Yêu cầu 2 (`/speckit.clarify`)
```text
/speckit.clarify
```

### Lệnh 10 — Lập kế hoạch kỹ thuật Yêu cầu 2 (`/speckit.plan`)
```text
/speckit.plan Sử dụng `pandas`, `numpy`, `matplotlib`, `seaborn` và `sklearn.model_selection.train_test_split(..., test_size=0.2, stratify=y, random_state=42)` để khóa tập test 1.605 mẫu ngay từ đầu và chỉ chạy EDA trên tập train 6.420 mẫu. Thiết kế biểu đồ tiếng Việt rõ nét, có nhãn số liệu trực tiếp trên cột/đường dễ đọc, thực thi toàn bộ cell từ Phần 1 qua Phần 2 trong `23810017_DoAn.ipynb` để trích đúng các con số thực tế viết vào nhận xét Markdown dưới từng bảng và từng biểu đồ, sau đó cập nhật Phần 2 vào `23810017_NhatKyAI.md`.
```

### Lệnh 11 — Chia task Yêu cầu 2 (`/speckit.tasks`)
```text
/speckit.tasks Chia nhỏ kế hoạch Yêu cầu 2 thành các task tuần tự gồm: kiểm toán làm sạch & xuất bảng đối chiếu trước-sau xử lý, tách khóa tập train/test, tạo bảng tóm tắt biến & phân phối nhãn, lập trình 4 biểu đồ EDA trên tập train, thực thi notebook lấy số liệu thật để viết nhận xét Markdown chi tiết dưới từng bảng/biểu đồ và cập nhật `23810017_NhatKyAI.md`.
```

### Lệnh 12 — Kiểm tra chéo Yêu cầu 2 (`/speckit.analyze`)
```text
/speckit.analyze
```

### Lệnh 13 — Thực thi code Yêu cầu 2 (`/speckit.implement`)
```text
/speckit.implement Thực thi đầy đủ các task của Yêu cầu 2 vào mục 2 của `23810017_DoAn.ipynb` mà không làm xáo trộn Phần 1, chạy thực thi toàn bộ các cell Phần 1 và Phần 2 để đảm bảo cả 4 biểu đồ hiển thị đẹp, không lỗi font/cảnh báo và mọi tỷ lệ phần trăm trong lời nhận xét khớp tuyệt đối với kết quả chạy code.
```

---

## LẦN 3 / 5 — YÊU CẦU 3: Phần 3 — Mô hình học máy, Pipeline, CV, Tuning & Đánh giá Test 1 lần (2.5 điểm)

### Lệnh 14 — Đặc tả Yêu cầu 3 (`/speckit.specify`)
```text
/speckit.specify Thực hiện Yêu cầu 3 (Phần 3: Mô hình học máy - 2.5 điểm) bổ sung tiếp nối vào mục 3 của `23810017_DoAn.ipynb` (bảo toàn nguyên vẹn Phần 1 và Phần 2). Cần hoàn thành đầy đủ cả 5 yêu cầu chấm điểm của Phần 3: (1) Xác nhận dùng lại đúng phép tách tập train (6.420 mẫu) và tập test giữ riêng (1.605 mẫu, `stratify=y`, `random_state=42`) đã khóa trước đó và chỉ chạm vào tập test đúng 1 lần duy nhất ở bước cuối cùng của Phần 3; (2) Xây dựng quy trình tiền xử lý khép kín bằng `ColumnTransformer` và `Pipeline` (điền ô thiếu bằng median + chuẩn hóa `StandardScaler` cho biến định lượng; điền ô thiếu + mã hóa `OneHotEncoder(handle_unknown="ignore")` cho biến phân loại và biến thứ bậc Likert QWL); (3) Huấn luyện mô hình ngây thơ `DummyClassifier` làm mốc chuẩn và so sánh ít nhất 3 mô hình học máy khác nhau (`LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`) bằng kiểm tra chéo phân tầng 5-fold (`StratifiedKFold`, `random_state=42`) trên tập train, xuất bảng Mean ± Std của các độ đo, sau đó thực hiện tìm kiếm siêu tham số (Hyperparameter Tuning bằng Cross-Validation trên tập train) cho ít nhất 1-2 mô hình tốt nhất; (4) Biện luận chặt chẽ việc chọn độ đo phù hợp với bối cảnh HR (so sánh chi phí bỏ sót nhân viên sắp nghỉ False Negative đắt hơn nhiều so với hỗ trợ nhầm False Positive, giải thích vai trò của ROC-AUC, F1-score, Recall, Precision, ma trận nhầm lẫn và lựa chọn ngưỡng xác suất tối ưu chi phí nếu cần trên tập train bằng out-of-fold predictions); (5) Chốt 1 mô hình tốt nhất từ tập train, fit trên toàn bộ tập train và báo cáo kết quả đánh giá ĐÚNG MỘT LẦN trên tập test kèm biểu đồ Confusion Matrix, đường cong ROC / Calibration và nhận xét chi tiết.
```

### Lệnh 15 — Làm rõ đặc tả Yêu cầu 3 (`/speckit.clarify`)
```text
/speckit.clarify
```

### Lệnh 16 — Lập kế hoạch kỹ thuật Yêu cầu 3 (`/speckit.plan`)
```text
/speckit.plan Sử dụng `scikit-learn` (`ColumnTransformer`, `Pipeline`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `DummyClassifier`, `LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`, `StratifiedKFold`, `RandomizedSearchCV` hoặc `GridSearchCV`, `cross_validate`, `cross_val_predict`). Thiết kế cấu hình tìm siêu tham số gọn và hiệu quả với `random_state=42` sao cho tổng thời gian chạy toàn bộ Phần 3 dưới 90 giây. Lưu biến mô hình cuối cùng đã fit trên train và các mảng dự đoán trên tập test (`y_test`, `y_pred_test`, `y_prob_test`) trong bộ nhớ phiên chạy notebook để Phần 4 dùng tiếp mà không phải chấm lại tập test nhiều lần; cập nhật Phần 3 vào `23810017_NhatKyAI.md`.
```

### Lệnh 17 — Chia task Yêu cầu 3 (`/speckit.tasks`)
```text
/speckit.tasks Chia nhỏ kế hoạch Yêu cầu 3 thành các task tuần tự gồm: định nghĩa ColumnTransformer/Pipeline chống rò rỉ, đánh giá 5-fold CV trên tập train cho DummyClassifier và 3 mô hình học máy, tinh chỉnh siêu tham số trên tập train, phân tích chọn độ đo & ngưỡng quyết định theo chi phí sai lầm HR, đánh giá mô hình được chọn đúng 1 lần trên tập test kèm biểu đồ & nhận xét Markdown khớp số thật, và cập nhật `23810017_NhatKyAI.md`.
```

### Lệnh 18 — Kiểm tra chéo Yêu cầu 3 (`/speckit.analyze`)
```text
/speckit.analyze
```

### Lệnh 19 — Thực thi code Yêu cầu 3 (`/speckit.implement`)
```text
/speckit.implement Thực thi toàn bộ các task của Yêu cầu 3 vào mục 3 của `23810017_DoAn.ipynb` (giữ nguyên Phần 1-2), chạy thực thi từ đầu đến hết Phần 3 để lấy chính xác từng con số CV, siêu tham số tối ưu và điểm tập test điền vào phần nhận xét Markdown, đảm bảo tuyệt đối không có bất kỳ dòng code nào fit tiền xử lý hay chọn mô hình trên tập test.
```

---

## LẦN 4 / 5 — YÊU CẦU 4: Phần 4 — Kiểm chứng, Giải thích mô hình & Phân tích lỗi (1.5 điểm)

### Lệnh 20 — Đặc tả Yêu cầu 4 (`/speckit.specify`)
```text
/speckit.specify Thực hiện Yêu cầu 4 (Phần 4: Kiểm chứng và giải thích - 1.5 điểm) bổ sung tiếp nối vào mục 4 của `23810017_DoAn.ipynb` (giữ nguyên Phần 1, 2, 3 và sử dụng đúng mô hình đã chốt ở cuối Phần 3). Cần trả lời đầy đủ bằng code, biểu đồ và nhận xét cho cả 4 nội dung của Phần 4: (1) Kết quả chắc chắn đến đâu: kết hợp độ lệch chuẩn 5-fold CV và thực hiện lấy mẫu lại Bootstrap 1.000 lần (`random_state=42`) trên kết quả tập kiểm tra để tính khoảng tin cậy 95% cho ROC-AUC, F1-score, Recall, Precision kèm biểu đồ phân phối Bootstrap; (2) Mô hình dựa vào đâu: tính độ quan trọng hoán vị (`Permutation Importance`, `n_repeats=10`, `random_state=42`) theo đúng 48 biến đặc trưng gốc trên tập kiểm tra, vẽ biểu đồ Top 15 đặc trưng quan trọng nhất kèm thanh độ lệch chuẩn và đối chiếu xem các yếu tố hàng đầu (như hài lòng công việc `satjob1`, tuổi `age`, độ dễ tìm việc tương tự `jobfind1`, công bằng thu nhập `fairearn`, an toàn việc làm `jobsecok`...) có hợp lý với hiểu biết thực tế về nhân sự không; (3) Phân tích lỗi: trích xuất ít nhất 6 trường hợp dự đoán sai nặng nhất trên tập kiểm tra (3 ca False Positive có xác suất dự đoán cao nhất nhưng nhãn thật là 0, và 3 ca False Negative có xác suất dự đoán thấp nhất nhưng nhãn thật là 1), in bảng hồ sơ các đặc trưng chính của từng người và giải thích cụ thể vì sao mô hình dự đoán sai ở từng ca; (4) Rà soát rò rỉ dữ liệu: kiểm tra tổng thể lại danh sách 48 biến, quy trình tách test trước EDA/Pipeline và mức điểm thực tế đạt được để chứng minh kết quả trung thực, không bị "quá đẹp" giả tạo do rò rỉ dữ liệu.
```

### Lệnh 21 — Làm rõ đặc tả Yêu cầu 4 (`/speckit.clarify`)
```text
/speckit.clarify
```

### Lệnh 22 — Lập kế hoạch kỹ thuật Yêu cầu 4 (`/speckit.plan`)
```text
/speckit.plan Sử dụng `numpy` cho mô phỏng Bootstrap 1.000 lần (`random_state=42`) trực tiếp từ `y_test`, `y_prob_test`, `y_pred_test` của cuối Phần 3 và dùng `sklearn.inspection.permutation_importance` gọi trên đối tượng Pipeline hoàn chỉnh với `X_test` dạng DataFrame 48 cột gốc (để độ quan trọng tính gộp chuẩn xác trên từng cột gốc thay vì bị xé lẻ theo các cột one-hot). Lập bảng đối chiếu 6 ca lỗi nặng nhất kèm giải thích sâu sắc từng ca vào mục 4 của `23810017_DoAn.ipynb` và cập nhật Phần 4 vào `23810017_NhatKyAI.md`.
```

### Lệnh 23 — Chia task Yêu cầu 4 (`/speckit.tasks`)
```text
/speckit.tasks Chia nhỏ kế hoạch Yêu cầu 4 thành các task tuần tự gồm: tính và vẽ khoảng tin cậy Bootstrap 95% trên tập test, tính và vẽ Top 15 Permutation Importance kèm bình luận nghiệp vụ HR, trích xuất và phân tích chi tiết 6 ca dự đoán sai nặng nhất (3 FP + 3 FN), viết mục rà soát tổng thể chống rò rỉ dữ liệu, thực thi notebook khớp số liệu nhận xét và cập nhật `23810017_NhatKyAI.md`.
```

### Lệnh 24 — Kiểm tra chéo Yêu cầu 4 (`/speckit.analyze`)
```text
/speckit.analyze
```

### Lệnh 25 — Thực thi code Yêu cầu 4 (`/speckit.implement`)
```text
/speckit.implement Thực thi toàn bộ các task của Yêu cầu 4 vào mục 4 của `23810017_DoAn.ipynb` (giữ nguyên Phần 1-3), chạy thực thi từ đầu đến hết Phần 4 để lấy đúng các khoảng tin cậy Bootstrap 95%, thứ hạng Permutation Importance và mã hồ sơ 6 ca lỗi thật điền chính xác vào phần nhận xét Markdown.
```

---

## LẦN 5 / 5 — YÊU CẦU 5: Phần 5 (AI đương đại) + Phần 6 (Kết luận) + Nhật ký AI & Chốt nộp bài (2.0đ + 1.5đ trình bày)

### Lệnh 26 — Đặc tả Yêu cầu 5 (`/speckit.specify`)
```text
/speckit.specify Thực hiện Yêu cầu 5 để hoàn thiện trọn vẹn Phần 5 (AI đương đại - 1.5 điểm), Phần 6 (Kết luận - 0.5 điểm), mục Nhật ký AI của `23810017_DoAn.ipynb` và bộ tài liệu ôn tập vấn đáp, sẵn sàng nộp bài: (1) Ở Phần 5 chọn Hướng 5A (Tác tử AI làm cùng bài toán): trình bày rõ bài kiểm nghiệm giao cùng bộ dữ liệu GSS và câu hỏi dự đoán cho một tác tử AI phân tích dữ liệu độc lập (ghi rõ prompt đã giao, tóm tắt cách tác tử AI tự xử lý dữ liệu/chọn mô hình và lưu tệp bằng chứng tóm tắt trong dự án), viết code Python TỰ TÍNH LẠI ĐỘC LẬP để kiểm chứng trực tiếp ít nhất 4 con số cụ thể mà tác tử AI báo cáo (ví dụ: kích thước mẫu và tỷ lệ lớp nhãn, thống kê đặc trưng, điểm đánh giá mô hình khi làm theo cách của tác tử vs khi sửa đúng quy trình), xuất bảng đối chiếu "Con số tác tử AI báo cáo vs Con số tự tính lại vs Nhận xét" và phân tích rõ tác tử AI làm tốt/nhanh ở đâu, mắc những lỗi phương pháp nào đã học trong môn (như tiền xử lý trước khi chia tách tập test, bỏ qua mô hình ngây thơ Dummy, chỉ dùng ngưỡng mặc định 0.5 mà không xét chi phí sai lầm HR, hoặc diễn giải nhân quả quá mức); (2) Ở Phần 6 (Kết luận): trả lời ngắn gọn, dễ hiểu câu hỏi ban đầu cho nhà quản lý HR không chuyên (mô hình hữu ích đến đâu, cách ứng dụng ở cấp nhóm/phòng ban và lưu ý an toàn), nêu rõ các giới hạn trung thực của dữ liệu khảo sát GSS tại Mỹ 2002-2022 (dữ liệu quan sát không suy ra nhân quả, nhãn `trynewjb` là ý định tự khai 12 tháng tới chứ không phải hành vi nghỉ việc thực tế), và đề xuất hướng mở rộng nếu có thêm dữ liệu nội bộ; (3) Điền hoàn chỉnh bảng Nhật ký AI cho cả 6 phần ngay cuối `23810017_DoAn.ipynb` đồng bộ với `23810017_NhatKyAI.md`, tạo tài liệu `ON_TAP_VAN_DAP.md` (kịch bản trình bày 5 phút + câu hỏi phản biện & tình huống sửa code trực tiếp khi vấn đáp 10 phút), và chạy kiểm định toàn bộ `23810017_DoAn.ipynb` từ đầu đến cuối (Restart & Run All) đảm bảo 0 lỗi.
```

### Lệnh 27 — Làm rõ đặc tả Yêu cầu 5 (`/speckit.clarify`)
```text
/speckit.clarify
```

### Lệnh 28 — Lập kế hoạch kỹ thuật Yêu cầu 5 (`/speckit.plan`)
```text
/speckit.plan Giữ nguyên toàn bộ Phần 1 đến Phần 4 đã hoàn chỉnh trong `23810017_DoAn.ipynb`. Lưu hồ sơ bằng chứng phiên phân tích của tác tử AI tại `docs/bang_chung_tac_tu_5A.md` (nếu có sẵn tư liệu đối chiếu hợp lệ trong workspace có thể tham khảo hoặc dựng kịch bản kiểm chứng minh bạch tái lập được 100% bằng code Python), viết code tự tính lại ít nhất 4 con số kiểm chứng trong mục 5 của notebook, hoàn thiện văn bản Phần 6 và bảng Nhật ký AI 6 phần. Cuối cùng dùng `jupyter nbconvert --to notebook --execute --inplace 23810017_DoAn.ipynb` (hoặc script Python `nbformat`/`nbclient` trong `.venv`) chạy lại toàn bộ notebook từ Cell 1 đến Cell cuối cùng để xác nhận Restart & Run All đạt 0 lỗi, dưới 3 phút, đồng thời xuất `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md`.
```

### Lệnh 29 — Chia task Yêu cầu 5 (`/speckit.tasks`)
```text
/speckit.tasks Chia nhỏ kế hoạch Yêu cầu 5 thành các task tuần tự gồm: chuẩn bị tư liệu bằng chứng & lập trình kiểm chứng >=4 con số cho Phần 5A, biên soạn Phần 6 Kết luận & Giới hạn cho người dùng HR không chuyên, hoàn thiện bảng Nhật ký AI 6 phần trong notebook và `23810017_NhatKyAI.md`, biên soạn `ON_TAP_VAN_DAP.md`, và chạy kiểm định thực thi toàn bộ `23810017_DoAn.ipynb` từ đầu đến cuối không lỗi.
```

### Lệnh 30 — Tạo bảng kiểm chấm điểm theo Barem 10đ (`/speckit.checklist`)
```text
/speckit.checklist Tạo checklist kiểm tra chất lượng bài nộp cuối cùng bám sát barem 10 điểm của `doan_Ki1_2026-2027.ipynb` (Phần 1: 1đ kèm cơ chế tự động tải `data/GSS_stata.zip` từ link NORC nếu máy chấm bài chưa có thư mục `data/`, Phần 2: 1.5đ, Phần 3: 2.5đ, Phần 4: 1.5đ, Phần 5: 1.5đ, Phần 6: 0.5đ, Trình bày & Nhật ký AI & Restart-Run-All: 1.5đ) và các lỗi trừ điểm nặng (rò rỉ dữ liệu, thiếu nhận xét dưới bảng/biểu đồ, không khai báo AI).
```

### Lệnh 31 — Kiểm tra chéo Yêu cầu 5 (`/speckit.analyze`)
```text
/speckit.analyze
```

### Lệnh 32 — Thực thi code hoàn thiện toàn bộ Đồ án (`/speckit.implement`)
```text
/speckit.implement Thực thi toàn bộ các task của Yêu cầu 5 để hoàn thiện `23810017_DoAn.ipynb`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md`, sau đó bắt buộc chạy lại toàn bộ notebook từ đầu đến cuối để xác nhận mọi cell đều có output sạch đẹp, 0 lỗi và mọi con số trong Markdown khớp 100% với kết quả code.
```

---

## KHÓA SỔ KIỂM TRA LẦN CUỐI (Tùy chọn sau Lệnh 32)

### Lệnh 33 — Rà soát tự động xem còn sót hạng mục nào không (`/speckit.converge`)
```text
/speckit.converge Rà soát toàn bộ `23810017_DoAn.ipynb`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md` đối chiếu với Constitution và yêu cầu đề bài `doan_Ki1_2026-2027.ipynb` để phát hiện bất kỳ chi tiết nhỏ nào còn thiếu hoặc chưa khớp số liệu.
```
*(Nếu Lệnh 33 báo đã đạt 100% thì bạn hoàn tất đồ án! Nếu nó có ghi thêm task bù sót vào `tasks.md`, bạn chỉ cần gõ `/speckit.implement` thêm 1 lần nữa là xong).*
