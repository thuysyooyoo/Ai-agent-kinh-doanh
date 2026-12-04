# QUY CHẾ CAM KẾT THỜI GIAN PHẢN HỒI (SALES SLA), CƠ CHẾ LEO THANG CẢNH BÁO VÀ BỘ TỪ ĐIỂN TỪ KHÓA BỨC XÚC KHẨN CẤP
## HỆ THỐNG GIÁM SÁT TỐC ĐỘ DỊCH VỤ VÀ PHÒNG NGỪA KHỦNG HOẢNG — EUREKA LOGISTICS 2026

> **Mã văn bản:** SOP-SALES-07 / EUREKA-LOGISTICS-2026  
> **Đối tượng áp dụng:** Toàn bộ Nhân viên Kinh doanh (NVKD), Trưởng nhóm Kinh doanh (Team Lead), Trưởng phòng Kinh doanh (TPKD), Chăm sóc khách hàng (CSKH), Điều phối Vận hành (Operations), Chứng từ Hải quan (Customs) và Kế toán (Finance)  
> **Cơ quan ban hành:** Ban Giám đốc Eureka Logistics  
> **Hiệu lực thi hành:** Từ ngày 01/01/2026 | Phiên bản: 2.1 (Chuẩn hóa Tham chiếu Động & Phân tách CSDL)  
> **Tài liệu tham chiếu thông số:** [`CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`](file:///d:/AI%20AGENT%20THUY/AI%20Agent%202/knowledge/sales/CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md)

---

## CHƯƠNG 1: HỆ THỐNG TIÊU CHUẨN THỜI GIAN PHẢN HỒI (SALES SLA FRAMEWORK)

### 1.1 Triết lý Vận hành: "Tốc độ tạo ra Tỷ lệ Chuyển đổi" (Speed-to-Lead Philosophy)
Trong thị trường Logistics B2B Trung - Việt đầy cạnh tranh, **tốc độ phản hồi là yếu tố sống còn quyết định 70% khả năng thắng thầu đơn hàng**. Khách hàng doanh nghiệp và chủ hàng thường gửi yêu cầu báo giá đồng thời cho 2–3 đơn vị. Đơn vị nào phản hồi trước, chuyên nghiệp và chuẩn xác sẽ chiếm thế thượng phong trong tâm trí khách hàng.  
Hệ thống Eureka Logistics ban hành chuẩn mực thời gian xử lý công việc (Service Level Agreement - SLA) nhằm:
1. **Loại bỏ triệt để tình trạng "ngâm việc", "quên task"** của nhân viên kinh doanh.
2. **Thiết lập đồng hồ đếm ngược tự động (Timer)** cho từng trạng thái đơn hàng trên CRM.
3. **Minh bạch hóa trách nhiệm phối hợp liên phòng ban** (Sales ↔ Ops ↔ Hải quan ↔ Kế toán).

```
┌─────────────────────────────────────────────────────────────────────────────┐
│          TIÊU CHUẨN THỜI GIAN TIẾP CẬN VÀ PHẢN HỒI EUREKA LOGISTICS         │
├──────────────────────────────┬──────────────────────────────┬───────────────┤
│ 1. HOT LEAD MARKETING        │ 2. BÁO GIÁ GOM CONT (LCL)    │ 3. HỎI GIÁ FCL│
│    [Trường: SLA_HOT_LEAD]    │    [Trường: SLA_QUOTE_LCL]   │ [Trường: FCL] │
├──────────────────────────────┼──────────────────────────────┼───────────────┤
│ 4. CHAT NHÓM ZALO VIP        │ 5. HỘP THƯ CHUNG M365 (RFQ)  │ 6. LOG CRM    │
│    [Trường: SLA_ZALO_VIP]    │    [Trường: SLA_MAILBOX_RFQ] │ [Trường: LOG] │
└──────────────────────────────┴──────────────────────────────┴───────────────┘
```

> [!NOTE]
> **NGUYÊN TẮC THAM CHIẾU THÔNG SỐ ĐỘNG:**  
> Nhằm duy trì tính linh hoạt trong điều hành, toàn bộ các mốc thời gian xử lý cụ thể (phút, giờ, ngày) dưới đây được thiết lập dưới dạng **Trường tìm kiếm tham chiếu động (Dynamic Lookup Keys)**. Các giá trị số thực tế được cập nhật độc lập tại file dữ liệu:  
> 👉 [`CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`](file:///d:/AI%20AGENT%20THUY/AI%20Agent%202/knowledge/sales/CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md)  
> Khi Ban Giám đốc điều chỉnh mốc thời gian, toàn bộ hệ thống tự động cập nhật mà không cần sửa đổi văn bản quy chế này.

---

### 1.2 Bảng Ma trận Tiêu chuẩn SLA Chi tiết cho Mọi Tác vụ Bán hàng

Toàn bộ thời gian xử lý được đo lường tự động trên hệ thống CRM từ thời điểm phát sinh trigger đến khi nhân sự cập nhật trạng thái hợp lệ:

| STT | Tác vụ Bán hàng (Sales Task) | Điểm kích hoạt (Trigger Point) | Chuẩn SLA Mục tiêu (Trường tìm) | Giới hạn Tối đa Cho phép (Trường tìm) | Trách nhiệm thực hiện |
|:---:|---|---|:---:|:---:|:---:|
| **1** | **Tiếp cận Lead nóng từ Marketing** | Lead đổ về CRM từ Ads/Webform/Fanpage | `[Trường tìm: SLA_HOT_LEAD_FIRST_TOUCH_TARGET]` | `[Trường tìm: SLA_HOT_LEAD_FIRST_TOUCH_MAX]` | NVKD được phân bổ |
| **2** | **Phản hồi tin nhắn Hotline / Chat Web** | Khách nhắn tin vào Fanpage/Zalo OA | `[Trường tìm: SLA_CHAT_INBOUND_RESPONSE_TARGET]` | `[Trường tìm: SLA_CHAT_INBOUND_RESPONSE_MAX]` | NVKD trực ca / CSKH |
| **3** | **Tiếp nhận email Báo giá từ Hộp thư chung** | Email gửi vào `support@erktransport.com` | `[Trường tìm: SLA_MAILBOX_RFQ_PICKUP_TARGET]` | `[Trường tìm: SLA_MAILBOX_RFQ_PICKUP_MAX]` | NVKD quản lý mailbox |
| **4** | **Báo giá Đơn gom cont (LCL) tiêu chuẩn** | Khách cung cấp đủ Packing list/Tên hàng | `[Trường tìm: SLA_QUOTE_LCL_STANDARD_TARGET]` | `[Trường tìm: SLA_QUOTE_LCL_STANDARD_MAX]` | NVKD phụ trách |
| **5** | **Báo giá Đơn gom cont (LCL) phức tạp/hàng khó** | Cần check mã HS, kiểm tra chuyên ngành | `[Trường tìm: SLA_QUOTE_LCL_COMPLEX_TARGET]` | `[Trường tìm: SLA_QUOTE_LCL_COMPLEX_MAX]` | NVKD + Customs Spec |
| **6** | **Báo giá FCL (Nguyên container đường bộ/biển)** | Nhận đủ cảng đi, cảng đến, loại cont | `[Trường tìm: SLA_QUOTE_FCL_TRUCKING_SEA_TARGET]` | `[Trường tìm: SLA_QUOTE_FCL_TRUCKING_SEA_MAX]` | NVKD + Pricing Lead |
| **7** | **Soạn thảo Hợp đồng dịch vụ / Hợp đồng ủy thác** | Khách hàng chốt chấp thuận báo giá | `[Trường tìm: SLA_CONTRACT_DRAFTING_TARGET]` | `[Trường tìm: SLA_CONTRACT_DRAFTING_MAX]` | NVKD + Legal/Admin |
| **8** | **Cập nhật Báo cáo lộ trình đơn hàng (Daily Tracking)**| Định kỳ mỗi sáng trên nhóm Zalo | `[Trường tìm: SLA_DAILY_TRACKING_TARGET]` | `[Trường tìm: SLA_DAILY_TRACKING_DEADLINE]` | Operations / Sale |
| **9** | **Nhập nhật ký hoạt động (CRM Activity Log)** | Sau mỗi cuộc gọi, tin nhắn, gặp mặt | `[Trường tìm: SLA_CRM_LOG_IMMEDIATE]` | `[Trường tìm: SLA_CRM_LOG_WINDOW]` | Toàn bộ NVKD |
| **10**| **Follow-up Báo giá đã gửi (Chăm sóc sau báo giá)** | Theo chu kỳ quy định sau khi gửi | `[Trường tìm: SLA_FOLLOW_UP_INTERVALS]` | `[Trường tìm: SLA_FOLLOW_UP_MAX]` | NVKD phụ trách |

---

### 1.3 Quy chuẩn Phối hợp Liên phòng ban (Cross-Department Internal SLA)
NVKD không thể báo giá nhanh nếu các phòng ban hỗ trợ chậm trễ. Quy định cam kết thời gian hỗ trợ nội bộ giữa các bộ phận được liên kết động theo các trường tìm kiếm:

```
                  LUỒNG XỬ LÝ YÊU CẦU NỘI BỘ (INTERNAL SLA CHAIN)
      
      [ NVKD ] ───(Gửi yêu cầu tra mã HS)───► [ BỘ PHẬN HẢI QUAN (DOCS) ]
          │                                         │
          │                                         └── SLA: [Trường tìm: SLA_INTERNAL_DOCS_HS]
          │
          ├───(Gửi yêu cầu giá cước FCL/Kho TQ)──► [ BỘ PHẬN VẬN HÀNH (OPS) ]
          │                                         │
          │                                         └── SLA: [Trường tìm: SLA_INTERNAL_OPS_TRUCK_SPACE]
          │
          └───(Gửi duyệt công nợ / HĐ 1 sổ)─────► [ BỘ PHẬN KẾ TOÁN (FINANCE) ]
                                                    │
                                                    └── SLA: [Trường tìm: SLA_INTERNAL_FIN_CREDIT_INVOICE]
```

| Phòng ban tiếp nhận | Nội dung yêu cầu từ NVKD | Thời hạn Phản hồi Chuẩn (Trường tìm) | Thời hạn Leo thang Cảnh báo (Trường tìm) |
|---|---|:---:|---|
| **Bộ phận Kỹ thuật Hải quan (DOCS)** | Tra cứu mã HS, kiểm tra chính sách nhập khẩu, tư vấn C/O Form E | `[Trường tìm: SLA_INTERNAL_DOCS_HS]` | Vượt thời hạn $\rightarrow$ Báo động Trưởng bộ phận Hải quan |
| **Bộ phận Vận hành Kho vận (OPS)** | Check tải trọng xe, check chỗ cont FCL, xác nhận quy cách kiện hàng | `[Trường tìm: SLA_INTERNAL_OPS_TRUCK_SPACE]` | Vượt thời hạn $\rightarrow$ Báo động Trưởng phòng Vận hành |
| **Bộ phận Kế toán Doanh nghiệp (FIN)** | Thẩm định hồ sơ công nợ, đối soát cước, duyệt phương án xuất HĐ 1 sổ | `[Trường tìm: SLA_INTERNAL_FIN_CREDIT_INVOICE]` | Vượt thời hạn $\rightarrow$ Báo động Kế toán trưởng |

---

## CHƯƠNG 2: ĐỘNG CƠ GIÁM SÁT ĐẾM NGƯỢC VÀ CƠ CHẾ LEO THANG CẢNH BÁO (AUTO-ESCALATION ENGINE)

### 2.1 Hệ thống Đồng hồ Đếm ngược (SLA Timers on CRM)
Mỗi task trên CRM gắn liền với một bộ đếm ngược thời gian thực (Real-time Countdown Timer). Màu sắc của Task tự động thay đổi theo tiến trình thời gian:
* 🟢 **XANH (An toàn):** Còn trên 50% thời hạn SLA.
* 🟡 **VÀNG (Cảnh báo cấp 1 - Sắp trễ hạn):** Kích hoạt khi đồng hồ chạm mốc `[Trường tìm: TIMER_WARNING_YELLOW]` $\rightarrow$ Hệ thống gửi Notification âm thanh nhắc nhở NVKD.
* 🟠 **CAM (Cảnh báo cấp 2 - Quá hạn cấp nhân viên):** Kích hoạt khi quá hạn mốc `[Trường tìm: TIMER_WARNING_ORANGE]` $\rightarrow$ Đổi màu đỏ trên Dashboard cá nhân, gửi cảnh báo tới Trưởng nhóm KD.
* 🔴 **ĐỎ (Cảnh báo cấp 3 - Báo động khẩn cấp):** Kích hoạt khi quá hạn mốc `[Trường tìm: TIMER_WARNING_RED]` (hoặc tắc nghẽn liên phòng ban vượt mốc `[Trường tìm: SLA_CROSS_DEPT_BOTTLENECK]`) $\rightarrow$ Kích hoạt báo động đỏ gửi Trưởng phòng Kinh doanh và Giám đốc điều hành.

---

### 2.2 Ba Tầng Cảnh báo Leo thang Tự động (The 3-Tier Escalation Protocol)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 MA TRẬN LEO THANG CẢNH BÁO TỰ ĐỘNG CỦA AI                   │
├──────────────┬────────────────────────┬─────────────────────────────────────┤
│ CẤP ĐỘ       │ MỐC KÍCH HOẠT ĐỘNG     │ HÀNH ĐỘNG HỆ THỐNG & ĐỐI TƯỢNG NHẬN │
├──────────────┼────────────────────────┼─────────────────────────────────────┤
│ 🟡 TẦNG 1    │ [Trường tìm:           │ • Bắn Pop-up nhắc nhở NVKD trên CRM │
│ (Nhắc nhở)   │  TIMER_WARNING_YELLOW] │ • Gửi tin nhắn Zalo/Telegram Bot    │
├──────────────┼────────────────────────┼─────────────────────────────────────┤
│ 🟠 TẦNG 2    │ [Trường tìm:           │ • Gửi cảnh báo SMS/Zalo cho TeamLead│
│ (Cảnh cáo)   │  TIMER_WARNING_ORANGE] │ • Trừ điểm P3 chuyên cần của NVKD   │
│              │                        │ • Task chuyển trạng thái [OVERDUE]  │
├──────────────┼────────────────────────┼─────────────────────────────────────┤
│ 🔴 TẦNG 3    │ [Trường tìm:           │ • Phát còi báo động đỏ trên CRM     │
│ (Khẩn cấp)   │  TIMER_WARNING_RED]    │ • Báo cáo trực tiếp TPKD & GDKD     │
│              │                        │ • AI kích hoạt quyền TÁI PHÂN BỔ:   │
│              │                        │   Thu hồi Lead/Task giao Sale khác  │
└──────────────┴────────────────────────┴─────────────────────────────────────┘
```

---

### 2.3 Quy trình Tháo gỡ Tắc nghẽn Liên phòng ban (Deadlock Resolution SOP)
Khi NVKD gửi yêu cầu sang bộ phận khác (DOCS/OPS/FIN) mà bị "ngâm việc":
1. **Mốc nhắc nhở lần 1:** AI gửi tin nhắn nhắc nhở người phụ trách trực tiếp của bộ phận tiếp nhận khi chạm ngưỡng tiêu chuẩn.
2. **Mốc nâng mức ưu tiên:** AI tự động nâng độ ưu tiên lên `HIGH PRIORITY` và gửi thông báo cho Trưởng bộ phận đó.
3. **Mốc kích hoạt Phiếu tắc nghẽn (`[Trường tìm: SLA_CROSS_DEPT_BOTTLENECK]`):** AI kích hoạt **Phiếu tắc nghẽn liên phòng ban (Cross-Department Bottleneck Ticket)** gửi trực tiếp cho Trưởng phòng Kinh doanh và Trưởng phòng ban liên quan để triệu tập xử lý ngay. NVKD không bị tính lỗi trễ hạn SLA nếu chứng minh được nguyên nhân chậm trễ từ khâu phối hợp nội bộ.

---

### 2.4 Khung Đánh giá Tuân thủ SLA và Chế tài Xử lý Chuyên cần (P3)

Định kỳ hàng tháng, hệ thống tự động tổng hợp **Tỷ lệ Tuân thủ SLA (SLA Compliance Rate)** của từng nhân viên kinh doanh:

$$\text{Tỷ lệ Tuân thủ SLA} = \frac{\text{Số lượng Task hoàn thành đúng hạn SLA}}{\text{Tổng số lượng Task được giao trong tháng}} \times 100\%$$

Các mốc tỷ lệ phần trăm và chế tài xử lý chuyên cần được ánh xạ động theo các trường tìm kiếm tham chiếu:

| Phân loại Hiệu suất | Mã Trường Tìm kiếm Tham chiếu | Mức Đánh giá Chuyên cần | Khung Chế tài & Khen thưởng Áp dụng |
|:---:|---|:---:|---|
| **Hạng Xuất sắc** | `[Trường tìm: GRADE_SLA_APLUS]` | **Xuất sắc (A+)** | `[Trường tìm: REWARD_GRADE_APLUS]` *(Thưởng nóng năng suất định kỳ, ưu tiên thêm Lead MKT)* |
| **Hạng Đạt chuẩn** | `[Trường tìm: GRADE_SLA_A]` | **Đạt yêu cầu (A)** | `[Trường tìm: SANCTION_GRADE_A]` *(Đạt chuẩn KPI chuyên cần, hưởng 100% lương P3)* |
| **Hạng Cảnh báo** | `[Trường tìm: GRADE_SLA_B]` | **Cần cải thiện (B)** | `[Trường tìm: SANCTION_GRADE_B]` *(Nhắc nhở văn bản, trừ % điểm P3 theo quy định)* |
| **Hạng Vi phạm** | `[Trường tìm: GRADE_SLA_C]` | **Vi phạm nghiêm trọng (C)** | `[Trường tìm: SANCTION_GRADE_C]` *(Trừ % điểm P3, cắt giảm % hạn mức nhận Lead MKT)* |
| **Hạng Kém** | `[Trường tìm: GRADE_SLA_D]` | **Kém (D)** | `[Trường tìm: SANCTION_GRADE_D]` *(Trừ 100% điểm P3, đình chỉ nhận Lead mới, họp hội đồng kỷ luật)* |

> 📌 *Các mốc tỷ lệ % và mức khấu trừ P3 chi tiết được cập nhật định kỳ tại: [`CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`](file:///d:/AI%20AGENT%20THUY/AI%20Agent%202/knowledge/sales/CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md)*

---

## CHƯƠNG 3: BỘ TỪ ĐIỂN NHẬN DIỆN TỪ KHÓA BỨC XÚC KHẨN CẤP (SALES URGENT & CRISIS KEYWORDS)

### 3.1 Cơ chế Hoạt động của AI NLP Listening Engine
Hệ thống AI Agent được tích hợp module xử lý ngôn ngữ tự nhiên (NLP) hoạt động 24/7 trên tất cả các kênh giao tiếp số của Eureka:
* Quét nội dung tin nhắn trên **Zalo OA**, **Zalo Group VIP**, **Facebook Fanpage**, **Website Livechat**.
* Quét tiêu đề và nội dung email đến trên hệ thống **Microsoft 365 Exchange** (`support@erktransport.com`, hộp thư cá nhân Sale).
* Phân tích văn bản ghi chú (Call Notes / Ticket Summary) của NVKD sau cuộc gọi.

Khi phát hiện khách hàng sử dụng các từ ngữ mang tính tiêu cực, bức xúc hoặc đe dọa, AI lập tức thực hiện 3 hành động song song trong vòng **60 giây**:
1. **Phân loại cấp độ rủi ro (L1 đến L5).**
2. **Bắn cờ đỏ (Red Flag Alert)** trực tiếp vào nhóm Zalo Quản trị Khẩn cấp và Notification CRM của Trưởng phòng KD.
3. **Tự động sinh Kịch bản Xoa dịu (De-escalation Script)** để Sale/CSKH có thể phản hồi làm dịu cơn giận của khách ngay tức thì.

---

### 3.2 Bộ Từ điển 5 Cấp độ Từ khóa Bức xúc Khẩn cấp

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 5 CẤP ĐỘ TỪ KHÓA BỨC XÚC & BÁO ĐỘNG KHỦNG HOẢNG             │
├─────────────────────────────────────────────────────────────────────────────┤
│ 🟥 CẤP 5: NGUY CƠ PHÁP LÝ & BÓC PHỐT (Kiện, công an, lừa đảo, phốt)        │
│ 🟧 CẤP 4: NGUY CƠ RỜI BỎ / MẤT DEAL (Hủy đơn, rút cọc, đổi bên khác)        │
│ 🟨 CẤP 3: HƯ HỎNG & THẤT THOÁT HÀNG HÓA (Vỡ nát, mất hàng, thiếu kiện)     │
│ 🟦 CẤP 2: THÁI ĐỘ & MẤT LIÊN LẠC (Không nghe máy, vô trách nhiệm, trốn à)  │
│ ⬜ CẤP 1: CHẬM TRỄ & SỐT RUỘT (Lâu thế, ngâm báo giá, chờ mãi)             │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### Cấp độ 1 (Mức độ Nhẹ - Phản hồi Chậm & Sốt ruột)
* **Ý nghĩa:** Khách hàng bắt đầu sốt ruột vì chờ đợi báo giá hoặc tiến độ vận chuyển quá lâu.
* **Danh mục Từ khóa nhận diện (Keywords):**
  > *"báo giá lâu thế", "chờ mãi chưa thấy", "sao lâu thế", "lâu quá em ơi", "sốt ruột quá", "ngâm báo giá à", "hỏi từ sáng", "nhắn không ai rep", "chậm chạp", "lề mề", "mãi chưa thấy hàng", "sao chưa có giá", "quá giờ hẹn rồi", "hẹn lần hẹn lượt"*
* **Hành động của AI:**
  - Bắn nhắc nhở Sale phụ trách: *"Khách hàng đang sốt ruột, hãy phản hồi nhanh chóng!"*
  - Gợi ý mẫu tin nhắn báo tiến độ xử lý ngay lập tức.

#### Cấp độ 2 (Mức độ Trung bình - Bức xúc Thái độ & Đứt gãy Liên lạc)
* **Ý nghĩa:** Khách hàng bức xúc vì gọi điện không ai nghe máy, cảm giác bị bỏ rơi hoặc không được tôn trọng.
* **Danh mục Từ khóa nhận diện (Keywords):**
  > *"sao không nghe máy", "thuê bao là sao", "gọi chục cuộc không bắt máy", "sale trốn đâu rồi", "làm ăn tắc trách", "vô trách nhiệm", "chăm sóc kém", "thái độ lồi lõm", "xem thường khách", "làm ăn như trẻ con", "bỏ rơi khách à", "không thèm trả lời"*
* **Hành động của AI:**
  - Báo động vàng tới Team Lead.
  - Tự động kiểm tra trạng thái NVKD: Nếu NVKD đang bận/nghỉ ốm $\rightarrow$ Lập tức chỉ định NVKD trực thay gọi lại ngay.

#### Cấp độ 3 (Mức độ Cao - Sự cố Hàng hóa Tổn thất & Thất lạc)
* **Ý nghĩa:** Hàng về kho bị dập nát, vỡ hỏng, thiếu kiện hoặc sai lệch nghiêm trọng so với hợp đồng.
* **Danh mục Từ khóa nhận diện (Keywords):**
  > *"vỡ hết rồi", "bẹp dúm", "hỏng nát", "ướt hết hàng", "móp méo hết", "mất hàng rồi", "thiếu mất 3 thùng", "hàng của tôi đâu", "thất lạc hàng", "giao sai hàng", "hàng biến đi đâu", "hàng nát như tương", "rách bao bì", "chảy nước", "bể nát"*
* **Hành động của AI:**
  - Gắn nhãn sự cố `DAMAGE_LOSS_INCIDENT` trên CRM.
  - Báo động đồng thời cho **NVKD + Operations Lead + Bộ phận Bồi thường**.
  - Tự động hiển thị **Checklist Hướng dẫn Khách hàng thu thập bằng chứng** (Video mở thùng A-Z, ảnh chụp mã vận đơn).

#### Cấp độ 4 (Mức độ Rất cao - Đe dọa Hủy hợp đồng & Chuyển sang Đối thủ)
* **Ý nghĩa:** Khách hàng mất kiên nhẫn, đòi hủy hợp đồng, rút tiền cọc và tuyên bố bỏ sang đơn vị vận chuyển khác.
* **Danh mục Từ khóa nhận diện (Keywords):**
  > *"hủy đơn", "hủy hợp đồng", "không đi nữa", "trả lại tiền cho tôi", "rút cọc ngay", "hoàn tiền cọc", "chuyển sang bên khác", "tìm bên khác làm", "cạch mặt bên này", "không bao giờ quay lại", "bên khác báo rẻ hơn nhiều", "thôi bỏ đi", "sang bên A làm cho nhanh"*
* **Hành động của AI:**
  - Đóng băng tiến trình hủy tự động trên hệ thống.
  - Báo động đỏ cho **Trưởng phòng Kinh doanh (TPKD)**.
  - Kích hoạt Quy trình Giữ chân Khách hàng khẩn cấp (Emergency Churn-Prevention SOP). TPKD hoặc Senior Sale phải trực tiếp gọi điện can thiệp.

#### Cấp độ 5 (Mức độ Cực kỳ nghiêm trọng - Đe dọa Pháp lý, Cơ quan Công an & Khủng hoảng Truyền thông)
* **Ý nghĩa:** Khách hàng đe dọa khởi kiện ra tòa, báo cơ quan chức năng hoặc đăng bài bóc phốt lên mạng xã hội/hội nhóm logistics.
* **Danh mục Từ khóa nhận diện (Keywords):**
  > *"lừa đảo", "chiếm đoạt tài sản", "báo công an", "khởi kiện", "ra tòa", "mời luật sư", "làm đơn tố cáo", "bóc phốt lên mạng", "đăng hội nhóm", "cho lên facebook", "báo đài", "gọi quản lý thị trường", "gian lận thương mại", "đồ lừa đảo", "làm việc với viện kiểm sát"*
* **Hành động của AI:**
  - **Báo động Khẩn cấp Cấp Công ty (Red Alert Level 5):** Gửi SMS, Call Bot và tin nhắn Telegram khẩn tới: **Giám đốc Kinh doanh (GDKD) + Trưởng phòng Pháp chế/DOCS + Ban Giám đốc**.
  - **Khóa quyền nhắn tin tùy tiện của NVKD:** Khóa chat tự do trên nhóm Zalo/email để tránh NVKD hoảng loạn phát ngôn sai sót làm trầm trọng thêm tình hình pháp lý.
  - Thành lập Tổ xử lý Khủng hoảng do đích thân Trưởng phòng/Giám đốc làm Trưởng ban.

---

### 3.3 Danh sách Đen các Cụm từ Cấm Kỵ NVKD Tuyệt Đối Không Được Dùng (Banned Phrasing)
Khi khách hàng đang bức xúc, NVKD tuyệt đối không được sử dụng các câu từ mang tính trốn tránh trách nhiệm sau đây (AI sẽ tự động quét và phạt nếu Sale gõ vào tin nhắn):

| Cụm từ NVKD BỊ CẤM NÓI | Lý do cấm | Cách diễn đạt chuẩn mực thay thế |
|---|---|---|
| ❌ *"Cái này lỗi do Hải quan/Cửa khẩu chứ bên em không biết"* | Đổ lỗi, khiến khách cảm thấy Eureka vô trách nhiệm. | ✅ *"Dạ hiện tại cửa khẩu đang tăng cường kiểm tra chuyên ngành ngẫu nhiên. Em đang trực tiếp làm việc với bộ phận hiện trường để ưu tiên thông quan sớm nhất cho mình ạ."* |
| ❌ *"Kho Trung Quốc đóng gói ẩu làm hỏng chứ bọn em vận chuyển bình thường"* | Đổ lỗi cho xưởng/kho nội bộ, làm mất uy tín chuỗi dịch vụ. | ✅ *"Em rất tiếc và hiểu cảm giác của anh/chị khi nhận hàng bị tổn thất. Em đã ghi nhận ngay hồ sơ để phối hợp với bộ phận kho bãi thẩm định và xử lý bồi thường theo đúng chính sách cho công ty mình ạ."* |
| ❌ *"Hợp đồng ghi rõ rồi, anh/chị không đọc kỹ à?"* | Thách thức, coi thường khách hàng, kích động xung đột. | ✅ *"Dạ em xin phép đối soát lại điều khoản quy định về trường hợp này để cùng tìm phương án hỗ trợ tối ưu nhất cho bên mình anh/chị nhé."* |
| ❌ *"Bên em nhiều khách lắm, không trả lời kịp"* | Biểu hiện thái độ ngạo mạn, xem nhẹ khách hàng. | ✅ *"Dạ em thành thật xin lỗi vì đã để anh/chị phải chờ đợi. Em xin phép vào việc giải quyết ngay yêu cầu của mình đây ạ."* |
| ❌ *"Thôi anh/chị muốn hủy thì tùy"* | Đuổi khách, thiếu tôn trọng đối tác kinh doanh. | ✅ *"Dạ Eureka luôn trân trọng sự hợp tác của Quý Công ty. Nếu đơn hàng này có điểm nào chưa hài lòng, em xin phép báo cáo Quản lý để đưa ra chính sách tháo gỡ thỏa đáng nhất cho mình ạ."* |

---

## CHƯƠNG 4: QUY TRÌNH XỬ LÝ KHỦNG HOẢNG CẢM XÚC VÀ KỊCH BẢN XOA DỊU KHẨN CẤP (DE-ESCALATION SOP)

### 4.1 Nguyên tắc Vàng "Hạ hỏa Khách hàng": 3 KHÔNG & 3 PHẢI

```
┌───────────────────────────────────┬───────────────────────────────────┐
│         3 NGUYÊN TẮC PHẢI         │          3 NGUYÊN TẮC KHÔNG       │
├───────────────────────────────────┼───────────────────────────────────┤
│ 1. PHẢI LẮNG NGHE & GHI NHẬN NGAY │ 1. KHÔNG ĐÔI CO, NGẮT LỜI KHÁCH   │
│    (Xác nhận cảm xúc tức thì)     │    (Dù khách đang nói gay gắt)    │
│ 2. PHẢI ĐỒNG CẢM & XIN LỖI TRẢI   │ 2. KHÔNG ĐỔ LỖI CHO KHÁCH / BÊN T3│
│    NGHIỆM (Chưa nhận lỗi pháp lý) │    (Hải quan, thời tiết, tài xế)  │
│ 3. PHẢI CÓ MỐC HẸN XỬ LÝ RÕ RÀNG  │ 3. KHÔNG TỰ Ý HỨA ĐỀN BÙ VƯỢT     │
│    (Hẹn lại kết quả xác minh)     │    THẨM QUYỀN TRƯỚC KHI XÁC MINH  │
└───────────────────────────────────┴───────────────────────────────────┘
```

---

### 4.2 Kịch bản Mẫu Phản hồi Nhanh cho Từng Nhóm Bức xúc

#### Kịch bản 1: Xoa dịu khi Khách bức xúc vì Báo giá chậm / Sốt ruột
*Gửi qua Zalo hoặc đọc qua điện thoại:*
> *"Dạ em chào anh/chị [Tên KH]! Em thành thật xin lỗi vì đã để anh/chị phải chờ đợi báo giá sốt ruột suốt từ sáng đến giờ ạ! Do lô hàng của bên mình có một số mã hàng đặc thù, em đang cùng chuyên viên hải quan rà soát thật kỹ biểu thuế và chứng nhận Form E để đảm bảo tối ưu mức thuế 0% chuẩn xác nhất cho công ty mình, tránh rủi ro phát sinh chi phí sau này.  
> Hiện tại bảng giá đã hoàn thiện được 90%, em cam kết sẽ gửi bản Báo giá chi tiết chuẩn chỉnh qua Zalo cho anh/chị trước **[Ghi rõ mốc giờ cụ thể]** ạ. Em cảm ơn anh/chị đã kiên nhẫn đồng hành cùng em!"*

#### Kịch bản 2: Xoa dịu khi Khách bức xúc vì Hàng trễ tiến độ vận chuyển
> *"Dạ em chào anh/chị [Tên KH]! Em hoàn toàn hiểu việc chậm hàng đang ảnh hưởng rất lớn đến kế hoạch sản xuất và giao hàng của công ty mình, em rất sốt ruột và đồng cảm với anh/chị ạ!  
> Em xin cập nhật ngay thông tin thực tế: Chuyến xe chở lô hàng của mình hiện đã qua cửa khẩu và đang trên cung đường về kho Hà Nội. Nguyên nhân chậm vừa qua là do phía biên giới ùn ứ kiểm hóa tăng cường. Đội ngũ vận hành của Eureka đã bố trí xe tải trung chuyển sẵn sàng tại kho, ngay khi hàng hạ bến vào chiều nay, bên em sẽ ưu tiên giao thẳng đến tận kho công ty mình trước **[Ghi rõ giờ]** mà không cần chờ gom chuyến khác. Mọi chi phí tăng cường này Eureka xin phép chịu hoàn toàn để hỗ trợ bên mình ạ!"*

#### Kịch bản 3: Xoa dịu khi Khách phát hiện Hàng hóa Vỡ hỏng / Mất mát
> *"Dạ em chào anh/chị [Tên KH]! Nhìn thấy hình ảnh kiện hàng bị móp móp/vỡ hỏng em thực sự rất xót và thành thật xin lỗi Quý Công ty vì sự cố ngoài ý muốn này ạ!  
> Anh/chị hoàn toàn yên tâm, Eureka làm việc chính ngạch 100% có hợp đồng và cam kết bảo hiểm hàng hóa rõ ràng, bên em tuyệt đối không bao giờ trốn tránh trách nhiệm đền bù.  
> Để em đẩy nhanh thủ tục bồi thường tài chính nhanh nhất cho mình theo đúng thời hạn cam kết nội bộ, em nhờ thủ kho bên mình chụp giúp em:  
> 1. Ảnh chụp toàn cảnh kiện hàng còn dán mã vận đơn Eureka.  
> 2. Video ngắn lúc khui thùng và kiểm đếm số lượng hàng bị ảnh hưởng.  
> Em đã lập hồ sơ sự cố mã số **`[CLAIM-2026-xxx]`** gửi sang Trưởng phòng Vận hành và Kế toán để ưu tiên xử lý khẩn cấp ngay bây giờ ạ!"*

#### Kịch bản 4: Can thiệp khi Khách đe dọa Hủy đơn / Rút cọc
*(Dành cho Trưởng phòng Kinh doanh hoặc Senior Sale gọi điện trực tiếp):*
> *"Kính chào anh/chị [Tên Giám đốc/Trưởng thu mua]! Em là [Họ tên] - Trưởng phòng Kinh doanh của Eureka Logistics.  
> Em nhận được báo cáo từ bạn [Tên Sale] về vướng mắc trong chuyến hàng vừa rồi của Quý Công ty và việc anh/chị đang rất thất vọng muốn dừng hợp tác. Em gọi điện trực tiếp cho anh/chị trước hết là để gửi lời xin lỗi chân thành từ phía Ban Quản lý Eureka vì trải nghiệm phục vụ chưa làm hài lòng anh/chị.  
> Eureka luôn coi Quý Doanh nghiệp là đối tác chiến lược quan trọng lâu dài, và uy tín phụng sự của Eureka trong suốt 9 năm qua không cho phép bọn em để khách hàng phải chịu bất kỳ thiệt thòi vô lý nào. Em xin phép mời anh/chị dành cho em **10 phút** để em lắng nghe toàn bộ khúc mắc và trực tiếp đưa ra giải pháp xử lý triệt để, đảm bảo lợi ích tối đa cho công ty mình trước khi anh/chị đưa ra quyết định cuối cùng được không ạ?"*

---

### 4.3 Quy trình Bàn giao lên Cấp Quản lý (Management Escalation Flow)

```
        ┌─────────────────────────────────────────────────────────────┐
        │ BƯỚC 1: PHÁT HIỆN SỰ CỐ CẤP ĐỘ 4 HOẶC CẤP ĐỘ 5              │
        │ • AI bắt trúng từ khóa khủng hoảng / Khách từ chối nói Sale │
        │ • Đổi trạng thái khách hàng sang [CRISIS_ESCALATED]          │
        └──────────────────────────────┬──────────────────────────────┘
                                       │
                                       ▼
        ┌─────────────────────────────────────────────────────────────┐
        │ BƯỚC 2: BÀN GIAO HỒ SƠ TÁC CHIẾN NHANH (TRONG 10 PHÚT)      │
        │ • NVKD xuất trích lục: Lịch sử đơn hàng, giá trị, doanh số  │
        │ • Bản ghi âm / Ảnh chụp toàn bộ đoạn chat phát sinh bức xúc │
        └──────────────────────────────┬──────────────────────────────┘
                                       │
                                       ▼
        ┌─────────────────────────────────────────────────────────────┐
        │ BƯỚC 3: QUẢN LÝ (TPKD / GDKD) TRỰC TIẾP CAN THIỆP           │
        │ • Gọi điện thoại trực tiếp hoặc đến tận văn phòng khách hàng│
        │ • Lắng nghe không ngắt lời, áp dụng nguyên tắc bồi thường   │
        └──────────────────────────────┬──────────────────────────────┘
                                       │
                                       ▼
        ┌─────────────────────────────────────────────────────────────┐
        │ BƯỚC 4: THỎA THUẬN GIẢI PHÁP & KÝ BIÊN BẢN XỬ LÝ             │
        │ • Áp dụng thẩm quyền chiết khấu / bồi thường tài chính      │
        │ • Ký biên bản giải quyết thỏa đáng, khôi phục niềm tin      │
        └──────────────────────────────┬──────────────────────────────┘
                                       │
                                       ▼
        ┌─────────────────────────────────────────────────────────────┐
        │ BƯỚC 5: HỌP RÚT KINH NGHIỆM NỘI BỘ (POST-MORTEM REVIEW)     │
        │ • Phân tích nguyên nhân gốc rễ (Root-Cause Analysis)        │
        │ • Cập nhật tiền lệ vào Risk Registry để đào tạo toàn đội ngũ│
        └─────────────────────────────────────────────────────────────┘
```

---

## CHƯƠNG 5: CƠ CHẾ TRA CỨU VÀ ĐỒNG BỘ DỮ LIỆU ĐỘNG (DYNAMIC LOOKUP & PARAMETER SYNC)

### 5.1 Nguyên tắc Phân tách: "Quy chuẩn Bất biến - Tham số Động"
Nhằm đảm bảo tính linh hoạt tối đa trong quản trị doanh nghiệp, Eureka Logistics tách biệt hoàn toàn giữa hai tầng tài liệu:
1. **Tầng Quy chế Quy trình (`SOP-SALES-07` - File này):** Đóng vai trò là khung pháp lý, logic vận hành, luồng tác nghiệp, nguyên tắc phối hợp và bộ từ điển nhận diện ngôn ngữ bất biến. File này không bị xáo trộn hay phải ban hành lại mỗi khi có sự thay đổi cơ học về con số thời gian hoặc mức thưởng phạt.
2. **Tầng Cơ sở Dữ liệu Tham số (`CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`):** Đóng vai trò là bảng giá trị thực tế chứa toàn bộ các con số thời hạn (phút, giờ, ngày) và tỷ lệ % chế tài. Ban Giám đốc có toàn quyền cập nhật, siết chặt hoặc nới lỏng các chỉ số này theo từng chiến dịch kinh doanh hàng quý/hàng năm.

### 5.2 Cơ chế Tra cứu Động trên Hệ sinh thái AI Agent CRM
* Khi một tác vụ bán hàng (Task) được khởi tạo trên CRM, hệ thống tự động gọi hàm tìm kiếm (Lookup Function) theo `Mã trường tìm kiếm (Lookup Key)` tương ứng trong file Cơ sở dữ liệu để kích hoạt bộ đếm giờ (Timer).
* Khi Ban Quản trị cập nhật thông số mới trong file `CSDL_Thong_So_Thoi_Gian_SLA_Va_Che_Tai_2026.md`, toàn bộ bộ đếm ngược và quy tắc tính điểm P3 trên CRM sẽ tự động áp dụng thông số mới cho các Task phát sinh tiếp theo mà không cần sửa đổi file quy trình này.

---

## CHƯƠNG 6: ĐIỀU KHOẢN THI HÀNH VÀ ĐO LƯỜNG HIỆU QUẢ

1. **Hiệu lực thi hành:** Quy chế này có hiệu lực kể từ ngày ban hành. Toàn bộ cán bộ nhân viên thuộc khối Kinh doanh, Vận hành, Chứng từ và Kế toán có trách nhiệm tuân thủ nghiêm ngặt.
2. **Cơ chế Đo lường Hiệu quả Hàng tuần:**
   - Trưởng phòng Kinh doanh chủ trì họp rà soát Dashboard SLA vào sáng thứ Hai hàng tuần.
   - Công khai danh sách các nhân sự đạt chuẩn SLA 100% (Vinh danh Top Speed) và các trường hợp để xảy ra vi phạm cảnh báo Cấp 2, Cấp 3.
3. **Chính sách Khen thưởng & Bảo vệ Doanh thu:**
   - Đội nhóm duy trì tỷ lệ tuân thủ SLA $\ge 98\%$ trong cả quý được thưởng Quỹ hoạt động nhóm từ Ban Giám đốc.
   - Mọi nỗ lực xử lý xoa dịu thành công các case khách hàng bức xúc Cấp 4, Cấp 5 giữ lại được hợp đồng doanh số lớn sẽ được thưởng nóng tương đương 10% giá trị hợp đồng dịch vụ giữ lại.

---

**BAN GIÁM ĐỐC EUREKA LOGISTICS**  
*(Đã ký và ban hành trên toàn hệ sinh thái)*
