# CƠ CHẾ GIẢM GIÁ VÀ PHÂN QUYỀN CHIẾT KHẤU - EUREKA LOGISTICS
> **Mã tài liệu:** `KNOWLEDGE-SALES-03`  
> **Cơ sở dữ liệu tham chiếu:** Sheet `05_Phan_Quyen_Chiet_Khau_SLA` trong file `CSDL_Bang_Gia_Va_Bieu_Phi_Eureka_2026.xlsx` và tài liệu quản trị `TASK-SLA/01-noi-bo-pkd.md`.  
> **Áp dụng cho:** Agent Sales, Agent Approval (BOD), Trưởng phòng Kinh doanh, Giám đốc Kinh doanh.

---

## 1. MA TRẬN 3 CẤP PHÂN QUYỀN CHIẾT KHẤU GIẢM GIÁ

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                    MA TRẬN PHÂN QUYỀN DUYỆT GIẢM GIÁ (EUREKA LOGISTICS)                         │
├──────────────────────────┬───────────────────────────────┬──────────────────────────────────────┤
│ CẤP PHÊ DUYỆT            │ HẠN MỨC CHIẾT KHẤU            │ ĐIỀU KIỆN TIÊN QUYẾT                 │
├──────────────────────────┼───────────────────────────────┼──────────────────────────────────────┤
│ 1. Nhân viên KD (NVKD)   │ Tự quyết giảm ≤ 5.0%          │ BẮT BUỘC Lợi nhuận gộp ≥ 10.0%       │
├──────────────────────────┼───────────────────────────────┼──────────────────────────────────────┤
│ 2. Trưởng phòng KD (PKD) │ Phê duyệt giảm từ >5% đến ≤10%│ BẮT BUỘC Lợi nhuận gộp ≥ 10.0%       │
├──────────────────────────┼───────────────────────────────┼──────────────────────────────────────┤
│ 3. Giám đốc KD (GDKD)    │ Phê duyệt giảm > 10.0%        │ Cho phép ngoại lệ Lợi nhuận < 10.0%  │
└──────────────────────────┴───────────────────────────────┴──────────────────────────────────────┘
```

---

## 2. CÔNG THỨC TOÁN HỌC KIỂM SOÁT SÀN LỢI NHUẬN GỘP (GROSS MARGIN FLOOR)

* **Giá vốn dịch vụ (Cost Price):**
  $$\text{Cost Price} = \text{Cước VC đầu vào trả nhà xe/hãng tàu} + \text{Phí thông quan đầu vào} + \text{Chi phí bốc xếp/trung chuyển}$$
* **Giá bán dịch vụ (Selling Price):**
  $$\text{Selling Price} = \text{Cước VC báo khách (đã trừ chiết khấu)} + \text{Phí ủy thác} + \text{Phí dịch vụ phát sinh}$$
* **Tỷ suất Lợi nhuận gộp (Profit Margin):**
  $$\text{Profit Margin (\%)} = \frac{\text{Selling Price} - \text{Cost Price}}{\text{Selling Price}} \times 100\%$$

> [!CAUTION]
> **ĐIỀU KIỆN SÀN BẮT BUỘC: PROFIT MARGIN $\ge 10.0\%$**  
> * Cả Nhân viên Kinh doanh (khi tự quyết giảm $\le 5\%$) và Trưởng phòng Kinh doanh (khi duyệt giảm $\le 10\%$) **bắt buộc phải đảm bảo Profit Margin sau khi giảm giá vẫn đạt tối thiểu 10.0%**.  
> * Bất kỳ trường hợp nào làm Profit Margin tụt xuống $< 10.0\%$, hệ thống AI **phải tự động khóa nút gửi báo giá và chuyển quyền phê duyệt lên Giám đốc Kinh doanh (GDKD)**.

---

## 3. QUY TRÌNH THỰC THI CHI TIẾT CỦA AI AGENT

### 3.1. Cấp 1: Nhân viên Kinh doanh (Mã quyền ERP: `PKD-NVKD-CONSULT-QUOTE`)
* **Thẩm quyền:** Tự động áp dụng giá chuẩn theo bảng hoặc tự quyết giảm thêm tối đa **$\le 5.0\%$** (hoặc giảm tối đa $300$ đ/kg).
* **Kiểm tra tự động của AI:**
  * Nếu `Discount <= 5.0%` VÀ `Profit Margin >= 10.0%`:  
    $\rightarrow$ AI **tự động phê duyệt**, lưu Audit Trail trên ERP và cho phép Sale gửi báo giá ngay cho khách hàng.
  * Nếu `Discount <= 5.0%` NHƯNG `Profit Margin < 10.0%`:  
    $\rightarrow$ AI **chặn lại** và thông báo: *"Mức giảm giá làm lợi nhuận gộp tụt xuống dưới sàn 10% (chỉ đạt X%). Nhân viên KD không có thẩm quyền duyệt. Yêu cầu chuyển Trình duyệt GDKD!"*

### 3.2. Cấp 2: Trưởng phòng Kinh doanh (Mã Task: `PKD-PKD-APPROVE-QUOTE`)
* **Thẩm quyền:** Phê duyệt các mức chiết khấu từ **$> 5.0\%$ đến $\le 10.0\%$** (hoặc giảm $400$ đ – $1.000$ đ/kg).
* **Điều kiện:** Profit Margin sau giảm giá vẫn phải **$\ge 10.0\%$**.
* **Hồ sơ bắt buộc:** AI tự động trích xuất và điền vào form duyệt:
  * `quote_id`: Mã báo giá hệ thống.
  * `customer_id`: Tên khách hàng & lịch sử nợ.
  * `standard_price`: Giá theo bảng chuẩn.
  * `quoted_price`: Giá đề xuất giảm.
  * `discount_percent`: Tỷ lệ giảm giá (%) đề xuất.
  * `discount_reason`: Lý do giảm (khách cam kết sản lượng, đối thủ cạnh tranh...).
  * `order_expected_value`: Giá trị đơn hàng dự kiến.
* **SLA phê duyệt:** Trưởng phòng duyệt trên Mobile/ERP trong vòng **2 giờ làm việc**.

### 3.3. Cấp 3: Giám đốc Kinh doanh (Mã Task: `PKD-GDKD-APPROVE-PRICING`)
* **Thẩm quyền:** Phê duyệt chiết khấu **$> 10.0\%$** HOẶC phê duyệt các đơn hàng có **Profit Margin $< 10.0\%$**.
* **Trường hợp áp dụng:**
  * Đơn hàng chiến lược của khách hàng trọng điểm (VIP Key Account).
  * Đơn hàng dự án cạnh tranh trực tiếp phá giá cước để chiếm lĩnh thị phần.
* **Quy trình:** AI lập bản phân tích tác động tài chính (Doanh số, Giá vốn, Lợi nhuận dự kiến, Tỷ lệ lấp đầy xe/cont) trình GDKD xem xét phê duyệt ngoại lệ.

---

## 4. BỘ KỊCH BẢN PROMPTS & LOGIC ĐIỀU PHỐI CỦA AI AGENT

### Tình huống 1: Khách mặc cả đòi giảm 4% cước (NVKD tự duyệt)
* **Câu hỏi của Sale:** *"Khách hàng chê giá cước 5.600.000 đ hơi cao, muốn giảm 4% còn 5.376.000 đ để chốt đơn ngay. AI kiểm tra xem tôi tự duyệt được không?"*
* **Thuật toán AI kiểm tra:**
  1. Chiết khấu đề xuất: $4.0\% \le 5.0\% \rightarrow$ Nằm trong hạn mức NVKD tự quyết.
  2. Kiểm tra sàn lợi nhuận: Giả sử Giá vốn là $4.500.000$ đ, Giá bán sau giảm là $6.576.000$ đ (đã gồm phí UT $1.200.000$ đ).
     $$\text{Profit Margin} = \frac{6.576.000 - 4.500.000}{6.576.000} \times 100\% = 31.5\% \ge 10.0\%$$
  3. **Phản hồi của AI:** *"HỢP LỆ. Mức giảm 4% nằm trong thẩm quyền tự quyết của bạn và biên lợi nhuận gộp đạt 31.5% (vượt xa sàn 10%). Đã phê duyệt tự động, bạn có thể gửi báo giá chốt đơn ngay!"*

---

### Tình huống 2: Khách sỉ đòi giảm 8% (Leo thang Trưởng phòng KD)
* **Câu hỏi của Sale:** *"Khách hàng cam kết đi 5 tấn/tháng nếu đơn đầu tiên này được giảm 8% cước vận chuyển. AI hỗ trợ lập tờ trình duyệt."*
* **Thuật toán AI kiểm tra:**
  1. Chiết khấu đề xuất: $8.0\% > 5.0\%$ và $\le 10.0\% \rightarrow$ Thuộc thẩm quyền Trưởng phòng Kinh doanh.
  2. Kiểm tra sàn lợi nhuận: $\text{Profit Margin} = 18.2\% \ge 10.0\% \rightarrow$ Hợp lệ điều kiện sàn.
  3. **Hành động của AI:** Tự động tạo Task `PKD-PKD-APPROVE-QUOTE` gửi Trưởng phòng KD qua Mobile/ERP với đầy đủ thông số: Chiết khấu 8%, Lợi nhuận gộp 18.2%, Lý do cam kết sản lượng 5 tấn/tháng.

---

### Tình huống 3: Giảm giá làm thủng sàn lợi nhuận <10% (Leo thang GDKD)
* **Câu hỏi của Sale:** *"Khách hàng đòi giảm 12% và tuyến cước này giá vốn rất cao, biên lợi nhuận chỉ còn 6.5%. Cho tôi xuất báo giá gấp."*
* **Thuật toán AI kiểm tra:**
  1. Phát hiện 2 vi phạm: Chiết khấu $12.0\% > 10.0\%$ và Profit Margin $6.5\% < 10.0\%$.
  2. **Hành động của AI:** **KHÓA NÚT XUẤT BÁO GIÁ**, kích hoạt báo động Đỏ và tạo tờ trình cấp Ban Giám Đốc (`PKD-GDKD-APPROVE-PRICING`):
     * Cảnh báo: *"CẢNH BÁO: Báo giá có mức giảm 12% làm tỷ suất lợi nhuận chỉ còn 6.5% (thủng sàn 10%). Nhân viên KD và Trưởng phòng không có thẩm quyền duyệt. Đã chuyển hồ sơ đặc biệt lên Giám đốc Kinh doanh (GDKD) phê duyệt ngoại lệ!"*