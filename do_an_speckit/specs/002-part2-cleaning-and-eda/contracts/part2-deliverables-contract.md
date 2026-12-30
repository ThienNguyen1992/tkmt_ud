# Deliverable Contract: Phần 2 — Làm sạch, Khám phá Dữ liệu & Nhật ký AI

**Feature**: `002-part2-cleaning-and-eda`
**Date**: 2026-12-25

## 1. Hợp đồng Cấu trúc Notebook (`23810017_DoAn.ipynb`)

1. **Bảo toàn Phần 1 & Khung Phần 3–6**:
   - Toàn bộ cells từ đầu đến hết Mục `1.3` của Phần 1 giữ nguyên 100% nội dung mã nguồn và nhận xét.
   - Toàn bộ đề mục và cell trống khung từ `## 3. Mô hình học máy (2.5 điểm)` đến `*(Kết luận)*` giữ nguyên vẹn, sạch sẽ cho các chặng sau.
2. **Nội dung Bắt buộc trong Mục `## 2. Làm sạch và khám phá dữ liệu (1.5 điểm)`**:
   - **Mục 2.1 — Tách khóa tập kiểm tra 20% & Kiểm tra, làm sạch dữ liệu**:
     - Cell tách khóa `train_test_split(X_raw, y_raw, test_size=0.2, stratify=y_raw, random_state=42)` đầu tiên (`6.420` train / `1.605` test).
     - Kiểm tra kiểu dữ liệu, số lượng và tỷ lệ ô thiếu theo cột trên `X_train_raw`, kiểm tra giá trị lạ/bất thường logic (`age`, `hrs1`, `realrinc`, `yearsjob` so với `age`) và dòng trùng lặp.
     - Áp dụng hàm làm sạch tất định từng bản ghi `clean_gss_features` (chuyển `yearsjob > age - 14` thành `NaN`, bảo toàn `100%` dòng khảo sát thật cho `Pipeline` Phần 3, chuẩn hóa ánh xạ nhãn sạch cho `df_eda`).
     - Xuất **Bảng đối chiếu trước và sau khi làm sạch** (`X_train_raw` vs `X_train`) kèm cell Markdown nhận xét định lượng ngay bên dưới.
   - **Mục 2.2 — Tóm tắt thống kê biến và phân phối nhãn (trên tập huấn luyện 6.420 mẫu)**:
     - Xuất bảng tóm tắt `6` biến định lượng và bảng tóm tắt `8` biến định tính/thứ bậc tiêu biểu kèm nhận xét định lượng ngay bên dưới từng bảng.
     - Xuất bảng phân phối 2 lớp nhãn `trynewjb -> target` trên tập train (`~41,2%` Có ý định vs `~58,8%` Không có ý định) kèm nhận xét mức độ cân bằng lớp ngay bên dưới.
   - **Mục 2.3 — Trực quan hóa khám phá gắn với câu hỏi dự đoán (trên tập huấn luyện 6.420 mẫu)**:
     - Xuất đủ **4 biểu đồ** tiếng Việt sắc nét, có nhãn số liệu trực tiếp trên cột/đường/trung vị, mỗi biểu đồ đi kèm ngay bên dưới một cell Markdown nhận xét định lượng trích dẫn chính xác con số trên hình và giữ vững chuẩn mực ngôn ngữ quan sát (*"ý định nghỉ việc/đổi việc"*, *"mối liên hệ thống kê"*, không kết luận nhân quả).
3. **Mục `## Nhật ký AI`**:
   - Cập nhật hàng `2` trong bảng cuối notebook `23810017_DoAn.ipynb` và đồng bộ mục Phần 2 trong `23810017_NhatKyAI.md`.

## 2. Hợp đồng Trạng thái Dữ liệu Đầu ra Cuối Phần 2 (In-Memory State Contract)

Sau khi chạy hết các cell Phần 1 và Phần 2 trong kernel:
- `X_train`: `pd.DataFrame` kích thước `(6420, 48)`, `0` ca `yearsjob > age - 14`, vẫn bảo toàn `NaN` để `SimpleImputer` trong `Pipeline` Phần 3 xử lý.
- `X_test`: `pd.DataFrame` kích thước `(1605, 48)` đã đi qua cùng hàm tất định `clean_gss_features`, chưa từng bị thống kê, xem phân phối hay dùng trong bất kỳ phép `fit` nào.
- `y_train`: `pd.Series` kích thước `(6420,)` chỉ gồm `{0, 1}` (`2.646` lớp `1`, `3.774` lớp `0`).
- `y_test`: `pd.Series` kích thước `(1605,)` chỉ gồm `{0, 1}` (`661` lớp `1`, `944` lớp `0`).
- `train_years`: `pd.Series` kích thước `(6420,)` (không nằm trong `X_train`/`X_test`).
