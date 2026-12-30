---

description: "Task list for completing Part 5 (5A), Part 6, AI Log sync, Defense Prep, and full notebook validation"
---

# Tasks: Phần 5 (AI đương đại 5A), Phần 6 (Kết luận), Nhật ký AI & Ôn tập Vấn đáp

**Input**: Design documents from `/specs/005-part5-6-ai-conclusion/`  
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [part5-6-deliverables-contract.md](./contracts/part5-6-deliverables-contract.md), [quickstart.md](./quickstart.md)

**Tests**: Kiểm định bắt buộc thông qua chạy toàn bộ Notebook từ Cell 1 đến Cell cuối (`nbconvert --execute`) xác nhận `0` lỗi, `0` cảnh báo stderr trong output cell và thời gian thực thi `< 180s`.

**Organization**: Chia theo User Story (`US1`, `US2`, `US3`) từ [spec.md](./spec.md) để dễ kiểm chứng độc lập từng hạng mục và chốt nghiệm thu toàn bài.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (khác tệp, không phụ thuộc tác vụ chưa xong)
- **[Story]**: Ánh xạ User Story (`US1` Phần 5A, `US2` Phần 6 Kết luận, `US3` Nhật ký AI & Ôn tập Vấn đáp)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Kiểm tra hiện trạng Notebook sau Phần 4 và chuẩn bị cấu trúc thư mục bàn giao

- [X] T001 Kiểm tra cấu trúc các cell hiện có trong `23810017_DoAn.ipynb` từ vị trí `## 5. AI đương đại (1.5 điểm)` trở về cuối và xác nhận giữ nguyên toàn bộ Phần 1–4 (`cells[:idx_part5_hdr]`)
- [ ] T002 Khởi tạo thư mục `docs/` tại gốc dự án đúng theo [part5-6-deliverables-contract.md](./contracts/part5-6-deliverables-contract.md) (chuẩn bị lưu `docs/bang_chung_tac_tu_5A.md`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Thu thập bằng chứng thực nghiệm độc lập của tác tử AI cho Hướng 5A trước khi lập trình kiểm chứng

**⚠️ CRITICAL**: Cần hoàn tất phiên chạy tác tử AI độc lập để có nguồn số liệu thật trước khi viết mã kiểm chứng `BẢNG 5.1` ở Phần 5

- [ ] T003 Thực nghiệm giao cùng dữ liệu `data/GSS_stata.zip` và câu hỏi dự đoán `trynewjb` cho một tác tử AI phân tích dữ liệu độc lập (cô lập không tiếp cận `.specify/`, Hiến pháp hay Phần 1–4), rồi ghi nhận đầy đủ prompt, quy trình, mã nguồn và các con số báo cáo vào `docs/bang_chung_tac_tu_5A.md` (tuân thủ [data-model.md](./data-model.md) `Hồ sơ Thực nghiệm Tác tử AI 5A.Tên tác tử AI / Vai trò`, `Nguồn dữ liệu đầu vào`, `Prompt giao việc chuẩn`, `Đầu ra gốc & danh sách con số báo cáo`)

**Checkpoint**: Đã có hồ sơ bằng chứng thật `docs/bang_chung_tac_tu_5A.md` với tối thiểu `4–6` con số cụ thể từ tác tử AI độc lập.

---

## Phase 3: User Story 1 — Phần 5A Kiểm nghiệm & Kiểm chứng Độc lập Tác tử AI (Priority: P1) 🎯 MVP

**Goal**: Bổ sung trọn vẹn mục `## 5. AI đương đại (1.5 điểm)` theo Hướng **5A** vào `23810017_DoAn.ipynb`, tự tính lại độc lập tối thiểu `4` con số của tác tử AI và phản biện rõ các lỗi phương pháp luận đã học.

**Independent Test**: Chạy Phần 5 trong `23810017_DoAn.ipynb` xác nhận biến `best_model`/`X_train`/`X_test` của Phần 3–4 không bị ghi đè, xuất đủ `BẢNG 5.1` (`>= 4` con số kiểm chứng độc lập), `BẢNG 5.2`, `Biểu đồ 5.1` và nhận xét Markdown khớp 100% stdout.

### Implementation for User Story 1

- [ ] T004 [US1] Thiết kế và lập trình các cell mã Python cô lập biến (`ai5a_*`) dưới `## 5. AI đương đại (1.5 điểm)` trong `23810017_DoAn.ipynb` để tự tính lại độc lập tối thiểu `5` con số (vượt mức tối thiểu `4`) từ dữ liệu GSS và kết quả tác tử AI báo cáo trong `docs/bang_chung_tac_tu_5A.md`
- [ ] T005 [US1] Xuất `BẢNG 5.1` (đối chiếu con số AI vs tự tính lại theo [data-model.md](./data-model.md) `BẢNG 5.1`), `BẢNG 5.2` (so sánh phương pháp theo [data-model.md](./data-model.md) `BẢNG 5.2`) và vẽ `Biểu đồ 5.1` (`[data-model.md](./data-model.md)` `Biểu đồ 5.1`) trực quan hóa chênh lệch hiệu năng/quy trình trong `23810017_DoAn.ipynb`
- [ ] T006 [US1] Viết các ô Markdown thuyết minh quy trình 5A (dẫn chiếu `docs/bang_chung_tac_tu_5A.md`) và nhận xét chi tiết bên dưới `BẢNG 5.1`, `BẢNG 5.2`, `Biểu đồ 5.1` trong `23810017_DoAn.ipynb`, chỉ rõ ưu điểm tốc độ và các lỗi phương pháp của AI (rò rỉ tiền xử lý, thiếu `DummyClassifier`, ngưỡng `0,5`, suy diễn nhân quả)

**Checkpoint**: Mục 5 hoàn chỉnh về mặt mã nguồn, bảng biểu, biểu đồ và đối chiếu bằng chứng Hướng 5A.

---

## Phase 4: User Story 2 — Phần 6 Kết luận Thực tiễn cho HR & Giới hạn Dữ liệu (Priority: P1)

**Goal**: Hoàn thiện mục `## 6. Kết luận (0.5 điểm)` trong `23810017_DoAn.ipynb` với ngôn ngữ dễ hiểu cho nhà quản lý HR không chuyên, nêu trung thực giới hạn dữ liệu quan sát và hướng mở rộng.

**Independent Test**: Kiểm tra Mục 6 trả lời đủ 3 gạch đầu dòng của `doan_Ki1_2026-2027.ipynb`, giữ đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* và *"mối liên hệ thống kê"*, không có kết luận nhân quả hay khuyến nghị chấm điểm cá nhân.

### Implementation for User Story 2

- [ ] T007 [P] [US2] Biên soạn đầy đủ `Mục 6.1`, `Mục 6.2`, `Mục 6.3` dưới tiêu đề `## 6. Kết luận (0.5 điểm)` trong `23810017_DoAn.ipynb` theo đúng cấu trúc [data-model.md](./data-model.md) `Mục 6.1`, `Mục 6.2`, `Mục 6.3`, lồng ghép trung thực các con số `ROC-AUC = 0,8151`, `Recall = 80,18%`, giới hạn GSS 2002–2022 (`trynewjb` tự khai) và định hướng dữ liệu nội bộ theo dõi dọc

**Checkpoint**: Phần 6 Kết luận đạt chuẩn trình bày dành cho nhà quản lý HR không chuyên và tuân thủ Hiến pháp Nguyên tắc IV.

---

## Phase 5: User Story 3 — Đồng bộ Nhật ký AI 6 Phần & Bộ Tài liệu Ôn tập Vấn đáp (Priority: P1)

**Goal**: Hoàn chỉnh bảng Nhật ký AI đủ `6` phần đồng bộ giữa `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`, đồng thời tạo `ON_TAP_VAN_DAP.md` sẵn sàng cho buổi bảo vệ 5 phút + 10 phút vấn đáp.

**Independent Test**: Bảng `## Nhật ký AI` cuối `23810017_DoAn.ipynb` có đủ 6 hàng khớp với `23810017_NhatKyAI.md`; `ON_TAP_VAN_DAP.md` có đủ 3 phần bám đúng số liệu và chỉ số cell thực tế của Notebook.

### Implementation for User Story 3

- [ ] T008 [US3] Cập nhật hoàn chỉnh hàng `5` và hàng `6` trong bảng Markdown `## Nhật ký AI` cuối `23810017_DoAn.ipynb` theo [data-model.md](./data-model.md) `Bảng Nhật ký AI` (đồng thời rà soát giữ nguyên hàng 1–4)
- [ ] T009 [P] [US3] Cập nhật hàng `5`–`6` cùng mục `Chi tiết kiểm chứng độc lập — Phần 5 & Phần 6` trong `23810017_NhatKyAI.md` đồng bộ tuyệt đối với `23810017_DoAn.ipynb` và `docs/bang_chung_tac_tu_5A.md`
- [ ] T010 [P] [US3] Biên soạn tài liệu `ON_TAP_VAN_DAP.md` tại gốc dự án theo [data-model.md](./data-model.md) `ON_TAP_VAN_DAP.md` (Phần A: Kịch bản trình bày `5` phút; Phần B: Bộ câu hỏi phản biện `10` phút gắn số liệu thật Phần 1–6; Phần C: Kịch bản thực hành sửa nhanh tham số/ngưỡng theo đúng vị trí cell của `23810017_DoAn.ipynb`)

**Checkpoint**: Toàn bộ tài liệu báo cáo phụ trợ (`docs/bang_chung_tac_tu_5A.md`, `23810017_NhatKyAI.md`, `ON_TAP_VAN_DAP.md`) và `23810017_DoAn.ipynb` đều đầy đủ.

---

## Phase 6: Final Validation & End-to-End Execution

**Purpose**: Kiểm định chạy lại toàn bộ Notebook từ Cell 1 đến Cell cuối và đồng bộ 100% số liệu Markdown với kết quả thực thi thực tế

- [ ] T011 Chạy kiểm định *Restart & Run All* (`.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb`) theo [quickstart.md](./quickstart.md), xác nhận `0` lỗi ngoại lệ, `0` cảnh báo stderr trong cell output, tổng thời gian `< 180` giây và Phần 1–4 giữ nguyên vẹn
- [ ] T012 Kiểm tra trực quan ảnh `Biểu đồ 5.1`, xác nhận không còn `*(Trình bày)*` hay `placeholder`, đối chiếu lại `100%` con số trong Phần 5–6 của `23810017_DoAn.ipynb`, `docs/bang_chung_tac_tu_5A.md`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md` khớp hoàn toàn với kết quả thực thi cuối cùng

---

## Dependencies & Execution Order

- **Phase 1 (`T001`–`T002`)** → **Phase 2 (`T003` — chạy tác tử AI độc lập)** là điều kiện tiên quyết để có số liệu thật cho Phần 5A.
- **US1 (`T004`–`T006`)** chạy tuần tự trên vùng Phần 5 của `23810017_DoAn.ipynb`; **US2 (`T007`)** có thể soạn song song trước khi ghép cùng vào builder script cập nhật `23810017_DoAn.ipynb`.
- **US3 (`T008`–`T010`)**: `T009` và `T010` độc lập với nhau về tệp, nhưng cần cập nhật đồng bộ với số liệu chạy thực tế từ `T004`–`T006` và kiểm định lần cuối ở `T011`–`T012`.

## Parallel Execution Examples

- Có thể chạy song song `T009` (`23810017_NhatKyAI.md`) và `T010` (`ON_TAP_VAN_DAP.md`) ngay sau khi có đủ số liệu thực thi Phần 5A từ `T004`–`T006` và kết quả kiểm chứng toàn bộ ở `T011`.

## Implementation Strategy

1. Chạy `T001`–`T003` trước để tạo `docs/` và thu được log thực tế của tác tử AI độc lập tại `docs/bang_chung_tac_tu_5A.md`.
2. Xây dựng script lắp ghép nối tiếp (`build_part5_6_nb.py` trong scratch) chỉ ghi đè từ `idx_part5_hdr` trở đi của `23810017_DoAn.ipynb` (Phần 5, Phần 6, Nhật ký AI), giữ nguyên 100% Phần 1–4.
3. Chạy `nbconvert --execute` một lượt, kiểm tra ảnh + output thực tế của Phần 5A, rồi chốt hoàn thiện các con số chính xác 100% trong `23810017_DoAn.ipynb`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md` trước khi chạy lại lần kiểm định cuối cùng (`T011`–`T012`).

---

## Phase 7: Convergence

- [ ] T013 CRITICAL: Hoàn thiện nội dung Phần 5 (`## 5. AI đương đại (1.5 điểm)`) theo Hướng 5A trong `23810017_DoAn.ipynb` (chạy mã Python cô lập `ai5a_*` tự kiểm chứng `>= 4` con số, xuất `BẢNG 5.1`, `BẢNG 5.2`, `Biểu đồ 5.1` kèm nhận xét tiếng Việt) per Constitution §V / FR-003 (missing)
- [ ] T014 CRITICAL: Hoàn thiện hàng `5`–`6` trong bảng `## Nhật ký AI` ở `23810017_DoAn.ipynb` và đồng bộ cùng mục kiểm chứng độc lập trong `23810017_NhatKyAI.md` per Constitution §V / FR-005 (partial)
- [ ] T015 Tạo thư mục `docs/` và hoàn chỉnh tệp bằng chứng thực nghiệm tác tử AI độc lập tại `docs/bang_chung_tac_tu_5A.md` per FR-002 / US1/AC1 (missing)
- [ ] T016 Hoàn thiện Phần 6 (`## 6. Kết luận (0.5 điểm)`) trong `23810017_DoAn.ipynb` trả lời cho HR không chuyên, nêu giới hạn GSS 2002–2022/`trynewjb` và hướng mở rộng per FR-004 / Constitution §IV (missing)
- [ ] T017 Tạo tài liệu ôn tập vấn đáp `ON_TAP_VAN_DAP.md` (kịch bản 5 phút + phản biện & tình huống sửa code 10 phút) per FR-006 / US3/AC2 (missing)
- [ ] T018 Chạy kiểm định *Restart & Run All* toàn bộ `23810017_DoAn.ipynb` từ Cell 1 đến Cell cuối (`0` lỗi, `< 180` giây) và đối chiếu 100% số liệu Markdown sau khi điền xong Phần 5–6 per Constitution §II / FR-007 (partial)
