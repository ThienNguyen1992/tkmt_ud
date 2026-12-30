# Implementation Plan: Phần 5 (AI đương đại 5A), Phần 6 (Kết luận), Nhật ký AI & Ôn tập Vấn đáp

**Branch**: `005-part5-6-ai-conclusion` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Hoàn thiện trọn vẹn chặng cuối cùng của đồ án `23810017_DoAn.ipynb` gồm: **Phần 5 (AI đương đại — Hướng 5A, 1,5 điểm)**, **Phần 6 (Kết luận, 0,5 điểm)** và **bảng Nhật ký AI đủ 6 phần**, đồng thời bảo toàn nguyên vẹn `100%` nội dung và kết quả đã kiểm chứng của Phần 1 đến Phần 4. Bổ sung tệp bằng chứng thực nghiệm tác tử AI tại `docs/bang_chung_tac_tu_5A.md`, đồng bộ `23810017_NhatKyAI.md`, biên soạn tài liệu `ON_TAP_VAN_DAP.md` (kịch bản 5 phút + phản biện & sửa code 10 phút), và chạy kiểm định toàn bộ Notebook từ Cell 1 đến Cell cuối cùng (*Restart & Run All*) đạt `0` lỗi ngoại lệ trong tổng thời gian dưới `3` phút.

## Technical Context

**Language/Version**: Python 3.14.7 (môi trường `.venv` có sẵn trong dự án)

**Primary Dependencies**: `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`, `nbformat`, `nbconvert`, `ipykernel` (tái sử dụng hoàn toàn thư viện chuẩn đã dùng ở Phần 1–4)

**Storage**: Đọc nối tiếp trạng thái phiên chạy từ Phần 1–4 (`raw_df`, `df_qwl`, `X_train`, `X_test`, `y_train`, `y_test`, `best_model`, `best_threshold`, `y_prob_test`, `y_pred_test`, `cv_summary_df`, `FEATURE_COLS`); lưu các tài liệu Markdown `docs/bang_chung_tac_tu_5A.md`, `23810017_NhatKyAI.md` và `ON_TAP_VAN_DAP.md`

**Testing**: Thực thi toàn bộ Notebook từ Cell 1 đến Cell cuối cùng qua `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb`; kiểm tra `0` code errors, `0` stderr warnings trong cell output, tổng thời gian `< 180s`, Phần 1–4 không bị xáo trộn, và khớp `100%` số liệu Markdown vs stdout

**Target Platform**: Windows / Đa nền tảng Jupyter Notebook

**Project Type**: Báo cáo Khoa học Dữ liệu & Học máy hoàn chỉnh trên Jupyter Notebook (`23810017_DoAn.ipynb`) kèm hồ sơ minh bạch AI & ôn tập vấn đáp

**Performance Goals**: Thời gian chạy riêng Phần 5 dưới **20 giây**; tổng thời gian chạy toàn bộ Notebook từ Phần 1 đến hết Phần 6 dưới **90 giây** (`<< 180` giây giới hạn Hiến pháp)

**Constraints**: Bảo toàn 100% kết quả Phần 1–4 (không ghi đè `best_model`, `best_threshold`, `X_train`, `X_test`, `y_prob_test`, `y_pred_test`); mọi nhận xét dùng đúng thuật ngữ *"ý định nghỉ việc/đổi việc"* và *"mối liên hệ thống kê"*; không suy diễn nhân quả; không khuyến nghị áp dụng lên cá nhân

**Scale/Scope**: Kiểm chứng độc lập ít nhất `4` con số (mục tiêu `5–6` con số) của tác tử AI trong Phần 5A; `1` biểu đồ đối chiếu (nếu minh họa chênh lệch độ đo); `3` mục kết luận Phần 6; bảng Nhật ký AI `6` phần; `1` tài liệu bằng chứng `docs/bang_chung_tac_tu_5A.md` và `1` tài liệu `ON_TAP_VAN_DAP.md`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc / Cổng Hiến pháp (`v1.0.0`) | Trạng thái | Đối chiếu Thiết kế Cụ thể |
|---|:---:|---|
| **I. Chống rò rỉ dữ liệu — Zero Data Leakage (NON-NEGOTIABLE)** | **PASS** | Trong Phần 5A, mọi mô phỏng lại lỗi của tác tử AI (như chuẩn hóa toàn bộ trước split hoặc bỏ quên cột gộp `wrkgovt`) chạy trên bản sao biến cô lập `ai5a_*` chỉ nhằm *định lượng tác hại của lỗi*; tập `X_train`/`X_test` và mô hình chốt `best_model` của đồ án không bị thay đổi hay tái đánh giá. |
| **II. Tính tái lập & chất lượng thực thi — Reproducibility** | **PASS** | Mọi bước mô phỏng & kiểm chứng ở Phần 5 cố định `random_state = 42`; kiểm định cuối chạy lại toàn bộ `23810017_DoAn.ipynb` từ Cell 1 đến Cell cuối đạt `0` lỗi trong `< 3` phút (kể cả tự tải/kiểm tra `data/GSS_stata.zip`). |
| **III. Tư duy mô hình đơn giản, đánh giá trung thực & có kiểm chứng** | **PASS** | Phần 5A đối chiếu trực diện tác hại khi tác tử AI bỏ qua `DummyClassifier`, chỉ nhìn `Accuracy`/`F1@0.5` hoặc không kiểm tra độ bất định CV/Bootstrap như cách làm chuẩn ở Phần 3–4. |
| **IV. Trung thực khoa học & đạo đức diễn giải dữ liệu quan sát** | **PASS** | Phần 6 khẳng định rõ `trynewjb` là *ý định tự khai 12 tháng tới*, dữ liệu quan sát Mỹ 2002–2022 chỉ cho biết *mối liên hệ thống kê*, và khuyến nghị HR chỉ dùng ở cấp chính sách nhóm/phòng ban. |
| **V. Tiêu chuẩn trình bày báo cáo trên Notebook & Nhật ký AI** | **PASS** | Toàn bộ Phần 5, Phần 6 viết bằng tiếng Việt mạch lạc, mọi bảng/biểu đồ đều có nhận xét ngay bên dưới; Phần 5A tự tính kiểm chứng `>= 4` con số độc lập; bảng Nhật ký AI đủ `6/6` phần đồng bộ giữa `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md`. |
| **Cổng Chất lượng 1, 2 & 3** | **PASS** | Phủ trọn vẹn barem `10/10` điểm (Phần 5: `1,5đ`, Phần 6: `0,5đ`, Nhật ký AI & Trình bày/Vấn đáp: `1,5đ`) cùng bộ kiểm chứng toàn bài. |

## Project Structure

### Documentation (this feature)

```text
specs/005-part5-6-ai-conclusion/
├── plan.md                                  # Kế hoạch triển khai kỹ thuật Phần 5, 6 & Nhật ký AI
├── research.md                              # Quyết định thiết kế thực nghiệm 5A & kiểm định toàn bài Phase 0
├── data-model.md                            # Cấu trúc bảng đối chiếu 5A, Phần 6, Nhật ký AI & ON_TAP_VAN_DAP Phase 1
├── quickstart.md                            # Hướng dẫn chạy kiểm định toàn bài & rà soát tài liệu nộp
├── contracts/
│   └── part5-6-deliverables-contract.md     # Hợp đồng bàn giao Phần 5, Phần 6, Nhật ký AI & ON_TAP_VAN_DAP.md
└── tasks.md                                 # Danh sách đầu việc chi tiết (tạo bởi /speckit.tasks)
```

### Source Code & Deliverables (repository root)

```text
do_an_speckit/
├── 23810017_DoAn.ipynb                      # Báo cáo chính hoàn chỉnh cả 6 phần + Nhật ký AI
├── 23810017_NhatKyAI.md                     # Nhật ký AI đầy đủ 6 phần + chi tiết kiểm chứng độc lập
├── ON_TAP_VAN_DAP.md                        # Kịch bản thuyết trình 5 phút + hỏi đáp & sửa code 10 phút
├── docs/
│   └── bang_chung_tac_tu_5A.md              # Hồ sơ bằng chứng phiên làm việc của tác tử AI (Hướng 5A)
└── data/
    └── GSS_stata.zip                        # Nguồn dữ liệu gốc đã xác thực từ Phần 1
```

**Structure Decision**: Bổ sung phần tiếp nối ngay vào các cell sau Phần 4 của `23810017_DoAn.ipynb` bằng builder script ở scratch (`build_part5_6_nb.py`) bảo toàn tuyệt đối toàn bộ cell từ Phần 1 đến hết Phần 4 (`cells[:idx_part5_hdr]`), rồi thực thi toàn bộ bằng `nbconvert --execute` để cập nhật đầy đủ output thực tế trước khi đồng bộ số liệu vào Markdown và tài liệu đi kèm.

## Complexity Tracking

Không có vi phạm nào đối với [constitution.md](../../.specify/memory/constitution.md) (`0` violations).
