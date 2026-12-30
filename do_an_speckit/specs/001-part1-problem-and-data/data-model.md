# Data Model: Phần 1 — Bài toán và Dữ liệu Khảo sát GSS Quality of Worklife

**Feature**: `001-part1-problem-and-data`
**Date**: 2026-12-25
**Source Archive**: NORC General Social Survey (GSS) 1972–2024 Release 3a (`data/GSS_stata.zip` → `GSS_stata/gss7224_r3a.dta`)

## 1. Cấu hình Nguồn Dữ liệu & Xác thực Toàn vẹn (`GSSArchiveConfig`)

| Hằng số / Thuộc tính | Giá trị chuẩn | Ràng buộc & Quy tắc xác thực |
|---|---|---|
| `DATA_PATH` | `"data/GSS_stata.zip"` | Đường dẫn tương đối từ thư mục gốc dự án; tự động tạo thư mục `data/` và tải xuống nếu chưa tồn tại. |
| `DATA_URL` | `"https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip"` | Tải bằng `urllib.request.Request` kèm header `{"User-Agent": "Mozilla/5.0"}` khi thiếu tệp cục bộ. |
| `DATA_SHA256` | `"d4fd4e5057d53d6023e55d5114685430321c3ab00ef2bc11099c2358efc65dfe"` | Bắt buộc khớp 100% qua `assert hashlib.sha256` trước khi mở tệp nén. |
| `DTA_MEMBER` | `"GSS_stata/gss7224_r3a.dta"` | Đọc trực tiếp trong RAM qua `zipfile.ZipFile` + `io.BytesIO` với `pd.read_stata(..., columns=LOAD_COLS, convert_categoricals=False)`. |
| `QWL_YEARS` | `[2002, 2006, 2010, 2014, 2018, 2022]` | 6 đợt khảo sát GSS có triển khai chuyên đề Quality of Worklife (NIOSH). |

## 2. Phễu Lọc Quần thể Nghiên cứu & Quy tắc Hợp nhất (`CohortFunnel`)

### 2.1. Quy tắc hợp nhất biến `wrkgovt` cho đợt năm 2022

Trước khi loại bỏ cột phụ, với mọi bản ghi có `wrkgovt` bị khuyết (`NaN`):
1. Nếu `wrkgovt1 == 1` (*Yes — làm việc cho chính phủ/nhà nước*) → gán `wrkgovt = 1.0` (`government`).
2. Ngược lại, nếu `wrkgovt2 == 1` (*Yes — làm việc cho doanh nghiệp/tổ chức tư nhân*) → gán `wrkgovt = 2.0` (`private`).
3. Các trường hợp còn lại (cả hai đều `2` = *No* hoặc khuyết) → giữ nguyên `NaN` (để xử lý trong `Pipeline` sau khi tách `train/test` ở Phần 3).

### 2.2. Các bước phễu lọc số dòng chuẩn xác

| Bước | Điều kiện áp dụng | Số dòng còn lại | Số dòng loại bỏ | Ý nghĩa thống kê |
|:---:|---|---:|---:|---|
| 0 | Tệp tích lũy gốc `GSS_stata/gss7224_r3a.dta` (1972–2024) | `75.699` | `0` | Toàn bộ người trả lời khảo sát GSS qua các đợt 1972–2024. |
| 1 | `year ∈ {2002, 2006, 2010, 2014, 2018, 2022}` | `17.749` | `57.950` | Chỉ giữ 6 đợt khảo sát có triển khai mô-đun Quality of Worklife. |
| 2 | `trynewjb ∈ {1, 2, 3}` | `9.226` | `8.523` | Chỉ giữ người đang làm việc được hỏi mô-đun QWL và có trả lời hợp lệ về ý định tìm việc mới. |
| 3 | `wrkslf == 2` (*someone else*) | **`8.025`** | `1.201` | Chỉ giữ người lao động đi làm thuê cho tổ chức/người khác (loại người tự làm chủ `wrkslf == 1`). |

*(Phân bố `8.025` dòng theo 6 đợt khảo sát: `2002`: 1.536 | `2006`: 1.475 | `2010`: 1.000 | `2014`: 1.068 | `2018`: 1.249 | `2022`: 1.697).*

## 3. Biến Mục tiêu Nhị phân (`TargetVariable`)

- **Biến nguồn**: `trynewjb` (*"Taking everything into consideration, how likely is it you will make a genuine effort to find a new job with another employer within the next year?"*)
- **Quy tắc ánh xạ nhị phân (`y`)**:
  - `y = 1` (**Có ý định nghỉ việc/đổi việc**): `trynewjb ∈ {1, 2}` — gồm mã `1` (*"very likely"*: `1.448` dòng) + mã `2` (*"somewhat likely"*: `1.859` dòng) → Tổng **`3.307` dòng (`41,21%`)**.
  - `y = 0` (**Không có ý định nghỉ việc/đổi việc**): `trynewjb == 3` (*"not at all likely"*) → Tổng **`4.718` dòng (`58,79%`)**.
- **Ràng buộc diễn giải bắt buộc**: Phản ánh **ý định tự khai** tìm việc ở công ty khác trong 12 tháng tới, không phải hành vi nghỉ việc thực tế đã diễn ra.

## 4. Từ điển Đầy đủ 48 Đặc trưng Dự đoán (`FEATURE_COLS`)

Toàn bộ 48 cột trong `FEATURE_COLS` giữ nguyên giá trị số đọc từ Stata (`convert_categoricals=False`), bảo toàn trạng thái `NaN` nguyên bản ở Phần 1 (tuyệt đối chưa điền khuyết trước khi tách `train/test` ở Phần 3).

### 4.1. Nhóm 1 — Đặc điểm công việc, thu nhập & vốn nhân lực (16 cột)

| STT | Tên cột | Ý nghĩa tiếng Việt | Đơn vị / Thang đo (Mã Stata) | Loại biến |
|:---:|---|---|---|---|
| 1 | `age` | Độ tuổi của người lao động | Năm tuổi (`18–89`, trong đó `89` = từ 89 tuổi trở lên) | Định lượng |
| 2 | `educ` | Số năm đi học chính quy cao nhất đã hoàn thành | Năm học (`0` = không đi học → `12` = tốt nghiệp THPT → `16` = đại học 4 năm → `20` = ≥8 năm đại học/sau ĐH) | Định lượng |
| 3 | `realrinc` | Thu nhập cá nhân thực tế từ công việc (đã quy đổi cố định giá) | Đô-la Mỹ cố định (constant USD) | Định lượng |
| 4 | `hrs1` | Số giờ làm việc thực tế trong tuần trước khảo sát | Giờ/tuần (`1–89`, trong đó `89` = ≥89 giờ/tuần) | Định lượng |
| 5 | `yearsjob` | Thâm niên làm việc tại công việc/tổ chức hiện tại | Năm (có giá trị thập phân như `0.25`, `0.75` cho dưới 1 năm) | Định lượng |
| 6 | `moredays` | Số ngày trong tháng phải làm thêm ngoài giờ quy định | Ngày/tháng (`0–31`) | Định lượng |
| 7 | `localnum` | Quy mô nhân sự tại địa điểm làm việc hiện tại | 7 bậc quy mô: `1` (1–9), `2` (10–49), `3` (50–99), `4` (100–499), `5` (500–999), `6` (1.000–1.999), `7` (2.000+) | Thứ bậc |
| 8 | `wrkhome` | Tần suất làm việc tại nhà | 6 mức: `1` (Không bao giờ) → `6` (Chủ yếu làm tại nhà) | Thứ bậc |
| 9 | `chngtme` | Mức độ linh hoạt được phép thay đổi giờ bắt đầu/kết thúc làm việc | 4 mức: `1` (Thường xuyên), `2` (Thỉnh thoảng), `3` (Hiếm khi), `4` (Không bao giờ) | Thứ bậc |
| 10 | `mustwork` | Yêu cầu làm thêm giờ có mang tính bắt buộc từ cấp trên không | Nhị phân: `1` (Có bắt buộc), `2` (Không) | Nhị phân (Định danh) |
| 11 | `secondwk` | Hiện có làm thêm công việc thứ hai ngoài công việc chính không | Nhị phân: `1` (Có), `2` (Không) | Nhị phân (Định danh) |
| 12 | `laidoff` | Có từng bị cho thôi việc/giãn việc ở công việc chính trong năm qua không | Nhị phân: `1` (Có), `2` (Không) | Nhị phân (Định danh) |
| 13 | `wrkstat` | Trạng thái làm việc tuần qua | 3 nhóm lao động: `1` (Toàn thời gian), `2` (Bán thời gian), `3` (Có việc nhưng tạm nghỉ ốm/phép/đình công) | Định danh |
| 14 | `wrkgovt` | Khu vực làm việc (đã hợp nhất `wrkgovt1`/`wrkgovt2` cho năm 2022) | Nhị phân: `1` (Nhà nước / Chính phủ), `2` (Tư nhân) | Nhị phân (Định danh) |
| 15 | `wrktype` | Hình thức thỏa thuận/hợp đồng làm việc ở công việc chính | 5 nhóm: `1` (Nhà thầu độc lập/tư vấn/freelance), `2` (Làm theo ca gọi `on-call`), `3` (Qua công ty cung ứng lao động tạm thời), `4` (Làm cho nhà thầu dịch vụ), `5` (Nhân viên chính thức, dài hạn) | Định danh |
| 16 | `wrksched` | Ca/lịch làm việc thông thường | 6 nhóm: `1` (Ca ngày), `2` (Ca chiều), `3` (Ca đêm), `4` (Ca gãy), `5` (Ca không cố định/`on-call`), `6` (Ca xoay vòng) | Định danh |

### 4.2. Nhóm 2 — Mức độ hài lòng & cảm nhận chất lượng cuộc sống công việc QWL (32 cột)

| STT | Tên cột | Ý nghĩa tiếng Việt | Đơn vị / Thang đo (Mã Stata) | Loại biến |
|:---:|---|---|---|---|
| 17 | `satjob1` | Mức độ hài lòng chung với công việc hiện tại | Likert 4 mức: `1` (Rất hài lòng) → `4` (Hoàn toàn không hài lòng) | Thứ bậc |
| 18 | `proudemp` | Tự hào khi được làm việc cho tổ chức/công ty hiện tại | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 19 | `trustman` | Tin tưởng vào ban lãnh đạo/quản lý tại nơi làm việc | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 20 | `respect` | Được đối xử tôn trọng tại nơi làm việc | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 21 | `safehlth` | Điều kiện an toàn và sức khỏe lao động tại nơi làm việc tốt | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 22 | `learnnew` | Công việc đòi hỏi phải học hỏi những điều mới | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 23 | `workfast` | Công việc đòi hỏi phải làm việc với tốc độ nhanh | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 24 | `workdiff` | Công việc cho phép thực hiện nhiều nhiệm vụ đa dạng khác nhau | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 25 | `overwork` | Có quá nhiều việc phải làm khiến không thể hoàn thành tốt hết | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 26 | `knowwhat` | Nắm rõ những gì được kỳ vọng ở bản thân trong công việc | Likert 4 mức: `1` (Rất đồng ý) → `4` (Rất không đồng ý) | Thứ bậc |
| 27 | `jobsecok` | Sự đảm bảo ổn định việc làm (*job security*) là tốt | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 28 | `fringeok` | Chế độ phúc lợi phụ thêm (*fringe benefits*) là tốt | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 29 | `promteok` | Cơ hội thăng tiến của bản thân là tốt | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 30 | `promtefr` | Việc xét thăng tiến tại nơi làm việc được thực hiện công bằng | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 31 | `opdevel` | Có cơ hội để phát triển năng lực chuyên môn của bản thân | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 32 | `wkfreedm` | Được trao nhiều quyền tự chủ quyết định cách thức thực hiện công việc | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 33 | `supcares` | Cấp trên trực tiếp quan tâm đến phúc lợi của nhân viên dưới quyền | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 34 | `suphelp` | Cấp trên trực tiếp hỗ trợ hiệu quả để hoàn thành công việc | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 35 | `cowrkint` | Đồng nghiệp dành sự quan tâm cá nhân chân thành cho người lao động | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 36 | `cowrkhlp` | Có thể tin cậy vào sự hỗ trợ của đồng nghiệp khi cần giúp đỡ | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 37 | `hlpequip` | Được cung cấp đủ sự hỗ trợ và trang thiết bị để hoàn thành việc | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 38 | `haveinfo` | Có đầy đủ thông tin cần thiết để hoàn thành công việc | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 39 | `wrktime` | Có đủ thời gian để hoàn thành khối lượng công việc được giao | Likert 4 mức: `1` (Rất đúng) → `4` (Hoàn toàn không đúng) | Thứ bậc |
| 40 | `manvsemp` | Đánh giá mối quan hệ giữa ban quản lý và người lao động | Likert 5 mức: `1` (Rất tốt) → `3` (Bình thường) → `5` (Rất tệ) | Thứ bậc |
| 41 | `wkpraise` | Khi làm tốt công việc, có khả năng được cấp trên khen ngợi/ghi nhận không | 3 mức: `1` (Có), `2` (Có thể), `3` (Không) | Thứ bậc |
| 42 | `fairearn` | Cảm nhận mức thu nhập hiện nhận được công bằng đến đâu so với đóng góp | Likert 5 mức: `1` (Thấp hơn nhiều so với mức xứng đáng) → `3` (Đúng mức xứng đáng) → `5` (Cao hơn nhiều so với mức xứng đáng) | Thứ bậc |
| 43 | `wkdecide` | Tần suất được tham gia vào việc ra các quyết định ảnh hưởng đến công việc | 4 mức tần suất: `1` (Thường xuyên), `2` (Thỉnh thoảng), `3` (Hiếm khi), `4` (Không bao giờ) | Thứ bậc |
| 44 | `toofewwk` | Tần suất nơi làm việc bị thiếu nhân sự để hoàn thành công việc | 4 mức tần suất: `1` (Thường xuyên), `2` (Thỉnh thoảng), `3` (Hiếm khi), `4` (Không bao giờ) | Thứ bậc |
| 45 | `famwkoff` | Mức độ khó khăn khi xin nghỉ vài giờ trong ngày để giải quyết việc cá nhân/gia đình | 4 mức độ: `1` (Hoàn toàn không khó) → `4` (Rất khó) | Thứ bậc |
| 46 | `wkvsfam` | Tần suất yêu cầu công việc gây cản trở/xung đột với đời sống gia đình | 4 mức tần suất: `1` (Thường xuyên), `2` (Thỉnh thoảng), `3` (Hiếm khi), `4` (Không bao giờ) | Thứ bậc |
| 47 | `stress` | Tần suất cảm thấy công việc căng thẳng (*stressful*) | 5 mức tần suất: `1` (Luôn luôn), `2` (Thường xuyên), `3` (Thỉnh thoảng), `4` (Hiếm khi), `5` (Không bao giờ) | Thứ bậc |
| 48 | `jobfind1` | Cảm nhận mức độ dễ dàng tìm được một công việc khác có thu nhập/phúc lợi tương đương | 3 mức: `1` (Rất dễ tìm việc tương tự), `2` (Khá dễ), `3` (Hoàn toàn không dễ) | Thứ bậc |

## 5. Chính sách Loại bỏ Cột Chống Rò rỉ Dữ liệu & Thiên kiến (`ExcludedColumnsPolicy`)

| Nhóm cột bị loại khỏi `X` | Tên cột cụ thể trong GSS | Lý do bắt buộc loại bỏ |
|---|---|---|
| Biến mục tiêu gốc & biến hậu nghiệm | `trynewjb`, `trynwjbr` (và mọi biến hỏi lý do nghỉ/tìm việc) | `trynewjb` dùng trực tiếp để tạo nhãn `y`; `trynwjbr` chỉ được hỏi sau khi người lao động đã trả lời có ý định tìm việc mới → đưa vào `X` gây **rò rỉ nhãn trực tiếp (target leakage)**. |
| Mã định danh & thời điểm đợt khảo sát | `id`, `year` | `id` là số thứ tự phiếu khảo sát trong từng đợt (lặp lại `1, 2, 3...` ở mỗi đợt), không mang thông tin quy luật dự báo; `year` chỉ dùng để lọc 6 đợt QWL (2002–2022), loại khỏi `X` để mô hình dự báo dựa trên điều kiện làm việc thực chất thay vì học vẹt năm khảo sát. |
| Biến lọc quần thể hằng số | `wrkslf` | Đã dùng cố định `wrkslf == 2` (*đi làm thuê*) trong bước lọc mẫu; phương sai trên tập 8.025 mẫu bằng `0`. |
| Trọng số thiết kế mẫu khảo sát | `wtssps`, `wtssnrps` (và các trọng số chọn mẫu khác) | Là siêu dữ liệu thống kê của NORC để suy rộng dân số Mỹ (tính toán sau thu thập khảo sát), không phải thuộc tính của nhân viên tại thời điểm HR đánh giá điều kiện làm việc. |
| Cột phụ trùng lặp sau hợp nhất | `wrkgovt1`, `wrkgovt2` | Đã được hợp nhất trọn vẹn vào `wrkgovt`; giữ lại gây đa cộng tuyến/trùng lặp thông tin và làm lộ dấu hiệu riêng của đợt khảo sát năm 2022 (`NaN` ở 2002–2018). |
| Biến nhân khẩu cá nhân nhạy cảm ngoài 48 biến công việc | `sex`, `race`, `marital`, `born`, `region`, ... | Không thuộc 48 đặc trưng công việc & cảm nhận QWL; chủ động loại trừ giúp mô hình tập trung vào các yếu tố môi trường làm việc mà HR có thể cải thiện bằng chính sách, đồng thời phòng ngừa thiên kiến phân biệt đối xử theo giới tính, chủng tộc hay xuất thân. |
