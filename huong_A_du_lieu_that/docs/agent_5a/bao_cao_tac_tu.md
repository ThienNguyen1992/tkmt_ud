<!-- Báo cáo cuối của tác tử AI (subagent của Claude Code), chép nguyên văn, chỉ bỏ phần khung tin nhắn của hệ thống. Tác tử không thấy kết quả nào của người làm bài. -->

## Báo cáo: mô hình dự đoán `Attrition` (dữ liệu nhân viên khu vực tư nhân Ả Rập Xê Út)

### Phát hiện quan trọng nhất: hai cột kinh nghiệm gần như là "đáp án"
Hai cột `Years_Experience` (tổng kinh nghiệm) và `Years_experience_lastorganization` (kinh nghiệm ở tổ chức gần nhất) làm kết quả đẹp giả tạo. Code đã kiểm tra bằng cách lấy khoảng kinh nghiệm tổng trừ khoảng kinh nghiệm tại tổ chức gần nhất:
- `gap` = 0: 940 người, tỷ lệ Yes là 0.281.
- `gap` > 0 (195 + 30 + 21 + 4 = **250 người**): tỷ lệ Yes là **1.000**, tức 100%.

Nếu tổng kinh nghiệm lớn hơn kinh nghiệm ở tổ chức gần nhất thì người đó đã làm ở nơi khác trước, nên theo định nghĩa họ "đã từng nghỉ việc". Đây là suy luận gần như đồng nghĩa với nhãn, không phải yếu tố dự báo thật. Ngoài ra, những người hai khoảng bằng nhau và từ 11 năm trở lên (n=115) chỉ có tỷ lệ Yes 0.061.

Vì vậy tôi đặt **mô hình chính là mô hình bỏ hai cột này**. Mô hình dùng đủ cột chỉ báo cáo để tham khảo. Con số "tốt" của nó chủ yếu đến từ quy tắc trên.

### Những gì đã làm
1. Làm sạch dữ liệu:
   - Cắt khoảng trắng thừa ở mọi cột chữ (đây là nguyên nhân khiến cùng một mức bị tách thành nhiều giá trị).
   - Đổi tên cột có dấu cách hoặc ký tự lạ.
   - Gộp khác biệt hoa/thường ở `Sector`, `Department`, `JobTitle`.
   - Gộp các nhóm hiếm (dưới 20 người) của 3 cột này thành "other".
   - Loại 1 dòng trùng (1191 xuống 1190 dòng). Không có giá trị thiếu.
   - Bỏ `ID`: tỷ lệ Yes theo năm nhóm ID là [0.483, 0.487, 0.483, 0.29, 0.416], tức là hiệu ứng thứ tự dòng chứ không phải đặc điểm của nhân viên.
2. Mã hóa các cột có thứ bậc (tuổi, lương, đào tạo, học vấn) theo thứ tự. Các cột còn lại dùng one-hot.
3. Chia train/test 80/20 có phân tầng: 952 / 238. Tập test chỉ dùng một lần ở cuối.
4. Trên tập train, chạy 5-fold CV để so sánh baseline, Logistic Regression (L2), Random Forest và Gradient Boosting. Chỉnh siêu tham số bằng CV và chọn ngưỡng quyết định (0.42) từ dự đoán out-of-fold của train.
5. Đo độ quan trọng bằng permutation importance trên tập test (30 lần lặp). Đối chiếu bằng mô hình thứ hai (Logistic Regression) và hệ số của nó.

Tỷ lệ Attrition=Yes là 0.4319 (n=1190).

### Mô hình cuối (không có 2 cột kinh nghiệm, 31 biến)
Gradient Boosting (HistGradientBoosting, `learning_rate` 0.03, `max_depth` 3, `max_iter` 200). Mô hình này được chọn vì có CV AUC cao nhất trên tập train.

| Chỉ số | Giá trị |
|---|---|
| CV AUC trên train (5-fold) | 0.834 (HistGB); 0.819 (LogReg); 0.836 (RF, chưa chỉnh) |
| **Test AUC** | **0.792** (khoảng tin cậy bootstrap 95%: [0.733, 0.846]) |
| Test Accuracy | 0.697 (baseline đoán lớp đa số: 0.567) |
| Balanced Accuracy | 0.702 |
| F1 | 0.679 |
| Precision / Recall | 0.628 / 0.738 |
| Brier | 0.183 |
| Ma trận nhầm lẫn (test) | TN 90, FP 45, FN 27, TP 76 |

Logistic Regression cho test AUC 0.768, thấp hơn một chút.

Mô hình khá hơn đoán mò rõ rệt nhưng chưa mạnh. Cỡ mẫu test nhỏ nên con số có sai số khoảng ±0.05 AUC. Chênh lệch giữa các loại mô hình nằm trong khoảng nhiễu.

### Tham khảo: mô hình dùng đủ 33 cột (có 2 cột "gần như đáp án")
Test AUC 0.884, Accuracy 0.811, Balanced Accuracy 0.806, F1 0.778. Trong mô hình này hai cột kinh nghiệm chiếm áp đảo độ quan trọng: `Years_Experience` giảm AUC 0.1603 khi xáo trộn, `Years_experience_lastorganization` giảm 0.1340. **Không nên dùng con số này để nói mô hình dự đoán tốt**, vì phần lớn là do quy tắc suy diễn ở trên.

### Các yếu tố quan trọng nhất (mô hình chính, giảm AUC khi xáo trộn trên tập test)
1. **`Job_Opportunities`** (có cơ hội việc làm khác hay không): 0.1135, áp đảo. Mô hình Logistic Regression cho 0.0788. Tỷ lệ Yes là 0.609 ở nhóm "Yes" và 0.262 ở nhóm "No".
2. `JobTitle` 0.0202, `Training_programs_last3y` (số khóa đào tạo) 0.0178, `Sector` 0.0147, `Department` 0.0122, `Get_Deserved_Promotion` 0.0100, `MedicalInsurance` 0.0072. Các yếu tố này đều nhỏ.

Xu hướng theo hệ số Logistic Regression và tỷ lệ thô:
- Làm tăng khả năng từng nghỉ việc: có cơ hội việc làm khác (hệ số +1.334), ngành truyền thông-IT (+0.435) và năng lượng (+0.420), có bảo hiểm y tế (+0.471, có thể là biến phản ánh ngành hoặc vị trí), công việc khó gắn kết (+0.281).
- Làm giảm khả năng: công việc ổn định (-0.521), được thăng chức xứng đáng (-0.440), cam kết cảm xúc cao (-0.344), nhiều khóa đào tạo (-0.282), nghề giáo viên và ngành giáo dục. Tỷ lệ Yes theo số khóa đào tạo: 7 khóa trở lên là 0.132, 1-3 khóa là 0.520.
- Lương, tăng ca, thưởng và khoảng cách đi làm gần như không đóng góp sau khi có các biến khác.

### Kết luận và lưu ý
- Với các biến hành vi và công việc (không tính hai cột kinh nghiệm), có thể dự đoán Attrition ở mức trung bình: AUC khoảng 0.79, đúng khoảng 70% trường hợp trên tập test.
- Yếu tố liên quan mạnh nhất là nhận thức về cơ hội việc làm khác. Đây chỉ là **mối liên hệ, không phải quan hệ nhân quả**. Người đã từng đổi việc có thể thấy mình dễ tìm việc hơn, nên chiều nhân quả có thể ngược lại.
- `Attrition` là hành vi trong quá khứ, còn các câu trả lời khảo sát (hài lòng, ổn định, thăng chức...) được ghi ở hiện tại. Vì thế chúng có thể là hệ quả chứ không phải nguyên nhân của việc từng nghỉ việc.
- Nếu coi khoảng kinh nghiệm là biến hợp lệ, cần hỏi lại ý nghĩa thật của cột `Years_experience_lastorganization`. Với dữ liệu hiện tại, hai cột này không nên dùng làm "yếu tố dự báo".

### File đã lưu
- Script phân tích cuối cùng: `final_analysis.py`
- Kết quả chạy đầy đủ (mọi con số trên lấy từ đây): `run_out.txt`
- Script khám phá ban đầu, phụ: `explore.py` và `explore2.py`. Ngoài ra còn tệp tạm `_head.py` trong cùng thư mục (không đưa vào repo).
