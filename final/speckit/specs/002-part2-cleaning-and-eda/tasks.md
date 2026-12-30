---

description: "Task list for Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)"
---

# Tasks: Phần 2 — Làm sạch và Khám phá Dữ liệu (Zero-Leakage EDA)

**Input**: Design documents from `/specs/002-part2-cleaning-and-eda/`

**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/part2-deliverables-contract.md`, `quickstart.md`

**Tests**: Kiểm chứng thực thi trực tiếp qua các lệnh `assert` bảo toàn kích thước/zero-leakage và chạy *Restart & Run All* (`nbconvert --execute`) theo `quickstart.md`.

**Organization**: Các đầu việc được sắp xếp tuần tự để khóa tập kiểm tra trước, thực hiện làm sạch và tóm tắt trên tập huấn luyện, vẽ 4 biểu đồ EDA, chạy thực tế lấy số liệu chuẩn xác cho nhận xét Markdown và cập nhật Nhật ký AI.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (khác tệp đích, không phụ thuộc đầu việc chưa hoàn tất)
- **[Story]**: Nhãn User Story tương ứng trong `spec.md` (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Mọi đầu việc đều nêu rõ đường dẫn tệp thao tác cụ thể

## Path Conventions

- **Notebook báo cáo chính**: `23810017_DoAn.ipynb` (tiếp nối mục `## 2. Làm sạch và khám phá dữ liệu (1.5 điểm)`, giữ nguyên Phần 1 & khung Phần 3–6)
- **Tài liệu Nhật ký AI**: `23810017_NhatKyAI.md`
- **Môi trường thực thi**: `.venv/` (`Python 3.14.7`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Kiểm tra trạng thái sạch sẽ của Phần 1 và chuẩn bị cấu hình trực quan hóa dùng chung cho Phần 2

- [X] T001 Xác minh trạng thái hiện tại của `23810017_DoAn.ipynb` (toàn bộ cells Phần 1 và khung trống Phần 3–6 nguyên vẹn) và khả năng import `pandas`, `numpy`, `matplotlib`, `seaborn`, `sklearn.model_selection.train_test_split` trong môi trường `.venv/` (`FR-001`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Thiết lập cấu hình hiển thị biểu đồ tiếng Việt sắc nét và tách khóa tập kiểm tra ngay đầu Phần 2 để mọi bước làm sạch & EDA phía sau tuân thủ tuyệt đối Zero Data Leakage

**⚠️ CRITICAL**: Không được thực hiện bất kỳ thống kê phân phối hay vẽ biểu đồ nào trước khi tách khóa tập kiểm tra 20%

- [X] T002 Khởi tạo cell thiết lập thư viện trực quan hóa (`seaborn`, `matplotlib` theme, cỡ chữ, bảng màu rõ nét hỗ trợ Unicode tiếng Việt) ngay dưới đề mục `## 2. Làm sạch và khám phá dữ liệu (1.5 điểm)` trong `23810017_DoAn.ipynb` (`FR-001`, `FR-007`)

**Checkpoint**: Cấu hình trực quan hóa đã sẵn sàng ngay đầu Phần 2 của `23810017_DoAn.ipynb`

---

## Phase 3: User Story 1 - Tách khóa Tập Kiểm tra 20% & Kiểm định Làm sạch Dữ liệu Có Đối chiếu (Priority: P1) 🎯 MVP

**Goal**: Tách khóa tập test 20% (`1.605` mẫu) bằng `train_test_split(..., test_size=0.2, stratify=y_raw, random_state=42)` ngay đầu Mục 2.1, kiểm tra kiểu dữ liệu, tỷ lệ thiếu từng cột, bất thường logic (`age`, `hrs1`, `realrinc`, `yearsjob > age - 14`) và dòng trùng lặp, áp dụng hàm làm sạch tất định và xuất bảng đối chiếu trước – sau kèm nhận xét tiếng Việt

**Independent Test**: Chạy nối tiếp từ Phần 1 đến hết Mục 2.1 trong `23810017_DoAn.ipynb`, xác nhận `X_train` đạt `(6420, 48)`, `X_test` đạt `(1605, 48)`, bảng đối chiếu trước – sau hiển thị đủ các chỉ tiêu (dòng `6.420 → 6.420`, cột `48 → 48`, ô thiếu `3.310 → 3.314`, trùng `0 → 0`, ca phi lý `4 → 0`) kèm nhận xét tiếng Việt

### Implementation for User Story 1

- [X] T003 [US1] Soạn thảo thuyết minh mở đầu **Mục 2.1 — Tách khóa tập kiểm tra và kiểm toán làm sạch dữ liệu** và lập trình cell tách khóa phân tầng tạo `LockedTrainTestSplit.X_train_raw`, `LockedTrainTestSplit.X_test_raw`, `LockedTrainTestSplit.y_train`, `LockedTrainTestSplit.y_test` và `LockedTrainTestSplit.train_years` tại `specs/002-part2-cleaning-and-eda/data-model.md` ngay đầu Phần 2 trong `23810017_DoAn.ipynb` (kèm `assert` kiểm tra kích thước `(6420, 48)` / `(1605, 48)`) (`FR-002`)
- [X] T004 [US1] Lập trình cell kiểm toán chất lượng dữ liệu trên tập huấn luyện (`X_train_raw`) và áp dụng hàm làm sạch tất định `CleaningAuditPolicy.clean_gss_features` tại `specs/002-part2-cleaning-and-eda/data-model.md` trong `23810017_DoAn.ipynb`: kiểm tra kiểu dữ liệu, số lượng và tỷ lệ ô thiếu theo từng cột, kiểm tra bất thường logic (`age`, `hrs1`, `realrinc`, `yearsjob > age - 14`) và dòng trùng lặp hoàn toàn, giữ nguyên các mẫu khảo sát thật có khuyết lẻ tẻ cho `Pipeline` Phần 3, chuẩn hóa ánh xạ chuỗi danh mục sạch sẽ trên `CleaningAuditPolicy.df_eda`, đồng thời áp dụng cùng hàm tất định cho `X_test` (không đọc hay in thống kê `X_test`), và xuất **Bảng đối chiếu kiểm chứng trước và sau xử lý** (`FR-003`, `FR-004`, `FR-005`)
- [X] T005 [US1] Soạn thảo cell Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới bảng kiểm tra thiếu/bất thường và bảng đối chiếu trước – sau làm sạch trong `23810017_DoAn.ipynb`, giải thích rõ vì sao giữ nguyên mẫu khuyết lẻ tẻ, cách xử lý `4` ca `yearsjob > age - 14` và ý nghĩa các giá trị biên `hrs1 == 0`, chặn trên `89+` (`FR-004`, `FR-005`, `FR-008`)

**Checkpoint**: User Story 1 hoàn tất — tập kiểm tra đã được khóa kín và dữ liệu huấn luyện sạch đã được kiểm chứng định lượng

---

## Phase 4: User Story 2 - Tóm tắt Thống kê Đặc trưng & Phân tích Cân bằng Lớp trên Tập Huấn luyện (Priority: P1)

**Goal**: Tạo các bảng tóm tắt thống kê cho 6 biến định lượng, 8 biến định tính/thứ bậc tiêu biểu và phân phối nhãn mục tiêu `trynewjb -> target` trên tập huấn luyện `6.420` mẫu, kèm nhận xét định lượng và đánh giá mức độ cân bằng lớp

**Independent Test**: Chạy Mục 2.2 trong `23810017_DoAn.ipynb` xác nhận cả 3 bảng thống kê tính đúng trên `6.420` mẫu train (`2.646` lớp `1` = `41,21%` vs `3.774` lớp `0` = `58,79%`), mỗi bảng đều có nhận xét tiếng Việt ngay bên dưới

### Implementation for User Story 2

- [X] T006 [US2] Soạn thảo tiêu đề **Mục 2.2 — Tóm tắt thống kê đặc trưng và phân phối nhãn (trên tập huấn luyện)** và lập trình cell xuất 3 bảng tóm tắt trên `6.420` mẫu trong `23810017_DoAn.ipynb`: bảng biến định lượng `EDASummaryTables.QUANT_COLS`, bảng biến định tính/thứ bậc tiêu biểu `EDASummaryTables.CAT_SUMMARY_COLS`, và bảng phân phối nhãn mục tiêu `LockedTrainTestSplit.y_train` theo quy định tại `specs/002-part2-cleaning-and-eda/data-model.md` (`FR-006`)
- [X] T007 [US2] Soạn thảo cell Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới các bảng thống kê ở Mục 2.2 trong `23810017_DoAn.ipynb`, tóm tắt đặc điểm nhân khẩu – thu nhập – giờ làm, cảm nhận QWL nổi bật và phân tích mức độ cân bằng lớp (`41,21%` Có ý định vs `58,79%` Không có ý định) làm tiền đề cho Phần 3 (`FR-006`, `FR-008`)

**Checkpoint**: User Story 2 hoàn tất — bức tranh thống kê mô tả và phân tích cân bằng lớp trên tập huấn luyện đã rõ ràng

---

## Phase 5: User Story 3 - Khám phá Trực quan 4 Biểu đồ Gắn Trực tiếp với Câu hỏi Nghiên cứu (Priority: P1)

**Goal**: Thiết kế và chạy 4 biểu đồ trực quan tiếng Việt sắc nét có nhãn số liệu trực tiếp trên tập huấn luyện `6.420` mẫu (`satjob1` & `fairearn`; phân phối `age`, `yearsjob`, `realrinc` theo 2 lớp; `stress`, `wkvsfam`, `promteok`; xu hướng `2002–2022` & `jobfind1`), sau đó đối chiếu số liệu thực tế từ kết quả chạy để viết nhận xét Markdown định lượng ngay dưới từng biểu đồ

**Independent Test**: Chạy từng cell biểu đồ của Mục 2.3 trong `23810017_DoAn.ipynb`, kiểm tra 4 hình ảnh hiển thị sạch đẹp không chồng lấn chữ và mọi con số trong 4 ô Markdown nhận xét khớp 100% với số liệu in ra và hiển thị trên biểu đồ

### Implementation for User Story 3

- [X] T008 [US3] Soạn thảo tiêu đề **Mục 2.3 — Trực quan hóa khám phá gắn với câu hỏi dự đoán** và lập trình cell **Biểu đồ 1** (`EDAVisualizations` — tỷ lệ ý định nghỉ việc/đổi việc theo `satjob1` và `fairearn` có nhãn `%` và `n` trên cột) trên tập train trong `23810017_DoAn.ipynb` (`FR-007`)
- [X] T009 [US3] Lập trình cell **Biểu đồ 2** (`EDAVisualizations` — phân phối `age`, `yearsjob`, `realrinc` theo 2 lớp nhãn `0`/`1` kèm nhãn trung vị rõ ràng) trên tập train trong `23810017_DoAn.ipynb` (`FR-007`)
- [X] T010 [US3] Lập trình cell **Biểu đồ 3** (`EDAVisualizations` — tỷ lệ ý định nghỉ việc/đổi việc theo `stress`, `wkvsfam`, `promteok` có nhãn `%` trực tiếp trên cột) trên tập train trong `23810017_DoAn.ipynb` (`FR-007`)
- [X] T011 [US3] Lập trình cell **Biểu đồ 4** (`EDAVisualizations` — xu hướng ý định nghỉ việc/đổi việc qua 6 đợt `2002–2022` dùng `LockedTrainTestSplit.train_years` và mối liên hệ với độ dễ tìm việc mới `jobfind1` có nhãn `%` trực tiếp trên hình) trên tập train trong `23810017_DoAn.ipynb` (`FR-007`)
- [X] T012 [US3] Chạy thực thi toàn bộ notebook từ Phần 1 qua Phần 2 bằng `.venv/` để thu thập chính xác 100% số liệu đầu ra thực tế của Mục 2.1, 2.2 và 4 biểu đồ Mục 2.3, sau đó hoàn thiện/hiệu chỉnh toàn bộ các cell Markdown nhận xét định lượng ngay bên dưới từng bảng và từng biểu đồ trong `23810017_DoAn.ipynb` (dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* và *"mối liên hệ thống kê"*) (`FR-008`, `SC-003`)

**Checkpoint**: User Story 3 hoàn tất — toàn bộ 4 biểu đồ và chuỗi nhận xét định lượng khớp số liệu thật đã sẵn sàng

---

## Phase 6: User Story 4 - Bảo toàn Phần 1, Khung Phần 3–6 & Cập nhật Nhật ký AI Phần 2 (Priority: P2)

**Goal**: Cập nhật hàng Phần 2 trong bảng Nhật ký AI cuối `23810017_DoAn.ipynb` và mục Phần 2 trong `23810017_NhatKyAI.md` kèm bằng chứng tự kiểm chứng số liệu thực tế

**Independent Test**: Mở `23810017_NhatKyAI.md` và cell cuối `23810017_DoAn.ipynb`, kiểm tra hàng Phần 2 điền đủ 6 cột với con số tự kiểm chứng khớp output Phần 2

### Implementation for User Story 4

- [X] T013 [P] [US4] Cập nhật hàng `2` và bổ sung mục **Chi tiết kiểm chứng độc lập — Phần 2: Làm sạch và khám phá dữ liệu** trong `23810017_NhatKyAI.md` theo hợp đồng tại `specs/002-part2-cleaning-and-eda/contracts/part2-deliverables-contract.md` (`FR-009`)
- [X] T014 [US4] Cập nhật hàng `2` trong bảng `## Nhật ký AI` ở cuối `23810017_DoAn.ipynb` đồng bộ thông tin với `23810017_NhatKyAI.md` (`FR-009`)

**Checkpoint**: User Story 4 hoàn tất — hồ sơ minh bạch AI cho Phần 2 đã đồng bộ giữa cả hai tệp

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Chạy lại toàn bộ notebook từ trạng thái sạch (*Restart & Run All*) sau lần chỉnh sửa cuối và nghiệm thu cấu trúc

- [X] T015 Chạy thực thi toàn bộ `23810017_DoAn.ipynb` qua `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb` theo `specs/002-part2-cleaning-and-eda/quickstart.md`, kiểm tra `0` lỗi ngoại lệ, thời gian `< 30 giây`, Phần 1 và khung trống Phần 3–6 còn nguyên vẹn, và 100% con số trong nhận xét Markdown khớp với output code (`SC-001`, `SC-002`, `SC-003`, `SC-004`, `SC-005`)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1 — `T001`)**: Kiểm tra khung notebook hiện có và các thư viện trong `.venv/`.
- **Foundational (Phase 2 — `T002`)**: Phụ thuộc `T001`; cấu hình phong cách biểu đồ tiếng Việt ngay đầu Phần 2.
- **User Story 1 (Phase 3 — `T003` → `T005`)**: Phụ thuộc `T002`; `T003` tách khóa `20%` test set trước, sau đó `T004` làm sạch & đối chiếu trước – sau trên `X_train`, rồi `T005` viết nhận xét.
- **User Story 2 (Phase 4 — `T006` → `T007`)**: Phụ thuộc `T004`; tóm tắt thống kê & phân phối nhãn trên `X_train`, `y_train` đã làm sạch.
- **User Story 3 (Phase 5 — `T008` → `T012`)**: Phụ thuộc `T004`; vẽ 4 biểu đồ (`T008`–`T011`) trên `df_eda` (chỉ từ `6.420` mẫu train), rồi `T012` thực thi để trích đúng 100% con số thực tế viết vào mọi ô Markdown nhận xét.
- **User Story 4 (Phase 6 — `T013`, `T014`)**: Phụ thuộc `T012` để ghi nhận chính xác số liệu tự kiểm chứng; `T013 [P]` (trên `23810017_NhatKyAI.md`) có thể làm song song với `T014` (cuối `23810017_DoAn.ipynb`).
- **Polish (Phase 7 — `T015`)**: Phụ thuộc hoàn tất `T001`–`T014`; chạy *Restart & Run All* cuối cùng và rà soát toàn diện.

### Parallel Opportunities

- Sau khi `T012` chốt xong toàn bộ số liệu thực tế của Phần 2, `T013 [P] [US4]` (`23810017_NhatKyAI.md`) và `T014 [US4]` (`23810017_DoAn.ipynb`) thao tác trên hai tệp khác nhau nên có thể chạy song song.

---

## Implementation Strategy

1. Hoàn thành `T001`–`T005` trước để khóa cứng tập test `1.605` mẫu và xác thực dữ liệu sạch `X_train (6420, 48)`.
2. Triển khai `T006`–`T011` bổ sung các bảng thống kê mô tả và 4 biểu đồ EDA tiếng Việt trên `23810017_DoAn.ipynb`.
3. Chạy thực thi thực tế ở `T012` để đọc đúng từng con số từ output và cập nhật toàn bộ nhận xét Markdown khớp 100%.
4. Cập nhật đồng bộ Nhật ký AI (`T013`–`T014`) và chạy kiểm chứng *Restart & Run All* lần cuối (`T015`).
