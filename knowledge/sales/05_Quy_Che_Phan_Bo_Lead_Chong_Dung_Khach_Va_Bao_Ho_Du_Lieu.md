# QUY CHẾ PHÂN BỔ LEAD, CHỐNG ĐỤNG KHÁCH VÀ BẢO HỘ DỮ LIỆU KHÁCH HÀNG
## HỆ THỐNG QUẢN TRỊ DỮ LIỆU KINH DOANH — EUREKA LOGISTICS 2026

> **Mã văn bản:** SOP-SALES-05 / EUREKA-LOGISTICS-2026  
> **Đối tượng áp dụng:** Toàn bộ Nhân viên Kinh doanh (NVKD/Sale), Trưởng phòng Kinh doanh (TPKD), Marketing (MKT), Chăm sóc khách hàng (CSKH), Giám đốc Kinh doanh (GDKD)  
> **Cơ quan ban hành:** Ban Giám đốc Eureka Logistics  
> **Hiệu lực thi hành:** Từ ngày 01/01/2026 | Phiên bản: 2.0 (Tích hợp AI Agent CRM)

---

## CHƯƠNG 1: TỔNG QUAN VÀ NGUYÊN TẮC CỐT LÕI

### 1.1 Mục đích quy chế
1. **Bảo vệ tài nguyên dữ liệu công ty:** Xác lập nguyên tắc dữ liệu khách hàng (Leads, Contacts, Accounts) là tài sản độc quyền thuộc sở hữu của Công ty Cổ phần Eureka Logistics.
2. **Minh bạch hóa quyền khai thác:** Quy định rõ ràng, công bằng quyền khai thác và hưởng hoa hồng của từng Nhân viên Kinh doanh (NVKD), triệt tiêu xung đột nội bộ.
3. **Chống đụng khách tuyệt đối (Zero-Collision):** Thiết lập cơ chế kiểm soát dữ liệu tự động bằng AI, ngăn chặn tình trạng một khách hàng hỏi giá nhiều Sale để ép giá nội bộ, phá vỡ khung giá chuẩn của công ty.
4. **Tối đa hóa tốc độ chuyển đổi:** Thiết lập "Thời gian vàng" tiếp cận Lead (Golden Contact Window) từ 15 – 30 phút, đảm bảo 100% khách hàng tiềm năng được phục vụ với chất lượng cao nhất.
5. **Cơ chế thu hồi Lead ngâm (Reclamation Engine):** Tự động thu hồi và tái phân bổ các Lead không được chăm sóc hoặc không phát sinh tương tác đúng SLA, chống lãng phí ngân sách Marketing.

### 1.2 Triết lý quản trị dữ liệu
```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    TRIẾT LÝ QUẢN TRỊ DỮ LIỆU EUREKA                         │
│                                                                             │
│  "Dữ liệu khách hàng là TÀI SẢN CÔNG TY — NVKD được ỦY THÁC KHAI THÁC"      │
│  • Khách hàng giao dịch với Eureka vì Uy tín, Pháp lý chuẩn và Năng lực     │
│  • NVKD được bảo hộ độc quyền khai thác khi tuân thủ đầy đủ cam kết SLA     │
│  • Không ai được quyền 'ôm khách' mà không phục vụ                          │
│  • AI CRM tự động phân luồng, giám sát tính trung thực và ngăn chặn gian lận│
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## CHƯƠNG 2: TIÊU CHUẨN ĐỊNH DANH & XÁC LẬP QUYỀN SỞ HỮU (DATA OWNERSHIP)

### 2.1 Bốn khóa định danh dữ liệu duy nhất (Unique Identity Keys)
Hệ thống AI CRM Eureka quản lý và đối soát dữ liệu khách hàng dựa trên 4 trường thông tin bắt buộc:

| Khóa định danh | Mức độ ưu tiên | Ý nghĩa pháp lý & vận hành |
|---|:---:|---|
| **1. Mã số thuế (MST) Doanh nghiệp** | **Cấp 1 (Tối cao)** | Định danh pháp nhân kinh doanh chính thức. Bắt buộc 100% khi lên Báo giá chính thức và Hợp đồng xuất hóa đơn 1 sổ. Một MST chỉ thuộc sở hữu của 01 NVKD duy nhất tại một thời điểm. |
| **2. Số điện thoại (SĐT / Hotline KH)** | **Cấp 2** | Định danh người liên hệ chính (Contact Person). Kiểm tra tự động trên CRM ngay khi phát sinh tin nhắn, cuộc gọi hoặc form đăng ký. |
| **3. Zalo UID / Facebook PSID** | **Cấp 3** | Định danh kênh chat trực tiếp qua Zalo OA, Fanpage hoặc Chatbot. Tự động liên kết với SĐT khi khách hàng cung cấp. |
| **4. Tên Công ty & Địa chỉ Kho nhận** | **Cấp 4** | Dùng để đối soát chéo (Fuzzy Matching) trong trường hợp khách hàng sử dụng nhiều số điện thoại cá nhân khác nhau để liên hệ. |

### 2.2 Phân loại nguồn gốc Lead (Lead Sources)
Mọi Lead trên hệ thống CRM đều được phân loại rõ nguồn gốc để xác định quyền lợi và cơ chế bảo hộ:

1. **`MKT_NEW` (Lead Marketing mới):** 
   - Khách hàng để lại thông tin qua các kênh truyền thông của Eureka (Facebook Ads, Google Search, TikTok, Website Form, Zalo OA).
   - Thuộc tài sản chung của công ty, được AI tự động phân bổ theo thuật toán Round-Robin.
2. **`SALE_SELF` (Lead NVKD tự khai thác):** 
   - Do NVKD chủ động tìm kiếm, đi thị trường, tham gia hội thảo, gọi điện lạnh (Cold-call) hoặc phát triển từ mối quan hệ cá nhân.
   - NVKD nhập dữ liệu hợp lệ lên CRM trước khi khách hàng có bất kỳ tương tác nào với kênh công ty $\rightarrow$ NVKD sở hữu độc quyền.
3. **`REFERRAL` (Lead giới thiệu):** 
   - Khách hàng cũ giới thiệu đối tác mới cho NVKD đang chăm sóc. NVKD ghi nhận thông tin và được cấp quyền sở hữu.
4. **`MKT_RECYCLE` & `RESALE` (Lead tái sinh):** 
   - Khách hàng cũ đã ngưng giao dịch trên 30 ngày (chuyển về kho chung L3/L4) hoặc Lead MKT bị thu hồi do Sale cũ không chăm sóc, được kích hoạt lại bởi chiến dịch Remarketing hoặc phân bổ lại cho Sale mới.

### 2.3 Nguyên tắc xác lập quyền sở hữu (Account Ownership Rules)
* **Nguyên tắc "First-Touch / First-Log":** NVKD nào cập nhật thông tin định danh hợp lệ (SĐT/MST) của khách hàng lên CRM trước với đầy đủ ghi chú nhu cầu (Activity Log) thì được công nhận quyền sở hữu Lead đó.
* **Quyền lợi đi kèm:** NVKD sở hữu Lead (Account Owner) có quyền độc quyền tư vấn, báo giá, chốt hợp đồng và hưởng 100% chính sách hoa hồng/lương hiệu quả (P3) cho tất cả các lô hàng phát sinh từ Account đó trong thời gian được bảo hộ.
* **Thời hạn bảo hộ mặc định:**
  - **Lead đang chăm sóc (L0 - Mới & L1 - Đã báo giá):** Bảo hộ tối đa **30 ngày**. Nếu sau 30 ngày không phát sinh đơn hàng (chưa chuyển sang L2), hệ thống tự động xem xét tái phân bổ hoặc chuyển về kho chung.
  - **Khách hàng hiện hữu (L2 - Đang có đơn hàng):** Bảo hộ liên tục **30 ngày** tính từ ngày phát sinh lô hàng gần nhất (`last_order_at`). Chỉ cần khách tiếp tục gửi hàng đều đặn, quyền sở hữu của Sale được duy trì vĩnh viễn.

---

## CHƯƠNG 3: CƠ CHẾ CHỐNG ĐỤNG CỬA NGÕ (ZERO-COLLISION BY DESIGN)

### 3.1 Bản chất của cơ chế "Zero-Collision"
> **Lưu ý cốt lõi:**  
> Trong hệ thống AI CRM của Eureka Logistics, **nguyên tắc cơ bản nhất là "Chống đụng ngay từ cửa ngõ"**.  
> Khi một khách hàng (đã được định danh bằng SĐT, Zalo hoặc MST) thuộc quyền sở hữu của Sale A, **mọi yêu cầu hỏi giá hoặc tương tác mới từ khách hàng này đều được AI tự động điều hướng thẳng về cho Sale A**.  
> Hệ thống **tuyệt đối KHÔNG phân bổ Lead đó cho Sale B**, đồng thời **khóa quyền tạo Báo giá của tất cả NVKD khác** đối với Account này.

### 3.2 Sơ đồ Luồng Điều Hướng Cửa Ngõ Tự Động (Auto-Routing Workflow)

```
                       KHÁCH HÀNG LIÊN HỆ
           (Hotline, Fanpage, Zalo OA, Website, Chat)
                              │
                              ▼
                 AI CRM ĐỐI SOÁT DỮ LIỆU TỰ ĐỘNG
              (Quét SĐT, Zalo UID, Email, Tên/MST)
                              │
               ┌──────────────┴──────────────┐
               ▼                             ▼
       [ĐÃ TỒN TẠI TRÊN CRM]           [LEAD MỚI 100%]
               │                             │
    ┌──────────┴──────────┐                  ▼
    ▼                     ▼           CHUYỂN VÀO ENGINE
[ĐANG CÓ OWNER]     [TRONG PUBLIC POOL] PHÂN BỔ ROUND-ROBIN
(Thuộc Sale A)       (L3/L4 chưa ai nhận) (Xem Chương 4)
    │                     │
    ▼                     ▼
AI TỰ ĐỘNG:         AI GỢI Ý ASSIGN:
1. Chuyển ticket/tin  1. Kiểm tra lịch sử
   nhắn về Sale A        cũ (nếu có)
2. Gửi thông báo Push 2. Phân bổ cho Sale
   cho Sale A xử lý      mới theo năng lực
3. KHÓA TẤT CẢ SALE
   KHÁC tạo báo giá!
```

### 3.3 Quy tắc xử lý khi khách hàng chủ động tìm đến Sale khác (Sale B)
Trong trường hợp khách hàng bỏ qua kênh chính thống và chủ động nhắn tin riêng cho Sale B:
1. **Khi Sale B nhập SĐT của khách vào CRM để tạo Lead:**
   - Hệ thống lập tức hiện thông báo cảnh báo màu đỏ:
     > *"⚠️ KHÁCH HÀNG ĐÃ TỒN TẠI: Khách hàng [Tên KH] (SĐT: 0912xxx) hiện đang được phụ trách bởi NVKD [Sale A] (Phòng KD 1). Trạng thái: L1 - Đang đàm phán báo giá."*
   - Nút `[Tạo Báo Giá]` trên tài khoản của Sale B bị vô hiệu hóa (Disabled).
2. **Nghĩa vụ của Sale B:**
   - Tuyệt đối **không được tự ý báo giá riêng** bằng tin nhắn cá nhân, không cung cấp bảng giá cước hoặc bất kỳ mức chiết khấu nào.
   - Trả lời lịch sự theo kịch bản chuẩn:  
     *"Dạ chào anh/chị, em kiểm tra trên hệ thống điều phối của Eureka thì hồ sơ và yêu cầu vận chuyển của công ty mình hiện đang được chuyên viên [Tên Sale A] trực tiếp phụ trách theo dõi để đảm bảo chính sách giá tối ưu nhất. Em xin phép chuyển nhanh yêu cầu/ghi chú này của anh/chị sang bạn [Sale A] để bạn liên hệ phản hồi hỗ trợ mình ngay trong 10 phút tới nhé ạ!"*
   - Ấn nút `[Báo Tương Tác Về Cho Owner]` trên CRM để hệ thống bắn thông báo cho Sale A.

---

## CHƯƠNG 4: QUY TRÌNH PHÂN BỔ LEAD TỰ ĐỘNG (AI AUTO-ALLOCATION ENGINE)

### 4.1 Thuật toán phân bổ Round-Robin thông minh (Smart Round-Robin)
Đối với các Lead Marketing mới (`MKT_NEW`) hoặc Lead vãng lai chưa có chủ sở hữu, AI CRM sẽ tự động điều phối theo 4 tiêu chí lọc tuần tự:

```
BƯỚC 1: LỌC THEO NĂNG LỰC TUYẾN & NGÀNH HÀNG (Line & Commodity Matching)
├── Tuyến vận tải: Line bộ Bằng Tường/Đông Hưng vs Line biển Hải Phòng/Cát Lái vs FCL chuyên tuyến
└── Loại hàng: Hàng thông thường vs Hàng nhạy cảm/Kiểm tra chuyên ngành (pin, máy cũ, hóa chất, mỹ phẩm)
    ↓
BƯỚC 2: KIỂM TRA HẠN MỨC SỨC CHỨA (Capacity Limits Check)
└── Chỉ phân bổ cho NVKD chưa chạm trần tải trọng (Active Leads < Max Capacity)
    ↓
BƯỚC 3: ƯU TIÊN NVKD CÓ ĐIỂM CHUYỂN ĐỔI CAO (Conversion Rate & Quality Score)
└── NVKD có tỷ lệ chốt đơn (L0 → L2) cao và điểm SLA phản hồi tốt trong tháng
    ↓
BƯỚC 4: ROUND-ROBIN XOAY VÒNG CÂN BẰNG
└── Phân bổ đều cho các NVKD đủ điều kiện, đảm bảo không ai lệch quá 150% trung bình đội ngũ
```

### 4.2 Bảng hạn mức sức chứa NVKD đồng đều giữa các cấp bậc (Uniform Capacity Limits Matrix)

> **NGUYÊN TẮC BÌNH ĐẲNG CƠ HỘI & CHẤT LƯỢNG CHĂM SÓC:**  
> Hệ thống áp dụng **HẠN MỨC SỨC CHỨA ĐỒNG ĐỀU Ở TẤT CẢ CÁC CẤP BẬC** (Không phân biệt thâm niên Junior, Regular hay Senior):  
> 1. **Bình đẳng cơ hội nhận Lead:** Mọi NVKD đều có thời gian làm việc như nhau (8h/ngày) và có quyền bình đẳng tuyệt đối trong việc tiếp cận nguồn Lead Marketing để phát triển doanh số.  
> 2. **Kiểm soát chất lượng SLA đồng nhất:** Khống chế đồng đều mức trần **25 Active Leads (L0/L1)** và **20 Deals mở** để đảm bảo NVKD không bao giờ bị quá tải, luôn duy trì tốc độ phản hồi trong "Khung giờ vàng" 15–30 phút.  
> 3. **Triệt tiêu hiện tượng ôm Lead ngâm:** Ngăn chặn tình trạng Sale thâm niên ôm quá nhiều Lead (35–40 lead) nhưng chăm sóc hời hợt làm lãng phí ngân sách Marketing, trong khi Sale mới lại thiếu Lead để gọi.

| Cấp bậc NVKD | Số Lead Đang Chăm Sóc Tối Đa (Max Active Leads - L0/L1) | Số Cơ Hội / Deal Mở Tối Đa (Max Active Opps) | Điều kiện khi Chạm Trần (Full Capacity) |
|---|:---:|:---:|---|
| **Junior Sale** (Mới vào / Dưới 6 tháng) | **25 leads** | **20 deals** | AI tạm dừng cấp Lead MKT mới cho đến khi NVKD xử lý dứt điểm (chuyển đổi thành công sang L2 hoặc đóng trạng thái reject sang L3). Lead mới sẽ tự động chuyển lượt cho NVKD khác còn sức chứa. |
| **Regular Sale** (Từ 6 – 18 tháng) | **25 leads** | **20 deals** | Áp dụng đồng đều như nhau. Hệ thống tự động chuyển lượt nhận sang Sale tiếp theo khi chạm trần 25 leads. |
| **Senior Sale** (Trên 18 tháng) | **25 leads** | **20 deals** | Áp dụng đồng đều như nhau. Đảm bảo chất lượng chăm sóc chuyên sâu, không ôm đồm số lượng. |
| **Trưởng nhóm / TPKD** (Nếu có tham gia nhận Lead) | **25 leads** | **20 deals** | Áp dụng đồng đều theo hạn mức chuẩn của hệ thống. |

### 4.3 "Thời gian vàng" tiếp cận Lead (Golden Contact Window)
Tốc độ phản hồi quyết định 70% khả năng chốt sale trong ngành Logistics. Eureka quy định khung thời gian tiếp cận bắt buộc:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 KHUNG GIỜ VÀNG TIẾP CẬN LEAD (SLA TIẾP NHẬN)                 │
│                                                                             │
│  🔥 HOTLINE / ZALO INBOUND:        PHẢN HỒI TRONG VÒNG ≤ 15 PHÚT            │
│  📩 LEAD FORM MARKETING (MKT):     GỌI ĐIỆN / CHAT TRONG VÒNG ≤ 30 PHÚT     │
│  ⚠️ GIỚI HẠN TỐI ĐA TRONG NGÀY:    KHÔNG QUÁ 2 GIỜ LÀM VIỆC                 │
│                                                                             │
│  * Lưu ý: Ngoài giờ hành chính (sau 18h hoặc Chủ nhật): Phải gửi tin nhắn   │
│    chào hỏi tự động qua Zalo/SMS trong 5 phút và gọi lại trước 8h30 sáng hôm sau!│
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## CHƯƠNG 5: QUY TẮC PHÂN XỬ ĐỤNG ĐỘ NGOẠI LỆ (ANTI-COLLISION PROTOCOL FOR EDGE CASES)

### 5.1 Giải mã: Vì sao vẫn có tình huống "1 Khách hàng hỏi giá 2 Sale trong 48h"?
Mặc dù hệ thống đã có bộ lọc chặn theo Số điện thoại cá nhân (Chương 3), nhưng trong thực tế kinh doanh B2B Logistics, hiện tượng đụng độ khách hàng vẫn xảy ra do **4 TRƯỜNG HỢP NGOẠI LỆ (EDGE CASES)**:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      4 TÌNH HUỐNG ĐỤNG KHÁCH NGOẠI LỆ                       │
│                                                                             │
│  1. ĐA ĐẦU MỐI DOANH NGHIỆP (Multi-Contact Enterprise) — Phổ biến nhất:     │
│     • Giám đốc dùng SĐT 1 nhắn Sale A hỏi cước đường biển/bộ.               │
│     • Kế toán hoặc Nhân viên Thu mua dùng SĐT 2 nhắn Sale B hỏi cước.       │
│     • AI ban đầu ghi nhận 2 SĐT khác nhau nên tạo 2 Lead độc lập.           │
│     → Đụng độ chỉ phát hiện khi cả 2 Sale cùng nhập MÃ SỐ THUẾ (MST) để tạo  │
│       báo giá chính thức hoặc soạn hợp đồng pháp nhân 1 sổ!                 │
│                                                                             │
│  2. KHÁCH DÙNG SIM PHỤ / NICK ZALO KHÁC ĐỂ ÉP GIÁ CHÉO:                    │
│     • Khách đã nhận báo giá của Sale A nhưng muốn khảo giá thêm để ép giá.   │
│     • Khách lấy số điện thoại phụ nhắn Sale B: "Báo giá cho anh lô hàng X...".│
│     • Mục đích: Lấy 2 báo giá của cùng Eureka ra ép Sale A hạ giá.           │
│                                                                             │
│  3. TRANH CHẤP LEAD TÁI PHÂN BỔ (Expired / Recycled Lead):                 │
│     • Sale A để Lead quá hạn 30 ngày không có đơn, AI thu hồi về Public Pool.│
│     • Hệ thống cấp Lead cho Sale B. Sale B vừa liên hệ thì Sale A khiếu nại  │
│       là "vẫn đang tương tác offline qua điện thoại cá nhân".               │
│                                                                             │
│  4. SALE CỐ TÌNH LÁCH HỆ THỐNG ĐỂ GIỮ KHÁCH (Bypass Trick):                │
│     • Sale cố ý gõ sai 1 chữ số điện thoại hoặc viết tắt tên công ty để CRM  │
│       không quét trùng lúc nhập Lead thô.                                   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Cơ chế Kích hoạt Báo động Đụng độ Tự động (Collision Trigger Engine)
Hệ thống AI tự động giám sát liên tục 24/7. Khi xảy ra một trong các điều kiện sau:
* **Trigger 1 (Trùng MST Doanh nghiệp):** Hai Sale khác nhau cùng phát hành Báo giá hoặc tạo Đơn hàng cho **cùng 01 Mã số thuế (MST)** trong vòng **48 giờ**.
* **Trigger 2 (Trùng Tên Doanh nghiệp & Địa chỉ kho):** Thuật toán so khớp văn bản (Text Matching $\ge 90\%$) phát hiện 2 đơn hàng có cùng tên pháp nhân hoặc chung địa chỉ kho nhận hàng tại Việt Nam.
* **Trigger 3 (Trùng Vận đơn / Mã kiện hàng):** Hai Sale cùng tra cứu hoặc nhập trùng Mã vận đơn nội địa Trung Quốc (Waybill) hoặc thông tin nhà xưởng cung cấp bên Trung Quốc.

### 5.3 Quy trình Phân xử 4 Bước trong vòng 02 Giờ Làm Việc (4-Step Arbitration SOP)

```
                       PHÁT HIỆN TRÙNG MST / ĐỤNG ĐỘ
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │ BƯỚC 1: KHÓA BÁO GIÁ TỰ ĐỘNG & BẢO VỆ MẶT BẰNG GIÁ     │
        │ • AI lập tức KHÓA TẠM THỜI Báo giá thứ 2 phát sinh      │
        │ • Cảnh báo cả 2 Sale: "PHÁT HIỆN TRÙNG PHÁP NHÂN KHÁCH" │
        │ • TUYỆT ĐỐI KHÔNG BÁO GIÁ THẤP HƠN ĐỂ PHÁ GIÁ NỘI BỘ    │
        └────────────────────────────┬────────────────────────────┘
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │ BƯỚC 2: BẮN THÔNG BÁO KHẨN CẤP TỚI TRƯỞNG PHÒNG KD      │
        │ • Hệ thống gửi cảnh báo Telegram/Zalo & Ticket CRM      │
        │ • Bật đồng hồ đếm ngược SLA: PHÂN XỬ TRONG 2 GIỜ        │
        │ • Đính kèm dữ liệu đối soát: Thời điểm nhập, Call log,  │
        │   nội dung chat và lịch sử báo giá của Sale A & Sale B. │
        └────────────────────────────┬────────────────────────────┘
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │ BƯỚC 3: TPKD ĐỐI SOÁT THEO NGUYÊN TẮC BẰNG CHỨNG HỢP LỆ │
        │ • Ưu tiên 1: Ai có tương tác hợp lệ sớm hơn (First-Log) │
        │ • Ưu tiên 2: Ai làm việc trực tiếp với Người có thẩm    │
        │   quyền quyết định (Chủ hàng / Giám đốc / Trưởng thu mua)│
        │ • Ưu tiên 3: Chất lượng tư vấn (đã làm phương án CIF/   │
        │   DAP, check mã HS, tư vấn thuế chuyên sâu)             │
        └────────────────────────────┬────────────────────────────┘
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │ BƯỚC 4: BAN HÀNH PHÁN QUYẾT & GỘP DỮ LIỆU (MERGE LEAD) │
        │ • TPKD chỉ định 01 Sale CHÍNH THỨC phụ trách            │
        │ • Hủy báo giá trùng, AI gộp 2 Contact về 1 Account MST  │
        │ • NVKD được chỉ định liên hệ thống nhất 1 báo giá chuẩn │
        │ • Ghi nhận giải quyết trong vòng ≤ 2 giờ làm việc       │
        └─────────────────────────────────────────────────────────┘
```

### 5.4 Bảng tiêu chí phân định quyền ưu tiên của Trưởng phòng Kinh doanh

| Trường hợp cụ thể | Tiêu chí phân xử | Phán quyết quy chuẩn |
|---|---|---|
| **TH 1: Giám đốc hỏi Sale A, Nhân viên hỏi Sale B (cùng 1 công ty)** | Xác định đầu mối có quyền quyết định thanh toán và ký hợp đồng. | Ưu tiên Sale đang làm việc với Giám đốc/Người ký hợp đồng. Sale còn lại có trách nhiệm bàn giao toàn bộ ghi chú nhu cầu của nhân viên thu mua để gộp vào hồ sơ chung. |
| **TH 2: Khách dùng SĐT phụ khảo giá chéo nhằm ép giảm cước** | Đối chiếu thời điểm phát sinh tương tác đầu tiên trên CRM. | Công nhận quyền sở hữu cho Sale đầu tiên (Sale A). Khóa báo giá của Sale B. **Giữ nguyên mức giá của Sale A**, nghiêm cấm việc Sale B giảm giá để tranh khách. |
| **TH 3: Tranh chấp Lead tái phân bổ (Sale cũ khiếu nại Sale mới)** | Kiểm tra lịch sử ghi chép CRM (Activity Log) trong 30 ngày qua. | - Nếu Sale cũ **KHÔNG CÓ** log cuộc gọi/tin nhắn trên CRM trong 30 ngày: Bác khiếu nại, quyền sở hữu thuộc về Sale mới (Sale B).<br>- Nếu Sale cũ chứng minh được hợp đồng đang soạn thảo dở dang: Trả về Sale cũ nhưng phạt nhắc nhở vì không cập nhật CRM. |
| **TH 4: Cả 2 Sale cùng chăm sóc nhiệt tình, mức độ đóng góp ngang nhau** | Đánh giá thiện chí hợp tác nội bộ. | TPKD hòa giải: Cho phép 2 Sale phối hợp chăm sóc (Co-working deal), chia tỷ lệ doanh số/hoa hồng (Ví dụ: 50% - 50% hoặc 70% - 30% cho đơn đầu tiên) nếu cả hai đồng thuận. |

---

## CHƯƠNG 6: QUY CHẾ BẢO HỘ, THEO DÕI VÀ THU HỒI LEAD NGÂM (RECLAMATION ENGINE)

### 6.1 Chu kỳ vòng đời của Lead trên hệ thống CRM
Lead trong hệ thống Eureka trải qua các trạng thái chuẩn hóa:

```
[L0: MỚI TIẾP NHẬN] ──(Tạo báo giá)──► [L1: ĐANG BÁO GIÁ] ──(Có đơn hàng đầu)──► [L2: KHÁCH HÀNG ACTIVE]
        │                                      │                                         │
 (Không tương tác                        (Từ chối/Im lặng                          (30 ngày không
   quá 24h - 72h)                          quá 30 ngày)                              phát sinh đơn)
        │                                      │                                         │
        ▼                                      ▼                                         ▼
[THU HỒI VỀ POOL]                      [L3: TẠM DỪNG / POOL] ◄───────────────────────────┘
                                               │
                                       (Quá 7 ngày không giữ)
                                               │
                                               ▼
                                      [L4: RESALE POOL / MKT]
```

### 6.2 SLA Ghi nhận Tương tác (CRM Activity Log SLA)
Để được công nhận quyền bảo hộ, NVKD có nghĩa vụ chứng minh mình đang thực sự chăm sóc khách hàng thông qua hệ thống CRM:
* **Quy tắc 24h:** Mọi cuộc gọi, tin nhắn Zalo, buổi gặp gỡ trực tiếp hoặc báo giá gửi khách bắt buộc phải được ghi chú (`Activity Note` / `Call Log`) lên CRM trong vòng **24 giờ**.
* **Hình thức xác thực:** Đính kèm ảnh chụp màn hình Zalo, file ghi âm cuộc gọi (nếu dùng tổng đài Cloud) hoặc file Báo giá PDF tạo từ hệ thống.
* **Chế tài vi phạm SLA:** Nếu quá 24h kể từ khi nhận Lead mà không có bất kỳ ghi nhận tương tác nào $\rightarrow$ AI tự động phát cảnh báo nhắc nhở lần 1.

### 6.3 Quy chế Thu hồi Tự động (Lead Reclamation Engine)
Hệ thống AI tự động quét dữ liệu mỗi ngày vào lúc **08:00** và **14:00** để thực hiện thu hồi Lead theo các mốc:

| Thời gian không tương tác | Cấp độ xử lý | Hành động tự động của Hệ thống |
|:---:|:---:|---|
| **Sau 24 giờ** kể từ khi nhận Lead mới (L0) | **Cảnh báo lần 1 (Warning)** | AI gửi thông báo Push qua App/Zalo cho NVKD và thông báo tới TPKD: *"Lead [Tên KH] chưa được liên hệ sau 24h. Hạn chót còn 24h để cập nhật tương tác."* |
| **Sau 48 giờ** | **Cảnh báo khẩn cấp (Escalation)** | Gửi cảnh báo đỏ trực tiếp cho TPKD. NVKD bị trừ 2 điểm thi đua trong tuần. |
| **Sau 72 giờ** (3 ngày) | **TỰ ĐỘNG THU HỒI (Auto-Reclaim)** | **AI tự động gỡ bỏ quyền sở hữu của NVKD (`assigned_to = NULL`).** Chuyển Lead về Kho chung (Public Pool) và phân bổ ngay cho Sale khác có năng lực tốt hơn. NVKD bị khóa nhận Lead Marketing trong 03 ngày tiếp theo. |
| **Sau 30 ngày** ở trạng thái L1 (Báo giá nhưng không phát sinh đơn) | **Chuyển về Kho L3 (Recycle)** | Hệ thống tự động chuyển Lead sang trạng thái `L3 - Tạm dừng`. NVKD có 07 ngày để xác nhận tiếp tục chăm sóc (kèm cam kết ngày chốt). Nếu không xác nhận $\rightarrow$ Lead trở thành tài sản chung để Marketing chạy Remarketing. |

### 6.4 Quy chế bảo hộ Khách hàng cũ quay lại (180-Day Rule)
* Nếu một khách hàng cũ (đã từng có đơn hàng L2) tạm ngưng nhập hàng và chuyển sang trạng thái L3, sau đó khách hàng chủ động liên hệ lại với Eureka trong vòng **180 ngày (06 tháng)** kể từ đơn hàng cuối:
  - **Quyền ưu tiên số 1:** Thuộc về NVKD cũ đã từng chăm sóc khách hàng đó (với điều kiện NVKD cũ vẫn đang làm việc tại công ty và có tỷ lệ hoàn thành KPI tối thiểu $\ge 80\%$).
  - **Nếu quá 180 ngày (trên 6 tháng):** Khách hàng được coi là Lead mới 100%, quyền sở hữu thuộc về người tiếp cận hoặc được phân bổ lại theo quy trình mới.

---

## CHƯƠNG 7: QUY TRÌNH BÀN GIAO KHÁCH HÀNG KHI LUÂN CHUYỂN HOẶC NGHỈ VIỆC

### 7.1 Nguyên tắc bàn giao
Khi NVKD chuyển bộ phận, chuyển chi nhánh, thăng chức, hạ cấp hoặc chấm dứt hợp đồng lao động tại Eureka Logistics:
1. **Tuyệt đối không sở hữu cá nhân:** NVKD không được phép sao chép, trích xuất (Export Excel/CSV), chuyển tiếp danh bạ hoặc lưu trữ riêng thông tin khách hàng ra ngoài thiết bị/hệ thống công ty.
2. **Bàn giao nguyên trạng:** Bàn giao toàn bộ danh sách khách hàng (L0, L1, L2, L3) kèm đầy đủ lịch sử tư vấn, đặc thù mặt hàng, biểu giá đã báo, công nợ hiện tại và thông tin người quyết định.
3. **Thời hạn hoàn tất bàn giao:** Tối thiểu **15 ngày làm việc** trước ngày làm việc cuối cùng đối với nhân viên nghỉ việc.

### 7.2 Quy trình Bàn giao 3 Bên chuẩn hóa (3-Party Handover Workflow)

```
BƯỚC 1: TRÍCH XUẤT HỒ SƠ BÀN GIAO TRÊN CRM
└── TPKD cùng Nhân sự (HR) trích xuất toàn bộ danh mục Accounts đang gắn mã NVKD bàn giao
    ↓
BƯỚC 2: LẬP BIÊN BẢN BÀN GIAO CHI TIẾT
└── Phân loại khách hàng: Nhóm VIP/Thường xuyên (L2), Nhóm đang báo giá (L1), Nhóm tiềm năng (L0)
└── Ghi rõ các cam kết dịch vụ đang dở dang và các vấn đề cần lưu ý đặc biệt
    ↓
BƯỚC 3: HỌP KÝ XÁC NHẬN 3 BÊN
└── 1. NVKD bàn giao (Người rời vị trí)
└── 2. NVKD nhận bàn giao (Người kế thừa)
└── 3. Trưởng phòng Kinh doanh / Giám đốc Kinh doanh (Người giám sát & phê duyệt)
    ↓
BƯỚC 4: THỰC HIỆN RE-ASSIGN TRÊN HỆ THỐNG & LIÊN HỆ KHÁCH HÀNG
└── IT/Admin đổi Owner trên CRM sang NVKD mới
└── NVKD mới cùng NVKD cũ gửi thông báo chính thức (qua Email/Zalo) giới thiệu nhân sự phụ trách mới
```

### 7.3 Cam kết bảo mật và Chống lôi kéo khách hàng (Non-Solicitation & NDA)
* Toàn bộ NVKD khi ký Hợp đồng lao động đều ký kèm **Bản cam kết bảo mật thông tin (NDA) và Thỏa thuận không cạnh tranh / không lôi kéo khách hàng**.
* Trong vòng **12 tháng** kể từ ngày nghỉ việc, cựu NVKD tuyệt đối không được phép:
  - Tiếp cận, lôi kéo, chào dịch vụ vận chuyển hoặc môi giới dịch vụ cho bất kỳ khách hàng nào đã từng phát sinh đơn hàng hoặc nhận báo giá tại Eureka trong thời gian làm việc.
  - Sử dụng thông tin nguồn hàng, giá vốn, quy trình nội bộ của Eureka để trục lợi cá nhân.
* Mọi hành vi vi phạm sẽ bị xử lý nghiêm minh theo quy định của Pháp luật Việt Nam, phong tỏa quyền lợi tài chính còn lại và khởi kiện bồi thường thiệt hại kinh tế.

---

## CHƯƠNG 8: CHẾ TÀI XỬ LÝ VI PHẠM, GIAN LẬN VÀ LẤN RANH DỮ LIỆU

Nhằm duy trì môi trường kinh doanh minh bạch, đoàn kết và bảo vệ tối đa lợi ích của khách hàng, Eureka áp dụng khung chế tài nghiêm khắc đối với các hành vi gian lận dữ liệu:

| Hành vi vi phạm | Mức độ nghiêm trọng | Hình thức xử lý kỷ luật & Chế tài tài chính |
|---|:---:|---|
| **1. Chậm trễ tiếp cận Lead MKT quá SLA (Sau 24h không tương tác)** | Nhẹ | - Nhắc nhở bằng văn bản.<br>- Tự động thu hồi Lead sau 72h.<br>- Trừ **50.000 VNĐ - 100.000 VNĐ** vào quỹ thi đua/lead ngâm. |
| **2. Cố tình nhập sai SĐT, viết tắt tên cty để ôm khách / lách check trùng** | Nghiêm trọng | - Tước quyền sở hữu Lead ngay lập tức, chuyển cho Sale khác.<br>- Phạt **500.000 VNĐ / vụ việc**.<br>- Cắt quyền nhận Lead Marketing mới trong **14 ngày**. |
| **3. Cố tình chào giá phá giá hoặc tranh cướp khách hàng đã có Owner** | Rất nghiêm trọng | - Hủy toàn bộ hoa hồng phát sinh từ đơn hàng tranh chấp.<br>- Thu hồi khách hàng trả về cho Owner chính thức.<br>- Phạt **1.000.000 VNĐ - 2.000.000 VNĐ**.<br>- Hạ bậc thi đua tháng, cắt quyền nhận Lead MKT trong **30 ngày**. |
| **4. Tiếp tục lén lút liên hệ, chào cước khách hàng đã bàn giao** | Rất nghiêm trọng | - Khiển trách toàn công ty.<br>- Phạt trừ **100% lương hiệu quả (P3)** của tháng xảy ra vi phạm.<br>- Xem xét đình chỉ công tác 14 ngày. |
| **5. Trích xuất, sao chép, làm lộ hoặc chuyển dữ liệu khách hàng cho bên ngoài** | Cực kỳ nghiêm trọng (Vi phạm pháp luật) | - **SA THẢI NGAY LẬP TỨC** theo luật lao động.<br>- Thu hồi toàn bộ lương, thưởng, hoa hồng chưa chi trả.<br>- Yêu cầu bồi thường toàn bộ thiệt hại kinh tế ước tính.<br>- Chuyển hồ sơ sang Cơ quan Điều tra / Tòa án có thẩm quyền để xử lý hình sự về hành vi xâm phạm bí mật kinh doanh. |

---

## CHƯƠNG 9: HỆ THỐNG THÔNG SỐ CẤU HÌNH KỸ THUẬT (SYSTEM CONFIGURATION)

Các thông số cấu hình dưới đây được nạp trực tiếp vào mã nguồn của **AI Agent CRM Eureka (`lead-config.json`)** để tự động kích hoạt các luồng nghiệp vụ:

```json
{
  "config_version": "2026.1",
  "lead_capacity": {
    "uniform_policy": "EQUAL_ACROSS_ALL_RANKS",
    "junior": { "max_active_leads": 25, "max_active_opps": 20 },
    "regular": { "max_active_leads": 25, "max_active_opps": 20 },
    "senior": { "max_active_leads": 25, "max_active_opps": 20 },
    "team_leader": { "max_active_leads": 25, "max_active_opps": 20 }
  },
  "sla_thresholds": {
    "golden_window_hotline_minutes": 15,
    "golden_window_marketing_minutes": 30,
    "max_first_contact_hours": 2,
    "crm_activity_log_hours": 24,
    "lead_reclaim_warning_hours": 24,
    "lead_reclaim_auto_reassign_hours": 72,
    "recycle_stagnant_days": 30,
    "account_protection_history_days": 180
  },
  "anti_collision": {
    "deduplication_keys": ["tax_id", "phone_number", "zalo_uid", "company_name_normalized"],
    "collision_detection_window_hours": 48,
    "arbitration_sla_hours": 2,
    "action_on_duplicate_quote": "LOCK_SECOND_QUOTE_AND_ALERT_MANAGER",
    "allow_cross_sale_discount": false
  },
  "automation_cron": {
    "scan_reclaim_schedule": "0 8,14 * * 1-6",
    "scan_recycle_schedule": "0 23 * * 0"
  }
}
```

---

## CHƯƠNG 10: ĐIỀU KHOẢN THI HÀNH

1. **Hiệu lực áp dụng:** Quy chế này có hiệu lực kể từ ngày ký và thay thế toàn bộ các văn bản, quy định tạm thời về phân bổ khách hàng trước đây.
2. **Trách nhiệm giám sát:** 
   - **Giám đốc Kinh doanh (GDKD):** Chịu trách nhiệm tối cao về việc bảo đảm tính công bằng, ra phán quyết cuối cùng trong các trường hợp tranh chấp đặc biệt.
   - **Trưởng phòng Kinh doanh (TPKD):** Trực tiếp giám sát việc thực hiện SLA, phân xử đụng khách trong 2 giờ và ký duyệt các biên bản bàn giao.
   - **Bộ phận Kỹ thuật & Vận hành AI CRM:** Đảm bảo hệ thống phát hiện trùng lặp, khóa báo giá và thu hồi Lead hoạt động chính xác 24/7, không có lỗi kỹ thuật.
3. **Sửa đổi, bổ sung:** Quy chế được rà soát định kỳ hàng Quý. Mọi sự thay đổi phải được Tổng Giám Đốc phê duyệt bằng văn bản trước khi cập nhật lên hệ thống AI CRM.

---
**BAN GIÁM ĐỐC EUREKA LOGISTICS**  
*(Đã ký và ban hành trên toàn hệ sinh thái)*
