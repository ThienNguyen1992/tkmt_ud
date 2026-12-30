# Feature Specification: Phần 4 — Kiểm chứng và Giải thích Mô hình

**Feature Branch**: `004-part4-verification-and-explainability`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Thực hiện Yêu cầu 4 (Phần 4: Kiểm chứng và giải thích - 1.5 điểm) bổ sung tiếp nối vào mục 4 của `23810017_DoAn.ipynb` (giữ nguyên Phần 1, 2, 3 và sử dụng đúng mô hình đã chốt ở cuối Phần 3). Cần trả lời đầy đủ bằng code, biểu đồ và nhận xét cho cả 4 nội dung của Phần 4: (1) Kết quả chắc chắn đến đâu: kết hợp độ lệch chuẩn 5-fold CV và thực hiện lấy mẫu lại Bootstrap 1.000 lần (`random_state=42`) trên kết quả tập kiểm tra để tính khoảng tin cậy 95% cho ROC-AUC, F1-score, Recall, Precision kèm biểu đồ phân phối Bootstrap; (2) Mô hình dựa vào đâu: tính độ quan trọng hoán vị (`Permutation Importance`, `n_repeats=10`, `random_state=42`) theo đúng 48 biến đặc trưng gốc trên tập kiểm tra, vẽ biểu đồ Top 15 đặc trưng quan trọng nhất kèm thanh độ lệch chuẩn và đối chiếu xem các yếu tố hàng đầu (như hài lòng công việc `satjob1`, tuổi `age`, độ dễ tìm việc tương tự `jobfind1`, công bằng thu nhập `fairearn`, an toàn việc làm `jobsecok`...) có hợp lý với hiểu biết thực tế về nhân sự không; (3) Phân tích lỗi: trích xuất ít nhất 6 trường hợp dự đoán sai nặng nhất trên tập kiểm tra (3 ca False Positive có xác suất dự đoán cao nhất nhưng nhãn thật là 0, và 3 ca False Negative có xác suất dự đoán thấp nhất nhưng nhãn thật là 1), in bảng hồ sơ các đặc trưng chính của từng người và giải thích cụ thể vì sao mô hình dự đoán sai ở từng ca; (4) Rà soát rò rỉ dữ liệu: kiểm tra tổng thể lại danh sách 48 biến, quy trình tách test trước EDA/Pipeline và mức điểm thực tế đạt được để chứng minh kết quả trung thực, không bị \"quá đẹp\" giả tạo do rò rỉ dữ liệu."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Định lượng Độ Bất định bằng Độ lệch chuẩn CV & Bootstrap 95% (Priority: P1)

Giảng viên chấm bài và người quản lý Nhân sự (HR) xem Mục 4.1 trong `23810017_DoAn.ipynb` để biết hiệu năng đạt được trên tập kiểm tra (`1.605` mẫu) của mô hình đã chốt ở cuối Phần 3 ổn định và chắc chắn đến đâu khi đối chiếu độ lệch chuẩn giữa 5 folds CV với khoảng tin cậy Bootstrap 95% (`1.000` lần lấy mẫu lại có hoàn lại).

**Why this priority**: Một chỉ số đơn lẻ trên tập test có thể biến thiên do chọn mẫu hữu hạn; khoảng tin cậy Bootstrap 95% cùng độ lệch chuẩn CV là chuẩn mực thống kê bắt buộc của môn học (*Phương pháp mô phỏng ngẫu nhiên — Phần 3*) để đánh giá độ tin cậy thực sự của mô hình.

**Independent Test**: Chạy Mục 4.1 sử dụng trực tiếp các mảng dự đoán `y_test`, `y_prob_test`, `y_pred_test` đã lưu từ Phần 3 (không huấn luyện lại), xác nhận bảng kết quả có đủ ước lượng điểm và khoảng tin cậy 95% cho `ROC-AUC`, `F1-score`, `Recall`, `Precision`, cùng biểu đồ phân phối Bootstrap sắc nét và nhận xét tiếng Việt ngay bên dưới.

**Acceptance Scenarios**:

1. **Given** kết quả dự đoán trên tập kiểm tra từ cuối Phần 3 (`1.605` mẫu) và độ lệch chuẩn 5-fold CV trên tập huấn luyện, **When** thực hiện lấy mẫu lại Bootstrap `1.000` lần (hạt giống `42`), **Then** hệ thống xuất bảng tổng hợp điểm ước lượng, khoảng tin cậy 95% (`[percentile 2,5%, 97,5%]`) trên tập test cùng độ lệch chuẩn 5-fold CV cho `ROC-AUC`, `F1-score`, `Recall`, `Precision`, và vẽ biểu đồ phân phối Bootstrap với đường mốc trung bình/khoảng tin cậy 95% kèm nhận xét định lượng ngay bên dưới.

---

### User Story 2 - Giải thích Mô hình theo 48 Đặc trưng Gốc bằng Permutation Importance (Priority: P1)

Người quản lý Nhân sự (HR) và giảng viên xem Mục 4.2 để hiểu mô hình đã chốt ở Phần 3 thực sự dựa vào những yếu tố công việc và cảm nhận QWL nào trong số `48` đặc trưng gốc để đưa ra dự đoán, và đối chiếu mức độ hợp lý của các đặc trưng dẫn đầu với thực tiễn quản trị nhân sự.

**Why this priority**: Giúp mở "hộp đen" của mô hình cây tăng cường gradient (`HistGradientBoosting`), chứng minh mô hình học đúng tín hiệu chuyên môn nhân sự thay vì bám vào nhiễu ngẫu nhiên, đồng thời tạo căn cứ định lượng cho khuyến nghị chính sách cấp nhóm ở Phần 6.

**Independent Test**: Chạy Mục 4.2 tính `Permutation Importance` (`n_repeats=10`, `random_state=42`) trên đúng `48` cột đặc trưng gốc của `best_model`, xác nhận bảng xếp hạng và biểu đồ Top 15 đặc trưng kèm thanh sai số (`Mean ± Std`) hiển thị đầy đủ bằng tiếng Việt và có nhận xét đối chiếu chuyên môn HR ngay bên dưới.

**Acceptance Scenarios**:

1. **Given** `best_model` đã khớp trên tập huấn luyện và tập dữ liệu kiểm tra `48` đặc trưng gốc, **When** tính độ quan trọng hoán vị `10` lần lặp với hạt giống `42`, **Then** báo cáo hiển thị bảng và biểu đồ Top 15 đặc trưng có ảnh hưởng lớn nhất (kèm thanh độ lệch chuẩn và mô tả ý nghĩa tiếng Việt), đối chiếu trực tiếp tính hợp lý về mặt nhân sự của các yếu tố hàng đầu (như hài lòng công việc, tuổi, thâm niên, độ dễ tìm việc mới, công bằng thu nhập, an toàn việc làm, căng thẳng...) và nêu rõ mối liên hệ thống kê (không khẳng định nhân quả).

---

### User Story 3 - Phân tích Sâu ít nhất 6 Trường hợp Dự đoán Sai Nặng Nhất (Priority: P1)

Giảng viên và người làm mô hình xem Mục 4.3 phân tích hồ sơ chi tiết của ít nhất `6` người lao động bị mô hình dự đoán tự tin nhất nhưng sai nhãn thật (`3` ca *False Positive* có xác suất cao nhất dù nhãn thật `0`, và `3` ca *False Negative* có xác suất thấp nhất dù nhãn thật `1`) để hiểu rõ giới hạn dữ liệu khảo sát và nguyên nhân sai sót của mô hình.

**Why this priority**: Phân tích sai số giúp nhận diện các trường hợp đặc thù mà bảng câu hỏi định lượng không nắm bắt được (như yếu tố cá nhân, ràng buộc gia đình, cơ hội đột xuất hoặc trả lời mâu thuẫn), thể hiện tư duy phản biện khoa học của sinh viên khi vấn đáp.

**Independent Test**: Kiểm tra bảng hồ sơ `6` trường hợp (`3` FP nặng nhất + `3` FN nặng nhất) kèm đầy đủ giá trị đặc trưng trọng yếu và đoạn phân tích lý do sai cụ thể cho từng ca ngay bên dưới.

**Acceptance Scenarios**:

1. **Given** tập dự đoán trên `1.605` mẫu kiểm tra, **When** lọc `3` ca *False Positive* có `y_prob_test` cao nhất (nhãn thật `0`) và `3` ca *False Negative* có `y_prob_test` thấp nhất (nhãn thật `1`), **Then** báo cáo in bảng hồ sơ các đặc trưng chính (dùng mã ẩn danh theo chỉ số hàng, không PII) và viết giải thích cụ thể nguyên nhân vì sao mô hình nhầm lẫn ở từng trường hợp.

---

### User Story 4 - Rà soát Toàn diện Nguy cơ Rò rỉ Dữ liệu & Cập nhật Nhật ký AI Phần 4 (Priority: P2)

Giảng viên kiểm tra Mục 4.4 để xác nhận đồ án đã rà soát lại toàn bộ chuỗi quy trình từ Phần 1 đến Phần 4: danh sách `48` biến, thứ tự tách tập test trước EDA/Pipeline, sự nhất quán giữa điểm CV trên train và điểm trên test, qua đó chứng minh kết quả đạt được là trung thực chứ không bị "quá đẹp" giả tạo do rò rỉ dữ liệu, đồng thời bảo toàn Phần 1–3, khung Phần 5–6 và cập nhật Nhật ký AI Phần 4.

**Why this priority**: Đáp ứng tiêu chí thứ 4 của Phần 4 (*"Rà soát rò rỉ dữ liệu: rà lại danh sách đặc trưng và quy trình; kết quả có quá đẹp không?"*) và hoàn chỉnh hồ sơ minh bạch AI cho Phần 4.

**Independent Test**: Kiểm tra bảng rà soát chống rò rỉ ở Mục 4.4, kiểm tra Phần 1–3 & khung Phần 5–6 còn nguyên vẹn, và kiểm tra hàng Phần 4 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` cũng như trong `23810017_NhatKyAI.md`.

**Acceptance Scenarios**:

1. **Given** toàn bộ quy trình thực nghiệm từ Phần 1 đến hết Phần 3, **When** thực hiện rà soát kiểm toán ở Mục 4.4, **Then** báo cáo hiển thị bảng kiểm chứng tự động xác nhận `0` cột cấm trong `48` đặc trưng, tách test trước mọi thống kê EDA/Pipeline, hiệu năng trên tập test (`~0,815` ROC-AUC / `~0,704` F1) nhất quán với `5-fold CV` (`~0,806` ROC-AUC) và phản ánh đúng giới hạn tự nhiên của dữ liệu khảo sát thái độ con người (không bị cao giả tạo `0,95–0,99`).
2. **Given** việc hoàn thành Phần 4, **When** kiểm tra toàn bộ `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`, **Then** Phần 1, 2, 3 giữ nguyên nội dung/kết quả, khung Phần 5–6 giữ nguyên sạch sẽ, và Nhật ký AI Phần 4 được điền đầy đủ ở cả hai tệp.

---

### Edge Cases

- **Mẫu Bootstrap ngẫu nhiên không có đủ cả 2 lớp hoặc mẫu trùng**: Với `n = 1.605` và tỷ lệ lớp `41,18% / 58,82%`, xác suất một lần lấy mẫu lại `1.605` phần tử chỉ toàn 1 lớp gần như bằng `0`, nhưng hàm Bootstrap vẫn nên kiểm tra an toàn (`len(np.unique(y_boot)) == 2`) để không bị lỗi khi tính `roc_auc_score`.
- **Thời gian chạy `Permutation Importance` trên `1.605 × 48` với `HistGradientBoostingClassifier`**: Với `48` cột × `10` lần lặp = `480` lần gọi `predict_proba` trên `1.605` dòng, cần kiểm chứng thời gian chạy để đảm bảo tổng thời gian toàn notebook (Phần 1 → Phần 4) vẫn nằm gọn trong giới hạn `< 3 phút` của Hiến pháp.
- **Độ đo dùng cho `Permutation Importance`**: Vì mô hình chốt ở Phần 3 được đánh giá theo `ROC-AUC` (năng lực xếp hạng tổng quát trên xác suất) và `F1-score` tại ngưỡng khóa `0,34`, việc tính `Permutation Importance` theo `roc_auc` (độc lập ngưỡng, phản ánh trực tiếp mức độ suy giảm khả năng phân tách xác suất) hoặc đồng thời kiểm chứng với ngưỡng `0,34` cần được chọn nhất quán và giải thích rõ.
- **Khác biệt giữa `y_prob` cực đoan ở `3` ca FP và `3` ca FN khi phân tích lỗi**: Ở cả 6 ca sai nặng nhất, có thể có các biến bị thiếu (`NaN` trong hồ sơ gốc như `realrinc` hoặc `promtefr`) — cần hiển thị rõ giá trị gốc (kể cả khi `NaN`) để giải thích trung thực lý do mô hình thiếu thông tin hoặc gặp mâu thuẫn giữa thái độ công việc và quyết định tự khai.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Toàn bộ nội dung và kết quả Phần 1, Phần 2, Phần 3 cùng khung đề mục Phần 5 và Phần 6 trong `23810017_DoAn.ipynb` BẮT BUỘC được giữ nguyên vẹn; mọi nội dung mới chỉ được bổ sung vào mục `## 4. Kiểm chứng và giải thích (1.5 điểm)` và hàng Phần 4 của bảng Nhật ký AI, sử dụng trực tiếp `best_model`, `best_threshold`, `y_prob_test`, `y_pred_test` đã chốt ở cuối Phần 3.
- **FR-002**: Mục **4.1 — Kiểm chứng độ bất định (CV Std & Bootstrap 95%)** BẮT BUỘC kết hợp độ lệch chuẩn từ `5-fold CV` ở Phần 3 với quy trình Bootstrap `1.000` lần (`random_state=42`) trên kết quả tập kiểm tra (`1.605` mẫu) để tính ước lượng điểm và khoảng tin cậy `95%` cho cả 4 độ đo `ROC-AUC`, `F1-score`, `Recall`, `Precision`, xuất bảng đối chiếu và biểu đồ phân phối Bootstrap kèm nhận xét tiếng Việt ngay bên dưới.
- **FR-003**: Mục **4.2 — Giải thích mô hình bằng Permutation Importance** BẮT BUỘC tính độ quan trọng hoán vị (`n_repeats=10`, `random_state=42`) trên đúng **`48` đặc trưng gốc** của `X_test` với `best_model`, xuất bảng và biểu đồ Top 15 đặc trưng quan trọng nhất kèm thanh độ lệch chuẩn và tên/ý nghĩa tiếng Việt, kèm nhận xét đối chiếu tính hợp lý với kiến thức nhân sự thực tiễn ngay bên dưới (chỉ kết luận *mối liên hệ thống kê*).
- **FR-004**: Mục **4.3 — Phân tích lỗi sâu trên ít nhất 6 trường hợp sai nặng nhất** BẮT BUỘC trích xuất đúng `3` ca *False Positive* có xác suất dự đoán cao nhất (`y_true == 0`) và `3` ca *False Negative* có xác suất dự đoán thấp nhất (`y_true == 1`) từ tập kiểm tra, hiển thị bảng hồ sơ các đặc trưng chính (dùng mã dòng ẩn danh, không PII) và viết giải thích cụ thể nguyên nhân sai cho từng trường hợp ngay bên dưới.
- **FR-005**: Mục **4.4 — Rà soát tổng thể nguy cơ rò rỉ dữ liệu** BẮT BUỘC kiểm chứng lại danh sách `48` đặc trưng (`0` biến cấm/hậu nghiệm/định danh/trọng số), xác nhận quy trình tách test trước EDA & đóng gói `Pipeline`, và phân tích khoảng cách hợp lý giữa hiệu năng CV (~`0,806` ROC-AUC) và Test (~`0,815` ROC-AUC) để chứng minh kết quả trung thực, không bị "quá đẹp" giả tạo.
- **FR-006**: MỌI bảng số liệu và biểu đồ trong Phần 4 BẮT BUỘC có đoạn Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới khớp 100% với output thực tế và dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"*.
- **FR-007**: Hàng Phần 4 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` và mục Phần 4 trong `23810017_NhatKyAI.md` BẮT BUỘC được cập nhật đầy đủ công cụ, cấp độ, prompt chính, điểm đúng/sai của AI và bằng chứng tự kiểm chứng độc lập các con số Phần 4.

### Key Entities *(include if feature involves data)*

- **Báo cáo Độ Bất định Bootstrap (`BootstrapUncertaintyReport`)**: Kết quả `1.000` lần lấy mẫu lại (`random_state=42`) trên `(y_test, y_prob_test, y_pred_test)` cho khoảng tin cậy `95%` của `ROC-AUC`, `F1-score`, `Recall`, `Precision` kết hợp với độ lệch chuẩn CV.
- **Bảng & Biểu đồ Độ Quan trọng Hoán vị (`PermutationImportance48`)**: Mức suy giảm độ đo khi hoán vị từng cột trong `48` đặc trưng gốc (`n_repeats=10`, `random_state=42`) kèm `Mean ± Std` cho Top 15 đặc trưng.
- **Hồ sơ Phân tích Sai số Cực đoan (`TopErrorCaseProfiles`)**: `6` bản ghi sai nặng nhất (`3` FP có `y_prob_test` cao nhất + `3` FN có `y_prob_test` thấp nhất) kèm giá trị các đặc trưng trọng yếu và luận giải nguyên nhân.
- **Bảng Kiểm toán Chống Rò rỉ Tổng thể (`EndToEndLeakageAudit`)**: Kiểm tra tự động toàn bộ `48` cột, quy trình tách trước EDA/Pipeline và đối chiếu tính hợp lý CV vs Test.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Hoàn tất đầy đủ cả 4 nội dung của Phần 4 (1,5 điểm) bằng code, bảng số liệu, `2` biểu đồ sắc nét (Phân phối Bootstrap & Top 15 Permutation Importance) và bảng hồ sơ `6` ca lỗi nặng nhất kèm nhận xét định lượng tiếng Việt khớp 100% output.
- **SC-002**: Toàn bộ quá trình Bootstrap (`1.000` lần) và Permutation Importance (`48` biến × `10` lần lặp) chạy lại hoàn chỉnh từ Phần 1 đến hết Phần 4 (*Restart & Run All*) đạt **0 lỗi**, **0 cảnh báo** trong tổng thời gian dưới **150 giây** (nằm gọn dưới ngưỡng `< 3 phút` toàn bài của Hiến pháp).
- **SC-003**: Rà soát rò rỉ dữ liệu xác nhận `0` cột cấm trong tập đặc trưng và độ chênh lệch `|Test ROC-AUC - CV ROC-AUC| < 0,02`, chứng minh không có dấu hiệu rò rỉ hay quá khớp.
- **SC-004**: Nhật ký AI cho Phần 4 được cập nhật đồng bộ ở cả `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`.

## Assumptions

- Phép tính `Permutation Importance` trên đối tượng `best_model` (`Pipeline`) tác động trực tiếp lên từng cột trong `48` đặc trưng gốc của `X_test` trước khi đi qua `ColumnTransformer` (do đó không bị xé nhỏ thành `174` cột One-Hot rời rạc mà giữ đúng ý nghĩa của 48 câu hỏi khảo sát gốc).
- Mọi tính toán độ bất định Bootstrap ở Mục 4.1 tái sử dụng mảng `y_prob_test` và `y_pred_test` đã tính ở cuối Phần 3 mà không tinh chỉnh lại ngưỡng hay tham số trên tập kiểm tra.
