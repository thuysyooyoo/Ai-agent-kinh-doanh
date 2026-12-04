# QUY CHẾ KIỂM SOÁT CÔNG NỢ VÀ QUẢN LÝ RỦI RO TÍN DỤNG THƯƠNG MẠI
## TIÊU CHUẨN VẬN HÀNH DÒNG TIỀN, HẠN MỨC TÍN DỤNG VÀ CƠ CHẾ 6 LỚP BẢO VỆ TỰ ĐỘNG

> **Mã văn bản:** SOP-FIN-CREDIT-2026 / EUREKA-LOGISTICS  
> **Cơ quan ban hành:** Ban Giám đốc Tài chính (CFO) phối hợp Ban Giám đốc Kinh doanh (GDKD)  
> **Phạm vi áp dụng:** Toàn bộ hệ thống Sales, CSKH, Kế toán công nợ, Ops kho vận và Pháp chế  
> **Hiệu lực thi hành:** Năm tài chính 2026 | Phiên bản: 3.0 Chuẩn hóa  
> **Tài liệu căn cứ:**  
> - Hợp đồng ủy thác & Phương án Hóa đơn 1 Sổ (`02_Co_Che_Tinh_Gia_Khai_Bao_Va_Xuat_Hoa_Don_1_So.md`)  
> - Chính sách Phân hạng Khách hàng VIP 2026 (`06_Phan_Hang_Khach_Hang_Ho_So_Thau_Cam_Va_Quy_Trinh_Ban_Giao_VIP.md`)  
> - Cơ sở dữ liệu Thông số SLA & Chế tài (`CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`)  
> - Thông báo số 0109/2026/TB-ERK ngày 01/09/2026 về Biên bản đồng kiểm tổn thất (`BBDK-TT`)

---

## LƯU ĐỒ TỔNG QUAN KIỂM SOÁT CÔNG NỢ & RỦI RO TÍN DỤNG

```
┌─────────────────────────────────────────────────────────────────────────────┐
│       HỆ THỐNG ĐIỀU HÀNH TÍN DỤNG VÀ PHÒNG NGỪA RỦI RO NỢ EUREKA 2026       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   [ KHÁCH HÀNG MỚI / ĐANG GIAO DỊCH ]                                       │
│                 │                                                           │
│                 ▼                                                           │
│   ┌────────────────────────────────────────┐                                │
│   │ 1. CHẤM ĐIỂM CREDIT SCORE (0 - 100đ)   │                                │
│   │ • Lịch sử TT (30đ)  • Tuổi đời (20đ)   │                                │
│   │ • Doanh số (20đ)    • Pháp lý (15đ)    │                                │
│   │ • Tần suất giao dịch (15đ)             │                                │
│   └───────────────────┬────────────────────┘                                │
│                       │                                                     │
│                       ▼                                                     │
│   ┌────────────────────────────────────────┐                                │
│   │ 2. XẾP HẠNG TÍN DỤNG (AAA ➔ D)         │ ◄── [ TÁCH BIỆT HẠNG VIP ]     │
│   │ • AAA: Max 5 tỷ / 30 ngày (A/B ≤ 150%) │     (VIP chỉ giảm cước,        │
│   │ • AA:  Max 2 tỷ / 26 ngày (A/B ≤ 120%) │      không quyết định nợ)      │
│   │ • A:   Max 1 tỷ / 21 ngày (A/B ≤ 110%) │                                │
│   │ • B:   Max 500tr / 16 ngày (A/B ≤ 100%)│                                │
│   │ • C:   Max 200tr / 11 ngày (A/B ≤ 100%)│                                │
│   │ • D:   COD / Cọc 100% (Không cấp nợ)   │                                │
│   └───────────────────┬────────────────────┘                                │
│                       │                                                     │
│                       ▼                                                     │
│   ┌────────────────────────────────────────┐                                │
│   │ 3. HẠN MỨC THỰC TẾ (ACTUAL LIMIT)      │                                │
│   │ = MIN(DS TB × Hệ số × Mùa vụ × Tiềm năng, Hard Cap)                     │
│   └───────────────────┬────────────────────┘                                │
│                       │                                                     │
│                       ▼                                                     │
│   ┌────────────────────────────────────────────────────────────────────┐    │
│   │ 4. VẬN HÀNH 6 LỚP BẢO VỆ TỰ ĐỘNG TRÊN CRM (THE 6-LAYER SHIELD)     │    │
│   │ • Lớp 1 (Soft Lock): Nợ ≥ 80% ➔ Cảnh báo sớm trên CRM, không chặn  │    │
│   │ • Lớp 2 (Hard Lock): Nợ ≥ 100% / Quá hạn ≥ 5d ➔ Khóa nợ, cọc 100%  │    │
│   │ • Lớp 3 (Credit Reset): Quá hạn ≥ 10d không cam kết ➔ Hạn mức về 0 │    │
│   │ • Lớp 4 (Cầm giữ hàng): Quá hạn ≥ 15d ➔ Cầm giữ hàng B tại kho VN  │    │
│   │ • Lớp 5 (Thanh lý phát mại): Quá hạn ≥ 60d ➔ Thanh lý thu hồi nợ   │    │
│   │ • Lớp 6 (Blacklist): Khóa vĩnh viễn, đưa vào sổ đen, khởi kiện Tòa │    │
│   └────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## CHƯƠNG 1: NGUYÊN TẮC QUẢN TRỊ TÍN DỤNG & CƠ CHẾ DÒNG TIỀN 1 SỔ

### 1.1 Mục đích và Tôn chỉ Quản trị Dòng tiền
1. **Bảo toàn nguồn vốn lưu động:** Đảm bảo dòng tiền kinh doanh thông suốt, ngăn chặn rủi ro thâm hụt tài chính do bị khách hàng chiếm dụng vốn hoặc phát sinh nợ khó đòi.
2. **Nguyên tắc Định lượng Tuyệt đối:** Toàn bộ việc cấp hạn mức nợ, số ngày nợ và thẩm quyền phê duyệt phải dựa trên số liệu toán học định lượng (Credit Score), không cấp nợ dựa trên cảm tính, quan hệ cá nhân hay lời hứa suông.
3. **Phòng ngừa Chủ động từ Tuyến đầu:** Nhân viên Kinh doanh (NVKD) là người bảo lãnh tín dụng ban đầu, phối hợp chặt chẽ với Kế toán công nợ theo dõi sát sao từng chu kỳ thanh toán.

---

### 1.2 Phân tách Phạm vi Công nợ trong Mô hình Hóa đơn 1 Sổ Cty-Cty

Trong mô hình nhập khẩu chính ngạch 1 Sổ của Eureka, dòng tiền của mỗi lô hàng được bóc tách làm **03 cấu phần tài chính**, mỗi cấu phần có quy chế kiểm soát công nợ riêng biệt tùy theo hình thức mua hàng và mức thuế:

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│          CƠ CẤU 3 CẤU PHẦN DÒNG TIỀN TRONG HÓA ĐƠN 1 SỔ (Phiên bản 3.1)           │
├───────────────────┬──────────────────────────────┬──────────────────────────────────┤
│ CẤU PHẦN          │ HÌNH THỨC / ĐIỀU KIỆN          │ QUY CHẾ CÔNG NỢ TÍN DỤNG        │
╞═══════════════════╪══════════════════════════════╪══════════════════════════════════╡
│ 1A. Tiền mua hàng │ KH TỰ MUA trên 1688/Taobao/ │ THANH TOÁN 100% TRỰC TIẾP.       │
│     TQ – KH tự    │ xưởng, Eureka chỉ vận chuyển │ Eureka không can thiệp dòng tiền │
│     mua & TT      │ thuần túy (không ủy thác).   │ mua hàng.                        │
├───────────────────┼──────────────────────────────┼──────────────────────────────────┤
│ 1B. Tiền mua hàng │ KH ỦY THÁC Eureka mua hàng   │ ĐƯỢC CẤP TÍN DỤNG MUA HÀNG      │
│     TQ – Ủy thác  │ TQ và nhập khẩu chính ngạch  │ THEO HẠNG VIP (đồng bộ File 06): │
│     qua Eureka    │ 1 Sổ theo Hợp đồng ủy thác. │ • Basic 🌱:  0% (TT 100%)        │
│                   │                              │ • Pro ⭐:    Ứng trước 10%        │
│                   │                              │ • Premium 💎: Ứng trước 20%       │
│                   │                              │ • Elite 👑:  Ứng trước 40%        │
├───────────────────┼──────────────────────────────┼──────────────────────────────────┤
│ 2A. Thuế NK & VAT │ Tổng thuế NK + VAT Hải quan  │ GỘP VÀO CÔNG NỢ CƯỚC.            │
│     Hải quan      │ của lô hàng ≤ 100.000.000đ.  │ Eureka tạm ứng nộp Hải quan, cộng│
│     (≤ 100tr/lô)  │                              │ vào hóa đơn quyết toán Đợt 3     │
│                   │                              │ theo hạn mức công nợ hiện hành.   │
├───────────────────┼──────────────────────────────┼──────────────────────────────────┤
│ 2B. Thuế NK & VAT │ Tổng thuế NK + VAT Hải quan  │ THANH TOÁN TRƯỚC KHI THÔNG QUAN.  │
│     Hải quan      │ của lô hàng > 100.000.000đ.  │ KH chuyển khoản đủ tiền thuế     │
│     (> 100tr/lô)  │                              │ trước khi Eureka nộp Hải quan    │
│                   │                              │ giải phóng hàng khỏi cửa khẩu.  │
├───────────────────┼──────────────────────────────┼──────────────────────────────────┤
│ 3. Tiền cước vận  │ Phí gom cont LCL, cước FCL,  │ ĐƯỢC ÁP DỤNG HẠN MỨC CÔNG NỢ    │
│    chuyển & Phí   │ phí ủy thác dịch vụ, phí bốc │ THƯƠNG MẠI. Cấp theo Hạng tín    │
│    dịch vụ        │ xếp và chi phí logistics.    │ dụng (AAA–D) và Hợp đồng bảo    │
│                   │                              │ lãnh nợ.                         │
└───────────────────┴──────────────────────────────┴──────────────────────────────────┘
```

> [!IMPORTANT]
> **ĐIỀU KHOẢN CỐT LÕI VỀ CÔNG NỢ 1 SỔ (Phiên bản cập nhật 3.1):**  
> - **Cước vận chuyển & Phí dịch vụ ủy thác (Cấu phần 3):** Được áp dụng hạn mức tín dụng thương mại theo Hạng Tín dụng (AAA – D).  
> - **Tiền mua hàng TQ – Ủy thác (Cấu phần 1B):** Được cấp tín dụng mua hàng quốc tế **theo Hạng VIP** như quy định tại Ma trận Quyền lợi VIP (`06_Phan_Hang_Khach_Hang_Ho_So_Thau_Cam_Va_Quy_Trinh_Ban_Giao_VIP.md`). Phần tín dụng mua hàng này do Eureka ứng trước cho xưởng TQ và được cộng dồn vào tổng dư nợ để kiểm soát qua Tỷ lệ A/B.  
> - **Tiền mua hàng TQ – KH tự mua (Cấu phần 1A):** KH tự thanh toán 100% trực tiếp cho xưởng/sàn TMĐT; Eureka không can thiệp.  
> - **Thuế Hải quan (Cấu phần 2):** Áp dụng ngưỡng **100.000.000 VNĐ / lô hàng**. Dưới ngưỡng: Eureka tạm ứng và gộp vào công nợ cước Đợt 3. Trên ngưỡng: KH thanh toán trước khi thông quan.  
> - Mọi trường hợp ngoại lệ vượt quy chế bắt buộc phải có Tờ trình do Kế toán trưởng và GDKD đồng ký, trình **Tổng Giám Đốc (CEO) phê duyệt bằng văn bản**.

---

## CHƯƠNG 2: HỆ THỐNG ĐÁNH GIÁ ĐIỂM TÍN DỤNG ĐỊNH LƯỢNG (CREDIT SCORE)

Hệ thống AI ERP tự động tổng hợp dữ liệu lịch sử giao dịch của khách hàng để tính toán điểm tín dụng tổng hợp theo thang điểm chuẩn **100 điểm**:

$$\text{CREDIT SCORE} = A + B + C + D + E$$

```
CREDIT SCORE TỔNG HỢP (0 – 100 ĐIỂM)
├── A: Tuổi đời quan hệ hợp tác (0 – 20 điểm)
├── B: Lịch sử thanh toán đúng hạn (0 – 30 điểm)  ◄── [TRỌNG SỐ QUAN TRỌNG NHẤT]
├── C: Quy mô và độ ổn định sản lượng (0 – 20 điểm)
├── D: Hồ sơ năng lực pháp lý & BCTC (0 – 15 điểm)
└── E: Tần suất giao dịch đều đặn (0 – 15 điểm)
```

---

### 2.1 Chi tiết 5 Thành tố Chấm điểm Định lượng:

> [!NOTE]
> **CHU KỲ DỮ LIỆU TÍNH TOÁN:**  
> Mỗi tiêu chí Credit Score được tính trên **khoảng thời gian dữ liệu riêng**, đảm bảo phản ánh đúng hành vi hiện tại của khách hàng mà không bị pha loãng bởi dữ liệu quá cũ:
> - **Tiêu chí A (Tuổi đời):** Tích lũy từ đầu quan hệ hợp tác.
> - **Tiêu chí B (Lịch sử TT):** Cửa sổ trượt **06 tháng gần nhất**.
> - **Tiêu chí C (Biến động DS):** Cửa sổ trượt **06 tháng gần nhất**.
> - **Tiêu chí D (Pháp lý & BCTC):** Cập nhật **hàng năm** theo kỳ nộp BCTC.
> - **Tiêu chí E (Tần suất GD):** Trung bình **03 tháng gần nhất**.

#### Tiêu chí A: Tuổi đời Quan hệ Hợp tác (Tối đa 20 điểm)
Thước đo độ gắn kết và thời gian kiểm chứng uy tín giữa khách hàng và Eureka.  
📊 *Chu kỳ dữ liệu: Tích lũy từ ngày phát sinh đơn hàng đầu tiên.*

| Thời gian phát sinh đơn hàng liên tục | Điểm chuẩn | Tiêu chuẩn đánh giá |
|---|:---:|---|
| **Dưới 03 tháng** | **0 điểm** | Khách hàng mới, chưa có dữ liệu kiểm chứng |
| **Từ 03 đến dưới 06 tháng** | **5 điểm** | Bắt đầu hình thành thói quen giao dịch |
| **Từ 06 đến dưới 12 tháng** | **10 điểm** | Khách hàng ổn định bước đầu |
| **Từ 12 đến dưới 24 tháng** | **15 điểm** | Đối tác quen thuộc, thấu hiểu quy trình |
| **Từ 24 tháng trở lên (≥ 2 năm)** | **20 điểm** | Đối tác thâm niên, độ gắn kết cao |

---

#### Tiêu chí B: Lịch sử Thanh toán Đúng hạn (Tối đa 30 điểm - Trọng số Cốt lõi)
Thước đo tính kỷ luật tài chính và mức độ tôn trọng cam kết thanh toán của khách hàng.  
📊 *Chu kỳ dữ liệu: Cửa sổ trượt 06 tháng gần nhất — đảm bảo phản ánh hành vi thanh toán hiện tại, KH từng tốt nhưng gần đây xấu đi sẽ bị phản ánh ngay.*

$$\text{Tỷ lệ Đúng hạn} = \frac{\text{Số đơn hàng thanh toán đúng hạn SLA}}{\text{Tổng số đơn hàng đã hoàn tất công nợ}} \times 100\%$$

| Tỷ lệ Thanh toán Đúng hạn | Điểm Cơ bản | Đánh giá Mức độ Rủi ro |
|---|:---:|---|
| **Dưới 70.0%** | **0 điểm** | Rủi ro rất cao, chây ỳ thanh toán thường xuyên |
| **Từ 70.0% đến 79.9%** | **5 điểm** | Rủi ro trung bình cao, cần đôn đốc liên tục |
| **Từ 80.0% đến 89.9%** | **15 điểm** | Tương đối tốt, thỉnh thoảng trễ hạn ngắn ngày |
| **Từ 90.0% đến 94.9%** | **22 điểm** | Tốt, tuân thủ nghiêm túc lịch thanh toán |
| **Từ 95.0% đến 99.9%** | **27 điểm** | Rất tốt, hầu như không có nợ quá hạn |
| **Tuyệt đối 100%** | **30 điểm** | Hoàn hảo, đối tác gương mẫu |

> [!CAUTION]
> **CƠ CHẾ TRỪ ĐIỂM PHẠT (PENALTY POINTS) TRONG TIÊU CHÍ B:**  
> - Mỗi lần phát sinh nợ quá hạn **từ 05 đến 15 ngày**: Trừ **-5 điểm** vào tổng điểm B.  
> - Mỗi lần phát sinh nợ quá hạn **từ 16 đến 30 ngày**: Trừ **-10 điểm** vào tổng điểm B.  
> - Phát sinh nợ quá hạn **trên 30 ngày**: Trừ **-20 điểm** và lập tức đưa vào diện xem xét hạ hạng tín dụng.

---

#### Tiêu chí C: Quy mô và Độ Ổn định Sản lượng (Tối đa 20 điểm)
Đánh giá độ ổn định dòng tiền hàng tháng và biên độ trồi sụt thất thường.  
📊 *Chu kỳ dữ liệu: Cửa sổ trượt 06 tháng gần nhất — đánh giá xu hướng kinh doanh hiện tại.*

| Biên độ Biến động Doanh số Tháng ([(Max - Min) / Trung bình]) | Điểm chuẩn | Đánh giá Độ ổn định |
|---|:---:|---|
| **Biến động > 100%** (Trồi sụt dữ dội) | **0 điểm** | Đi hàng theo đợt đột xuất, khó dự báo dòng tiền |
| **Biến động từ 50% - 100%** | **5 điểm** | Tính mùa vụ cao, có tháng gần như không có hàng |
| **Biến động từ 30% - 50%** | **10 điểm** | Khá ổn định, dao động trong biên độ chấp nhận |
| **Biến động từ 15% - 30%** | **15 điểm** | Rất ổn định, sản lượng kinh doanh vững chắc |
| **Biến động ≤ 15%** | **20 điểm** | Tuyệt vời, nguồn hàng ổn định xuyên suốt năm |

---

#### Tiêu chí D: Tính Pháp lý & Báo cáo Tài chính (Tối đa 15 điểm)
Thẩm định tư cách pháp nhân và năng lực bảo toàn trách nhiệm dân sự.  
📊 *Chu kỳ dữ liệu: Cập nhật hàng năm theo kỳ nộp BCTC và gia hạn ĐKKD.*

| Tiêu chuẩn Hồ sơ Pháp lý thẩm định | Điểm cộng | Yêu cầu Chứng từ bắt buộc |
|---|:---:|---|
| **Giấy ĐKKD / MST hoạt động ≥ 02 năm** | **+5 điểm** | Tra cứu cổng thông tin quốc gia không bị đóng MST |
| **Ký Hợp đồng Nguyên tắc & Thỏa thuận Công nợ** | **+5 điểm** | Bản gốc có chữ ký Giám đốc đại diện PL và đóng dấu đỏ |
| **Báo cáo Tài chính năm gần nhất có lãi / Sao kê thuế** | **+5 điểm** | Doanh nghiệp chứng minh dòng tiền dương và nộp thuế đủ |

---

#### Tiêu chí E: Tần suất Giao dịch Hàng tháng (Tối đa 15 điểm)
Thước đo mức độ gắn liền của chuỗi cung ứng khách hàng với hệ thống Eureka.  
📊 *Chu kỳ dữ liệu: Trung bình 03 tháng gần nhất — phản ánh mức độ hoạt động gần nhất, tránh bị pha loãng bởi giai đoạn dài không đi hàng.*

| Tần suất Đơn hàng trung bình / Tháng | Điểm chuẩn | Đánh giá Mức độ Phụ thuộc |
|---|:---:|---|
| **Dưới 02 đơn / tháng** | **3 điểm** | Khách lẻ đi đợt, mối quan hệ lỏng lẻo |
| **Từ 02 đến 05 đơn / tháng** | **7 điểm** | Đi hàng đều đặn hàng tuần |
| **Từ 06 đến 10 đơn / tháng** | **11 điểm** | Tần suất cao, hàng luân chuyển liên tục |
| **Trên 10 đơn / tháng** | **15 điểm** | Đối tác chiến lược, container về liên tục |

---

## CHƯƠNG 3: MA TRẬN PHÂN HẠNG TÍN DỤNG (CREDIT TIERING)

Dựa trên tổng điểm Credit Score (0 – 100 điểm), hệ thống xếp khách hàng vào **06 Hạng Tín dụng Chuẩn**:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│             MA TRẬN 6 HẠNG TÍN DỤNG THƯƠNG MẠI EUREKA LOGISTICS             │
├──────┬──────────┬──────────────┬─────────────┬───────────┬────────┬─────────┤
│ HẠNG │ CREDIT   │ ĐẶC TẢ ĐỐI   │ SỐ NGÀY NỢ  │ BASE LIMIT│ HẠN MỨC│ TỶ LỆ   │
│      │ SCORE    │ TÁC          │ CHUẨN (DAYS)│ MULTIPLIER│ TỐI ĐA │ A/B MAX │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ AAA  │ 90 – 100 │ Đối tác      │ 25 – 30 ngày│   1.5×    │ 5.0 Tỷ │  150%   │
│      │          │ Chiến lược   │             │ (150% DS) │        │         │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ AA   │ 80 – 89  │ Khách hàng   │ 20 – 26 ngày│   1.2×    │ 2.0 Tỷ │  120%   │
│      │          │ Ưu tiên      │             │ (120% DS) │        │         │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ A    │ 70 – 79  │ Khách hàng   │ 15 – 21 ngày│   1.0×    │ 1.0 Tỷ │  110%   │
│      │          │ Tin cậy      │             │ (100% DS) │        │         │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ B    │ 60 – 69  │ Khách hàng   │ 10 – 16 ngày│   0.7×    │ 500 Tr │  100%   │
│      │          │ Cần theo dõi │             │ (70% DS)  │        │         │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ C    │ 50 – 59  │ Hạn chế      │ 05 – 11 ngày│   0.5×    │ 200 Tr │  100%   │
│      │          │ Tín dụng     │             │ (50% DS)  │        │         │
├──────┼──────────┼──────────────┼─────────────┼───────────┼────────┼─────────┤
│ D    │ Dưới 50  │ Rủi ro cao / │ 00 ngày     │   0.0×    │ 0 VNĐ  │   N/A   │
│      │          │ Mới bắt đầu  │ (COD)       │ (0% DS)   │ (COD)  │(Cọc100%)│
└──────┴──────────┴──────────────┴─────────────┴───────────┴────────┴─────────┘
```

---

### 3.2 Phân định Tuyệt đối giữa Hạng Tín dụng vs Hạng VIP

> [!WARNING]
> **NGUYÊN TẮC ĐỘC LẬP TÀI CHÍNH:**  
> **Hạng VIP** và **Hạng Tín dụng** là **HAI HỆ THỐNG PHÂN LOẠI HOÀN TOÀN ĐỘC LẬP**, do hai phòng ban khác nhau chủ trì:
> 
> | Tiêu chí So sánh | HẠNG VIP (Khách hàng Ưu đãi) | HẠNG TÍN DỤNG (Rủi ro Tài chính) |
> |---|---|---|
> | **Mã phân cấp** | **Basic 🌱 / Pro ⭐ / Premium 💎 / Elite 👑** | **Hạng AAA / AA / A / B / C / D** |
> | **Cơ quan quản lý** | **Phòng Kinh doanh & Marketing** | **Phòng Kế toán & Ban Quản trị Tài chính** |
> | **Căn cứ xét duyệt** | Doanh số cước tích lũy hoặc Sản lượng tấn/tháng | Điểm Credit Score (Lịch sử trả nợ + Pháp lý) |
> | **Quyền lợi mang lại**| **Mức chiết khấu giảm giá cước vận chuyển** | **Hạn mức tiền nợ (VNĐ) & Số ngày được nợ** |
> | **Mối quan hệ chéo** | Khách Elite có thể ở Hạng D tín dụng (nếu chây ỳ trả tiền) $\rightarrow$ Vẫn được giá rẻ nhưng phải thanh toán trước 100%! |

---

### 3.3 Tỷ lệ Đặt cọc Bắt buộc theo Hạng VIP khi Lên Đơn Mới

Khi khách hàng tạo đơn hàng mới, tỷ lệ đặt cọc tiền cước/dịch vụ tối thiểu được quy định theo Hạng VIP:

| Gói Hạng VIP | Tỷ lệ Đặt cọc Tối thiểu | Thời điểm Quyết toán Phần còn lại |
|---|:---:|---|
| **Hạng BASIC 🌱** | **100%** | Thanh toán toàn bộ trước khi hàng xuất kho TQ |
| **Hạng PRO ⭐** | **90%** | 10% còn lại quyết toán khi hàng về kho VN |
| **Hạng PREMIUM 💎** | **80%** | 20% còn lại quyết toán theo hạn mức công nợ |
| **Hạng ELITE 👑** | **70%** | 30% còn lại quyết toán theo hạn mức công nợ |

---

## CHƯƠNG 4: THUẬT TOÁN XÁC ĐỊNH HẠN MỨC & SỐ NGÀY CÔNG NỢ

### 4.1 Công thức Tính Hạn mức Tín dụng Thực tế (ACTUAL Limit)

$$\text{ACTUAL Limit} = \min(\text{Calc Limit}, \text{Hard Cap})$$

$$\text{Calc Limit} = \text{Base Limit} \times \text{Season Factor} \times \text{Potential Factor}$$

Trong đó:
* **Base Limit (Hạn mức Nền tảng):**  
  $$\text{Base Limit} = \text{Doanh số Cước TB 03 Tháng Gần Nhất} \times \text{Base Limit Multiplier}$$
* **Hard Cap (Hạn mức Trần Tuyệt đối):** Mức trần tối đa theo bảng tại Chương 3 (AAA tối đa 5 tỷ, AA tối đa 2 tỷ, A tối đa 1 tỷ...). Dù công thức tính ra cao hơn thì hệ thống ERP vẫn tự động cắt về mức Hard Cap để khống chế rủi ro tập trung vốn.

---

### 4.2 Cơ chế Hệ số Mùa vụ Thông minh (AI-Driven Season Factor)

Hệ số mùa vụ (**Season Factor**) ảnh hưởng trực tiếp đến hạn mức tín dụng. Tuy nhiên, **mỗi khách hàng có chu kỳ kinh doanh riêng** (KH bán quần áo mùa đông khác KH bán đồ chơi Tết, và có KH kinh doanh đa ngành). Do đó, hệ thống AI ERP **không áp dụng 1 bảng hệ số cố định cho tất cả**, mà tính toán hệ số cá nhân hóa theo **2 cơ chế**:

#### Cơ chế 1: Khách hàng có Lịch sử ≥ 12 tháng (Dữ liệu Năm trước)

Hệ thống AI phân tích **doanh số cước 12 tháng năm trước** của chính khách hàng đó để suy ra quy luật mùa vụ riêng:

$$\text{Season Factor}_{\text{tháng } m} = \frac{\text{Doanh số Cước KH tháng } m \text{ năm trước}}{\text{Doanh số Cước KH Trung bình/tháng cả năm trước}}$$

* **Biên độ cho phép:** Season Factor tự động được kiểm soát trong khoảng **[0.5 – 1.5]** để tránh biến động quá lớn.
* **Cập nhật:** Tự động tính lại vào **ngày 01/01 hàng năm** dựa trên dữ liệu năm liền kề.
* **Ưu điểm:** Phản ánh chính xác chu kỳ kinh doanh thực tế của từng KH, kể cả KH kinh doanh đa ngành.

#### Cơ chế 2: Khách hàng Mới (Lịch sử < 12 tháng) — Phân cụm KH Tương tự

Khi chưa có đủ dữ liệu 12 tháng, hệ thống AI sử dụng thuật toán **phân cụm khách hàng tương tự (Customer Clustering)** để gán hệ số mùa vụ tạm thời:

* **Tiêu chí phân cụm:** Mã HS hàng hóa khai báo phổ biến nhất, nhóm ngành hàng, biên độ doanh số các tháng đã có.
* **Hệ số tạm:** Lấy trung bình Season Factor của **nhóm khách hàng tương tự có lịch sử ≥ 12 tháng**.
* **Chuyển đổi:** Ngay khi KH đủ 12 tháng dữ liệu → tự động chuyển sang Cơ chế 1 (dùng dữ liệu chính KH đó).

#### Bảng Tham chiếu Mùa vụ Mặc định (Dùng cho Fallback khi chưa đủ dữ liệu clustering)

Trong trường hợp hệ thống chưa có đủ dữ liệu clustering (ví dụ giai đoạn khởi động ban đầu), áp dụng bảng hệ số mặc định theo chu kỳ logistics Trung-Việt làm **giá trị fallback**:

| Tháng trong năm | Hệ số Mặc định | Bản chất Chu kỳ Logistics Thực tế |
|---|:---:|---|
| **Tháng 1 (Tháng Chạp)** | **1.3** | Cao điểm Tết Nguyên đán |
| **Tháng 2 (Tháng Giêng)** | **0.8** | Thấp điểm sau Tết, siết thu hồi nợ cũ |
| **Tháng 3 – Tháng 6** | **1.0** | Giai đoạn phục hồi và ổn định |
| **Tháng 7 – Tháng 8** | **1.1** | Mùa Trung thu & Khai trường |
| **Tháng 9 – Tháng 10** | **1.2** | Đón sóng Thu Đông |
| **Tháng 11 – Tháng 12** | **1.4** | Siêu cao điểm cuối năm: 11/11, 12/12, Noel |

---

### 4.3 Hệ số Tiềm năng Tăng trưởng (Potential Factor)

| Tiềm năng Khách hàng | Hệ số Nhân | Tiêu chí Nhận diện Định lượng trên CRM |
|---|:---:|---|
| **Tiềm năng Cao (High)** | **1.3** | Sản lượng/doanh số 3 tháng gần nhất tăng trưởng **> 30%** so với chu kỳ 6 tháng trước; pháp lý chuẩn mực. |
| **Trung bình (Stable)** | **1.0** | Sản lượng ổn định, biến động trong biên độ ± 30%. |
| **Tiềm năng Thấp (Low)** | **0.8** | Sản lượng suy giảm **> 30%**, có dấu hiệu thu hẹp kinh doanh hoặc thanh toán chậm dần. |

---

### 4.4 Thuật toán Tính Số ngày Công nợ Thực tế (DAYS Limit)

$$\text{DAYS Limit} = \min(\text{Base Days} + \text{Bonus Days}, 30\text{ ngày})$$

* **Base Days:** Số ngày nợ cơ bản theo hạng (AAA: 25 ngày, AA: 20 ngày, A: 15 ngày, B: 10 ngày, C: 5 ngày).
* **Bonus Days (Ngày nợ thưởng thêm - Tối đa +6 ngày):**
  - Khách duy trì tỷ lệ đúng hạn 100% trong 6 tháng liên tiếp: **+3 ngày**.
  - Doanh số cước trung bình đạt > 200.000.000 đ/tháng: **+2 ngày**.
  - Thời gian hợp tác liên tục ≥ 12 tháng: **+1 ngày**.
* **Trần Giới hạn Tuyệt đối:** Số ngày công nợ tại Eureka **KHÔNG VƯỢT QUÁ 30 NGÀY** trong mọi tình huống.

---

## CHƯƠNG 5: CƠ CHẾ KIỂM TRA KÉP DÒNG TIỀN A/B (COLLATERAL RATIO)

Một trong những phát minh kiểm soát rủi ro độc quyền của Eureka là **Tỷ số Bảo đảm Hàng hóa A/B (Collateral Ratio)**:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       ĐỊNH NGHĨA TỶ SỐ DÒNG TIỀN A / B                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   A = TỔNG DƯ NỢ CÔNG NỢ HIỆN TẠI (Các lô hàng ĐÃ GIAO khách chưa thanh toán│
│   ───────────────────────────────────────────────────────────────────────── │
│   B = TỔNG GIÁ TRỊ HÀNG ĐANG ĐI (Hàng đang nằm tại Kho TQ, trên đường       │
│                                  vận chuyển cont hoặc tại Kho phân loại VN) │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.1 Bản chất Nghiệp vụ của Cơ chế A/B
* **Lô hàng đang đi (B) chính là "Vật thế chấp tự nhiên" (Natural Collateral)**: Khi hàng đang nằm trong quyền kiểm soát vật lý của Eureka, khách hàng buộc phải có ý thức thanh toán khoản nợ cũ ($A$) để được giải phóng lô hàng mới ($B$).
* **Rủi ro mất vốn:** Nếu $A$ quá lớn so với $B$ ($A/B$ vượt ngưỡng trần), khách hàng có thể sẵn sàng **"bỏ cọc, bỏ hàng $B$" để xù khoản nợ $A$** nếu giá trị nợ lớn hơn nhiều so với giá trị hàng đang giữ!

---

### 5.2 Ngưỡng Trần Tỷ lệ A/B và Biện pháp Cưỡng chế Hệ thống

| Hạng Tín dụng | Ngưỡng Trần A/B Tối đa | Hành động Cưỡng chế khi A/B Vượt Trần |
|:---:|:---:|---|
| **AAA** | **≤ 150%** | Hệ thống tự động thu hẹp hạn mức tín dụng xuống còn **70%**. Yêu cầu thanh toán bớt nợ A. |
| **AA** | **≤ 120%** | Tự động thu hẹp hạn mức tín dụng xuống còn **60%**. Tạm hoãn giao hàng lô mới. |
| **A** | **≤ 110%** | Tự động thu hẹp hạn mức xuống **50%**. Bắt buộc cấn trừ nợ trước khi bốc dỡ hàng. |
| **B & C** | **≤ 100%** | **BẮT BUỘC A ≤ B TUYỆT ĐỐI**. Nếu A > B: Khóa tạo đơn nợ mới, bắt thanh toán hết nợ cũ. |

> [!NOTE]
> **CƠ CHẾ TỰ KHÓA ĐA TẦNG CỦA HỆ THỐNG (SELF-LOCKING MECHANISM):**  
> Dư nợ công nợ ($A$) luôn bị khống chế đồng thời bởi **02 gọng kìm độc lập**:
> 1. **Gọng kìm 1 - Hạn mức tối đa (Hard Cap):** AAA (5 tỷ), AA (2 tỷ), A (1 tỷ), B (500tr), C (200tr). Dù giá trị hàng đang đi ($B$) có lớn đến đâu, dư nợ $A$ tuyệt đối không bao giờ được vượt qua trần `ACTUAL Limit` này.
> 2. **Gọng kìm 2 - Khóa cứng Hard Lock (Lớp 2):** Ngay khi nợ chạm 100% hạn mức HOẶC có bất kỳ khoản nợ nào quá hạn $\ge 05$ ngày, hệ thống lập tức khóa toàn bộ quyền mua nợ, bắt buộc đặt cọc 100% cho mọi đơn mới.  
> $\rightarrow$ Nhờ 2 gọng kìm này, khách hàng **hoàn toàn không thể tạo thêm đơn mới để gối đầu nợ**, bởi vì hệ thống tự động chặn đứng ngay từ lớp hạn mức tối đa và số ngày quá hạn!

## CHƯƠNG 6: CƠ CHẾ 6 LỚP BẢO VỆ TỰ ĐỘNG (THE 6-LAYER DEFENSE SHIELD)

Hệ thống AI ERP vận hành cơ chế giám sát thời gian thực (Real-time Monitoring), tự động kích hoạt **06 Lớp Bảo vệ Phòng ngừa Nợ xấu tuần tự**:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│            LƯU ĐỒ 6 LỚP BẢO VỆ TÍN DỤNG TỰ ĐỘNG (THE 6-LAYER SHIELD)        │
├───────┬─────────────────┬───────────────────────────┬───────────────────────┤
│ LỚP   │ TÊN GỌI         │ ĐIỀU KIỆN KÍCH HOẠT       │ HÀNH ĐỘNG CƯỠNG CHẾ   │
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 1 │ 🟡 SOFT LOCK    │ Dư nợ ≥ 80% hạn mức       │ Cảnh báo sớm trên CRM.│
│       │ (Khóa mềm)      │                           │ NVKD chuẩn bị đôn đốc.│
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 2 │ 🟠 HARD LOCK    │ Dư nợ ≥ 100% hạn mức HOẶC │ KHÓA CỨNG HỆ THỐNG.   │
│       │ (Khóa cứng)     │ Nợ quá hạn ≥ 05 ngày HOẶC │ Dừng cấp tín dụng; đơn│
│       │                 │ Tỷ lệ A/B vượt trần       │ mới bắt buộc cọc 100%.│
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 3 │ 🔴 CREDIT RESET │ Nợ quá hạn ≥ 10 ngày mà   │ HỦY TOÀN BỘ HẠN MỨC.  │
│       │ (Tước hạn mức)  │ KHÔNG ký cam kết thanh    │ Đưa hạn mức về 0 VNĐ. │
│       │                 │ toán có dấu đỏ            │ Phục hồi khi TT / có B│
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 4 │ ⛔ GIỮ HÀNG     │ Nợ quá hạn ≥ 15 ngày      │ CẦM GIỮ HỢP PHÁP TOÀN │
│       │ (Cargo Hold)    │                           │ BỘ HÀNG HÓA TẠI KHO VN│
│       │                 │                           │ theo Điều 44 Luật TM. │
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 5 │ ⚖️ THANH LÝ     │ Nợ quá hạn ≥ 60 ngày VÀ   │ PHÁT MẠI THANH LÝ     │
│       │ (Liquidation)   │ Đã phát 03 công văn đòi nợ│ toàn bộ hàng hóa cầm  │
│       │                 │ mà khách không thanh toán │ giữ để thu hồi công nợ│
├───────┼─────────────────┼───────────────────────────┼───────────────────────┤
│ Lớp 6 │ 🚫 BLACKLIST    │ Quá hạn ≥ 60 ngày hoặc có │ TẨY CHAY VĨNH VIỄN.   │
│       │ & KHỞI KIỆN     │ hành vi lừa đảo, trốn nợ  │ Đưa vào Sổ đen ngành; │
│       │                 │                           │ nộp đơn khởi kiện Tòa.│
└───────┴─────────────────┴───────────────────────────┴───────────────────────┘
```

---

### Chi tiết Vận hành Từng Lớp Bảo vệ:

#### Lớp 1: Soft Lock (Khóa Mềm - Ngưỡng 80% Hạn mức)
* **Kích hoạt:** Khi tổng dư nợ công nợ của khách hàng chạm mức **≥ 80%** của `ACTUAL Limit`.
* **Tác vụ hệ thống:**
  - AI tự động gửi thông báo cảnh báo màu Vàng cho NVKD phụ trách và Kế toán công nợ trên CRM/Email/Zalo: *"Cảnh báo: Khách hàng [Tên KH] đã sử dụng [Số %]% hạn mức tín dụng. Dư nợ hiện tại: [Số tiền] VNĐ / Hạn mức: [Số tiền] VNĐ"*.
  - NVKD và Kế toán chủ động rà soát lịch đến hạn của các lô hàng, chuẩn bị đối soát và nhắc nợ lịch sự trước hạn (T-3).
  - **Không chặn tạo đơn:** Khách hàng **vẫn được tạo đơn hàng mới và lên xe bình thường**, hệ thống không áp dụng biện pháp khóa để tránh gây gián đoạn hoạt động kinh doanh của khách.

#### Lớp 2: Hard Lock (Khóa Cứng - Dừng Toàn bộ Tín dụng Trả sau)
* **Kích hoạt khi vi phạm 1 trong 3 điều kiện:**
  1. Dư nợ chạm hoặc vượt **100% hạn mức tín dụng**.
  2. Phát sinh bất kỳ khoản nợ nào **quá hạn từ 05 ngày trở lên**.
  3. Tỷ số bảo đảm hàng hóa A/B vượt ngưỡng trần quy định tại Chương 5.
* **Tác vụ cưỡng chế:**
  - Khóa toàn bộ tính năng nợ trả sau trên tài khoản khách hàng.
  - Chuyển toàn bộ các đơn hàng mới sang trạng thái: **`BẮT BUỘC ĐẶT CỌC 100% TIỀN HÀNG VÀ CƯỚC`**.
  - Không phân biệt khách quen hay khách VIP, hệ thống tự động khóa không có ngoại lệ nếu chưa thanh toán khoản nợ cũ.

#### Lớp 3: Credit Reset (Tước Toàn bộ Hạn mức Tín dụng)
* **Kích hoạt:** Nợ quá hạn **≥ 10 ngày** mà khách hàng không hợp tác ký "Bản Cam kết Tiến độ Trả nợ" có đóng dấu pháp nhân.
* **Tác vụ cưỡng chế:**
  - Hệ thống tự động xóa bỏ toàn bộ hạn mức tín dụng hiện tại của khách hàng về **0 VNĐ**.
  - Hạ cấp tín dụng xuống **Hạng D (COD)** cho đến khi đủ điều kiện phục hồi.
* **Cơ chế Phục hồi Hạn mức (KHÔNG đóng băng):**
  Khách hàng được phục hồi hạn mức **về đúng hạng tín dụng cũ** (không hạ bậc) và chờ kỳ xét duyệt quý đánh giá lại chính thức, khi thỏa mãn **MỘT TRONG HAI** điều kiện sau:
  1. **Thanh toán hết nợ** gốc + lãi phạt trong vòng **15 ngày** kể từ ngày bị Credit Reset; **HOẶC**
  2. **Eureka vẫn đang nắm giữ hàng hóa** (giá trị B đang vận chuyển/lưu kho) có giá trị **≥ tổng dư nợ A** hiện tại — tức tỷ lệ A/B ≤ 100%, đảm bảo Eureka luôn có tài sản đối ứng bảo vệ dòng vốn.

> [!NOTE]
> **Ý nghĩa:** Lớp 3 là biện pháp gây áp lực mạnh để buộc KH hành động. Nhưng nếu KH cho thấy thiện chí (thanh toán) hoặc rủi ro thực tế thấp (Eureka nắm đủ hàng), thì **không trừng phạt quá mức** để duy trì quan hệ kinh doanh. Việc hạ hạng vĩnh viễn (nếu cần) sẽ do AI tự động đánh giá lại vào kỳ xét duyệt quý gần nhất.

#### Lớp 4: Giữ Hàng tại Kho (Cầm giữ Tài sản Hợp pháp theo Luật Thương mại)
* **Kích hoạt:** Nợ quá hạn **≥ 15 ngày**.
* **Căn cứ pháp lý:** Áp dụng **Điều 44 & Điều 239 Luật Thương mại 2005** và điều khoản Cầm giữ tài sản trong Hợp đồng ủy thác: *"Đơn vị vận chuyển có quyền cầm giữ hàng hóa đang vận chuyển để bảo đảm thanh toán các khoản nợ cước đã đến hạn"*.
* **Tác vụ cưỡng chế:**
  - Hệ thống gửi lệnh khẩn cấp xuống Bộ phận Kho vận tải: Chuyển toàn bộ các lô hàng mới đang về của khách sang trạng thái `GIỮ_HÀNG_BẢO_ĐẢM_NỢ`.
  - Nghiêm cấm mọi hành vi xuất kho giao hàng cho đến khi Kế toán xác nhận khách đã thanh toán 100% nợ gốc và lãi phạt phát sinh.

#### Lớp 5: Phát mại Thanh lý Tài sản Thu hồi Công nợ
* **Kích hoạt:** Nợ quá hạn **≥ 60 ngày**, Eureka đã gửi đủ **03 Công văn đôn đốc thanh toán bằng thư bảo đảm** mà khách hàng cố tình chây ỳ, không thanh toán.
* **Tác vụ cưỡng chế:**
  - Thành lập Hội đồng Thanh lý Tài sản (gồm Giám đốc Tài chính, Trưởng phòng Ops, Trưởng phòng Kinh doanh và Pháp chế).
  - Thuê đơn vị thẩm định giá độc lập hoặc bán phát mại thanh lý lô hàng đang cầm giữ theo giá thị trường.
  - Dòng tiền thu được dùng để cấn trừ: (1) Nợ gốc công nợ, (2) Lãi phạt chậm trả, (3) Chi phí lưu kho bãi, (4) Chi phí tổ chức thanh lý. Nếu còn thừa hoàn trả cho khách; nếu thiếu tiếp tục truy đòi.

#### Lớp 6: Blacklist (Sổ Đen Ngành) & Khởi kiện Pháp lý
* **Kích hoạt:** Nợ xấu khó đòi > 60 ngày hoặc khách hàng có dấu hiệu giải thể, tẩu tán tài sản, cắt liên lạc lừa đảo.
* **Tác vụ cưỡng chế:**
  - Đưa tên Doanh nghiệp, Mã số thuế, Họ tên Giám đốc/Kế toán trưởng vào **Sổ đen Blacklist toàn ngành logistics**.
  - Tước toàn bộ tài khoản thành viên, chấm dứt vĩnh viễn quyền sử dụng dịch vụ trong toàn bộ hệ sinh thái Eureka.
  - Bộ phận Pháp chế hoàn thiện hồ sơ chứng từ (Hợp đồng, Tờ khai, Vận đơn POD, Công văn nhắc nợ) nộp đơn khởi kiện chính thức ra Tòa án Nhân dân có thẩm quyền để thi hành án kê biên tài sản.

---

## CHƯƠNG 7: QUY TRÌNH THU HỒI CÔNG NỢ 5 BƯỚC & MA TRẬN PHÂN QUYỀN RACI

### 7.1 Lưu đồ Quy trình Thu hồi Công nợ Chuẩn 5 Bước (T-3 đến T+60 Ngày)

```
       ┌─────────────────────────────────────────────────────────────┐
       │ BƯỚC 1: ĐỐI SOÁT & NHẮC NỢ TRƯỚC HẠN (T - 3 NGÀY)           │
       │ • Kế toán gửi Bảng kê đối soát công nợ qua Email/Zalo       │
       │ • NVKD gọi điện/nhắn tin chăm sóc, nhắc lịch thanh toán     │
       └──────────────────────────────┬──────────────────────────────┘
                                      │
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │ BƯỚC 2: ĐÔN ĐỐC ĐẾN HẠN & QUÁ HẠN NHẸ (T - 0 ĐẾN T + 5 NGÀY) │
       │ • Đúng hạn T-0: Báo nhắc hạn thanh toán trong ngày          │
       │ • Quá hạn T+1 đến T+5: Nhắc nợ cấp 1, kích hoạt Soft Lock   │
       │ • Tính lãi phạt chậm thanh toán 0.05%/ngày kể từ T+1        │
       └──────────────────────────────┬──────────────────────────────┘
                                      │
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │ BƯỚC 3: KÍCH HOẠT HARD LOCK & KÝ CAM KẾT (T + 6 ĐẾN T + 15D) │
       │ • Kích hoạt Hard Lock trên CRM, dừng toàn bộ tín dụng mới   │
       │ • Yêu cầu khách ký "Bản Cam kết Tiến độ Trả nợ" có đóng dấu │
       │ • Nếu sau T+10d không ký ➔ Credit Reset (Hạn mức về 0)      │
       └──────────────────────────────┬──────────────────────────────┘
                                      │
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │ BƯỚC 4: CẦM GIỮ HÀNG & PHÁT CÔNG VĂN ĐÒI NỢ (T + 16 ĐẾN T + 30D)
       │ • Ra lệnh Cầm giữ toàn bộ hàng hóa tại kho Việt Nam         │
       │ • Phát Công văn đòi nợ chính thức Lần 1 & Lần 2 có dấu đỏ   │
       │ • NVKD cùng Trưởng phòng trực tiếp đến trụ sở khách đàm phán│
       └──────────────────────────────┬──────────────────────────────┘
                                      │
                                      ▼
       ┌─────────────────────────────────────────────────────────────┐
       │ BƯỚC 5: PHÁT MẠI THANH LÝ & KHỞI KIỆN PHÁP LÝ (T + 31 ➔ T + 60D)
       │ • Phát Công văn Lần 3 thông báo thanh lý tài sản cầm giữ    │
       │ • Hội đồng thanh lý phát mại hàng hóa thu hồi nợ gốc + lãi  │
       │ • Đưa Blacklist, nộp đơn khởi kiện Tòa án Nhân dân          │
       └─────────────────────────────────────────────────────────────┘
```

---

### 7.2 Lãi phạt Chậm thanh toán (Overdue Interest Rate)

* **Mức phạt áp dụng:** **0.05% / ngày** tính trên số tiền chậm nộp nhân với số ngày quá hạn thực tế:
  $$\text{Tiền phạt chậm trả} = \text{Số tiền nợ quá hạn} \times 0.05\% \times \text{Số ngày quá hạn thực tế}$$
  *(Tương đương 1.5% / tháng và 18.25% / năm).*
* **Nguyên tắc tài chính:** Tiền phạt chậm thanh toán được hệ thống tự động cộng dồn vào hóa đơn thanh toán của kỳ tiếp theo. Eureka **tuyệt đối không tự ý xóa bỏ tiền phạt**. Mọi trường hợp miễn giảm lãi phạt thiện chí bắt buộc phải có Tờ trình do Trưởng phòng KD lập và được **Giám đốc Tài chính hoặc Tổng Giám Đốc phê duyệt bằng văn bản**.

---

### 7.3 Quy định Xử lý Khiếu nại Vỡ hỏng & Tranh chấp Thuế
Nhằm chấm dứt tình trạng khách hàng lợi dụng sự cố để chây ỳ thanh toán công nợ cước:

1. **Tuyệt đối không được giữ nợ cước khi chưa có Biên bản hợp lệ:**  
   Khách hàng không được tự ý trừ tiền cước vận chuyển khi phát sinh hàng nứt vỡ hoặc thiếu kiện nếu chưa hoàn tất **Biên bản đồng kiểm và xác định tổn thất hàng hóa (Mẫu `BBDK-TT`)** có chữ ký đóng dấu xác nhận của đại diện Eureka và Khách hàng theo đúng Thông báo số 0109/2026/TB-ERK.
2. **Quy tắc Tách bạch Hai Dòng tiền:**  
   - Phần cước vận chuyển của các lô hàng không có tranh chấp: Khách hàng bắt buộc phải thanh toán đúng hạn quy định.
   - Phần giá trị hàng hóa bị tổn thất: Được Eureka xử lý đền bù độc lập theo Cơ chế bồi thường 3 tầng (Ủy thác $\rightarrow$ Quỹ rủi ro $\rightarrow$ Ví tài khoản) quy định tại SOP File 08.
3. **Đơn hàng tranh chấp thuế hải quan (Tham vấn giá / Bẻ mã HS):**  
   - Phải được xử lý dứt điểm trong vòng **07 ngày làm việc**.
   - Nếu lỗi thuộc về kê khai của khách: Khách hàng chịu trách nhiệm nộp thuế bổ sung và phạt chậm nộp.
   - Nếu lỗi thuộc về chứng từ Eureka: Eureka chịu chi phí và thông quan giải phóng hàng ngay cho khách.

---

### 7.4 Ma trận Phân công Trách nhiệm Đa phòng ban (RACI Matrix)

* **R (Responsible):** Người trực tiếp thực thi tác vụ.
* **A (Accountable):** Người chịu trách nhiệm phê duyệt cuối cùng.
* **C (Consulted):** Người được tham vấn chuyên môn, phối hợp.
* **I (Informed):** Người được thông báo kết quả.

| Bước Tác nghiệp Thu hồi Công nợ | NVKD (Sale) | CSKH Lead | Kế toán Công nợ | Kế toán trưởng | Thủ kho VN | Pháp chế | GDKD / CEO |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1. Chấm điểm & Cấp hạn mức nợ** | C | I | R | **A** | — | C | I (Duyệt >1 tỷ)|
| **2. Đối soát & Nhắc nợ trước hạn (T-3)** | R | C | **R / A** | I | — | — | — |
| **3. Đôn đốc đến hạn (T-0 đến T+5)** | **R / A** | C | R | I | — | — | — |
| **4. Kích hoạt Soft Lock / Hard Lock** | I | I | R | **A** | I | — | I |
| **5. Cầm giữ hàng hóa tại kho (T+15)** | C | I | C | C | **R / A** | C | **A (Phê duyệt)**|
| **6. Phát Công văn đòi nợ chính thức** | C | — | R | C | — | R | **A (Ký văn bản)**|
| **7. Thành lập Hội đồng Thanh lý hàng**| C | — | C | C | C | C | **A (Ra QĐ)** |
| **8. Nộp đơn khởi kiện & Đưa Blacklist**| I | — | C | C | — | **R / A** | **A (Duyệt kiện)**|

---

## CHƯƠNG 8: TRÁCH NHIỆM NVKD, KHUNG CHẾ TÀI & ĐIỀU KHOẢN THI HÀNH

### 8.1 Trách nhiệm Tuyến đầu của Nhân viên Kinh doanh (Sales Ownership)
1. **Người Bảo lãnh Tín dụng Ban đầu:** NVKD là người trực tiếp tiếp xúc, nắm rõ năng lực tài chính và uy tín kinh doanh của khách hàng. Do đó, NVKD chịu trách nhiệm thẩm định thực tế sơ bộ trước khi đề xuất cấp công nợ.
2. **Nghĩa vụ Đôn đốc Thu hồi Nợ:** Mọi khoản nợ công nợ của khách hàng do NVKD nào phụ trách thì NVKD đó bắt buộc phải bám sát lịch thanh toán, đôn đốc đúng quy trình 5 bước. Không được ỷ lại hoặc đùn đẩy trách nhiệm cho bộ phận Kế toán.
3. **Báo cáo Định kỳ Thứ Hai Hàng tuần:** Định kỳ 08:30 sáng thứ Hai hàng tuần, NVKD phối hợp với Kế toán công nợ rà soát danh sách công nợ khách hàng, lập kế hoạch thu hồi dứt điểm trong tuần.

---

### 8.2 Nguyên tắc Trách nhiệm & Cơ chế Kỷ luật Nội bộ

1. **Gắn kết Doanh số với Thu hồi Dòng tiền:** Quyền lợi hoa hồng và đánh giá hiệu quả kinh doanh của NVKD gắn liền trực tiếp với kết quả thu hồi công nợ thực tế của các khách hàng do NVKD quản lý.
2. **Khung Chế tài Kỷ luật & Trách nhiệm Tài chính:** Khung chế tài cụ thể (đánh giá chuyên cần, phân bổ Lead, trách nhiệm tài chính khi phát sinh nợ khó đòi) được quy định chi tiết tại **Quy chế Đánh giá Hiệu quả Công việc (KPI) & Kỷ luật Nội bộ Phòng Kinh doanh**, ban hành theo văn bản riêng để phù hợp với từng giai đoạn phát triển của công ty.
3. **Nghiêm cấm Hành vi Gian lận Tài chính:** Mọi hành vi thông đồng, gian lận chứng từ, chiếm dụng tiền cước hoặc thu tiền mặt của khách hàng mà không nộp về tài khoản công ty đều bị xử lý kỷ luật ở mức cao nhất (sa thải và chuyển cơ quan pháp luật xử lý theo quy định).

---

### 8.3 Điều khoản Thi hành & Hiệu lực Văn bản

1. **Hiệu lực thi hành:** Quy chế này có hiệu lực thi hành kể từ ngày ban hành, áp dụng đồng bộ trên toàn bộ nền tảng Eureka ERP, CRM và các văn phòng chi nhánh.

2. **Chu kỳ Đánh giá & Cập nhật Hạn mức Tín dụng:**

| Loại thay đổi | Tần suất | Ai thực hiện | Cơ chế Vận hành |
|---|---|---|---|
| **Tính lại Credit Score** | Cuối mỗi tháng | AI ERP tự động | Hệ thống tự động tính lại điểm 5 tiêu chí cho toàn bộ KH. Kết quả lưu vào hồ sơ tín dụng KH trên CRM. |
| **Cập nhật Hạn mức Tín dụng (Kỳ Quý)** | Đầu mỗi Quý (4 lần/năm) | **AI ERP tự động áp dụng** | AI tự động tính lại và **áp dụng luôn** hạn mức mới cho **toàn bộ** KH dựa trên Credit Score, Season Factor và Potential Factor. **Không cần duyệt thủ công từng KH.** |
| **Duyệt Ngoại lệ (Exception Review)** | Theo kỳ Quý hoặc bất kỳ | KTT + GDKD | Chỉ can thiệp khi: ① AI đánh giá có **biến động bất thường** (tăng/giảm > 2 bậc hạng); ② NVKD **đề xuất bằng Tờ trình** xin nâng hạn mức đặc biệt cho KH tiềm năng; ③ Phát sinh tranh chấp hoặc khiếu nại về hạn mức. |
| **Hạ cấp Khẩn cấp** | Real-time (tức thì) | AI ERP tự động | Khi 6-Layer Shield kích hoạt (Lớp 2 trở lên) → hệ thống tự động hạ cấp/khóa ngay lập tức, **không chờ kỳ duyệt quý**. |
| **Nâng cấp Giữa kỳ (đặc biệt)** | Bất kỳ lúc nào | Tờ trình NVKD → KTT → GDKD/CEO duyệt | Dành cho KH mới tăng trưởng đột biến cần nâng hạn mức trước kỳ quý. Bắt buộc có Tờ trình bằng văn bản. |

> [!TIP]
> **Nguyên tắc vận hành:** AI ERP là **cơ quan quyết định mặc định** cho 100% khách hàng. Con người (KTT, GDKD, CEO) chỉ can thiệp vào **các trường hợp ngoại lệ** — giúp đảm bảo hiệu quả vận hành với quy mô hàng trăm khách hàng mà không tạo nút thắt cổ chai phê duyệt thủ công.

3. **Ngoại lệ thẩm quyền:** Mọi trường hợp đặc biệt phát sinh ngoài quy chế này bắt buộc phải lập Tờ trình bằng văn bản do Kế toán trưởng và Giám đốc Kinh doanh đồng ký tên, trình **Tổng Giám Đốc (CEO)** phê duyệt thì mới có giá trị thi hành.

---

**BAN GIÁM ĐỐC EUREKA LOGISTICS**  
*(Đã ký và ban hành trên toàn hệ thống)*
