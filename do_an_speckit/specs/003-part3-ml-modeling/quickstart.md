# Quickstart & Validation Guide: Phần 3 — Mô hình Học máy

**Feature**: `003-part3-ml-modeling`
**Date**: 2026-12-25
**Related Docs**: [spec.md](./spec.md) | [data-model.md](./data-model.md) | [part3-deliverables-contract.md](./contracts/part3-deliverables-contract.md)

## 1. Kiểm chứng Chạy lại Từ Đầu (Restart & Run All)

Chạy toàn bộ notebook `23810017_DoAn.ipynb` từ Phần 1 đến hết Phần 3 trên `.venv`:

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb
```

**Kết quả kỳ vọng**:
- Mã thoát `0`, **`0` lỗi**, **`0` cảnh báo `FutureWarning`/`UndefinedMetricWarning`**.
- Tổng thời gian chạy Phần 1 → Phần 3 **< 90 giây** (mục tiêu thực tế ~`45–60 giây`).
- Toàn bộ cells Phần 1–2 và khung trống Phần 4–6 giữ nguyên vẹn.

## 2. Kiểm chứng Chống Rò rỉ, Tuning & Đánh giá Tập Test Một Lần

1. **Zero Data Leakage**: Toàn bộ `cross_validate`, `GridSearchCV`, `RandomizedSearchCV`, `cross_val_predict` (tối ưu ngưỡng) chỉ nhận `(X_train, y_train)` (`6.420` mẫu). `X_test` (`1.605` mẫu) chỉ được đưa vào `best_model.predict_proba(X_test)` đúng **1 lần duy nhất** ở Mục 3.5.
2. **Bảng CV & Tinh chỉnh**: Đủ `DummyClassifier` + 3 mô hình học máy với `Mean ± Std` trên `5` folds; rõ tham số tối ưu và điểm trước/sau tuning.
3. **Biểu đồ Test & Nhận xét**: Confusion Matrix, ROC Curve và Calibration Curve hiển thị sắc nét bằng tiếng Việt; mọi con số trong nhận xét Markdown khớp 100% với output thực tế.
4. **Nhật ký AI**: Hàng Phần 3 trong `23810017_DoAn.ipynb` và `23810017_NhatKyAI.md` ghi nhận đầy đủ kèm số liệu tự kiểm chứng.
