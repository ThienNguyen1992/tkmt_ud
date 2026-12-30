<!--
Sync Impact Report
- Version change: N/A (uninitialized template) → 1.0.0
- Modified principles:
  - [PRINCIPLE_1_NAME] → I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)
  - [PRINCIPLE_2_NAME] → II. Tính tái lập & chất lượng thực thi — Reproducibility
  - [PRINCIPLE_3_NAME] → III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng
  - [PRINCIPLE_4_NAME] → IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát
  - [PRINCIPLE_5_NAME] → V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI
- Added sections:
  - Ràng buộc Kỹ thuật, Dữ liệu & Sản phẩm Bàn giao
  - Quy trình Thực hiện & Cổng Kiểm soát Chất lượng (Quality Gates)
- Removed sections: None
- Follow-up TODOs: None
-->

# Đồ án Thống kê Máy tính & Ứng dụng (GSS QWL) Constitution

## Core Principles

### I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)

- **BẮT BUỘC (MUST)** tách tập kiểm tra (`test set`) **NGAY ĐẦU Phần 3** trước mọi bước xử lý thống kê, điền khuyết, mã hóa, chọn đặc trưng hay chuẩn hóa có sử dụng thông tin phân phối dữ liệu.
- Mọi bước tiền xử lý (`SimpleImputer`, `OneHotEncoder`/`OrdinalEncoder`, `StandardScaler`, ...) **BẮT BUỘC (MUST)** được đóng gói hoàn toàn trong `scikit-learn` `Pipeline` / `ColumnTransformer` và chỉ được `fit` trên tập huấn luyện (`train set`).
- Tập kiểm tra (`test set`) **BẮT BUỘC (MUST)** chỉ được đánh giá **ĐÚNG MỘT LẦN DUY NHẤT** ở cuối Phần 3 để báo cáo mô hình đã chọn và dùng để kiểm chứng độ bất định / phân tích lỗi ở Phần 4; **TUYỆT ĐỐI KHÔNG (MUST NOT)** dùng `test set` để chọn mô hình hay tinh chỉnh siêu tham số.
- **BẮT BUỘC (MUST)** loại bỏ triệt để khỏi tập đặc trưng dự đoán các cột định danh, cột trọng số khảo sát hoặc biến lọc không khả dụng/không dùng làm đặc trưng dự đoán (như `id`, `wtssps`, `wtssnrps`, `wrkslf`), đồng thời kiểm tra và loại bỏ các cột trùng lặp thông tin thành phần (như `wrkgovt1`, `wrkgovt2`, `wrkgovt` khi sử dụng `wrkgovt_merged`, cũng như cột nhãn gốc `trynewjb`).

**Lý do (Rationale):** Rò rỉ dữ liệu làm phồng giả tạo hiệu năng mô hình, phá vỡ tính hợp lệ thống kê của thực nghiệm học máy và là lỗi phương pháp luận nghiêm trọng nhất cần ngăn chặn tuyệt đối.

### II. Tính tái lập & chất lượng thực thi — Reproducibility

- Sản phẩm nộp chính **BẮT BUỘC (MUST)** là Jupyter Notebook `23810017_DoAn.ipynb` bám sát đúng cấu trúc 6 phần chuyên môn cộng mục Nhật ký AI của tệp khung `doan_Ki1_2026-2027.ipynb`.
- Notebook **BẮT BUỘC (MUST)** chạy lại tuần tự từ đầu đến cuối không lỗi (*Restart & Run All* đạt 0 lỗi ngoại lệ) trong tổng thời gian thực thi hợp lý (**< 3 phút**).
- **BẮT BUỘC (MUST)** cố định hạt giống ngẫu nhiên `random_state = 42` nhất quán ở mọi bước chia dữ liệu, kiểm tra chéo (*Cross-Validation*), huấn luyện mô hình, tìm kiếm siêu tham số, lấy mẫu lại `Bootstrap` và tính `Permutation Importance`.
- **BẮT BUỘC (MUST)** tuân thủ điều khoản dữ liệu NORC GSS: có đoạn mã minh bạch kiểm tra tệp dữ liệu cục bộ hoặc tự tải/trích xuất từ nguồn chính thức của NORC, không nhúng thông tin định danh cá nhân (PII), và in đối chiếu kiểm chứng rõ ràng số dòng cùng số ô thiếu trước và sau khi làm sạch.

**Lý do (Rationale):** Đảm bảo giảng viên và người đánh giá có thể tái lập chính xác 100% mọi bảng biểu, con số trên môi trường chuẩn, đồng thời sẵn sàng cho yêu cầu chỉnh sửa nhỏ và chạy lại trực tiếp trong buổi vấn đáp.

### III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng

- **BẮT BUỘC (MUST)** ưu tiên các mô hình dễ hiểu, giải thích được cơ chế hoạt động (`DummyClassifier` làm mô hình ngây thơ *baseline*, `LogisticRegression`, `DecisionTreeClassifier` / `RandomForestClassifier` / `HistGradientBoostingClassifier`) thay vì chạy đua theo các mô hình phức tạp khó giải thích khi vấn đáp.
- **BẮT BUỘC (MUST)** so sánh các mô hình bằng `Stratified K-Fold Cross-Validation` trên tập huấn luyện và thực hiện tinh chỉnh siêu tham số (`GridSearchCV` hoặc `RandomizedSearchCV`) trên tập huấn luyện cho ít nhất 1 mô hình.
- **BẮT BUỘC (MUST)** chọn và biện luận độ đo chính phù hợp với bài toán phân lớp nhị phân có tỷ lệ lớp khoảng `41,2%` / `58,8%` trong bối cảnh Nhân sự (HR): phân tích rõ chi phí sai lầm bất đối xứng giữa *False Negative* so với *False Positive*, đồng thời báo cáo đầy đủ `F1-score`, `Recall`, `Precision`, `ROC-AUC` và `Confusion Matrix`.
- **BẮT BUỘC (MUST)** định lượng độ bất định của kết quả bằng độ lệch chuẩn qua các lần kiểm tra chéo (CV) và khoảng tin cậy `Bootstrap 95%` trên tập kiểm tra; giải thích mô hình bằng `Permutation Importance` và phân tích chi tiết ít nhất **5 trường hợp dự đoán sai lớn nhất**.

**Lý do (Rationale):** Bám sát mục tiêu cốt lõi của môn học — một mô hình đơn giản, được đánh giá trung thực kèm khoảng bất định và phân tích sai số rõ ràng có giá trị thực tiễn cao hơn một mô hình phức tạp nhưng thiếu kiểm chứng.

### IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát

- Nhãn `trynewjb` phản ánh **Ý ĐỊNH tự khai** tìm việc mới trong 12 tháng tới, **KHÔNG** phải hành vi nghỉ việc thực tế đã xảy ra; mọi phân tích và nhận xét **BẮT BUỘC (MUST)** dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"*, **TUYỆT ĐỐI KHÔNG (MUST NOT)** đồng nhất với hành vi nghỉ việc thực tế.
- Dữ liệu GSS Quality of Worklife là dữ liệu khảo sát quan sát cắt ngang lặp lại (giai đoạn 2002–2022 tại Mỹ); mọi kết luận **BẮT BUỘC (MUST)** chỉ dừng ở **MỐI LIÊN HỆ thống kê**, **TUYỆT ĐỐI KHÔNG (MUST NOT)** khẳng định quan hệ nhân quả.
- Mọi khuyến nghị cho bộ phận Nhân sự (HR) **BẮT BUỘC (MUST)** chỉ áp dụng ở cấp chính sách nhóm/phòng ban nhằm cải thiện môi trường và điều kiện làm việc; **TUYỆT ĐỐI KHÔNG (MUST NOT)** dùng mô hình để phán xét, sàng lọc hay ra quyết định nhân sự lên từng cá nhân.

**Lý do (Rationale):** Đảm bảo chuẩn mực trung thực học thuật đối với dữ liệu khảo sát xã hội học và tuân thủ đạo đức ứng dụng AI/Học máy trong quản trị nguồn nhân lực.

### V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI

- **BẮT BUỘC (MUST)** trình bày toàn bộ báo cáo bằng **tiếng Việt** rõ ràng, mạch lạc, súc tích. Notebook chính là báo cáo hoàn chỉnh: **MỌI** bảng số liệu, biểu đồ và con số kết quả quan trọng **BẮT BUỘC (MUST)** có đoạn Markdown nhận xét ngay bên dưới, trích dẫn con số cụ thể khớp với kết quả chạy code và nêu rõ ý nghĩa thực tế.
- Ở Phần 5 (*AI đương đại*) và mục *Nhật ký AI*: **BẮT BUỘC (MUST)** ghi nhận trung thực công cụ AI, cấp độ sử dụng, prompt chính, các lỗi phương pháp của AI và tự viết đoạn mã tính toán lại để **kiểm chứng độc lập ít nhất 3 con số cụ thể** do AI đưa ra.

**Lý do (Rationale):** Thực thi nghiêm quy định minh bạch học thuật của môn học (phần dùng AI không khai báo hoặc không kiểm chứng bị giới hạn tối đa 50% số điểm) và giúp người đọc nắm bắt trọn vẹn lập luận ngay trên Notebook.

## Ràng buộc Kỹ thuật, Dữ liệu & Sản phẩm Bàn giao

- **Định danh sản phẩm**: Tệp nộp chính `23810017_DoAn.ipynb` (cùng `23810017_NhatKyAI.md` nếu tách riêng phần phụ lục bằng chứng AI), giữ nguyên đề mục 6 phần và bảng Nhật ký AI theo khung `doan_Ki1_2026-2027.ipynb`.
- **Môi trường & thư viện**: Sử dụng hệ sinh thái Python khoa học dữ liệu tiêu chuẩn trong `.venv` (`numpy`, `pandas`, `scipy`, `matplotlib`, `seaborn`, `scikit-learn`); tránh phụ thuộc các gói ngoài luồng khó cài đặt để đảm bảo khả năng chạy lại độc lập.
- **Chuẩn dữ liệu đầu vào**: Khảo sát thực tế NORC General Social Survey — Quality of Worklife (6 đợt 2002, 2006, 2010, 2014, 2018, 2022; quy mô chuẩn 8.025 người lao động làm thuê), đáp ứng đầy đủ điều kiện dữ liệu thật công khai, không chứa thông tin cá nhân, vượt ngưỡng tối thiểu 300 dòng × 5 cột và không trùng lặp với các bộ dữ liệu minh họa trong bài giảng.

## Quy trình Thực hiện & Cổng Kiểm soát Chất lượng (Quality Gates)

- **Cổng 1 — Kiểm tra Thiết kế trước Triển khai**: Mọi bản đặc tả (`spec.md`), kế hoạch kỹ thuật (`plan.md`) và danh sách đầu việc (`tasks.md`) **BẮT BUỘC (MUST)** vượt qua bước đối chiếu với 5 Nguyên tắc cốt lõi — đặc biệt là thứ tự tách `train/test` trước tiền xử lý, đóng gói `Pipeline` và danh sách biến bị loại bỏ.
- **Cổng 2 — Đối chiếu Barem 10 Điểm**: Sản phẩm **BẮT BUỘC (MUST)** đáp ứng trọn vẹn yêu cầu của từng phần chấm điểm: Phần 1 Bài toán & dữ liệu (1,0đ), Phần 2 Làm sạch & khám phá dữ liệu với tối thiểu 3 biểu đồ gắn trực tiếp câu hỏi dự đoán (1,5đ), Phần 3 Mô hình học máy (2,5đ), Phần 4 Kiểm chứng & giải thích (1,5đ), Phần 5 AI đương đại (1,5đ), Phần 6 Kết luận (0,5đ) và Nhật ký AI phục vụ Trình bày & vấn đáp (1,5đ).
- **Cổng 3 — Nghiệm thu Thực thi & Đồng bộ Số liệu**: Trước khi chốt bàn giao, **BẮT BUỘC (MUST)** chạy lại toàn bộ Notebook từ trạng thái sạch (*Restart & Run All* < 3 phút, 0 lỗi) và kiểm tra chéo để mọi con số trích dẫn trong ô Markdown khớp chính xác 100% với output thực tế của ô code.

## Governance

- Hiến pháp này (`constitution.md`) có hiệu lực cao nhất đối với mọi quy ước, thiết kế và mã nguồn của đồ án. Bất kỳ điểm không nhất quán nào giữa `spec.md`, `plan.md`, `tasks.md` hoặc `23810017_DoAn.ipynb` với tài liệu này đều được phân loại là lỗi mức `CRITICAL` và **BẮT BUỘC (MUST)** được khắc phục theo đúng Hiến pháp.
- **Quy trình sửa đổi (Amendment Procedure)**: Mọi đề xuất thay đổi nguyên tắc **BẮT BUỘC (MUST)** được thực hiện tường minh qua quy trình cập nhật `.specify/memory/constitution.md`, ghi rõ lý do điều chỉnh, cập nhật *Sync Impact Report* và rà soát đồng bộ các tài liệu đặc tả/kế hoạch liên quan.
- **Chính sách phiên bản (Versioning Policy)**: Tuân theo quy tắc Semantic Versioning (`MAJOR.MINOR.PATCH`):
  - `MAJOR`: Loại bỏ hoặc thay đổi không tương thích ngược đối với bất kỳ nguyên tắc bắt buộc hay quy tắc quản trị cốt lõi nào.
  - `MINOR`: Bổ sung nguyên tắc mới, mục kiểm soát mới hoặc mở rộng đáng kể các yêu cầu bắt buộc.
  - `PATCH`: Tinh chỉnh diễn đạt, làm rõ thuật ngữ hoặc sửa lỗi trình bày không làm thay đổi bản chất quy tắc.
- **Rà soát tuân thủ (Compliance Review)**: Mọi bước lập kế hoạch (`/speckit.plan`), phân tích chéo (`/speckit.analyze`), thực thi (`/speckit.implement`) và rà soát hội tụ (`/speckit.converge`) **BẮT BUỘC (MUST)** kiểm tra và xác nhận tuân thủ toàn bộ 5 Nguyên tắc cốt lõi cùng 3 Cổng Kiểm soát Chất lượng.

**Version**: 1.0.0 | **Ratified**: 2026-12-25 | **Last Amended**: 2026-12-25
