# Feature Specification: Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc (Zero-Leakage Pipeline)

**Feature Branch**: `003-part3-ml-modeling`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Thực hiện Yêu cầu 3 (Phần 3: Mô hình học máy - 2.5 điểm) bổ sung tiếp nối vào mục 3 của `23810017_DoAn.ipynb` (bảo toàn nguyên vẹn Phần 1 và Phần 2). Cần hoàn thành đầy đủ cả 5 yêu cầu chấm điểm của Phần 3: (1) Xác nhận dùng lại đúng phép tách tập train (6.420 mẫu) và tập test giữ riêng (1.605 mẫu, `stratify=y`, `random_state=42`) đã khóa trước đó và chỉ chạm vào tập test đúng 1 lần duy nhất ở bước cuối cùng của Phần 3; (2) Xây dựng quy trình tiền xử lý khép kín bằng `ColumnTransformer` và `Pipeline` (điền ô thiếu bằng median + chuẩn hóa `StandardScaler` cho biến định lượng; điền ô thiếu + mã hóa `OneHotEncoder(handle_unknown=\"ignore\")` cho biến phân loại và biến thứ bậc Likert QWL); (3) Huấn luyện mô hình ngây thơ `DummyClassifier` làm mốc chuẩn và so sánh ít nhất 3 mô hình học máy khác nhau (`LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`) bằng kiểm tra chéo phân tầng 5-fold (`StratifiedKFold`, `random_state=42`) trên tập train, xuất bảng Mean ± Std của các độ đo, sau đó thực hiện tìm kiếm siêu tham số (Hyperparameter Tuning bằng Cross-Validation trên tập train) cho ít nhất 1-2 mô hình tốt nhất; (4) Biện luận chặt chẽ việc chọn độ đo phù hợp với bối cảnh HR (so sánh chi phí bỏ sót nhân viên sắp nghỉ False Negative đắt hơn nhiều so với hỗ trợ nhầm False Positive, giải thích vai trò của ROC-AUC, F1-score, Recall, Precision, ma trận nhầm lẫn và lựa chọn ngưỡng xác suất tối ưu chi phí nếu cần trên tập train bằng out-of-fold predictions); (5) Chốt 1 mô hình tốt nhất từ tập train, fit trên toàn bộ tập train và báo cáo kết quả đánh giá ĐÚNG MỘT LẦN trên tập test kèm biểu đồ Confusion Matrix, đường cong ROC / Calibration và nhận xét chi tiết."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Xác nhận Phân tách Khóa Kín & Quy trình Tiền xử lý Chống Rò rỉ (Priority: P1)

Giảng viên chấm bài kiểm tra đầu Phần 3 trong `23810017_DoAn.ipynb` để xác nhận quy trình tiếp tục sử dụng đúng tập huấn luyện (`6.420` mẫu) và tập kiểm tra (`1.605` mẫu, phân tầng, hạt giống `42`) đã tách khóa từ trước, đồng thời đóng gói mọi bước điền khuyết, chuẩn hóa và mã hóa trong một quy trình tiền xử lý khép kín chỉ học tham số từ từng phần dữ liệu huấn luyện.

**Why this priority**: Ngăn chặn rò rỉ dữ liệu (*Zero Data Leakage*) là nguyên tắc bất khả xâm phạm của Hiến pháp đồ án; mọi mô hình chỉ có giá trị kiểm chứng nếu bộ tiền xử lý không bao giờ nhìn thấy thông tin phân phối của tập kiểm tra hay các fold kiểm định ngoài vòng lặp kiểm tra chéo.

**Independent Test**: Kiểm tra đoạn đầu Phần 3 trong `23810017_DoAn.ipynb` xác nhận kích thước `X_train (6420, 48)` và `X_test (1605, 48)` khớp với Phần 2, toàn bộ `48` đặc trưng được phân nhóm chuẩn xác (nhóm định lượng vs nhóm phân loại/thứ bậc Likert QWL) và quy trình tiền xử lý khép kín chưa từng khớp dữ liệu kiểm tra trước bước đánh giá cuối.

**Acceptance Scenarios**:

1. **Given** `X_train`, `X_test`, `y_train`, `y_test` đã tách khóa ở Phần 2, **When** khởi tạo Phần 3, **Then** báo cáo xác nhận lại số lượng mẫu hai tập (`6.420` huấn luyện / `1.605` kiểm tra), tỷ lệ hai lớp đồng nhất (~`41,2%` / ~`58,8%`) và cam kết chỉ chạm vào `X_test`, `y_test` đúng **1 lần duy nhất** ở bước đánh giá cuối Phần 3.
2. **Given** `48` đặc trưng đầu vào vẫn còn `3.314` ô thiếu trên tập huấn luyện, **When** xây dựng bộ tiền xử lý, **Then** nhóm biến định lượng được điền khuyết bằng trung vị và đưa về cùng thang đo chuẩn, còn nhóm biến phân loại và thứ bậc Likert QWL được điền khuyết bằng giá trị phổ biến nhất và mã hóa thành các cột chỉ báo nhị phân (xử lý an toàn nhãn chưa gặp), toàn bộ đóng gói khép kín bên trong từng luồng huấn luyện mô hình.

---

### User Story 2 - So sánh Mô hình Ngây thơ, 3 Mô hình Học máy & Tinh chỉnh Siêu tham số trên Tập Huấn luyện (Priority: P1)

Người đánh giá chuyên môn xem bảng đối chiếu kiểm tra chéo 5-fold phân tầng trên tập huấn luyện giữa mô hình ngây thơ (*baseline*) và 3 họ mô hình học máy giải thích được (tuyến tính, rừng ngẫu nhiên và tăng cường gradient dựa trên cây), kèm bước tinh chỉnh siêu tham số cho các mô hình triển vọng nhất hoàn toàn trên tập huấn luyện.

**Why this priority**: Chứng minh mô hình học máy thực sự vượt trội rõ rệt so với đoán ngẫu nhiên/lớp đa số bằng quy trình so sánh công bằng có định lượng độ ổn định (`Mean ± Std`), đồng thời nâng cao năng lực tổng quát hóa thông qua tinh chỉnh siêu tham số hợp lệ không đụng chạm tập kiểm tra.

**Independent Test**: Chạy các cell kiểm tra chéo và tìm kiếm siêu tham số trên tập huấn luyện `6.420` mẫu, xác nhận xuất hiện đầy đủ bảng `Mean ± Std` qua 5 folds cho mô hình ngây thơ + 3 mô hình học máy trên các độ đo (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`), kết quả tìm siêu tham số tối ưu cho 1–2 mô hình dẫn đầu, kèm nhận xét định lượng tiếng Việt ngay bên dưới.

**Acceptance Scenarios**:

1. **Given** tập huấn luyện `6.420` mẫu và quy trình tiền xử lý khép kín, **When** thực hiện kiểm tra chéo phân tầng `5-fold` (hạt giống `42`), **Then** hệ thống huấn luyện và báo cáo `Mean ± Std` cho mô hình ngây thơ và 3 mô hình học máy khác nhau (tuyến tính, rừng ngẫu nhiên, tăng cường gradient) trên toàn bộ các độ đo chính.
2. **Given** bảng xếp hạng kiểm tra chéo trên tập huấn luyện, **When** tinh chỉnh siêu tham số bằng kiểm tra chéo nội bộ trên tập huấn luyện cho 1–2 mô hình tốt nhất, **Then** báo cáo ghi nhận rõ không gian tìm kiếm, cấu hình tối ưu tìm được, điểm cải thiện CV sau tinh chỉnh và không sử dụng bất kỳ thông tin nào từ tập kiểm tra.

---

### User Story 3 - Biện luận Độ đo theo Chi phí HR & Tối ưu Ngưỡng Out-of-Fold trên Tập Huấn luyện (Priority: P1)

Người quản lý Nhân sự (HR) và giảng viên xem phần biện luận chọn độ đo và ngưỡng quyết định phân lớp để hiểu vì sao bỏ sót nhóm lao động có ý định đổi việc (*False Negative*) tốn kém hơn việc triển khai nhầm chính sách hỗ trợ cải thiện điều kiện làm việc cho nhóm thực ra vẫn gắn bó (*False Positive*), và xem quy trình xác định ngưỡng xác suất tối ưu chi phí chỉ từ dự đoán *out-of-fold* trên tập huấn luyện.

**Why this priority**: Bài toán HR có chi phí sai lầm bất đối xứng rõ rệt; chọn sai độ đo (chỉ nhìn `Accuracy`) hoặc chỉnh ngưỡng xác suất trên tập kiểm tra sẽ gây sai lệch nghiệm thu và vi phạm chống rò rỉ dữ liệu.

**Independent Test**: Kiểm tra phần thuyết minh Mục 3.4 và kết quả tính ngưỡng tối ưu từ dự đoán *out-of-fold* trên `6.420` mẫu huấn luyện, xác nhận phân tích rõ 2 loại sai lầm FN vs FP, vai trò từng độ đo (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, ma trận nhầm lẫn), và chứng minh ngưỡng lựa chọn được khóa lại trước khi đánh giá tập kiểm tra.

**Acceptance Scenarios**:

1. **Given** bối cảnh bộ phận HR xây dựng chính sách giữ chân và cải thiện môi trường làm việc ở cấp nhóm/phòng ban, **When** phân tích độ đo đánh giá, **Then** báo cáo giải trình rõ *False Negative* (bỏ sót dấu hiệu ý định nghỉ việc của nhóm nhân sự có rủi ro) dẫn tới tổn thất chi phí tuyển dụng, đào tạo lại và gián đoạn vận hành cao hơn nhiều so với *False Positive* (tốn chi phí khảo sát/cải thiện điều kiện làm việc cho nhóm vốn gắn bó), từ đó chọn tổ hợp độ đo ưu tiên `F1-score` & `Recall` đi kèm `ROC-AUC` và `Precision`.
2. **Given** mô hình đã chọn và tinh chỉnh trên tập huấn luyện, **When** đánh giá cân bằng ngưỡng xác suất trên dự đoán *out-of-fold* của 5 folds huấn luyện, **Then** hệ thống so sánh rõ ngưỡng mặc định (`0,50`) với ngưỡng tối ưu `F1-score`/chi phí HR (nếu có cải thiện đáng kể) và khóa dứt khoát cặp **(mô hình tốt nhất, ngưỡng quyết định)** hoàn toàn trên tập huấn luyện trước khi mở khóa tập kiểm tra.

---

### User Story 4 - Đánh giá Duy nhất Một lần trên Tập Kiểm tra & Cập nhật Nhật ký AI Phần 3 (Priority: P1)

Giảng viên kiểm tra bước chốt mô hình ở cuối Phần 3 để xác nhận mô hình tốt nhất được huấn luyện lại một lần trên toàn bộ `6.420` mẫu train và chấm điểm **đúng một lần duy nhất** trên `1.605` mẫu test, kèm đầy đủ số liệu độ đo, biểu đồ Ma trận nhầm lẫn (*Confusion Matrix*), đường cong ROC và đường cong hiệu chuẩn xác suất (*Calibration curve*), nhận xét chi tiết và cập nhật Nhật ký AI cho Phần 3.

**Why this priority**: Đây là bước kết luận thực nghiệm của Phần 3 (2,5 điểm), cung cấp đánh giá trung thực khả năng tổng quát hóa trên dữ liệu hoàn toàn mới và chuẩn bị sẵn mô hình đã khớp để sang Phần 4 kiểm chứng và giải thích.

**Independent Test**: Chạy đến hết Phần 3 trong `23810017_DoAn.ipynb`, xác nhận tập test `1.605` mẫu chỉ xuất hiện đúng 1 lần ở cell đánh giá cuối Phần 3, biểu đồ Confusion Matrix, ROC và Calibration hiển thị sắc nét bằng tiếng Việt với con số khớp tuyệt đối trong Markdown nhận xét, Phần 1–2 và khung Phần 4–6 giữ nguyên vẹn, và Nhật ký AI Phần 3 được cập nhật ở cả notebook lẫn `23810017_NhatKyAI.md`.

**Acceptance Scenarios**:

1. **Given** mô hình tốt nhất và ngưỡng đã khóa từ tập huấn luyện, **When** khớp lại trên toàn bộ `6.420` mẫu huấn luyện và dự đoán đúng **1 lần duy nhất** trên `1.605` mẫu kiểm tra, **Then** báo cáo hiển thị bảng tổng hợp toàn bộ độ đo trên tập test (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`) đối chiếu với điểm CV trên train (nhằm kiểm tra mức độ quá khớp), cùng biểu đồ Ma trận nhầm lẫn, đường cong ROC và đường cong hiệu chuẩn xác suất (*Calibration curve*) kèm nhận xét định lượng chi tiết ngay bên dưới.
2. **Given** việc hoàn thành Phần 3, **When** kiểm tra toàn bộ `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`, **Then** Phần 1 và Phần 2 không bị thay đổi, khung trống Phần 4–6 giữ nguyên sạch sẽ, và hàng Phần 3 trong Nhật ký AI ở cả hai tệp ghi nhận đầy đủ công cụ, cấp độ, prompt chính, điểm đúng/sai và kết quả tự kiểm chứng độc lập.

---

### Edge Cases

- **Thang đo thứ bậc Likert QWL trong `OneHotEncoder` vs mất thứ tự tự nhiên**: Việc dùng `OneHotEncoder(handle_unknown="ignore")` cho cả biến phân loại và biến thứ bậc Likert giúp các mô hình tuyến tính nắm bắt được hiệu ứng phi tuyến theo từng mức độ (ví dụ mức *"Không hài lòng"* nhảy vọt khác biệt so với *"Ít hài lòng"*), nhưng cần lưu ý đảm bảo mô hình cây/gradient boosting xử lý tốt ma trận đặc trưng sau mã hóa (đối với mô hình không hỗ trợ thưa thì cần xuất mảng dày tương thích).
- **Thời gian chạy kiểm tra chéo và tìm kiếm siêu tham số trong giới hạn < 3 phút toàn bài**: Với `6.420` mẫu × ~`140+` cột sau One-Hot Encoding, việc tìm lưới siêu tham số quá dày trên nhiều mô hình cùng lúc có thể kéo dài thời gian chạy *Restart & Run All*. Không gian tìm kiếm siêu tham số phải được thiết kế tinh gọn, tập trung vào các tham số có ảnh hưởng lớn nhất để toàn bộ Phần 1 → Phần 3 chạy hoàn tất mượt mà trong dưới `60–90` giây.
- **Khả năng hiệu chuẩn xác suất (*Probability Calibration*) khi dùng `class_weight="balanced"`**: Khi mô hình tuyến tính dùng cân bằng trọng số lớp (`class_weight="balanced"`), xác suất dự đoán thô có xu hướng bị đẩy cao hơn tỷ lệ thực tế (~`41,2%`), khiến đường cong hiệu chuẩn (*Calibration curve*) lệch về phía trên đường chéo nếu không chú ý phân biệt giữa ngưỡng `0,50` và xác suất thực. Báo cáo cần hiển thị rõ đường cong Calibration trên tập kiểm tra và giải thích chính xác hiện tượng này nếu xảy ra.
- **Phòng tránh chạm tập test khi tối ưu ngưỡng quyết định**: Việc quét ngưỡng xác suất (ví dụ từ `0,30` đến `0,70`) tuyệt đối không được thực hiện trên xác suất dự đoán của tập test; chỉ được phép thực hiện trên xác suất *out-of-fold* của 5 folds tập huấn luyện.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Toàn bộ nội dung và kết quả Phần 1, Phần 2 cùng các khung đề mục Phần 4, Phần 5, Phần 6 trong `23810017_DoAn.ipynb` BẮT BUỘC được giữ nguyên vẹn, sạch sẽ; mọi nội dung mới chỉ được bổ sung vào mục `## 3. Mô hình học máy (2.5 điểm)` và hàng Phần 3 của bảng Nhật ký AI.
- **FR-002**: Phần 3 BẮT BUỘC kế thừa và xác nhận lại chính xác phép phân tách khóa kín `6.420` mẫu huấn luyện / `1.605` mẫu kiểm tra (`test_size=0.2`, `stratify=y`, `random_state=42`) từ Phần 2, cam kết và bảo đảm tập kiểm tra chỉ được dùng **ĐÚNG MỘT LẦN DUY NHẤT** ở bước đánh giá cuối cùng của Phần 3.
- **FR-003**: Phần 3 BẮT BUỘC xây dựng quy trình tiền xử lý khép kín bằng bộ chuyển đổi cột theo nhóm biến (`ColumnTransformer`) tích hợp trong chuỗi xử lý (`Pipeline`): điền khuyết bằng trung vị (`median`) kết hợp chuẩn hóa (`StandardScaler`) cho nhóm biến định lượng, và điền khuyết bằng giá trị phổ biến nhất (`most_frequent`) kết hợp mã hóa `OneHotEncoder(handle_unknown="ignore")` cho nhóm biến phân loại và biến thứ bậc Likert QWL; bộ tiền xử lý chỉ được khớp (`fit`) trên tập dữ liệu huấn luyện (bên trong từng fold CV và trên toàn bộ tập train khi chốt mô hình).
- **FR-004**: Phần 3 BẮT BUỘC huấn luyện mô hình ngây thơ (`DummyClassifier`) làm mốc tham chiếu cơ sở và so sánh ít nhất **3 mô hình học máy thuộc các họ khác nhau** (`LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`) bằng kiểm tra chéo phân tầng `5-fold` (`StratifiedKFold`, `random_state=42`) trên `6.420` mẫu huấn luyện, xuất bảng `Mean ± Std` của đầy đủ các độ đo (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`) kèm nhận xét định lượng ngay bên dưới.
- **FR-005**: Phần 3 BẮT BUỘC thực hiện tinh chỉnh siêu tham số (*Hyperparameter Tuning* bằng `GridSearchCV` hoặc `RandomizedSearchCV` trên `5-fold CV` của tập huấn luyện, `random_state=42`) cho ít nhất **1–2 mô hình tốt nhất** từ vòng so sánh cơ sở, báo cáo rõ tham số tối ưu và điểm CV trước – sau tinh chỉnh kèm nhận xét tiếng Việt ngay bên dưới.
- **FR-006**: Phần 3 BẮT BUỘC có mục biện luận chặt chẽ việc chọn độ đo đánh giá phù hợp bối cảnh HR: phân tích chi phí sai lầm bất đối xứng giữa *False Negative* (bỏ sót nhân viên có ý định nghỉ việc) so với *False Positive* (hỗ trợ nhầm nhân viên vốn gắn bó), làm rõ vai trò của `ROC-AUC`, `F1-score`, `Recall`, `Precision` và ma trận nhầm lẫn; đồng thời khảo sát ngưỡng xác suất tối ưu chi phí/F1 trên **dự đoán *out-of-fold* của tập huấn luyện** (tuyệt đối không chạm tập test).
- **FR-007**: Phần 3 BẮT BUỘC chốt **duy nhất 1 mô hình tốt nhất** (cùng ngưỡng quyết định đã khóa trên tập train), khớp (`fit`) trên toàn bộ `6.420` mẫu huấn luyện và đánh giá **ĐÚNG MỘT LẦN DUY NHẤT** trên `1.605` mẫu kiểm tra, báo cáo đầy đủ các chỉ số trên tập test đối chiếu với CV trên tập train, vẽ biểu đồ **Confusion Matrix**, **đường cong ROC** và **đường cong Calibration** sắc nét bằng tiếng Việt kèm nhận xét định lượng chi tiết ngay bên dưới.
- **FR-008**: MỌI bảng số liệu và biểu đồ trong Phần 3 BẮT BUỘC có đoạn Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới, trích dẫn đúng 100% con số thực tế từ output chạy code và dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* (không đồng nhất với nghỉ việc thực tế, không suy diễn nhân quả).
- **FR-009**: Hàng Phần 3 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` và mục Phần 3 trong `23810017_NhatKyAI.md` BẮT BUỘC được cập nhật đầy đủ công cụ, cấp độ, prompt chính, điểm đúng/sai của AI và bằng chứng tự kiểm chứng độc lập các số liệu của Phần 3.

### Key Entities *(include if feature involves data)*

- **Quy trình Tiền xử lý Khép kín (`PreprocessingPipeline`)**: Tổ hợp xử lý tách bạch `6` biến định lượng (`median` + `StandardScaler`) và `42` biến phân loại/thứ bậc Likert QWL (`most_frequent` + `OneHotEncoder(handle_unknown="ignore")`) đóng gói trong `ColumnTransformer` + `Pipeline`.
- **Bảng Đối chiếu Kiểm tra Chéo (`ModelComparisonCVTable`)**: Kết quả `Mean ± Std` qua `5-fold StratifiedKFold` trên `6.420` mẫu huấn luyện cho `DummyClassifier` và 3 mô hình học máy (`LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`).
- **Kết quả Tinh chỉnh & Khóa Ngưỡng trên Tập Huấn luyện (`TunedModelAndThreshold`)**: Cặp cấu hình siêu tham số tối ưu từ tìm kiếm CV và ngưỡng quyết định xác suất tối ưu theo bài toán HR được xác định hoàn toàn trên dự đoán *out-of-fold* của tập huấn luyện.
- **Báo cáo Nghiệm thu Tập Kiểm tra Một lần (`SingleShotTestEvaluation`)**: Bộ chỉ số đánh giá cuối cùng (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`), ma trận nhầm lẫn, đường cong ROC và đường cong Calibration thu được từ lần đánh giá duy nhất trên `1.605` mẫu tập kiểm tra.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Tập kiểm tra (`1.605` mẫu) chỉ bị truy cập để đánh giá **đúng 1 lần duy nhất** ở bước cuối Phần 3; **100%** các bước chọn mô hình, tinh chỉnh siêu tham số và chọn ngưỡng xác suất đều thực hiện hoàn toàn trên `6.420` mẫu huấn luyện qua `5-fold CV`.
- **SC-002**: Tất cả các mô hình học máy trong quy trình đạt hiệu năng kiểm tra chéo và trên tập kiểm tra vượt trội rõ ràng so với mô hình ngây thơ `DummyClassifier` (chứng minh tín hiệu dự đoán có ý nghĩa thống kê thực chất trên bộ QWL).
- **SC-003**: Toàn bộ biểu đồ đánh giá (Confusion Matrix, đường cong ROC, đường cong Calibration và biểu đồ minh họa tối ưu ngưỡng nếu có) hiển thị rõ nét bằng tiếng Việt với con số chính xác, và **100%** bảng số liệu cùng biểu đồ đều có nhận xét định lượng ngay bên dưới khớp 100% output chạy code.
- **SC-004**: Chạy lại toàn bộ `23810017_DoAn.ipynb` từ Phần 1 đến hết Phần 3 (*Restart & Run All*) đạt **0 lỗi** trong tổng thời gian dưới **120 giây** (bảo đảm dư địa thời gian cho Phần 4–6 nằm gọn trong ngưỡng `< 3 phút` của Hiến pháp).
- **SC-005**: Mục Nhật ký AI cho Phần 3 được cập nhật đầy đủ ở cả `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md` với các số liệu tự kiểm chứng khớp thực tế.

## Assumptions

- Việc chia `48` đặc trưng vào `ColumnTransformer` giữ nguyên định nghĩa loại biến đã xác lập ở Phần 1: `6` biến định lượng (`age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`) đi qua nhánh số (`median` + `StandardScaler`), còn `42` biến còn lại (gồm `7` biến định danh/nhị phân công việc, `3` biến thứ bậc công việc và `32` biến thang đo Likert QWL) đi qua nhánh phân loại (`most_frequent` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` để dùng đồng nhất cho cả mô hình tuyến tính lẫn `HistGradientBoostingClassifier`).
- Mô hình được chốt cuối cùng sẽ được lưu giữ trong biến kernel (như `best_model`, `best_threshold`, `y_test_proba`, `y_test_pred`) ngay cuối Phần 3 để Phần 4 (*Kiểm chứng và giải thích*) tái sử dụng trực tiếp cho Bootstrap 95%, Permutation Importance và phân tích sai số mà không cần huấn luyện lại hay phá vỡ nguyên tắc đánh giá tập kiểm tra.
