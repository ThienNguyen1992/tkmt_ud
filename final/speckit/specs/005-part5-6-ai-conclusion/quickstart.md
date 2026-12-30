# Quickstart Validation Guide: Phần 5, Phần 6, Nhật ký AI & Ôn tập Vấn đáp

**Feature**: `005-part5-6-ai-conclusion` | **Date**: 2026-12-25

## 1. Điều kiện tiên quyết

- Môi trường `.venv` có `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`, `nbformat`, `nbconvert`, `ipykernel`.
- Dữ liệu gốc `data/GSS_stata.zip` (hoặc kết nối mạng để Cell 1 tự động tải từ NORC và xác thực `SHA-256`).
- Đã hoàn tất Phần 1–4 trong `23810017_DoAn.ipynb` và có tệp bằng chứng `docs/bang_chung_tac_tu_5A.md`.

## 2. Chạy kiểm định toàn bộ Notebook (Restart & Run All)

```powershell
$sw = [System.Diagnostics.Stopwatch]::StartNew()
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 23810017_DoAn.ipynb
$ec = $LASTEXITCODE
$sw.Stop()
Write-Host "EXIT=$ec | ELAPSED_SEC=$([math]::Round($sw.Elapsed.TotalSeconds, 2))"
```

## 3. Kiểm tra tự động sau khi chạy

- Xác nhận `EXIT=0` và `ELAPSED_SEC < 180`.
- Xác nhận `0` output lỗi và `0` stderr warnings trong toàn bộ code cells.
- Xác nhận Phần 1–4 giữ nguyên nội dung, Phần 5–6 không còn `*(Trình bày)*`, bảng Nhật ký AI có đủ `6` dòng khớp với `23810017_NhatKyAI.md`, và `docs/bang_chung_tac_tu_5A.md` cùng `ON_TAP_VAN_DAP.md` tồn tại đầy đủ.
