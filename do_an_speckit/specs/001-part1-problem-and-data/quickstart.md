# Quickstart & Validation Guide: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS QWL

**Feature**: `001-part1-problem-and-data`
**Date**: 2026-12-25
**Related Docs**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [part1-deliverables-contract.md](./contracts/part1-deliverables-contract.md)

## 1. Chuẩn bị Môi trường (`.venv`)

Đảm bảo môi trường ảo `.venv` tại thư mục gốc dự án có đầy đủ thư viện chuẩn của môn học và công cụ thực thi Notebook:

```powershell
.\.venv\Scripts\pip.exe install numpy pandas matplotlib scipy seaborn scikit-learn nbformat nbclient nbconvert ipykernel
```

## 2. Kịch bản Kiểm chứng Thực thi End-to-End (Restart & Run All)

### Kịch bản A — Chạy khi đã có sẵn `data/GSS_stata.zip` cục bộ (Offline/Cached Fast Path)

1. Xác nhận tệp `data/GSS_stata.zip` tồn tại (~45 MB).
2. Thực thi lại toàn bộ notebook từ đầu đến cuối bằng kernel `.venv`:
   ```powershell
   .\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb
   ```
3. **Kết quả kỳ vọng**:
   - Lệnh kết thúc với mã thoát `0` (0 lỗi ngoại lệ) trong thời gian **< 60 giây**.
   - Không phát sinh truy cập tải lại tệp qua mạng; mã băm `SHA-256` của `data/GSS_stata.zip` khớp tuyệt đối với `d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe`.

### Kịch bản B — Kiểm chứng Phễu Lọc, Kích thước 8.025 × 48 & Chống Rò rỉ Cột

Sau khi thực thi `23810017_DoAn.ipynb`, kiểm tra output đã lưu trong các cell của Phần 1 theo [data-model.md](./data-model.md):

1. **Bảng phễu lọc số dòng**: Hiển thị chính xác chuỗi `75.699 → 17.749 → 9.226 → 8.025` dòng.
2. **Phân bố nhãn nhị phân**: Lớp `1` (*Có ý định tìm việc mới*, mã `1 + 2`) = `3.307` mẫu (`41,21%`); Lớp `0` (*Không có ý định*, mã `3`) = `4.718` mẫu (`58,79%`).
3. **Bảng đặc tả 48 đặc trưng**: Đủ `48` dòng đặc trưng chia rõ `16` biến *Đặc điểm công việc* + `32` biến *Hài lòng/cảm nhận QWL*, đầy đủ 4 thuộc tính mô tả tiếng Việt.
4. **Kiểm tra chống rò rỉ**: Danh sách `FEATURE_COLS` không chứa bất kỳ cột nào trong nhóm bị cấm (`trynewjb`, `trynwjbr`, `id`, `year`, `wrkslf`, `wtssps`, `wtssnrps`, `wrkgovt1`, `wrkgovt2`, `sex`, `race`, `marital`, `born`, `region`), và số lượng ô thiếu (`NaN`) của 48 cột đặc trưng giữ nguyên trạng (chưa bị can thiệp điền khuyết).

### Kịch bản C — Kiểm chứng Hành vi Tự tải khi Máy Chưa Có Tệp Dữ liệu

1. Tạm thời đổi tên `data/GSS_stata.zip` sang `data/GSS_stata.zip.bak` (hoặc chạy trên máy sạch chưa có thư mục `data/`).
2. Thực thi cell nạp dữ liệu Phần 1 khi có kết nối Internet.
3. **Kết quả kỳ vọng**: Hệ thống tự tạo `data/`, tải `GSS_stata.zip` từ `https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` với header `User-Agent: Mozilla/5.0`, kiểm tra khớp `SHA-256` và trích xuất đúng `8.025 × 48` mẫu. *(Khôi phục tệp nếu dùng tệp `.bak` để tránh tải lặp không cần thiết).*

### Kịch bản D — Kiểm chứng Cấu trúc Báo cáo & Nhật ký AI

1. Đối chiếu các đề mục cấp `##` của `23810017_DoAn.ipynb` với `doan_Ki1_2027` (`doan_Ki1_2026-2027.ipynb`) theo [part1-deliverables-contract.md](./contracts/part1-deliverables-contract.md): giữ nguyên vẹn đề mục Phần 1 → Phần 6 và bảng Nhật ký AI.
2. Kiểm tra mọi bảng số liệu quan trọng trong Phần 1 đều có cell Markdown tiếng Việt nhận xét định lượng ngay bên dưới.
3. Kiểm tra `23810017_NhatKyAI.md` đã được khởi tạo và điền đầy đủ thông tin minh bạch AI cùng bằng chứng tự kiểm chứng cho Phần 1.
