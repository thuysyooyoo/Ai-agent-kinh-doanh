---
name: eureka-customer-awards
description: "Quy trình và quy định tự động lập Bảng Xếp Hạng Customer Award, Tổng Hợp Khách Hàng Q4 và nâng hạng gói VIP+1 trên CMS cho Eureka Logistics. Áp dụng cho các lần tổng hợp định kỳ hàng tuần và chốt thưởng VIP theo chặng."
---

# KỸ NĂNG: TỔNG HỢP BẢNG XẾP HẠNG & DANH SÁCH KHÁCH HÀNG EUREKA (Q4/2026)

Kỹ năng này lưu giữ toàn bộ quy định nghiệp vụ, điều kiện lọc dữ liệu, quy tắc loại trừ và thuật toán phân bổ giải thưởng của Eureka Logistics do Chị Thúy phê duyệt và chuẩn hóa liên tục qua các phiên làm việc.

---

## 1. PHẠM VI DỮ LIỆU & FILE ĐẦU VÀO

Hàng tuần khi người dùng cung cấp các file dữ liệu mới xuất từ hệ thống:
1. **File Đơn - Kiện - Khách:** `DSkhach_don_kienhang<TIMESTAMP>.xlsx`
   - Sheet `ĐƠN HÀNG`: Gồm `#`, `Đơn hàng`, `Ngày tạo`, `Ngày đặt hàng xong`, `Ngày hoàn thành`, `Trạng thái đơn`, `Sale báo giá`, `Sale hiện tại`.
   - Sheet `KIỆN HÀNG`: Gồm `#`, `Kiện hàng`, `Đơn hàng`, `Ngày nhập kho TQ`, `Trạng thái kiện`, `Số kiện`, `Cân nặng(KG)`, `Tổng cân(KG)`, `Tổng khối(M3)`.
   - Sheet `KHÁCH HÀNG ĐANG SDDV` & `KHÁCH HÀNG MỚI SDDV`: Gồm `Mã khách`, `VIP`, `Đối tượng`, `Ngày tạo`, `Sale hiện tại`, `Đơn vị`, `Trạng thái`.
2. **File Doanh thu VIP:** `DThu- chi phí.xlsx` hoặc `DSdoanhthuTINHVIP<TIMESTAMP>.xlsx`
   - Sheet `Doanh thu ĐƠN (VIP)`: Cột `Mã đơn`, `Doanh thu (tính VIP)` (được dùng làm `Phí Dịch Vụ (VNĐ)`).
3. **File Hợp đồng khách hàng (Tra cứu Tên khách):** `DSTHEODOIHOPDONGKHACHHANG<TIMESTAMP>.xlsx`
   - Sheet `Sheet1`: Cột `Mã KH hệ thống` và `Tên khách hàng`.
   - **Quy tắc che tên (> 50%):** Giữ lại tiền tố loại hình (`Công ty TNHH...`, `Hộ KD...`, `Công ty CP...`), che TOÀN BỘ các từ trong tên riêng/thương hiệu cốt lõi bằng ký tự đầu + `***` (VD: `MINHGIA` $\rightarrow$ `M***`, `TUẤN CƯỜNG` $\rightarrow$ `T*** C***`, `VŨ ĐỨC THỊNH` $\rightarrow$ `V*** Đ*** T***`, nếu là số như `86`, `2003`, `1994` thì giữ nguyên số). **TUYỆT ĐỐI KHÔNG ĐỂ LỘ TÊN CUỐI CÙNG HOẶC TÊN THƯƠNG HIỆU** ra ngoài khi công bố bảng xếp hạng.

> [!IMPORTANT]
> **Lưu ý về Kiện hàng:** Nếu file xuất ngày ngắn thiếu kiện hàng của các đơn mở sớm (do kiện nhập kho sớm), hãy kiểm tra hoặc kết hợp với các file xuất kiện hàng khác, chống trùng lặp theo mã `Kiện hàng`.

---

## 2. QUY ĐỊNH LẬP BẢNG XẾP HẠNG (CUSTOMER AWARDS LEADERBOARD)

### 2.1. Điều kiện lọc đơn hợp lệ cho Bảng Xếp Hạng:
* **Chỉ lấy đơn hàng thỏa mãn ĐỒNG THỜI 2 điều kiện:**
  1. `Đơn mở mới` (`Ngày đặt hàng xong`): Từ `01/10/2026`.
  2. `Trạng thái đơn`: `Hoàn thành` (Ngày hoàn thành đến hết ngày chốt của kỳ báo cáo, ví dụ đến `07/11/2026`).
* Gom nhóm theo **Mã Khách Hàng** (phần trước dấu `-` của mã đơn, ví dụ `H382-238` $\rightarrow$ Mã KH: `H382`).

### 2.2. Danh sách loại trừ ngoại lệ (Bắt buộc tuân thủ):
1. **`F771-2698`**: Loại bỏ do nhân viên cập nhật sai ngày đặt hàng xong (đơn thực tế tạo từ 18/08/2026).
2. **`A481-1321`**: Loại bỏ do sale cập nhật sai ngày (Chỉ đạo ngày 02/11/2026).
3. **38 đơn của khách `I987`**: 
   `I987-170, 169, 154, 167, 166, 168, 171, 185, 186, 187, 184, 178, 181, 183, 180, 155, 172, 177, 182, 173, 190, 209, 210, 203, 208, 189, 204, 202, 206, 205, 194, 200, 201, 192, 195, 196, 207, 198` (Chỉ đạo loại bỏ ngày 09/11/2026). Khi loại 38 đơn này, số đơn hoàn thành của I987 giảm còn 2 đơn.
4. **Toàn bộ đơn của khách `J984` và `J852` (gõ nhầm `J582`)**: Loại bỏ toàn bộ mọi đơn hàng và tư cách tham gia chương trình Customer Awards theo chỉ đạo ngày 09/11/2026.

### 2.3. Xử lý ô trống:
* **Tên Khách Hàng:** Để trống `""` nếu chưa có tên trong hợp đồng (không tự ý bịa tên mẫu).
* **Tải Trọng (Kg) / Thể Tích (M³):** Để trống ô nếu đơn hàng chưa có kiện hoặc chưa có số cân/khối.
* **Phí Dịch Vụ (VNĐ):** Để trống ô nếu khách chưa phát sinh phí dịch vụ hoặc bằng 0đ.

### 2.4. Phân bổ giải thưởng & Quy chuẩn cột "Quà Tạm Tính":
> [!CRITICAL]
> **Quy chuẩn cột `Quà Tạm Tính`:** 
> - **CHỈ ĐIỀN ĐÚNG 7 GIẢI THƯỞNG THỰC TẾ** dưới đây.
> - **TUYỆT ĐỐI KHÔNG TỰ ĐIỀN** các danh hiệu thi đua / nhãn phong trào (`Bám đuổi Top 3`, `Bám đuổi Top 10`, `Cột mốc VIP+1`, `Khởi động 2026`...).
> - **Tất cả các dòng của các khách hàng còn lại BẮT BUỘC ĐỂ TRỐNG `""`** để bảng sạch sẽ, minh bạch.

**Quy tắc phân bổ: "MỖI NGƯỜI CHỈ ĐƯỢC 1 GIẢI LỚN NHẤT"**
* **Top 1 (Phí DV cao nhất):** 🏆 **`Laptop Surface 35Tr`** (35.000.000 đ)
* **Top 2 (Phí DV cao nhì):** 🥈 **`iPad Air M3 20Tr`** (20.000.000 đ)
* **Top 3 (Phí DV cao ba):** 🥉 **`Máy Lọc Dyson 10Tr`** (10.000.000 đ)
* **Các giải Kỷ Lục & Tân Binh (3.000.000 đ tiền mặt):**
  *(Vì Top 1, Top 2, Top 3 đã nhận giải lớn hơn, họ nhường lại giải kỷ lục 3Tr cho khách có thành tích cao nhất tiếp theo)*:
  1. **`Kỷ Lục Thể Tích (M³)`:** Khách có tổng thể tích m³ cao nhất ngoài Top 3.
  2. **`Kỷ Lục Tải Trọng (Kg)`:** Khách có tổng khối lượng kg cao nhất ngoài Top 3.
  3. **`Khách Hàng Mới Tiêu Biểu`:** Khách hàng mới (thuộc sheet `KHÁCH HÀNG MỚI SDDV` / mã K / tạo tài khoản Q4) có doanh số cao nhất ngoài Top 3.
  4. **`Kỷ Lục Số Đơn`:** Khách hàng có số lượng đơn hoàn thành nhiều nhất ngoài Top 3 (Ví dụ: `H472` với 10 đơn sau khi đã trừ 38 đơn của `I987`).
  5. *(Giải `Tái Hợp Tác Ấn Tượng`: Bỏ qua nếu không có tiêu chí xác định).*

### 2.5. Định dạng file xuất: TỐI GIẢN - CHỈ XUẤT CSV CHO LEADERBOARD
* **Yêu cầu cốt lõi:** *"để csv là đc rồi"*, *"xóa bớt đi, không tự sinh nhiều file thừa"*.
* **Bảng Xếp Hạng:** **CHỈ XUẤT DUY NHẤT 1 FILE CSV** `Bang_Xep_Hang_Eureka_<DATE>.csv` (Chuẩn UTF-8 with BOM, CRLF, đúng 9 cột: `Hạng`, `Tên Khách Hàng`, `Mã Khách Hàng`, `Hạng VIP`, `Tổng Đơn`, `Tải Trọng (Kg)`, `Thể Tích (M³)`, `Phí Dịch Vụ (VNĐ)`, `Quà Tạm Tính`).
* **Trường hợp Windows Lock file:** Nếu người dùng đang mở file CSV cũ trong Excel, hệ điều hành sẽ chặn ghi đè $\rightarrow$ Lưu sang `Bang_Xep_Hang_Eureka_<DATE>_CapNhat.csv` và nhắc người dùng.

---

## 3. QUY ĐỊNH SHEET "TỔNG HỢP KH ĐẶT HÀNG"

Khi được yêu cầu cập nhật danh sách khách hàng đặt hàng vào file gốc `DSkhach_don_kienhang<TIMESTAMP>.xlsx`:
1. **Điều kiện lọc:**
   * Lấy tất cả các đơn có `Ngày đặt hàng xong` từ `01/10/2026` đến `31/12/2026`.
   * **KHÔNG CẦN HOÀN THÀNH** (bao gồm cả Đặt hàng xong, Shop phát hàng, Về kho TQ, Về kho VN, Khách nhận hàng, Hoàn thành).
   * Đã loại bỏ hoàn toàn các đơn ngoại lệ (`F771-2698`, `A481-1321`, 38 đơn `I987`, toàn bộ đơn `J984`, `J852`).
2. **Cấu trúc 16 cột:**
   `#`, `Mã khách`, `Tên khách hàng`, `Hạng VIP`, `Loại khách`, `Đối tượng`, `Sale hiện tại`, `Đơn vị`, `Tổng đơn đặt`, `Đơn hoàn thành`, `Đơn đang xử lý`, `Tổng số kiện`, `Tổng cân(KG)`, `Tổng khối(M3)`, `Ngày đặt đầu`, `Ngày đặt gần nhất`, `Trạng thái`.
3. **Thao tác file:**
   * **Ghi đè trực tiếp sheet `TỔNG HỢP KH ĐẶT HÀNG` vào chính file gốc `DSkhach_don_kienhang<TIMESTAMP>.xlsx`**, không tạo thêm file Excel mới.
4. **Sắp xếp:**
   * `Tổng đơn đặt` giảm dần $\rightarrow$ `Tổng cân(KG)` giảm dần $\rightarrow$ `Tổng khối(M3)` giảm dần.
5. **Dòng TỔNG CỘNG:**
   * Đặt ở cuối bảng với công thức `=SUM(...)` cho các cột tổng đơn, đơn hoàn thành, đơn đang xử lý, số kiện, tổng cân, tổng khối.

---

## 4. QUY ĐỊNH TRUY VẤN ĐƠN ĐẶT HÀNG THEO GIAI ĐOẠN / MINIGAME

Khi người dùng yêu cầu lọc/tổng kết các khách hàng phát sinh đơn hàng trong một khoảng thời gian (ví dụ: *"KH có 02 đơn hàng đã đặt hàng xong từ 1/11 đến 20/11/2026"*):
1. **Trường căn cứ:** Lọc theo cột **`Ngày đặt hàng xong`** trong sheet `ĐƠN HÀNG` (chỉ tính các đơn có ngày đặt nằm trong khung thời gian yêu cầu, không phân biệt đơn đã hoàn thành hay đang vận chuyển).
2. **Loại trừ đơn rác/ngoại lệ:** Áp dụng đầy đủ danh sách loại trừ ngoại lệ ở Mục 2.2.
3. **Trình bày rõ 2 nhóm dữ liệu:**
   - **Nhóm 1:** Khách hàng có **ĐÚNG số lượng đơn yêu cầu** (ví dụ đúng 02 đơn).
   - **Nhóm 2:** Khách hàng có **TỪ số lượng đơn yêu cầu trở lên** (ví dụ $\ge 2$ đơn).
4. **Nội dung hiển thị:** STT, Mã KH, Tên KH (che bảo mật), Hạng VIP, Sale hiện tại, Danh sách mã từng đơn hàng cụ thể. Xuất file CSV tinh gọn tại `Downloads` nếu danh sách dài.

---

## 5. QUY ĐỊNH NÂNG HẠNG GÓI VIP+1 TRÊN CMS (`Quản lý gói VIP`)

Áp dụng khi nâng hạng VIP+1 (`01 tháng`) trên CMS (`/VipMonitor/CustomerVip`) cho danh sách khách hàng đạt mốc thưởng (ví dụ: đạt từ 02 đơn hàng trong giai đoạn quy định).

### 5.1. Quy tắc xác định "VIP thực tế" (Không dựa vào gói KM / Dùng thử):
* **TUYỆT ĐỐI KHÔNG** lấy cột `VIP hiện tại` (`levelValue`), `VIP sau tính toán` (`levelCacul`), hay cột `Hạng VIP` trong file báo cáo đơn hàng để nâng hạng — vì khách có thể đang hưởng gói khuyến mãi, mua thêm hoặc dùng thử từ chương trình khác.
* Phải tra cứu mục **`DOANH THU TÍNH VIP`** trong chi tiết khách hàng trên CMS (`POST /customer/GetRevenuaVip` với `year` hiện hành):
  $$\text{VIP thực tế} = \max(\text{VIP Năm trước } [\text{levelOld}],\; \text{VIP Năm chọn } [\text{levelNow}])$$
  theo thứ bậc: `BASIC (0) < PRO (1) < PREMIUM (2) < ELITE (3)`.

### 5.2. Bảng quy đổi nâng hạng VIP+1:
* `BASIC (0)` $\rightarrow$ **`PRO`** (`levelId = 1`)
* `PRO (1)` $\rightarrow$ **`PREMIUM`** (`levelId = 2`)
* `PREMIUM (2)` $\rightarrow$ **`ELITE`** (`levelId = 3`)
* `ELITE (3)` $\rightarrow$ **`ELITE+`**: **KHÔNG tạo tự động trên CMS** (CMS chỉ hỗ trợ 4 mức `0..3`); lọc thành danh sách riêng để Chị Thúy **nhập tay riêng**.

### 5.3. Kiểm tra trùng gói & Quy tắc bù thời hạn:
Trước khi tạo gói mới cho kỳ hiệu lực mục tiêu (ví dụ hết tháng dương lịch `01/12 – 31/12/2026`), kiểm tra các gói đang có trên `QL gói VIP` (`/VipMonitor/SearchCustomerVip`, `status` `0/1/2`) có `LevelId >= LevelId mục tiêu`:
1. **Không có gói `>= mục tiêu` kéo dài sang kỳ mới** *(hoặc có gói nhưng hạng thấp hơn mục tiêu)* $\rightarrow$ **Tạo mới 1 tháng** bắt đầu từ ngày đầu kỳ (`01/12/2026`).
2. **Đã có gói `>= mục tiêu` phủ hết tối thiểu bằng hạn cuối của gói 1 tháng tạo từ đầu kỳ trên CMS** *(ví dụ ở tháng 31 ngày mà gói đầu kỳ kết thúc ở `30/12/2026`, thì gói cũ hết `>= 30/12/2026` được tính là đã đủ hạn, như trường hợp `I682`)* $\rightarrow$ **Bỏ qua**, không tạo bù lố sang tháng sau.
3. **Đã có gói `>= mục tiêu` còn hạn sang kỳ mới nhưng hết trước mốc trên** *(VD gói cũ hết ngày `16/12/2026`, bị hụt từ `17/12` đến cuối kỳ)* $\rightarrow$ **Vẫn phải tạo bù cho phần ngày còn thiếu** bằng cách đặt ngày bắt đầu gói mới vào **ngày kế tiếp ngay sau ngày hết hạn của gói cũ** (VD hạn cũ `16/12/2026` $\rightarrow$ bắt đầu gói bù từ `17/12/2026`, `Số tháng = 1`).

### 5.4. Ràng buộc kỹ thuật bắt buộc của CMS (`/VipMonitor/AddMonitorVip`):
* **Định dạng ngày (`date`):** `dd/MM/yyyy` (VD: `01/12/2026`).
* **Trạng thái (`status`):** CMS **chỉ cho phép chọn 2 trạng thái** là `1` (`Chờ sử dụng`) và `2` (`Đang sử dụng`); trạng thái `0` (`Đăng ký`) sẽ bị server từ chối.
* **Điều kiện theo ngày bắt đầu:**
  * `status = 2` (`Đang sử dụng`): CMS bắt buộc `Ngày bắt đầu >= ngày bắt đầu gói đang chạy VÀ <= ngày hiện tại`. Nếu tạo trước ngày hiệu lực (VD tạo hôm nay cho ngày mai hoặc các ngày bù tương lai) sẽ bị chặn.
  * `status = 1` (`Chờ sử dụng`): Dùng khi tạo cho **ngày bắt đầu ở tương lai** (`> ngày hiện tại`), vừa hợp lệ với CMS vừa **giữ nguyên gói `Đang sử dụng` hiện tại không bị cắt ngang**.
* **Lưu ý hụt 1 ngày ở tháng 31 ngày (cơ chế `+29 ngày` của CMS):** Mỗi `1 tháng` (`month = 1..12`) CMS cứng quy đổi thành **30 ngày** (`StartDate + 29 ngày`), nên với tháng có **31 ngày** (VD tháng 12), tạo từ `01/12/2026` sẽ chỉ ra `EndDate = 30/12/2026` (**bị thiếu mất ngày cuối `31/12/2026`** so với yêu cầu chuẩn đủ tới `31/12`). Cần báo rõ lưu ý này ở bước Dry-Run trước khi chạy để Chị Thúy quyết định giữ `01/12` (chấp nhận hụt 1 ngày cuối do hệ thống) hay dịch sang `02/12` (để `EndDate` chạm đúng `31/12`).

### 5.5. Quy trình 2 bước bắt buộc (Dry-Run trước, chạy thật sau):
1. **Dry-Run (Chỉ đọc):** Map `Mã KH` $\rightarrow$ `CustomerId` (`/Customer/GetCustomerSearch`), quét `/customer/GetRevenuaVip` + `/VipMonitor/SearchCustomerVip`, phân loại rõ: (a) Tạo mới đầu kỳ, (b) Bỏ qua đã phủ đủ hết hạn cuối kỳ, (c) Tạo bù phần thiếu từ ngày ngay sau hạn cũ, (d) Danh sách `ELITE -> ELITE+` nhập tay; gửi Chị Thúy duyệt trước.
2. **Thực thi & Đối chiếu:** Chỉ gọi `/VipMonitor/AddMonitorVip` sau khi Chị Thúy duyệt; kiểm tra chống trùng trước khi tạo và xuất file kết quả kèm `ID bản ghi CMS` đối khớp `/VipMonitor/GetListVipStatus`.
