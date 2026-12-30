---

description: "Task list for Phần 4 — Kiểm chứng và Giải thích Mô hình"
---

# Tasks: Phần 4 — Kiểm chứng và Giải thích Mô hình

**Input**: Design documents from `/specs/004-part4-verification-and-explainability/`

**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/part4-deliverables-contract.md`, `quickstart.md`

**Tests**: Kiểm chứng thực thi trực tiếp qua `assert` chống rò rỉ và chạy *Restart & Run All* (`nbconvert --execute`) theo `quickstart.md`.

**Organization**: Tuần tự theo 4 mục chấm điểm Phần 4 (`US1` Bootstrap 95%, `US2` Permutation Importance 48 biến, `US3` Phân tích 6 ca lỗi nặng nhất, `US4` Rà soát rò rỉ & Nhật ký AI).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (khác tệp đích, không phụ thuộc đầu việc chưa hoàn tất)
- **[Story]**: Nhãn User Story tương ứng trong `spec.md` (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Mọi đầu việc đều chỉ định rõ đường dẫn tệp thao tác cụ thể

## Path Conventions

- **Notebook báo cáo chính**: `23810017_DoAn.ipynb` (bổ sung vào mục `## 4. Kiểm chứng và giải thích (1.5 điểm)`, giữ nguyên Phần 1–3 & khung Phần 5–6)
- **Tài liệu Nhật ký AI**: `23810017_NhatKyAI.md`
- **Môi trường thực thi**: `.venv/` (`Python 3.14.7`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Kiểm tra trạng thái Phần 1–3 nguyên vẹn và import hàm `permutation_importance`

- [X] T001 Xác minh trạng thái hiện tại của `23810017_DoAn.ipynb` (Phần 1–3 và khung trống Phần 5–6 nguyên vẹn) và khả năng import `sklearn.inspection.permutation_importance` trong `.venv/` (`FR-001`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Kiểm chứng lại biến trạng thái từ cuối Phần 3 trước khi chạy các phép kiểm chứng Phần 4

- [X] T002 Khởi tạo cell import `permutation_importance` và `assert` xác nhận các biến `best_model`, `best_threshold`, `y_prob_test`, `y_pred_test` từ Phần 3 tồn tại hợp lệ ngay dưới đề mục `## 4. Kiểm chứng và giải thích (1.5 điểm)` trong `23810017_DoAn.ipynb` (`FR-001`)

**Checkpoint**: Sẵn sàng triển khai cả 4 nội dung của Phần 4

---

## Phase 3: User Story 1 - Định lượng Độ Bất định bằng Độ lệch chuẩn CV & Bootstrap 95% (Priority: P1) 🎯 MVP

**Goal**: Tính khoảng tin cậy Bootstrap 95% (`1.000` lần, `random_state=42`) trên `(y_test, y_prob_test, y_pred_test)` cho `ROC-AUC`, `F1-score`, `Recall`, `Precision`, ghép với `5-fold CV Mean ± Std` và vẽ biểu đồ phân phối Bootstrap

**Independent Test**: Chạy Mục 4.1 trong `23810017_DoAn.ipynb` xác nhận bảng khoảng tin cậy 95% và biểu đồ `2×2` phân phối Bootstrap hiển thị sắc nét kèm nhận xét tiếng Việt ngay bên dưới

### Implementation for User Story 1

- [X] T003 [US1] Soạn thảo tiêu đề **Mục 4.1 — Độ chắc chắn của kết quả (Độ lệch chuẩn CV và Khoảng tin cậy Bootstrap 95%)** và lập trình cell chạy mô phỏng Bootstrap `n_bootstraps = 1000` (`np.random.default_rng(42)`) theo `BootstrapUncertaintyReport` tại `specs/004-part4-verification-and-explainability/data-model.md`, xuất bảng đối chiếu (`CV Mean ± Std`, `Test Estimate`, `Bootstrap CI 95%`) cho `ROC-AUC`, `F1-score`, `Recall`, `Precision` và vẽ biểu đồ `2×2` phân phối Bootstrap trong `23810017_DoAn.ipynb` (`FR-002`)
- [X] T004 [US1] Soạn thảo cell Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới bảng và biểu đồ Bootstrap ở Mục 4.1 trong `23810017_DoAn.ipynb` (`FR-002`, `FR-006`)

---

## Phase 4: User Story 2 - Giải thích Mô hình theo 48 Đặc trưng Gốc bằng Permutation Importance (Priority: P1)

**Goal**: Tính `Permutation Importance` (`n_repeats=10`, `random_state=42`, `scoring="roc_auc"`) trực tiếp trên đối tượng Pipeline `best_model` với `X_test` dạng DataFrame 48 cột gốc, xuất bảng & biểu đồ Top 15 kèm thanh độ lệch chuẩn và đối chiếu nghiệp vụ HR

**Independent Test**: Chạy Mục 4.2 trong `23810017_DoAn.ipynb` xác nhận đủ Top 15 biến gốc (không bị xé lẻ One-Hot) kèm thanh `± Std` và bình luận nghiệp vụ HR hợp lý

### Implementation for User Story 2

- [X] T005 [US2] Soạn thảo tiêu đề **Mục 4.2 — Giải thích mô hình dựa vào đâu (Permutation Importance trên 48 đặc trưng gốc)** và lập trình cell gọi `permutation_importance(best_model, X_test, y_test, scoring="roc_auc", n_repeats=10, random_state=42, n_jobs=-1)` theo `PermutationImportance48` tại `specs/004-part4-verification-and-explainability/data-model.md`, xuất bảng Top 15 đặc trưng kèm ý nghĩa tiếng Việt và vẽ biểu đồ thanh ngang kèm thanh độ lệch chuẩn (`xerr`) trong `23810017_DoAn.ipynb` (`FR-003`)
- [X] T006 [US2] Soạn thảo cell Markdown nhận xét định lượng và đối chiếu chuyên môn nhân sự ngay bên dưới biểu đồ Top 15 ở Mục 4.2 trong `23810017_DoAn.ipynb` (chỉ kết luận *mối liên hệ thống kê*, dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"*) (`FR-003`, `FR-006`)

---

## Phase 5: User Story 3 - Phân tích Sâu ít nhất 6 Trường hợp Dự đoán Sai Nặng Nhất (Priority: P1)

**Goal**: Trích xuất `3` ca *False Positive* (`y_true == 0` có `y_prob_test` cao nhất) và `3` ca *False Negative* (`y_true == 1` có `y_prob_test` thấp nhất) từ tập kiểm tra, hiển thị bảng hồ sơ các đặc trưng chính (ẩn danh) và phân tích sâu nguyên nhân sai ở từng ca

**Independent Test**: Chạy Mục 4.3 trong `23810017_DoAn.ipynb` xác nhận bảng hồ sơ gồm đủ `6` trường hợp (`3` FP + `3` FN) với giải thích cụ thể từng ca ngay bên dưới

### Implementation for User Story 3

- [X] T007 [US3] Soạn thảo tiêu đề **Mục 4.3 — Phân tích lỗi sâu trên 6 trường hợp dự đoán sai nặng nhất** và lập trình cell trích xuất `TopErrorCaseProfiles` (`3` FP cao xác suất nhất + `3` FN thấp xác suất nhất) theo `specs/004-part4-verification-and-explainability/data-model.md`, hiển thị bảng hồ sơ ẩn danh các đặc trưng chính dễ đọc trong `23810017_DoAn.ipynb` (`FR-004`)
- [X] T008 [US3] Soạn thảo cell Markdown phân tích chi tiết nguyên nhân dự đoán sai cho từng ca trong 6 trường hợp ở Mục 4.3 trong `23810017_DoAn.ipynb` (`FR-004`, `FR-006`)

---

## Phase 6: User Story 4 - Rà soát Toàn diện Nguy cơ Rò rỉ Dữ liệu & Cập nhật Nhật ký AI Phần 4 (Priority: P2)

**Goal**: Rà soát tổng thể 48 biến, quy trình tách test trước EDA/`Pipeline`, kiểm chứng sự nhất quán CV vs Test để chứng minh kết quả trung thực, chạy thực thi đối chiếu 100% số liệu thật vào nhận xét Markdown, và cập nhật Nhật ký AI Phần 4

**Independent Test**: Chạy đến hết Phần 4 trong `23810017_DoAn.ipynb` xác nhận bảng kiểm toán rò rỉ đạt `PASS`, mọi con số Markdown khớp 100% output, Phần 1–3 & khung Phần 5–6 nguyên vẹn, và hàng Phần 4 Nhật ký AI được cập nhật ở cả 2 tệp

### Implementation for User Story 4

- [X] T009 [US4] Soạn thảo tiêu đề **Mục 4.4 — Rà soát tổng thể nguy cơ rò rỉ dữ liệu** và lập trình cell kiểm toán `EndToEndLeakageAudit` theo `specs/004-part4-verification-and-explainability/data-model.md` (48 đặc trưng, 0 cột cấm, 0 giao cắt index train/test, đối chiếu độ chênh `Test ROC-AUC` vs `CV ROC-AUC`) kèm nhận xét Markdown chứng minh kết quả trung thực trong `23810017_DoAn.ipynb` (`FR-005`, `FR-006`)
- [X] T010 [US4] Chạy thực thi toàn bộ notebook từ Phần 1 đến hết Phần 4 bằng `.venv/` để lấy chính xác 100% con số Bootstrap 95%, Top 15 Permutation Importance, 6 ca lỗi (3 FP + 3 FN) và kiểm toán rò rỉ, rồi hoàn thiện toàn bộ các cell Markdown nhận xét của Phần 4 trong `23810017_DoAn.ipynb` (`FR-006`, `SC-001`)
- [X] T011 [P] [US4] Cập nhật hàng `4` và bổ sung mục **Chi tiết kiểm chứng độc lập — Phần 4: Kiểm chứng và giải thích** trong `23810017_NhatKyAI.md` theo hợp đồng tại `specs/004-part4-verification-and-explainability/contracts/part4-deliverables-contract.md` (`FR-007`)
- [X] T012 [US4] Cập nhật hàng `4` trong bảng `## Nhật ký AI` ở cuối `23810017_DoAn.ipynb` đồng bộ thông tin với `23810017_NhatKyAI.md` (`FR-007`)

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Chạy *Restart & Run All* cuối cùng trên toàn bộ Notebook (Phần 1 → Phần 4) và nghiệm thu toàn diện

- [X] T013 Chạy kiểm chứng toàn bộ `23810017_DoAn.ipynb` qua `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb` theo `specs/004-part4-verification-and-explainability/quickstart.md`, kiểm tra `0` lỗi, `0` cảnh báo `stderr`, tổng thời gian chạy `< 150 giây`, Phần 1–3 và khung trống Phần 5–6 giữ nguyên vẹn, và 100% con số Markdown khớp tuyệt đối với output code (`SC-001`, `SC-002`, `SC-003`, `SC-004`)

---

## Dependencies & Execution Order

- **Phase 1 & Phase 2 (`T001` → `T002`)**: Kiểm tra khung notebook và xác nhận biến từ Phần 3.
- **Phase 3–5 (`T003`–`T008`) & Phase 6 (`T009`–`T012`)**: Bổ sung lần lượt Mục 4.1, 4.2, 4.3, 4.4; chạy thực tế ở `T010` để lấy số liệu chuẩn viết nhận xét từng ca lỗi và toàn bộ Phần 4; cập nhật song song `T011 [P]` (`23810017_NhatKyAI.md`) và `T012` (`23810017_DoAn.ipynb`).
- **Phase 7 (`T013`)**: Chạy *Restart & Run All* lần cuối và nghiệm thu.
