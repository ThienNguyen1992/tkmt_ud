# tkmt_ud — Đồ án cuối kì: dự đoán nghỉ việc của nhân viên

Đề bài & khung chấm điểm: [doan_Ki1_2026-2027 (3).ipynb](doan_Ki1_2026-2027%20(3).ipynb)

## Góp ý của thầy (10/12/2026)

> "Dữ liệu mô phỏng nên các kết luận về yếu tố ảnh hưởng không phản ánh thực tế. Em đổi sang bộ dữ liệu thật, hoặc giữ bộ này nhưng bỏ phần kết luận cho HR và nói rõ giới hạn."

Đồ án được tách thành hai hướng, mỗi hướng một thư mục chạy độc lập (có `src/`, `docs/`, `outputs/`, `nhat_ky_ai.md` riêng). Chọn một hướng để nộp.

Ngoài ra có [Hướng C — Thuê xe đạp Seoul](huong_C_thue_xe_dap/) là **chủ đề dự phòng**, khác hẳn đề tài nghỉ việc: dữ liệu thật ([UCI 560](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand), CC BY 4.0), 8.760 × 14, bài toán hồi quy. Toàn bộ nằm trong một notebook; muốn nộp phải xin thầy duyệt lại đề tài.

[Hướng D — Ý định nghỉ việc, GSS](huong_D_y_dinh_nghi_viec_gss/) là **phương án dự phòng cùng chủ đề** với hướng A: khảo sát thật của Mỹ ([GSS Quality of Worklife](https://gss.norc.org/quality-of-worklife.html), NORC), 8.025 người (6 đợt khảo sát 2002–2022) × 48 đặc trưng, phân lớp. Nhãn là *ý định* đổi việc trong 12 tháng tới; muốn nộp phải xin thầy duyệt lại dữ liệu và tên đề tài.

| | [Hướng A — Dữ liệu thật](huong_A_du_lieu_that/) | [Hướng B — Giữ dữ liệu mô phỏng](huong_B_du_lieu_mo_phong/) |
|---|---|---|
| Dữ liệu | Saudi Employee Attrition Dataset (khảo sát thật, Mendeley, CC BY 4.0), 1.191 × 35 | Employee Attrition Classification Dataset (Kaggle, mô phỏng), 74.498 × 24 |
| Kế hoạch | [PLAN_A](huong_A_du_lieu_that/PLAN_A_doi_du_lieu_that.md) | [PLAN](huong_B_du_lieu_mo_phong/PLAN.md) + [PLAN_B](huong_B_du_lieu_mo_phong/PLAN_B_giu_du_lieu_mo_phong.md) |
| Giai đoạn 1 | Đã làm lại, đã tách tập test | Đã sửa câu chữ, thêm bằng chứng dữ liệu mô phỏng |
| Kết luận cho HR | Được giữ (chỉ là mối liên hệ, kèm giới hạn) | Bỏ hẳn |
| Cần thầy duyệt | Đăng ký lại đề tài và dữ liệu | Xác nhận hướng đi |
| Lưu ý lớn | Nhãn là câu hỏi hồi tưởng "đã từng nghỉ việc ở tổ chức trước chưa" | Phần 4, 6 chỉ nói về quy luật của bộ sinh dữ liệu |

## Chạy

Mỗi lệnh chạy **từ bên trong thư mục của hướng đó**:

```powershell
cd huong_A_du_lieu_that
python -m src.s0_convert_raw
python -m src.s1_data_audit
```

```powershell
cd huong_B_du_lieu_mo_phong
python -m src.s1_data_audit
python -m src.s2a_synthetic_signals
```

Hướng C: mở `huong_C_thue_xe_dap/MSSV_DoAn.ipynb` rồi *Restart & Run All* (khoảng nửa phút).

Hướng D: mở `huong_D_y_dinh_nghi_viec_gss/MSSV_DoAn.ipynb` rồi *Restart & Run All* (khoảng hai phút; tự tải dữ liệu 45 MB nếu thiếu).

Thư viện: `numpy`, `pandas`, `scipy`, `matplotlib`, `seaborn`, `scikit-learn`; hướng A cần thêm `openpyxl` để chạy `s0_convert_raw` (đọc Excel gốc).
