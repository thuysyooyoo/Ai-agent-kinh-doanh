# CƠ SỞ DỮ LIỆU THÔNG SỐ THỜI GIAN SLA VÀ KHUNG CHẾ TÀI SALES 2026
## BẢNG THAM CHIẾU THÔNG SỐ ĐIỀU HÀNH ĐỘNG (SALES SLA & PENALTY PARAMETERS DATABASE)

> **Mã dữ liệu:** DB-SALES-SLA-2026 / EUREKA-LOGISTICS  
> **Áp dụng cho:** Toàn bộ hệ thống đo lường hiệu suất Sales, phân bổ Lead và giám sát tác vụ tự động  
> **Cơ quan quản lý:** Ban Giám đốc Kinh doanh & Bộ phận Quản trị Vận hành Eureka Logistics  
> **Hiệu lực thi hành:** Năm tài chính 2026 | Phiên bản: 2.1 (Cập nhật định kỳ)  
> **Ghi chú vận hành:** Đây là file lưu trữ **con số thông số cụ thể**, cho phép Ban Quản trị cập nhật linh hoạt theo từng giai đoạn kinh doanh mà không cần sửa đổi file Quy chuẩn quy trình (`07_Cam_Ket_SLA_Phan_Hoi_Sales_Va_Tu_Dien_Tu_Khoa_Buc_Xuc.md`).

---

## 1. BẢNG THÔNG SỐ THỜI GIAN SLA TÁC NGHIỆP SALES (SALES TASK SLA METRICS)

| Mã trường tìm kiếm (Lookup Key) | Tên tác vụ tác nghiệp | Thông số Mục tiêu (Target) | Giới hạn Tối đa (Max Limit) | Đơn vị tính | Ghi chú điều hành |
|---|---|:---:|:---:|:---:|---|
| `SLA_HOT_LEAD_FIRST_TOUCH` | Tiếp cận Lead nóng từ Marketing | **15** | **30** | Phút | Tính từ khi Lead được phân bổ trên CRM |
| `SLA_CHAT_INBOUND_RESPONSE` | Phản hồi tin nhắn Hotline / Fanpage / Zalo OA | **05** | **15** | Phút | Giờ hành chính (Trực ca phản hồi ngay) |
| `SLA_MAILBOX_RFQ_PICKUP` | Tiếp nhận email Báo giá từ Hòm thư chung | **15** | **30** | Phút | Gán cho NVKD phụ trách xử lý |
| `SLA_QUOTE_LCL_STANDARD` | Báo giá Đơn gom cont (LCL) tiêu chuẩn | **30** | **60** | Phút | Khi khách cung cấp đủ packing list/tên hàng |
| `SLA_QUOTE_LCL_VIP` | Báo giá Đơn gom cont cho Khách VIP | **15** | **30** | Phút | Ưu tiên tính giá đặc quyền |
| `SLA_QUOTE_LCL_COMPLEX` | Báo giá Đơn gom cont phức tạp / Cần check HS | **02** | **04** | Giờ làm việc | Cần phối hợp chuyên viên Hải quan |
| `SLA_QUOTE_FCL_TRUCKING_SEA` | Báo giá FCL (Nguyên container đường bộ/biển) | **02** | **04** | Giờ làm việc | Cần phối hợp Pricing/Ops |
| `SLA_CONTRACT_DRAFTING` | Soạn thảo Hợp đồng dịch vụ / Hợp đồng ủy thác | **02** | **04** | Giờ làm việc | Kể từ khi khách chốt chấp thuận giá |
| `SLA_DAILY_TRACKING_DEADLINE` | Báo cáo tiến độ vận chuyển mỗi sáng (Daily) | **09:30** | **10:00** | Giờ hàng ngày | Cập nhật nhóm Zalo VIP & CRM |
| `SLA_CRM_LOG_WINDOW` | Nhập nhật ký hoạt động (Call log, Zalo note) | **Ngay khi xong** | **24** | Giờ | Bắt buộc ghi nhận mọi tương tác |
| `SLA_FOLLOW_UP_INTERVALS` | Chu kỳ theo dõi, chăm sóc sau khi gửi báo giá | **Ngày 1, 3, 5, 7** | — | Ngày | Theo kịch bản follow-up tự động |

---

## 2. BẢNG THÔNG SỐ PHỐI HỢP LIÊN PHÒNG BAN (CROSS-DEPARTMENT SLA)

| Mã trường tìm kiếm (Lookup Key) | Bộ phận tiếp nhận hỗ trợ | Nội dung hỗ trợ cho Sales | Thời hạn xử lý chuẩn | Thời hạn leo thang (Escalate) |
|---|---|---|:---:|:---:|
| `SLA_INTERNAL_DOCS_HS` | Bộ phận Hải quan (DOCS) | Tra cứu mã HS, biểu thuế nhập khẩu, tư vấn C/O Form E | **$\le 02$ Giờ** | $> 02$ Giờ $\rightarrow$ Báo Trưởng bộ phận |
| `SLA_INTERNAL_OPS_TRUCK_SPACE` | Bộ phận Vận hành (OPS) | Check tải trọng xe, chỗ cont FCL, xác nhận quy cách kiện hàng | **$\le 02$ Giờ** | $> 02$ Giờ $\rightarrow$ Báo Trưởng bộ phận |
| `SLA_INTERNAL_FIN_CREDIT_INVOICE` | Bộ phận Kế toán (FINANCE) | Thẩm định hạn mức công nợ, duyệt HĐ 1 sổ, đối soát cước | **$\le 04$ Giờ** | $> 04$ Giờ $\rightarrow$ Báo Kế toán trưởng |
| `SLA_CROSS_DEPT_BOTTLENECK` | Hai phòng ban liên quan | Kích hoạt Phiếu tháo gỡ tắc nghẽn liên phòng ban | **$\ge 24$ Giờ** ngâm việc | Họp xử lý khẩn cấp trong 30 phút |

---

## 3. BẢNG THÔNG SỐ ĐỒNG HỒ ĐẾM NGƯỢC VÀ NGƯỠNG LEO THANG CẢNH BÁO

| Mã trường tìm kiếm (Lookup Key) | Cấp độ Cảnh báo | Ngưỡng thời gian kích hoạt | Đối tượng nhận cảnh báo | Kênh cảnh báo |
|---|:---:|:---:|---|---|
| `TIMER_WARNING_YELLOW` | 🟡 Tầng 1 (Nhắc nhở) | **Trước hạn 30 phút** *(hoặc còn < 30% SLA)* | NVKD phụ trách | Pop-up CRM + Notification App |
| `TIMER_WARNING_ORANGE` | 🟠 Tầng 2 (Cảnh cáo) | **Quá hạn 01 giờ (60 phút)** | NVKD + Trưởng nhóm KD | Zalo Bot + Đổi Task sang [OVERDUE] |
| `TIMER_WARNING_RED` | 🔴 Tầng 3 (Khẩn cấp) | **Quá hạn 02 giờ (120 phút)** | Trưởng phòng KD + GDKD | Báo động đỏ CRM + Kích hoạt Tái phân bổ Lead |

---

## 4. BẢNG CHỈ SỐ TUÂN THỦ SLA VÀ KHUNG CHẾ TÀI ĐÁNH GIÁ CHUYÊN CẦN (P3)

Định kỳ hàng tháng, hệ thống tự động tổng hợp **Tỷ lệ Tuân thủ SLA (SLA Compliance Rate)** của từng nhân viên kinh doanh để áp dụng mức đánh giá P3 và chế tài điều hành:

$$\text{Tỷ lệ Tuân thủ SLA} = \frac{\text{Số lượng Task hoàn thành đúng hạn SLA}}{\text{Tổng số lượng Task được giao trong tháng}} \times 100\%$$

| Mã mức xếp loại | Tỷ lệ Tuân thủ SLA / Tháng | Đánh giá Chuyên cần (P3) | Mức Thưởng / Chế tài Xử lý Cụ thể |
|---|:---:|:---:|---|
| `GRADE_SLA_APLUS` | **Từ 95.0% trở lên** | **Xuất sắc (A+)** | • Thưởng nóng năng suất định kỳ từ Quỹ thi đua KD<br>• Ưu tiên phân bổ thêm 20% Hot Lead Marketing tháng tiếp theo |
| `GRADE_SLA_A` | **Từ 90.0% đến 94.9%** | **Đạt yêu cầu (A)** | • Đạt chuẩn KPI chuyên cần, hưởng 100% lương P3<br>• Duy trì hạn mức nhận Lead bình thường |
| `GRADE_SLA_B` | **Từ 80.0% đến 89.9%** | **Cần cải thiện (B)** | • Nhắc nhở bằng văn bản trên toàn phòng<br>• **Trừ 10% điểm P3** của tháng đánh giá |
| `GRADE_SLA_C` | **Từ 70.0% đến 79.9%** | **Vi phạm nghiêm trọng (C)** | • Khiển trách văn bản, **trừ 30% điểm P3**<br>• **Giảm 50% hạn mức nhận Lead Marketing** trong 02 tuần tiếp theo |
| `GRADE_SLA_D` | **Dưới 70.0%** | **Kém (D)** | • **Trừ 100% điểm P3** của tháng<br>• **Đình chỉ quyền nhận Lead mới 01 tháng**<br>• Chuyển hồ sơ họp Hội đồng kỷ luật xem xét năng lực |

---

## 5. BẢNG THÔNG SỐ PHẢN HỒI KHIẾU NẠI VẬN HÀNH NỘI BỘ (INTERNAL CLAIM BENCHMARKS)
*(Lưu hành nội bộ giữa Sales, CSKH, Ops và Kế toán — Tuyệt đối không công bố ra ngoài)*

| Hạng khách hàng | Thời gian tiếp nhận & phản hồi ban đầu | Thời hạn hoàn tất phương án bồi thường tài chính |
|---|:---:|:---:|
| **Hạng BASIC 🌱** | Trong vòng **1 – 2 ngày làm việc** | Trong vòng **5 – 7 ngày làm việc** |
| **Hạng PRO ⭐** | Trong vòng **24 giờ** | Trong vòng **48 giờ** |
| **Hạng PREMIUM 💎** | Trong vòng **12 giờ** | Trong vòng **48 giờ** |
| **Hạng ELITE 👑** | Trong vòng **04 giờ** | Trong vòng **24 giờ** |

---

## 6. BẢNG THÔNG SỐ QUẢN TRỊ KHIẾU NẠI VÀ THẨM QUYỀN PHÊ DUYỆT BỒI THƯỜNG

### 6.1 Thời hiệu và SLA Xử lý theo Cấp độ Khiếu nại (P1 - P4)

| Mã trường tìm kiếm (Lookup Key) | Cấp độ | Thời hạn Acknowledge | Thời hạn Giải quyết (Resolution) | Ghi chú |
|---|:---:|:---:|:---:|---|
| `CLAIM_WINDOW_DAYS` | Toàn bộ | — | — | **07 ngày** kể từ ngày nhận hàng (kèm Video dỡ hàng A-Z) |
| `SLA_CLAIM_P1` | **P1 (Khẩn cấp)** | **01 giờ** | **24 giờ** | Mất hàng, hư hỏng nặng, trễ hàng > 5 ngày |
| `SLA_CLAIM_P2` | **P2 (Nghiêm trọng)** | **04 giờ** | **48 giờ** | Trễ hàng > 3 ngày, sai chứng từ gây phí |
| `SLA_CLAIM_P3` | **P3 (Trung bình)** | **24 giờ** | **72 giờ** | Thắc mắc giá cước, thông tin sai, thái độ phục vụ |
| `SLA_CLAIM_P4` | **P4 (Nhẹ)** | **48 giờ** | **07 ngày** | Góp ý dịch vụ, đề xuất cải tiến quy trình |

### 6.2 Hệ số Ưu tiên Thời gian theo Gói Khách hàng (VIP Coefficients)

| Mã trường tìm kiếm | Hạng khách hàng | Hệ số nhân thời gian SLA | Ý nghĩa vận hành |
|---|---|:---:|---|
| `COEFF_SLA_ELITE` | **Hạng ELITE 👑** | **$\times 0.5$** | Thời gian xử lý nhanh gấp đôi chuẩn |
| `COEFF_SLA_PREMIUM` | **Hạng PREMIUM 💎** | **$\times 0.75$** | Rút ngắn 25% thời gian xử lý |
| `COEFF_SLA_PRO_BASIC` | **Hạng PRO ⭐ / BASIC 🌱** | **$\times 1.0$** | Áp dụng đúng thời gian SLA chuẩn |

### 6.3 Trọng số Tương đồng Tiền lệ & Cơ chế Phê duyệt (Precedent Matching)

| Tiêu chí matching | Trọng số tương đồng | Yêu cầu đối chiếu |
|---|:---:|---|
| Cùng chủng loại hàng hóa | **40%** | Khớp đúng nhóm mặt hàng |
| Cùng nguyên nhân tổn thất | **30%** | Khớp nguyên nhân thực tế |
| Cùng điều kiện bằng chứng | **20%** | Khớp tình trạng video/ảnh/camera |
| Cùng loại hình vận chuyển | **10%** | Khớp LCL gom cont / FCL / Kho |

* **Cơ chế Fast-Track (Tự động duyệt):** Chỉ kích hoạt khi độ khớp đạt chuẩn **100% (cả 4 tiêu chí khớp chính xác)**.
* **Trường hợp dưới 100%:** Hệ thống tự động phân tích các điểm sai khác, trích xuất tiền lệ gần nhất và gợi ý phương án tham chiếu để cấp Quản lý thẩm định và phê duyệt.

### 6.4 Phân cấp Thẩm quyền Phê duyệt Tài chính Bồi thường

| Cấp Thẩm quyền Phê duyệt | Hạn mức Tài chính Giá trị Khiếu nại | Thời hạn Phê duyệt Tối đa |
|---|:---:|:---:|
| **Hệ thống AI Tự động (Fast-Track)** | Khớp tiền lệ 100% *(Theo phương án cũ đã duyệt)* | **Tức thì (Ngay lập tức)** |
| **Trưởng phòng liên quan (Sales / Ops / Docs)** | **Đến 5.000.000 VNĐ** *(Trường hợp mới chưa có tiền lệ)* | **$\le 04$ giờ làm việc** |
| **Giám đốc Kinh doanh (GDKD)** | **Từ trên 5.000.000 VNĐ đến 20.000.000 VNĐ** | **$\le 01$ ngày làm việc** |
| **Tổng Giám đốc (CEO)** | **Trên 20.000.000 VNĐ** hoặc case có nguy cơ pháp lý | **$\le 02$ ngày làm việc** |

---
**BAN QUẢN LÝ ĐIỀU HÀNH EUREKA LOGISTICS**
