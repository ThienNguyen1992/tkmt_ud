# Quickstart & Validation Guide: Phần 2 — Làm sạch và Khám phá Dữ liệu

**Feature**: `002-part2-cleaning-and-eda`
**Date**: 2026-12-25
**Related Docs**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [part2-deliverables-contract.md](./contracts/part2-deliverables-contract.md)

## 1. Kiểm chứng Chạy lại Từ Đầu (Restart & Run All)

Chạy toàn bộ notebook `23810017_DoAn.ipynb` từ đầu đến hết Phần 2 trên môi trường `.venv`:

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb
```

**Kết quả kỳ vọng**:
- Mã thoát `0`, `0` lỗi cell, tổng thời gian thực thi **< 30 giây**.
- Toàn bộ cells Phần 1 và khung trống Phần 3–6 giữ nguyên vẹn so với trạng thái trước khi thêm Phần 2.

## 2. Kiểm chứng Chống Rò rỉ, Làm sạch & 4 Biểu đồ

1. **Tách khóa 80/20**: `X_train` có đúng `(6420, 48)`, `X_test` có đúng `(1605, 48)`, tỷ lệ lớp dương `y_train` = `41,21%` và `y_test` = `41,18%`, không có bất kỳ lệnh in thống kê hay vẽ hình nào tham chiếu tới `X_test` hoặc `y_test` ở Phần 2.
2. **Bảng đối chiếu trước – sau làm sạch**: Hiển thị đầy đủ số dòng (`6.420 → 6.420`), số cột (`48 → 48`), tổng ô thiếu (`3.310 → 3.314`), dòng trùng (`0 → 0`), ca bất thường `yearsjob > age - 14` (`4 → 0`), kèm nhận xét tiếng Việt ngay bên dưới.
3. **Thống kê mô tả & cân bằng lớp**: Bảng định lượng (`6` biến), bảng định tính/thứ bậc (`8` biến) và bảng phân phối nhãn trên `6.420` mẫu train đều có nhận xét ngay bên dưới.
4. **4 Biểu đồ trực quan**: Cả `4` hình đều hiển thị rõ nét trong output cell notebook (`image/png`), đầy đủ tiêu đề/nhãn tiếng Việt và con số trực tiếp trên cột/đường/trung vị, mỗi hình có nhận xét định lượng ngay bên dưới khớp 100% số liệu.
5. **Nhật ký AI**: Hàng Phần 2 trong `23810017_DoAn.ipynb` và mục Phần 2 trong `23810017_NhatKyAI.md` được cập nhật đầy đủ kèm các con số tự kiểm chứng độc lập.
