# Phase 0 Research: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife

**Feature**: `001-part1-problem-and-data`
**Date**: 2026-12-25
**Spec**: [spec.md](./spec.md)

## 1. Cơ chế Nạp & Xác thực Dữ liệu Độc lập từ Nguồn Chính thức NORC

- **Decision**: Thiết kế quy trình nạp dữ liệu trong Phần 1 hoàn toàn độc lập với mọi tệp `.csv` phụ trợ, sử dụng bộ hằng số chuẩn:
  - `DATA_PATH = "data/GSS_stata.zip"`
  - `DATA_URL = "https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip"`
  - `DATA_SHA256 = "d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe"`
  - `DTA_MEMBER = "GSS_stata/gss7224_r3a.dta"`
  Nếu `not os.path.exists(DATA_PATH)`, tự động tạo thư mục `data/` và tải tệp qua `urllib.request.Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})` theo luồng khối (chunked streaming). Nếu tệp đã có sẵn cục bộ, bỏ qua bước tải và chạy tức thì. Trước khi đọc, bắt buộc kiểm chứng toàn vẹn `assert hashlib.sha256(...).hexdigest() == DATA_SHA256`. Khi đọc dữ liệu, mở `zipfile.ZipFile(DATA_PATH)`, nạp `DTA_MEMBER` vào bộ đệm `io.BytesIO` và gọi `pd.read_stata(..., columns=LOAD_COLS, convert_categoricals=False)` để chỉ trích xuất đúng các cột cần thiết ngay trong bộ nhớ.
- **Rationale**:
  1. Tuân thủ nghiêm điều khoản sử dụng dữ liệu của NORC Đại học Chicago (không cấp giấy phép mở kiểu `CC BY` để tái phân phối tệp gốc, nhưng cho phép tải trực tiếp phục vụ học thuật).
  2. Máy chủ `gss.norc.org` yêu cầu header `User-Agent` hợp lệ (như `Mozilla/5.0`) để tránh bị chặn HTTP 403 đối với client mặc định của `urllib`.
  3. Tệp `gss7224_r3a.dta` (Stata format 118) có kích thước giải nén lớn (~75.699 dòng × 6.943 cột); bọc qua `io.BytesIO` cung cấp khả năng `seek()` ngẫu nhiên trong RAM mà không phải ghi tệp `.dta` ~450 MB ra đĩa, đồng thời tham số `columns=LOAD_COLS` (54 cột gồm 48 đặc trưng + 6 cột lọc/kiểm chứng) rút ngắn thời gian đọc xuống còn vài giây.
  4. Tham số `convert_categoricals=False` giữ nguyên mã số định lượng thực chất của Stata (đặc biệt biến `educ` giữ giá trị số năm đi học `0–20` thay vì biến thành 21 nhãn chuỗi rời rạc `"12th grade"`, `"4 years of college"`, ...) và tự động ánh xạ mọi mã khuyết mở rộng của Stata (`.a`, `.d`, `.i`, `.n`, `.s`, ...) thành `np.nan`.
- **Alternatives considered**:
  - *Đọc từ các tệp CSV trích xuất sẵn (`data/*_preview.csv`)*: Bị loại bỏ vì không chứng minh được quy trình tái lập gốc từ kho dữ liệu NORC và phụ thuộc tệp trung gian.
  - *Giải nén `gss7224_r3a.dta` ra ổ cứng hoặc đọc toàn bộ 6.943 cột*: Bị loại bỏ vì gây lãng phí ~450 MB ổ đĩa, tiêu tốn nhiều GB RAM và làm tăng thời gian chạy *Restart & Run All*.
  - *Đọc với `convert_categoricals=True`*: Bị loại bỏ vì biến đổi các biến số có gắn nhãn điểm mút (`age` tại `89+`, `hrs1` tại `89+`, `educ` tại `0..20`) thành kiểu `category`/chuỗi văn bản, gây sai lệch bản chất định lượng.

## 2. Quy tắc Hợp nhất Khu vực Làm việc Năm 2022 (`wrkgovt1`, `wrkgovt2` → `wrkgovt`)

- **Decision**: Trên dữ liệu đọc với `convert_categoricals=False`:
  - Giai đoạn 2002–2018: biến `wrkgovt` có mã `1 = government` (nhà nước), `2 = private` (tư nhân).
  - Đợt khảo sát năm 2022: biến `wrkgovt` bị để trống (`NaN`) và tách thành hai câu hỏi nhị phân riêng là `wrkgovt1` (*Govt employee*: `1 = yes, 2 = no`) và `wrkgovt2` (*Private employee*: `1 = yes, 2 = no`).
  - Áp dụng quy tắc hợp nhất cho các dòng có `wrkgovt` bị khuyết (`NaN`): nếu `wrkgovt1 == 1` thì gán `wrkgovt = 1.0`; ngược lại nếu `wrkgovt2 == 1` thì gán `wrkgovt = 2.0`; các trường hợp còn lại (cả hai đều `2` *"no"* hoặc khuyết) giữ nguyên `NaN`. Sau bước hợp nhất, loại bỏ hoàn toàn `wrkgovt1` và `wrkgovt2`.
- **Rationale**: Bảo toàn thang đo nhị phân `{1: Nhà nước, 2: Tư nhân}` thống nhất xuyên suốt 6 đợt khảo sát (2002–2022), khôi phục chính xác thông tin khu vực làm việc cho 1.454/1.697 người lao động đợt năm 2022 (`333` nhà nước, `1.121` tư nhân, `243` khuyết) mà không gán nhãn sai cho 226 trường hợp trả lời *"Không"* ở cả hai câu hỏi.
- **Alternatives considered**:
  - *Dùng phép thế trực tiếp `wrkgovt.fillna(wrkgovt1)`*: Bị loại bỏ vì sai ngữ nghĩa mã số (mã `2` của `wrkgovt1` nghĩa là *"Không làm nhà nước"*, bao gồm cả những người cũng trả lời *"Không"* ở `wrkgovt2`).
  - *Giữ song song cả `wrkgovt`, `wrkgovt1`, `wrkgovt2` trong tập đặc trưng*: Bị loại bỏ vì vi phạm Nguyên tắc I của Hiến pháp (trùng lặp thông tin và rò rỉ dấu hiệu nhận biết riêng đợt khảo sát 2022).

## 3. Kiểm chứng Phễu Lọc Quần thể Nghiên cứu (`75.699 → 17.749 → 9.226 → 8.025`)

- **Decision**: Thiết kế bảng phễu lọc 4 bước tuần tự, in ra số dòng còn lại, số dòng bị loại và tỷ lệ phần trăm tại mỗi bước kèm đoạn Markdown nhận xét định lượng ngay bên dưới:
  1. **Toàn bộ khảo sát tích lũy GSS 1972–2024 Release 3a**: `75.699` dòng.
  2. **Bước lọc 1 — Giữ 6 đợt khảo sát có mô-đun QWL (`year ∈ {2002, 2006, 2010, 2014, 2018, 2022}`)**: còn `17.749` dòng.
  3. **Bước lọc 2 — Giữ người có câu trả lời hợp lệ cho `trynewjb` (`trynewjb ∈ {1, 2, 3}`)**: còn `9.226` dòng.
  4. **Bước lọc 3 — Giữ người lao động đi làm thuê (`wrkslf == 2`, loại người tự kinh doanh `wrkslf == 1`)**: thu được chính xác **`8.025` dòng**.
  Từ `trynewjb` trên 8.025 dòng, ánh xạ nhãn nhị phân `y`: lớp `1` (*Có ý định tìm việc mới*: mã `1` *"very likely"* `1.448` + mã `2` *"somewhat likely"* `1.859` = **`3.307` dòng / `41,21%`**) và lớp `0` (*Không có ý định*: mã `3` *"not at all likely"* = **`4.718` dòng / `58,79%`**).
- **Rationale**: Chứng minh tường minh quy trình chọn mẫu nghiên cứu không có thao tác lọc ngầm gây thiên lệch và khớp tuyệt đối từng con số với đặc tả đề tài.
- **Alternatives considered**:
  - *Chỉ in kích thước cuối cùng `(8025, 48)`*: Bị loại bỏ vì thiếu tính minh bạch thống kê và không giải thích được vì sao từ 75.699 phiếu khảo sát rút xuống còn 8.025 mẫu nghiên cứu.

## 4. Cấu trúc Bảng Từ điển 48 Đặc trưng (16 Đặc điểm Công việc + 32 Cảm nhận QWL) & Kiểm soát Chống Rò rỉ

- **Decision**: Chia đúng 48 đặc trưng dự đoán (`FEATURE_COLS`) thành 2 nhóm có ý nghĩa quản trị nhân sự rõ rệt và xuất bảng đặc tả đầy đủ 4 cột (*Tên biến*, *Ý nghĩa tiếng Việt*, *Đơn vị / Thang đo mã hóa*, *Loại biến* — kèm thống kê tỷ lệ thiếu sơ bộ ở mức mô tả mà tuyệt đối chưa can thiệp điền khuyết):
  - **Nhóm 1 — Đặc điểm công việc, thu nhập & vốn nhân lực (16 biến)**: `age`, `educ`, `realrinc`, `hrs1`, `yearsjob`, `moredays`, `localnum`, `wrkhome`, `chngtme`, `mustwork`, `secondwk`, `laidoff`, `wrkstat`, `wrkgovt`, `wrktype`, `wrksched`.
  - **Nhóm 2 — Mức độ hài lòng & cảm nhận chất lượng cuộc sống công việc QWL (32 biến)**: `satjob1`, `proudemp`, `trustman`, `respect`, `safehlth`, `learnnew`, `workfast`, `workdiff`, `overwork`, `knowwhat`, `jobsecok`, `fringeok`, `promteok`, `promtefr`, `opdevel`, `wkfreedm`, `supcares`, `suphelp`, `cowrkint`, `cowrkhlp`, `hlpequip`, `haveinfo`, `wrktime`, `manvsemp`, `wkpraise`, `fairearn`, `wkdecide`, `toofewwk`, `famwkoff`, `wkvsfam`, `stress`, `jobfind1`.
  Đồng thời lập bảng phân tích rõ các biến bị loại khỏi tập đặc trưng `X`: `trynewjb` (biến tạo nhãn `y`) & `trynwjbr` (biến hậu nghiệm hỏi lý do muốn tìm việc mới), `id` (mã định danh phiếu), `year` (chỉ dùng lọc đợt khảo sát), `wrkslf` (hằng số `== 2` sau lọc), `wtssps`/`wtssnrps` (trọng số thiết kế mẫu khảo sát), `wrkgovt1`/`wrkgovt2` (cột phụ năm 2022 đã gộp vào `wrkgovt`), và các biến nhân khẩu nhạy cảm (`sex`, `race`, `marital`, `born`, `region`) không thuộc 48 đặc trưng công việc.
- **Rationale**: Đáp ứng trọn vẹn barem điểm Phần 1 (1,0 điểm) và khóa chặt cổng chống rò rỉ dữ liệu ở mức cột theo Nguyên tắc I & IV của Hiến pháp.
- **Alternatives considered**:
  - *Trình bày 48 biến không phân nhóm hoặc viết tay bảng Markdown tĩnh không kiểm tra khớp với cột DataFrame*: Bị loại bỏ; việc sinh/đối chiếu trực tiếp từ danh mục đặc tả chuẩn gắn với `df_qwl[FEATURE_COLS]` đảm bảo khớp 100% không sót hay sai tên cột nào.

## 5. Môi trường `.venv` & Quy trình Khởi tạo / Thực thi Sẵn Notebook `23810017_DoAn.ipynb`

- **Decision**:
  - Kiểm tra thực tế cho thấy môi trường `.venv` (`Python 3.14.7`) tại thư mục dự án hiện mới cài `specify-cli` và chưa cài các gói khoa học dữ liệu. Trong bước chuẩn bị môi trường đầu tiên của giai đoạn thực thi, cài đặt các thư viện chuẩn của môn học vào `.venv` (`numpy`, `pandas`, `matplotlib`, cùng `nbformat`, `nbclient`, `ipykernel`, `jupyter` để thực thi kiểm chứng notebook tự động; có thể cài sẵn `scipy`, `seaborn`, `scikit-learn` phục vụ các phần tiếp theo).
  - Khởi tạo `23810017_DoAn.ipynb` bằng cách sao chép toàn bộ cấu trúc cell gốc từ `doan_Ki1_2026-2027.ipynb`, cập nhật cell thông tin sinh viên (`MSSV: 23810017`, `Họ và tên: Nguyễn Phúc Thiện`, tên đề tài), mở rộng chi tiết các cell Markdown & Code của **Phần 1**, cập nhật hàng Phần 1 trong bảng **Nhật ký AI** cuối notebook (đồng thời khởi tạo `23810017_NhatKyAI.md`), giữ nguyên vẹn các đề mục Phần 2 → Phần 6, rồi thực thi thật toàn bộ notebook bằng kernel `.venv` để lưu sẵn output chuẩn xác 100%.
- **Rationale**: Bảo đảm giảng viên mở `23810017_DoAn.ipynb` thấy ngay toàn bộ bảng biểu, kết quả kiểm tra SHA-256, phễu lọc và nhận xét đã chạy sạch đẹp, đồng thời bấm *Restart & Run All* chạy lại mượt mà dưới 15 giây (vượt xa ngưỡng `< 60 giây` cho Phần 1 và `< 3 phút` toàn bài).
- **Alternatives considered**:
  - *Sửa trực tiếp lên tệp khung `doan_Ki1_2026-2027.ipynb`*: Bị loại bỏ vì làm mất tệp đề bài chuẩn dùng để đối chiếu cấu trúc.
