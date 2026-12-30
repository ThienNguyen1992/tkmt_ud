# Deliverable Contract: Phần 4 — Kiểm chứng, Giải thích & Nhật ký AI

**Feature**: `004-part4-verification-and-explainability`
**Date**: 2026-12-25

## 1. Hợp đồng Cấu trúc Notebook (`23810017_DoAn.ipynb`)

1. **Bảo toàn Phần 1–3 & Khung Phần 5–6**:
   - Toàn bộ cells Phần 1, Phần 2 và Phần 3 giữ nguyên 100% nội dung và kết quả.
   - Toàn bộ đề mục và cell khung trống từ `## 5. AI đương đại (1.5 điểm)` đến `*(Kết luận)*` giữ nguyên vẹn cho các chặng sau.
2. **Nội dung Bắt buộc trong Mục `## 4. Kiểm chứng và giải thích (1.5 điểm)`**:
   - **Mục 4.1 — Độ chắc chắn của kết quả (CV Std & Bootstrap 95%)**: Bảng tổng hợp `ROC-AUC`, `F1-score`, `Recall`, `Precision` gồm điểm ước lượng tập test, khoảng tin cậy Bootstrap 95% (`1.000` lần, `random_state=42`) và `CV Mean ± Std`; kèm biểu đồ `2×2` phân phối Bootstrap có mốc trung bình & CI 95% và nhận xét tiếng Việt ngay bên dưới.
   - **Mục 4.2 — Giải thích mô hình dựa vào đâu (Permutation Importance trên 48 biến gốc)**: Bảng Top 15 đặc trưng quan trọng nhất (`n_repeats=10`, `random_state=42`, `scoring="roc_auc"`) kèm ý nghĩa tiếng Việt và biểu đồ thanh ngang có thanh `± Std`, kèm nhận xét đối chiếu chuyên môn HR ngay bên dưới.
   - **Mục 4.3 — Phân tích lỗi sâu (3 ca False Positive + 3 ca False Negative nặng nhất)**: Bảng hồ sơ 6 ca sai nặng nhất (ẩn danh, không PII) và phân tích nguyên nhân cụ thể cho từng ca ngay bên dưới.
   - **Mục 4.4 — Rà soát tổng thể nguy cơ rò rỉ dữ liệu**: Bảng kiểm chứng tự động 5 lớp bảo vệ chống rò rỉ từ Phần 1 → Phần 4 kèm đánh giá trung thực vì sao hiệu năng (`~0,815` ROC-AUC) hợp lý, không bị "quá đẹp" giả tạo.
3. **Mục `## Nhật ký AI`**:
   - Cập nhật hàng `4` trong bảng cuối `23810017_DoAn.ipynb` và đồng bộ mục Phần 4 trong `23810017_NhatKyAI.md`.
