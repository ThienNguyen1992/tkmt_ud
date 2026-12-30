---

description: "Task list for Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc"
---

# Tasks: Phần 3 — Mô hình Học máy Dự đoán Ý định Đổi việc (Zero-Leakage Pipeline)

**Input**: Design documents from `/specs/003-part3-ml-modeling/`

**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/part3-deliverables-contract.md`, `quickstart.md`

**Tests**: Kiểm chứng thực thi trực tiếp qua các lệnh `assert` chống rò rỉ / khóa kích thước và chạy *Restart & Run All* (`nbconvert --execute`) theo `quickstart.md`.

**Organization**: Các đầu việc được sắp xếp tuần tự để khóa quy trình tiền xử lý, chạy kiểm tra chéo và tinh chỉnh siêu tham số hoàn toàn trên tập huấn luyện, phân tích độ đo HR & ngưỡng out-of-fold, đánh giá đúng 1 lần trên tập kiểm tra, rồi đối chiếu số liệu thật vào nhận xét Markdown và Nhật ký AI.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (khác tệp đích, không phụ thuộc đầu việc chưa hoàn tất)
- **[Story]**: Nhãn User Story tương ứng trong `spec.md` (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Mọi đầu việc đều chỉ định rõ đường dẫn tệp thao tác cụ thể

## Path Conventions

- **Notebook báo cáo chính**: `23810017_DoAn.ipynb` (bổ sung vào mục `## 3. Mô hình học máy (2.5 điểm)`, giữ nguyên Phần 1–2 & khung Phần 4–6)
- **Tài liệu Nhật ký AI**: `23810017_NhatKyAI.md`
- **Môi trường thực thi**: `.venv/` (`Python 3.14.7`, `scikit-learn 1.10.0`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Kiểm tra trạng thái sạch sẽ của Phần 1–2 cùng khung Phần 4–6 và chuẩn bị import thư viện học máy cho Phần 3

- [X] T001 Xác minh trạng thái hiện tại của `23810017_DoAn.ipynb` (Phần 1–2 và khung trống Phần 4–6 nguyên vẹn) và khả năng import đầy đủ các lớp `scikit-learn` (`ColumnTransformer`, `Pipeline`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `DummyClassifier`, `LogisticRegression`, `RandomForestClassifier`, `HistGradientBoostingClassifier`, `StratifiedKFold`, `GridSearchCV`, `RandomizedSearchCV`, `cross_validate`, `cross_val_predict`, `calibration_curve`, `roc_curve`, `confusion_matrix`) trong `.venv/` (`FR-001`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Khai báo import mô hình, hàm đo lường không cảnh báo (`zero_division=0`) và hằng số hạt giống ngẫu nhiên `RANDOM_STATE = 42` ngay đầu Phần 3

**⚠️ CRITICAL**: Phải cố định `RANDOM_STATE = 42` và cơ chế `make_scorer(..., zero_division=0)` trước khi chạy kiểm tra chéo các mô hình

- [X] T002 Khởi tạo cell import mô hình học máy, độ đo và thiết lập `RANDOM_STATE = 42` cùng bộ `SCORING` chuẩn (`roc_auc`, `f1`, `recall`, `precision`, `accuracy`) ngay dưới đề mục `## 3. Mô hình học máy (2.5 điểm)` trong `23810017_DoAn.ipynb` (`FR-001`, `FR-004`)

**Checkpoint**: Hạ tầng thư viện học máy và bộ độ đo chuẩn đã sẵn sàng ngay đầu Phần 3

---

## Phase 3: User Story 1 - Xác nhận Phân tách Khóa Kín & Quy trình Tiền xử lý Chống Rò rỉ (Priority: P1) 🎯 MVP

**Goal**: Xác nhận lại cặp tập dữ liệu đã tách khóa (`X_train (6420, 48)`, `X_test (1605, 48)`) từ Phần 2 và xây dựng `ColumnTransformer` + `Pipeline` khép kín cho `6` biến định lượng và `42` biến phân loại/thứ bậc Likert QWL

**Independent Test**: Chạy Mục 3.1 trong `23810017_DoAn.ipynb` xác nhận kích thước hai tập, không chạm `X_test`, và hàm `build_preprocessor()` khi thử `fit_transform` chỉ trên `X_train` tạo ma trận đặc trưng dày sạch `0` giá trị `NaN`

### Implementation for User Story 1

- [X] T003 [US1] Soạn thảo thuyết minh **Mục 3.1 — Xác nhận tập kiểm tra khóa kín và thiết kế Pipeline tiền xử lý** và lập trình cell xác nhận kích thước `X_train (6420, 48)` / `X_test (1605, 48)` cùng hàm `build_preprocessor()` cho `PreprocessingPipeline.num` (`median` + `StandardScaler` trên `6` biến định lượng) và `PreprocessingPipeline.cat` (`most_frequent` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` trên `42` biến phân loại/Likert QWL) theo `specs/003-part3-ml-modeling/data-model.md` trong `23810017_DoAn.ipynb` (`FR-002`, `FR-003`)
- [X] T004 [US1] Soạn thảo cell Markdown nhận xét ngay bên dưới kiểm chứng cấu trúc `ColumnTransformer` trong `23810017_DoAn.ipynb`, nêu rõ số chiều trước – sau mã hóa `OneHotEncoder` trên tập huấn luyện (`48 → số cột OHE`), xác nhận `0` ô thiếu sau `Pipeline` và khẳng định bộ tiền xử lý chưa từng `fit` trên `X_test` (`FR-003`, `FR-008`)

**Checkpoint**: User Story 1 hoàn tất — bộ tiền xử lý chống rò rỉ dữ liệu đã sẵn sàng bọc vào mọi mô hình

---

## Phase 4: User Story 2 - So sánh Mô hình Ngây thơ, 3 Mô hình Học máy & Tinh chỉnh Siêu tham số trên Tập Huấn luyện (Priority: P1)

**Goal**: Chạy `5-fold StratifiedKFold CV` (`random_state=42`) trên `6.420` mẫu tập huấn luyện cho `DummyClassifier` và 3 họ mô hình (`LogisticRegression` dùng tham số `alpha`, `RandomForestClassifier`, `HistGradientBoostingClassifier`), xuất bảng `Mean ± Std`, sau đó tinh chỉnh siêu tham số gọn (< 90s) cho 2 mô hình tốt nhất trên tập train

**Independent Test**: Chạy Mục 3.2 và Mục 3.3 trong `23810017_DoAn.ipynb`, xác nhận bảng `Mean ± Std` có đủ 6 hàng mô hình (2 biến thể `Dummy` + `LogReg default` + `LogReg balanced` + `RandomForest` + `HistGB`), kết quả `GridSearchCV`/`RandomizedSearchCV` hiển thị rõ tham số tốt nhất và điểm CV cải thiện, không có cảnh báo `FutureWarning`/`UndefinedMetricWarning`

### Implementation for User Story 2

- [X] T005 [US2] Soạn thảo tiêu đề **Mục 3.2 — So sánh mô hình ngây thơ và các mô hình học máy bằng kiểm tra chéo 5-fold** và lập trình cell chạy `cross_validate` với `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` trên `(X_train, y_train)` cho các cấu hình trong `ModelSuiteConfig` (`DummyClassifier` `most_frequent`/`stratified`, `LogisticRegression` dùng `alpha`, `RandomForestClassifier`, `HistGradientBoostingClassifier`) theo `specs/003-part3-ml-modeling/data-model.md`, xuất bảng `Mean ± Std` (`ROC-AUC`, `F1-score`, `Recall`, `Precision`, `Accuracy`) trong `23810017_DoAn.ipynb` (`FR-004`)
- [X] T006 [US2] Soạn thảo cell Markdown nhận xét định lượng ngay bên dưới bảng so sánh `5-fold CV` ở Mục 3.2 trong `23810017_DoAn.ipynb`, phân tích mức vượt trội so với `DummyClassifier`, độ ổn định qua độ lệch chuẩn (`Std`) giữa các fold và chọn ra 2 mô hình triển vọng nhất để tinh chỉnh siêu tham số (`FR-004`, `FR-008`)
- [X] T007 [US2] Soạn thảo tiêu đề **Mục 3.3 — Tinh chỉnh siêu tham số trên tập huấn luyện** và lập trình cell chạy tìm kiếm siêu tham số gọn (`GridSearchCV` cho `LogisticRegression` theo `alpha` & `class_weight`; `RandomizedSearchCV` `n_iter=8` cho `HistGradientBoostingClassifier`) theo `ModelSuiteConfig` tại `specs/003-part3-ml-modeling/data-model.md`, xuất bảng đối chiếu điểm `5-fold CV` trước và sau tinh chỉnh kèm thời gian thực thi trong `23810017_DoAn.ipynb` (`FR-005`)
- [X] T008 [US2] Soạn thảo cell Markdown nhận xét định lượng ngay bên dưới bảng tinh chỉnh siêu tham số ở Mục 3.3 trong `23810017_DoAn.ipynb`, ghi rõ cấu hình siêu tham số tối ưu tìm được, mức cải thiện `ROC-AUC` / `F1-score` và xác nhận quy trình tìm kiếm hoàn toàn khép kín trên tập huấn luyện (`FR-005`, `FR-008`)

**Checkpoint**: User Story 2 hoàn tất — đã có bảng xếp hạng CV đầy đủ và 2 ứng viên đã tinh chỉnh trên tập huấn luyện

---

## Phase 5: User Story 3 - Biện luận Độ đo theo Chi phí HR & Tối ưu Ngưỡng Out-of-Fold trên Tập Huấn luyện (Priority: P1)

**Goal**: Biện luận rõ chi phí sai lầm bất đối xứng (*False Negative* vs *False Positive*) trong bối cảnh HR, giải thích vai trò `ROC-AUC`, `F1-score`, `Recall`, `Precision`, ma trận nhầm lẫn, và chọn cặp `(best_model, best_threshold)` hoàn toàn trên dự đoán *out-of-fold* của `X_train`

**Independent Test**: Chạy Mục 3.4 trong `23810017_DoAn.ipynb`, xác nhận bảng/biểu đồ đường cong quét ngưỡng *out-of-fold* trên `6.420` mẫu train, lựa chọn ngưỡng `best_threshold` và `best_model` được khóa dứt khoát trước Mục 3.5 mà chưa từng gọi `X_test`

### Implementation for User Story 3

- [X] T009 [US3] Soạn thảo thuyết minh **Mục 3.4 — Biện luận độ đo theo chi phí sai lầm HR và tối ưu ngưỡng Out-of-Fold** trong `23810017_DoAn.ipynb`: phân tích chi phí *False Negative* (bỏ sót nhân viên có ý định rời bỏ) so với *False Positive* (hỗ trợ nhầm nhân viên vốn gắn bó), giải thích vai trò của `ROC-AUC`, `F1-score`, `Recall`, `Precision` và ma trận nhầm lẫn (`FR-006`)
- [X] T010 [US3] Lập trình cell tính dự đoán *out-of-fold* (`cross_val_predict(..., cv=cv, method="predict_proba")`) trên `(X_train, y_train)` cho hai ứng viên đã tinh chỉnh, quét ngưỡng xác suất `t ∈ [0.30, 0.65]` để chọn cặp `FinalTestArtifacts.best_model` và `FinalTestArtifacts.best_threshold` tại `specs/003-part3-ml-modeling/data-model.md` (tối đa hóa `F1-score` OOF kèm `Recall` cao), vẽ biểu đồ đường cong `F1 / Recall / Precision` theo ngưỡng, và viết cell Markdown nhận xét định lượng ngay bên dưới trong `23810017_DoAn.ipynb` (`FR-006`, `FR-008`)

**Checkpoint**: User Story 3 hoàn tất — mô hình thắng cuộc và ngưỡng quyết định đã được khóa trên tập huấn luyện

---

## Phase 6: User Story 4 - Đánh giá Duy nhất Một lần trên Tập Kiểm tra & Cập nhật Nhật ký AI Phần 3 (Priority: P1)

**Goal**: Fit `best_model` trên toàn bộ `6.420` mẫu train, đánh giá ĐÚNG MỘT LẦN DUY NHẤT trên `1.605` mẫu test, vẽ Confusion Matrix, ROC Curve và Calibration Curve bằng tiếng Việt sắc nét, đối chiếu số liệu thật vào Markdown nhận xét, bảo toàn Phần 1–2 & khung Phần 4–6, và cập nhật Nhật ký AI Phần 3

**Independent Test**: Chạy Mục 3.5 trong `23810017_DoAn.ipynb`, xác nhận `predict_proba(X_test)` chỉ được gọi 1 lần, các biến `best_model`, `best_threshold`, `y_prob_test`, `y_pred_test` tồn tại hợp lệ trong phiên chạy, 3 biểu đồ hiển thị đẹp không đè chữ, mọi con số trong Markdown khớp 100% output, và hàng Phần 3 Nhật ký AI cập nhật đầy đủ ở cả 2 tệp

### Implementation for User Story 4

- [X] T011 [US4] Soạn thảo tiêu đề **Mục 3.5 — Huấn luyện mô hình chốt và đánh giá duy nhất một lần trên tập kiểm tra** và lập trình cell fit `FinalTestArtifacts.best_model` trên toàn bộ `(X_train, y_train)`, gọi dự đoán đúng 1 lần để sinh `FinalTestArtifacts.y_prob_test` và `FinalTestArtifacts.y_pred_test` theo `specs/003-part3-ml-modeling/data-model.md`, in bảng đối chiếu hiệu năng CV (train) vs Test (`1.605` mẫu) và vẽ cụm 3 biểu đồ tiếng Việt (**Confusion Matrix**, **ROC Curve**, **Calibration Curve**) trong `23810017_DoAn.ipynb` (`FR-007`)
- [X] T012 [US4] Chạy thực thi toàn bộ notebook từ Phần 1 đến hết Phần 3 bằng `.venv/` để lấy chính xác 100% con số đầu ra thực tế của Mục 3.1–3.5 (đồng thời kiểm tra trực quan các biểu đồ vừa vẽ), rồi hoàn thiện/cập nhật toàn bộ các cell Markdown nhận xét định lượng ngay bên dưới từng bảng và từng biểu đồ của Phần 3 trong `23810017_DoAn.ipynb` (`FR-007`, `FR-008`, `SC-003`)
- [X] T013 [P] [US4] Cập nhật hàng `3` và bổ sung mục **Chi tiết kiểm chứng độc lập — Phần 3: Mô hình học máy** trong `23810017_NhatKyAI.md` theo hợp đồng tại `specs/003-part3-ml-modeling/contracts/part3-deliverables-contract.md` (`FR-009`)
- [X] T014 [US4] Cập nhật hàng `3` trong bảng `## Nhật ký AI` ở cuối `23810017_DoAn.ipynb` đồng bộ thông tin với `23810017_NhatKyAI.md` (`FR-009`)

**Checkpoint**: User Story 4 hoàn tất — toàn bộ Phần 3 (2,5 điểm) và Nhật ký AI đã hoàn chỉnh

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Thực thi *Restart & Run All* cuối cùng trên toàn bộ Notebook, xác nhận thời gian < 90s cho Phần 3 (< 3 phút toàn bài), 0 lỗi, 0 cảnh báo, và giữ nguyên Phần 1–2 cùng khung Phần 4–6

- [X] T015 Chạy kiểm chứng toàn bộ `23810017_DoAn.ipynb` qua `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb` theo `specs/003-part3-ml-modeling/quickstart.md`, kiểm tra `0` lỗi ngoại lệ, `0` cảnh báo `stderr`, tổng thời gian chạy `< 120 giây`, Phần 1–2 và khung trống Phần 4–6 giữ nguyên vẹn, và 100% con số trong nhận xét Markdown khớp tuyệt đối với output code (`SC-001`, `SC-002`, `SC-003`, `SC-004`, `SC-005`)

---

## Dependencies & Execution Order

- **Phase 1 & Phase 2 (`T001` → `T002`)**: Kiểm tra cấu trúc notebook và thiết lập import/hạt giống `RANDOM_STATE = 42` cùng bộ `SCORING` không cảnh báo.
- **Phase 3 (`US1`: `T003` → `T004`)**: Xác nhận tập tách `6.420` / `1.605` và hoàn tất `build_preprocessor()`.
- **Phase 4 (`US2`: `T005` → `T008`)**: Chạy `5-fold CV` so sánh (`T005`–`T006`) rồi tìm kiếm siêu tham số trên `X_train` (`T007`–`T008`).
- **Phase 5 (`US3`: `T009` → `T010`)**: Biện luận chi phí HR (`T009`) và tối ưu ngưỡng *out-of-fold* trên `X_train` (`T010`).
- **Phase 6 (`US4`: `T011` → `T014`)**: Đánh giá đúng 1 lần trên `X_test` và vẽ 3 biểu đồ (`T011`), chạy lấy số thật cập nhật toàn bộ nhận xét Markdown (`T012`), sau đó cập nhật song song Nhật ký AI trên `23810017_NhatKyAI.md` (`T013 [P]`) và cuối `23810017_DoAn.ipynb` (`T014`).
- **Phase 7 (`T015`)**: Chạy *Restart & Run All* cuối cùng và nghiệm thu.

## Parallel Opportunities

- Sau khi `T012` chốt xong toàn bộ số liệu thật Phần 3, `T013 [P] [US4]` (`23810017_NhatKyAI.md`) và `T014 [US4]` (`23810017_DoAn.ipynb`) thao tác trên hai tệp riêng nên có thể chạy song song.
