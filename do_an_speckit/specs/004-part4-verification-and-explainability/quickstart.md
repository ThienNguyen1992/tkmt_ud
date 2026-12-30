# Quickstart & Validation Guide: Phần 4 — Kiểm chứng và Giải thích

**Feature**: `004-part4-verification-and-explainability`
**Date**: 2026-12-25
**Related Docs**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [part4-deliverables-contract.md](./contracts/part4-deliverables-contract.md)

## 1. Kiểm chứng Chạy lại Từ Đầu (Restart & Run All)

Chạy toàn bộ notebook `23810017_DoAn.ipynb` từ Phần 1 đến hết Phần 4 trên `.venv`:

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb
```

**Kết quả kỳ vọng**:
- Mã thoát `0`, **`0` lỗi**, **`0` cảnh báo `stderr` trong cell**.
- Tổng thời gian chạy từ Phần 1 đến hết Phần 4 **< 150 giây** (nằm gọn dưới ngưỡng `< 3 phút` toàn bài của Hiến pháp).
- Phần 1–3 và khung trống Phần 5–6 giữ nguyên vẹn.

## 2. Kiểm chứng Nội dung Chuyên môn Phần 4

1. **Bootstrap 95%**: Bảng có đủ 4 độ đo (`ROC-AUC`, `F1-score`, `Recall`, `Precision`) với CI 95% tính từ `1.000` mẫu Bootstrap (`random_state=42`) trên `y_test`, `y_prob_test`, `y_pred_test` cùng biểu đồ `2×2` phân phối rõ nét.
2. **Permutation Importance**: Chạy trên `best_model` với `X_test` đủ `48` cột gốc (`n_repeats=10`, `random_state=42`), hiển thị bảng + biểu đồ Top 15 có thanh độ lệch chuẩn và đối chiếu thực tế nhân sự.
3. **Phân tích lỗi**: Đủ `3` ca FP nặng nhất + `3` ca FN nặng nhất kèm bảng hồ sơ đặc trưng chính và giải thích cụ thể từng ca.
4. **Rà soát rò rỉ & Nhật ký AI**: Bảng kiểm toán rò rỉ 5 hạng mục đạt `PASS`, hàng Phần 4 Nhật ký AI cập nhật đồng bộ ở cả 2 tệp, và 100% con số trong nhận xét Markdown khớp với output thực tế.
