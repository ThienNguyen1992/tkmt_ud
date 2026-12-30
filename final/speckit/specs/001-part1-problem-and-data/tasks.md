---

description: "Task list for Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife"
---

# Tasks: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife

**Input**: Design documents from `/specs/001-part1-problem-and-data/`

**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/part1-deliverables-contract.md`, `quickstart.md`

**Tests**: Kiểm chứng thực thi trực tiếp thông qua các lệnh `assert` dữ liệu ngay trong cell code Phần 1 và chạy kiểm thử *Restart & Run All* (`nbconvert --execute`) theo `quickstart.md` (không tạo bộ unit test tách rời ngoài Notebook).

**Organization**: Các đầu việc được tổ chức tuần tự theo từng User Story (`US1` → `US4`) để mỗi hợp phần của Phần 1 có thể được xây dựng và kiểm chứng độc lập, rõ ràng.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (khác tệp đích, không phụ thuộc đầu việc chưa hoàn tất)
- **[Story]**: Nhãn User Story tương ứng trong `spec.md` (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Mọi đầu việc đều chỉ định rõ đường dẫn tệp thao tác cụ thể

## Path Conventions

- **Notebook báo cáo chính**: `23810017_DoAn.ipynb` (khởi tạo từ tệp khung `doan_Ki1_2026-2027.ipynb` tại thư mục gốc)
- **Tài liệu Nhật ký AI**: `23810017_NhatKyAI.md` tại thư mục gốc
- **Kho dữ liệu khảo sát gốc**: `data/GSS_stata.zip` (chứa `GSS_stata/gss7224_r3a.dta`)
- **Môi trường thực thi**: `.venv/` (`Python 3.14.7`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Chuẩn bị môi trường ảo `.venv` và khởi tạo tệp báo cáo `23810017_DoAn.ipynb` đúng cấu trúc khung của môn học

- [X] T001 Cài đặt và xác minh các thư viện khoa học dữ liệu chuẩn cùng công cụ thực thi Notebook (`numpy`, `pandas`, `matplotlib`, `scipy`, `seaborn`, `scikit-learn`, `nbformat`, `nbclient`, `nbconvert`, `ipykernel`) trong môi trường `.venv/` theo hướng dẫn tại `specs/001-part1-problem-and-data/quickstart.md`
- [X] T002 Khởi tạo tệp `23810017_DoAn.ipynb` bằng cách sao chép nguyên vẹn cấu trúc cell và toàn bộ đề mục Phần 1 đến Phần 6 kèm bảng Nhật ký AI từ tệp khung `doan_Ki1_2026-2027.ipynb` theo hợp đồng tại `specs/001-part1-problem-and-data/contracts/part1-deliverables-contract.md` (`FR-001`, `FR-012`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Thiết lập cell import nền tảng và cấu hình hiển thị dữ liệu dùng chung cho toàn bộ các cell trong `23810017_DoAn.ipynb`

**⚠️ CRITICAL**: Cần hoàn thành trước khi lập trình và thực thi các cell nội dung của Phần 1

- [X] T003 Cập nhật cell code import đầu tiên trong `23810017_DoAn.ipynb` để nạp các thư viện chuẩn và thư viện phân tích dữ liệu (`os`, `io`, `zipfile`, `hashlib`, `urllib.request`, `numpy`, `pandas`, `matplotlib.pyplot`) cùng thiết lập định dạng hiển thị bảng `pandas` rõ ràng (hiển thị đủ tối đa 50 dòng/cột cho bảng từ điển 48 đặc trưng)

**Checkpoint**: Khung `23810017_DoAn.ipynb` và môi trường `.venv/` đã sẵn sàng để triển khai từng mục của Phần 1

---

## Phase 3: User Story 1 - Thiết lập Báo cáo Khung & Phát biểu Bài toán Dự đoán Nhân sự (Priority: P1) 🎯 MVP

**Goal**: Hoàn thiện thông tin định danh sinh viên ở đầu báo cáo và phát biểu chặt chẽ bài toán phân lớp nhị phân trên biến `trynewjb` cùng phạm vi đạo đức ứng dụng cho bộ phận Nhân sự (HR)

**Independent Test**: Mở `23810017_DoAn.ipynb`, đối chiếu với `doan_Ki1_2026-2027.ipynb` để xác nhận đủ 6 đề mục phần học, thông tin sinh viên chính xác và Mục 1.1 giải thích rõ hai lớp `0`/`1` của `trynewjb` là *ý định tự khai* phục vụ chính sách HR cấp nhóm/phòng ban

### Implementation for User Story 1

- [X] T004 [US1] Điền thông tin định danh `MSSV: 23810017`, `Họ và tên: Nguyễn Phúc Thiện` và `Tên đề tài: Dự đoán ý định nghỉ việc của nhân viên dựa trên đặc điểm công việc, thu nhập, mức độ hài lòng và điều kiện làm việc từ dữ liệu khảo sát GSS bằng các mô hình học máy` vào cell thông tin sinh viên ở đầu `23810017_DoAn.ipynb` (`FR-001`)
- [X] T005 [US1] Soạn thảo thuyết minh tiếng Việt cho **Mục 1.1 — Câu hỏi dự đoán và đối tượng sử dụng kết quả** ngay dưới đề mục `## 1. Bài toán và dữ liệu (1 điểm)` trong `23810017_DoAn.ipynb`: định nghĩa bài toán phân lớp nhị phân theo quy tắc chuẩn của `TargetVariable.trynewjb` và `TargetVariable.y` tại `specs/001-part1-problem-and-data/data-model.md`, khẳng định rõ đây là *ý định tự khai* tìm việc mới trong 12 tháng tới (không phải hành vi nghỉ việc thực tế), xác định người dùng kết quả là bộ phận HR ở cấp chính sách nhóm/phòng ban (tuyệt đối không phán xét/sàng lọc cá nhân) và không suy diễn nhân quả (`FR-002`, `FR-003`)

**Checkpoint**: User Story 1 hoàn tất — cấu trúc khung và phát biểu bài toán/đạo đức HR trong `23810017_DoAn.ipynb` đã đầy đủ và kiểm tra độc lập được ngay

---

## Phase 4: User Story 2 - Tự động Cung ứng, Xác thực Toàn vẹn & Trích xuất Tập Dữ liệu Chuẩn 8.025 × 48 (Priority: P1)

**Goal**: Thuyết minh nguồn dữ liệu & bản quyền NORC GSS, lập trình cơ chế tự kiểm tra/tải `data/GSS_stata.zip` kèm xác thực `SHA-256`, đọc trực tiếp `GSS_stata/gss7224_r3a.dta` trong bộ nhớ, gộp biến khu vực làm việc năm 2022, lọc phễu ra đúng `8.025` dòng × `48` đặc trưng và xuất bảng từ điển 48 biến (`16` Đặc điểm công việc + `32` Cảm nhận QWL)

**Independent Test**: Chạy các cell Mục 1.2 trong `23810017_DoAn.ipynb` để xác nhận mã băm `SHA-256` khớp 100%, bảng phễu lọc in đúng `75.699 → 17.749 → 9.226 → 8.025`, phân phối nhãn nhị phân khớp `3.307` lớp `1` / `4.718` lớp `0`, và bảng từ điển hiển thị trọn vẹn `48` đặc trưng kèm nhận xét tiếng Việt

### Implementation for User Story 2

- [X] T006 [US2] Soạn thảo phần thuyết minh mở đầu **Mục 1.2 — Nguồn dữ liệu, điều khoản sử dụng và quy trình thu thập** trong `23810017_DoAn.ipynb`: giới thiệu bộ khảo sát General Social Survey (GSS) 1972–2024 Release 3a — mô-đun Quality of Worklife (NORC Đại học Chicago & NIOSH), trích dẫn liên kết `https://gss.norc.org/quality-of-worklife.html` và `https://gss.norc.org/get-the-data/stata.html`, giải thích rõ vì NORC không cấp giấy phép mở kiểu `CC BY` để đăng lại tệp gốc nên notebook phải tích hợp cơ chế tự động tải và kiểm tra toàn vẹn từ nguồn chính thức (`FR-004`)
- [X] T007 [US2] Lập trình cell kiểm tra sự tồn tại của `data/GSS_stata.zip` và xác thực toàn vẹn trong `23810017_DoAn.ipynb` theo đúng định nghĩa chuẩn `GSSArchiveConfig.DATA_PATH`, `GSSArchiveConfig.DATA_URL` và `GSSArchiveConfig.DATA_SHA256` tại `specs/001-part1-problem-and-data/data-model.md`: nếu chưa có tệp cục bộ thì tự tạo thư mục `data/` và tải tệp bằng `urllib.request.Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})` (nếu đã có sẵn thì bỏ qua tải và chạy tức thì), tính mã băm thực tế, in đối chiếu minh bạch và thực thi `assert` khớp mã băm `SHA-256` (`FR-005`, `FR-006`)
- [X] T008 [US2] Lập trình cell đọc dữ liệu trong bộ nhớ và lọc phễu quần thể nghiên cứu trong `23810017_DoAn.ipynb` (độc lập hoàn toàn với các tệp CSV phụ): mở `zipfile.ZipFile(DATA_PATH)` đọc `GSSArchiveConfig.DTA_MEMBER` qua `io.BytesIO` bằng `pd.read_stata(..., columns=LOAD_COLS, convert_categoricals=False)`, hợp nhất `CohortFunnel.wrkgovt1` và `CohortFunnel.wrkgovt2` (đợt 2022) vào `CohortFunnel.wrkgovt`, lọc tuần tự theo `GSSArchiveConfig.QWL_YEARS` (`CohortFunnel.year`), `CohortFunnel.trynewjb` và `CohortFunnel.wrkslf`, ánh xạ nhãn nhị phân `TargetVariable.y` theo đúng quy tắc chuẩn tại `specs/001-part1-problem-and-data/data-model.md`, đồng thời xuất bảng phễu lọc (`75.699 → 17.749 → 9.226 → 8.025`), bảng phân bố mẫu qua 6 đợt khảo sát và bảng phân bố 2 lớp nhãn mục tiêu mà không can thiệp điền khuyết (`FR-007`, `FR-010`)
- [X] T009 [US2] Soạn thảo cell Markdown nhận xét định lượng bằng tiếng Việt ngay bên dưới kết quả xác thực `SHA-256`, bảng phễu lọc số dòng và phân bố nhãn trong `23810017_DoAn.ipynb`, trích dẫn chính xác các con số `75.699`, `17.749`, `9.226`, `8.025` cùng tỷ lệ hai lớp `41,21%` / `58,79%` và ý nghĩa thực tế đối với bài toán (`FR-010`)
- [X] T010 [US2] Lập trình cell xây dựng và hiển thị bảng từ điển dữ liệu đầy đủ cho toàn bộ `48` cột đặc trưng dự đoán trong `23810017_DoAn.ipynb` — chia rõ 16 cột *Đặc điểm công việc* (`FEATURE_COLS.age`, `FEATURE_COLS.educ`, `FEATURE_COLS.realrinc`, `FEATURE_COLS.hrs1`, `FEATURE_COLS.yearsjob`, `FEATURE_COLS.moredays`, `FEATURE_COLS.localnum`, `FEATURE_COLS.wrkhome`, `FEATURE_COLS.chngtme`, `FEATURE_COLS.mustwork`, `FEATURE_COLS.secondwk`, `FEATURE_COLS.laidoff`, `FEATURE_COLS.wrkstat`, `FEATURE_COLS.wrkgovt`, `FEATURE_COLS.wrktype`, `FEATURE_COLS.wrksched`) và 32 cột *Hài lòng/cảm nhận QWL* (`FEATURE_COLS.satjob1`, `FEATURE_COLS.proudemp`, `FEATURE_COLS.trustman`, `FEATURE_COLS.respect`, `FEATURE_COLS.safehlth`, `FEATURE_COLS.learnnew`, `FEATURE_COLS.workfast`, `FEATURE_COLS.workdiff`, `FEATURE_COLS.overwork`, `FEATURE_COLS.knowwhat`, `FEATURE_COLS.jobsecok`, `FEATURE_COLS.fringeok`, `FEATURE_COLS.promteok`, `FEATURE_COLS.promtefr`, `FEATURE_COLS.opdevel`, `FEATURE_COLS.wkfreedm`, `FEATURE_COLS.supcares`, `FEATURE_COLS.suphelp`, `FEATURE_COLS.cowrkint`, `FEATURE_COLS.cowrkhlp`, `FEATURE_COLS.hlpequip`, `FEATURE_COLS.haveinfo`, `FEATURE_COLS.wrktime`, `FEATURE_COLS.manvsemp`, `FEATURE_COLS.wkpraise`, `FEATURE_COLS.fairearn`, `FEATURE_COLS.wkdecide`, `FEATURE_COLS.toofewwk`, `FEATURE_COLS.famwkoff`, `FEATURE_COLS.wkvsfam`, `FEATURE_COLS.stress`, `FEATURE_COLS.jobfind1`) theo đúng định nghĩa chuẩn tại `specs/001-part1-problem-and-data/data-model.md` (gồm STT, nhóm biến, tên cột, ý nghĩa tiếng Việt, đơn vị/thang đo, loại biến và số lượng/tỷ lệ giá trị khuyết hiện trạng) — kèm cell Markdown nhận xét định lượng ngay bên dưới (`FR-008`, `FR-010`)

**Checkpoint**: User Story 2 hoàn tất — dữ liệu chuẩn `8.025 × 48` đã được trích xuất minh bạch từ `data/GSS_stata.zip` cùng bảng từ điển 48 biến hoàn chỉnh

---

## Phase 5: User Story 3 - Phân tích Thời điểm Biết Thông tin & Kiểm soát Chống Rò rỉ Dữ liệu ở Mức Cột (Priority: P2)

**Goal**: Phân tích rõ tính khả dụng của 48 đặc trưng tại thời điểm dự đoán và chứng minh bằng cả lập luận lẫn kiểm tra code rằng mọi cột gây rò rỉ dữ liệu, siêu dữ liệu khảo sát, cột phụ gộp trùng và biến nhân khẩu nhạy cảm ngoài danh mục công việc đều đã bị loại khỏi tập đặc trưng `X`

**Independent Test**: Đọc và chạy Mục 1.3 trong `23810017_DoAn.ipynb`, xác nhận bảng giải trình cột loại bỏ đầy đủ lý do và các lệnh `assert` kiểm chứng ma trận đặc trưng thô đạt đúng kích thước `(8025, 48)` với `0` cột bị cấm

### Implementation for User Story 3

- [X] T011 [US3] Soạn thảo thuyết minh **Mục 1.3 — Phân tích thời điểm biết thông tin và chống rò rỉ dữ liệu ở mức cột** kèm cell code kiểm chứng và cell Markdown nhận xét định lượng ngay bên dưới trong `23810017_DoAn.ipynb`: làm rõ vì sao 48 đặc trưng công việc & QWL đã biết tại thời điểm dự đoán, xuất bảng phân tích lý do loại bỏ và thực thi `assert` xác nhận tập `FEATURE_COLS` (48 biến) không chứa bất kỳ cột nào thuộc `ExcludedColumnsPolicy.trynewjb`, `ExcludedColumnsPolicy.trynwjbr`, `ExcludedColumnsPolicy.id`, `ExcludedColumnsPolicy.year`, `ExcludedColumnsPolicy.wrkslf`, `ExcludedColumnsPolicy.wtssps`, `ExcludedColumnsPolicy.wtssnrps`, `ExcludedColumnsPolicy.wrkgovt1`, `ExcludedColumnsPolicy.wrkgovt2`, `ExcludedColumnsPolicy.sex`, `ExcludedColumnsPolicy.race`, `ExcludedColumnsPolicy.marital`, `ExcludedColumnsPolicy.born`, `ExcludedColumnsPolicy.region` theo chuẩn tại `specs/001-part1-problem-and-data/data-model.md`, đồng thời xác nhận chưa có bất kỳ phép điền khuyết hay chuẩn hóa nào được áp dụng trước Phần 3 (`FR-009`, `FR-010`)

**Checkpoint**: User Story 3 hoàn tất — toàn bộ 3 nội dung chuyên môn của Phần 1 (1,0 điểm) trong `23810017_DoAn.ipynb` đã hoàn chỉnh

---

## Phase 6: User Story 4 - Minh bạch Hóa Quá trình Sử dụng & Kiểm chứng AI cho Phần 1 (Priority: P3)

**Goal**: Khởi tạo tệp `23810017_NhatKyAI.md` và cập nhật bảng Nhật ký AI trong `23810017_DoAn.ipynb` ghi nhận trung thực việc sử dụng và kiểm chứng độc lập kết quả AI cho Phần 1

**Independent Test**: Mở `23810017_NhatKyAI.md` và mục `## Nhật ký AI` cuối `23810017_DoAn.ipynb`, kiểm tra hàng Phần 1 điền đủ 6 cột quy định và có bằng chứng đối chiếu số liệu thực tế khớp output của notebook

### Implementation for User Story 4

- [X] T012 [P] [US4] Khởi tạo tệp `23810017_NhatKyAI.md` tại thư mục gốc dự án theo hợp đồng tại `specs/001-part1-problem-and-data/contracts/part1-deliverables-contract.md`, trình bày thông tin sinh viên, bảng tổng hợp Nhật ký AI 6 cột (điền đầy đủ hàng Phần 1, giữ khung chờ Phần 2–6) và mục chi tiết bằng chứng tự kiểm chứng độc lập ở Phần 1 (mã băm `SHA-256`, logic gộp mã số Stata của `wrkgovt1`/`wrkgovt2` năm 2022, các mốc phễu lọc `75.699 → 17.749 → 9.226 → 8.025` và phân bố nhãn `3.307` / `4.718`) (`FR-011`)
- [X] T013 [US4] Cập nhật hàng `Phần 1` trong bảng Markdown dưới đề mục `## Nhật ký AI` ở cuối `23810017_DoAn.ipynb` đồng bộ thông tin tóm tắt với `23810017_NhatKyAI.md` và dẫn chiếu rõ tới tệp `23810017_NhatKyAI.md` (`FR-011`, `FR-012`)

**Checkpoint**: User Story 4 hoàn tất — hồ sơ minh bạch AI cho Phần 1 đã đồng bộ giữa cả hai tệp bàn giao

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Thực thi kiểm chứng *Restart & Run All* từ đầu đến cuối để lưu sẵn output chuẩn xác vào Notebook và nghiệm thu toàn bộ cổng chất lượng theo Hiến pháp đồ án

- [X] T014 Chạy thực thi toàn bộ `23810017_DoAn.ipynb` từ trạng thái sạch (*Restart & Run All*) bằng lệnh `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb` theo kịch bản tại `specs/001-part1-problem-and-data/quickstart.md`, đảm bảo `0` lỗi ngoại lệ, thời gian chạy `< 60 giây` và toàn bộ bảng kết quả Phần 1 được lưu sẵn sạch đẹp trong tệp (`SC-001`, `SC-002`)
- [X] T015 Kiểm tra nghiệm thu chéo cuối cùng giữa `23810017_DoAn.ipynb`, `23810017_NhatKyAI.md` và `doan_Ki1_2026-2027.ipynb` theo `.specify/memory/constitution.md`: xác nhận 100% con số nêu trong các ô Markdown nhận xét khớp tuyệt đối với output thực tế của các ô code Phần 1, đủ `48/48` đặc trưng trong từ điển, `0` cột rò rỉ trong `FEATURE_COLS`, và toàn bộ đề mục khung từ Phần 2 đến Phần 6 còn nguyên vẹn (`SC-003`, `SC-004`, `SC-005`, `SC-006`, `FR-012`)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1 — `T001` → `T002`)**: Bắt đầu ngay lập tức; `T001` và `T002` tạo môi trường `.venv` và tệp `23810017_DoAn.ipynb`.
- **Foundational (Phase 2 — `T003`)**: Phụ thuộc `T002`; thiết lập thư viện dùng chung trong `23810017_DoAn.ipynb` trước khi viết các cell Phần 1.
- **User Story 1 (Phase 3 — `T004` → `T005`)**: Phụ thuộc Phase 2; hoàn tất thông tin mở đầu và Mục 1.1.
- **User Story 2 (Phase 4 — `T006` → `T010`)**: Phụ thuộc Phase 2 (thực hiện tuần tự sau `US1` trên cùng tệp `23810017_DoAn.ipynb` để tránh xung đột JSON notebook); hoàn tất Mục 1.2 (nạp dữ liệu, `SHA-256`, phễu lọc `8.025`, từ điển `48` biến).
- **User Story 3 (Phase 5 — `T011`)**: Phụ thuộc `T008` và `T010` của `US2` (sử dụng danh sách `FEATURE_COLS` và DataFrame sau lọc để chạy kiểm chứng `assert` chống rò rỉ ở Mục 1.3).
- **User Story 4 (Phase 6 — `T012`, `T013`)**: `T012 [P]` (trên tệp riêng `23810017_NhatKyAI.md`) có thể soạn song song ngay khi chốt xong thiết kế/số liệu phễu lọc; `T013` cập nhật bảng cuối `23810017_DoAn.ipynb` sau `T011`.
- **Polish (Phase 7 — `T014` → `T015`)**: Phụ thuộc hoàn tất toàn bộ `T001`–`T013`; chạy *Restart & Run All* lưu output thực tế và rà soát khớp số liệu 100%.

### User Story Dependencies

- **User Story 1 (P1)**: Độc lập hoàn toàn về dữ liệu — chỉ cần khung notebook từ Phase 2.
- **User Story 2 (P1)**: Độc lập về logic dữ liệu — nạp trực tiếp từ `data/GSS_stata.zip` và tạo bảng từ điển 48 biến.
- **User Story 3 (P2)**: Kế thừa biến dữ liệu trong bộ nhớ từ `US2` để kiểm chứng bằng code sự tách biệt giữa 48 đặc trưng hợp lệ và các cột loại bỏ.
- **User Story 4 (P3)**: Tổng hợp nhật ký quá trình thực hiện và kiểm chứng số liệu của `US1`–`US3`.

### Parallel Opportunities

- `T001` (cài đặt gói trong `.venv/`) và `T002` (khởi tạo khung `23810017_DoAn.ipynb` từ `doan_Ki1_2026-2027.ipynb`) thao tác trên hai đích độc lập nên có thể chạy song song.
- `T012 [P] [US4]` (tạo tệp riêng `23810017_NhatKyAI.md`) thao tác trên tệp tách biệt hoàn toàn với `23810017_DoAn.ipynb`, có thể thực hiện song song với các bước hoàn thiện cell trong `23810017_DoAn.ipynb`.

---

## Parallel Example: User Story 4 & Notebook Authoring

```bash
# Có thể thực hiện song song hai tác vụ trên hai tệp độc lập:
Task: "T011 [US3] Soạn thảo thuyết minh Mục 1.3 và kiểm chứng chống rò rỉ cột trong 23810017_DoAn.ipynb"
Task: "T012 [P] [US4] Khởi tạo tệp nhật ký minh bạch AI chi tiết cho Phần 1 tại 23810017_NhatKyAI.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2 Core Data Pipeline)

1. Hoàn thành Phase 1 (`T001`–`T002`) & Phase 2 (`T003`) để có môi trường `.venv` đầy đủ và khung `23810017_DoAn.ipynb`.
2. Hoàn thành Phase 3 (`US1`: `T004`–`T005`) để khóa định nghĩa bài toán dự đoán và nguyên tắc đạo đức HR.
3. Hoàn thành Phase 4 (`US2`: `T006`–`T010`) để xác thực `SHA-256`, lọc ra đúng `8.025 × 48` mẫu từ `GSS_stata/gss7224_r3a.dta` và xuất từ điển 48 đặc trưng.
4. **Dừng kiểm tra nhanh**: Chạy thử các cell Mục 1.2 để đối chiếu mọi con số thực tế trước khi chốt nhận xét và kiểm chứng chống rò rỉ.

### Incremental Delivery

1. Sau khi `US1` + `US2` chạy ra số liệu chuẩn xác, bổ sung `US3` (`T011` — phân tích & kiểm chứng chống rò rỉ mức cột).
2. Đồng bộ hồ sơ minh bạch AI qua `US4` (`T012`–`T013`).
3. Khóa sổ bằng Phase 7 (`T014`–`T015`): chạy *Restart & Run All* sạch từ đầu đến cuối và kiểm tra khớp 100% giữa output code và thuyết minh Markdown.
