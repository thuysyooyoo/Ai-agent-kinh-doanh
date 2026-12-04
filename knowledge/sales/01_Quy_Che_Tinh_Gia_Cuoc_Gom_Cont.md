# QUY CHẾ TÍNH GIÁ CƯỚC GOM CONT (LCL) - EUREKA LOGISTICS
> **Mã tài liệu:** `KNOWLEDGE-SALES-01`  
> **Cơ sở dữ liệu tham chiếu:** Sheet `01_LCL_Duong_Bo_VIP` và `02_LCL_Duong_Bo_Linh_Hoat` trong file `CSDL_Bang_Gia_Va_Bieu_Phi_Eureka_2026.xlsx`.  
> **Áp dụng cho:** Agent Sales (WF-01 Đơn mới, WF-04 Báo giá, WF-11 Báo giá sắp hết hạn).

---

## 1. NGUYÊN TẮC TOÁN HỌC & QUY ĐỔI KHỐI CHUẨN ĐƯỜNG BỘ
* **Tỷ lệ quy đổi thể tích sang khối lượng:** Trong vận tải hàng hóa đường bộ Trung - Việt, chuẩn quy đổi của Eureka là:
  $$1\text{ CBM (m³)} = 250\text{ kg}$$
* **Công thức tính thể tích quy đổi:**
  $$\text{Volume Converted (m³)} = \frac{\text{Trọng lượng thực tế (kg)}}{250}$$
* **Thể tích tính cước áp dụng ($K$):** Luôn lấy giá trị lớn hơn giữa thể tích thực tế và thể tích quy đổi từ cân nặng:
  $$K = \max\left(\text{Thể tích thực tế CBM}, \frac{\text{Trọng lượng thực tế kg}}{250}\right)$$

---

## 2. QUY TẮC XỬ LÝ MỐC SẢN LƯỢNG LỚN (> 30 m³ HOẶC > 10 TẤN)
* > [!IMPORTANT]
  > **NGƯỠNG CHẶN BÁO GIÁ TỰ ĐỘNG:**  
  > * Theo điều chỉnh mới nhất tại Bảng giá linh hoạt: Tại mốc **Thể tích > 30.0 m³** HOẶC **Trọng lượng > 10.000 kg (10 tấn)**, toàn bộ 4 tuyến đường đều được thiết lập là: **`"Liên hệ"`**.  
  > * **Quy tắc xử lý của AI:** Khi nhận thông tin lô hàng vượt quá các ngưỡng này, AI **TUYỆT ĐỐI KHÔNG áp đơn giá tự động**, mà lập tức xuất phản hồi:  
  >   *"CẢNH BÁO: Lô hàng có sản lượng lớn (>30 m³ hoặc >10 tấn), thuộc diện hàng nguyên lô / dự án đặc biệt. Đơn giá: LIÊN HỆ TRỰC TIẾP QUẢN LÝ / GIÁM ĐỐC KINH DOANH để phối hợp Điều phối xây dựng giá cont riêng/xe riêng tối ưu nhất cho khách hàng!"*

---

## 3. CƠ CHẾ XÁC ĐỊNH ĐƠN GIÁ CƯỚC LCL THÔNG THƯỜNG (MIN - MAX RULE)
Đối với các lô hàng nằm trong khung tính cước ($\le 30\text{ m}^3$ và $\le 10.000\text{ kg}$), AI Agent tính toán song song 2 phương án và chọn mức cước rẻ nhất cho khách:

```
                  ┌───────────────────────────────────────────────────────────┐
                  │                 TÍNH CƯỚC LCL GOM CONT                    │
                  └─────────────────────────────┬─────────────────────────────┘
                                                │
                 ┌──────────────────────────────┴──────────────────────────────┐
                 ▼                                                             ▼
     [PHƯƠNG ÁN 1: BẢNG GIÁ VIP]                                   [PHƯƠNG ÁN 2: BẢNG GIÁ LINH HOẠT]
     Cước VIP_M3 = CBM × Đơn giá VIP M3                            Cước LH_M3 = CBM × Đơn giá Mốc M3
     Cước VIP_KG = KG × Đơn giá VIP KG                             Cước LH_KG = KG × Đơn giá Mốc KG
     ──→ Cước VIP = max(Cước VIP_M3, Cước VIP_KG)                  ──→ Cước LH = max(Cước LH_M3, Cước LH_KG)
                 │                                                             │
                 └──────────────────────────────┬──────────────────────────────┘
                                                ▼
                                  [CHỌN GIÁ TỐI ƯU CHO KHÁCH]
                                  Cước VC = min(Cước VIP, Cước LH)
```

### 3.1. Phương án 1: Tính theo Bảng giá VIP cố định
Áp dụng theo 4 hạng khách hàng: `Basic` (chuẩn), `Pro` (giảm 10%), `Premium` (giảm 20%), `Elite` (giảm 30%):
* Tuyến **Quảng Châu -> Hà Nội (QC-HN):**
  * M3: Basic 1.850.000 đ | Pro 1.665.000 đ | Premium 1.480.000 đ | Elite 1.295.000 đ
  * KG: Basic 9.000 đ | Pro 8.100 đ | Premium 7.200 đ | Elite 6.300 đ
* Tuyến **Quảng Châu -> Hồ Chí Minh (QC-HCM):**
  * M3: Basic 2.600.000 đ | Pro 2.340.000 đ | Premium 2.080.000 đ | Elite 1.820.000 đ
  * KG: Basic 12.500 đ | Pro 11.250 đ | Premium 10.000 đ | Elite 8.750 đ
* Tuyến **Bằng Tường -> Hà Nội (BT-HN):**
  * M3: Basic 1.450.000 đ | Pro 1.305.000 đ | Premium 1.160.000 đ | Elite 1.015.000 đ
  * KG: Basic 9.000 đ | Pro 8.100 đ | Premium 7.200 đ | Elite 6.300 đ
* Tuyến **Bằng Tường -> Hồ Chí Minh (BT-HCM):**
  * M3: Basic 2.150.000 đ | Pro 1.935.000 đ | Premium 1.720.000 đ | Elite 1.505.000 đ
  * KG: Basic 12.500 đ | Pro 11.250 đ | Premium 10.000 đ | Elite 8.750 đ
* **Cước VIP áp dụng:**
  $$\text{Cước VIP} = \max(\text{CBM} \times \text{Đơn giá VIP M3}, \text{KG} \times \text{Đơn giá VIP KG})$$

### 3.2. Phương án 2: Tính theo Bảng giá Linh hoạt mốc sản lượng (Tiered Brackets)
* **Tra cứu Mốc Thể tích:** $<1\text{ m}^3$, $1-2\text{ m}^3$, $2-5\text{ m}^3$, $5-10\text{ m}^3$, $10-20\text{ m}^3$, $20-30\text{ m}^3$.
* **Tra cứu Mốc Cân nặng:** $<300\text{ kg}$, $300-500\text{ kg}$, $500-1500\text{ kg}$, $1500-5000\text{ kg}$, $5000-10000\text{ kg}$.
* **Cước Linh hoạt áp dụng:**
  $$\text{Cước Linh Hoạt} = \max(\text{CBM} \times \text{Đơn giá Mốc M3}, \text{KG} \times \text{Đơn giá Mốc KG})$$

### 3.3. So sánh chọn giá cước cuối cùng:
$$\text{Cước Vận Chuyển TQ-VN} = \min(\text{Cước VIP}, \text{Cước Linh Hoạt})$$

---

## 4. CÁC KHOẢN PHÍ DỊCH VỤ VÀ PHỤ PHÍ KÈM THEO
1. **Phí Dịch vụ Ủy thác LCL gom:**
   * Hàng LCL Gom Đường bộ: **400.000 VNĐ / mục hàng**.
   * Hàng LCL Gom Đường biển: **500.000 VNĐ / mục hàng**.
   * *Nguyên tắc phân bổ:* **Chia đều cho các dòng hàng LCL gom (không chia theo giá trị)** để tránh bất hợp lý cho dòng hàng nhỏ.
2. **Phí Phòng ngừa Rủi ro Hàng giá trị cao (1%):**
   * Ngưỡng bảo hiểm tiêu chuẩn: $K \times 100.000.000$ VNĐ.
   * Công thức:
     $$\text{Phí Rủi Ro} = \max(0, \text{Trị giá lô hàng (VND)} - K \times 100.000.000) \times 1\%$$
   * *Lưu ý sống còn:* Phí này được thu từ khách nhưng **TUYỆT ĐỐI KHÔNG ĐƯA VÀO GIÁ TÍNH THUẾ CIF** của Hải quan!
3. **Phí Đóng gỗ & Phí Kiểm đếm tại Kho TQ:**
   * Là các khoản phí **ĐỘNG (DYNAMIC)**, không áp đơn giá cố định.
   * AI nhắc Sale xác định theo kích thước thực tế kiện hàng và số lượng cái/sản phẩm yêu cầu kiểm đếm.

---

## 5. VÍ DỤ TÍNH TOÁN THỰC CHIẾN DÀNH CHO AI AGENT
* **Đầu vào:** Khách VIP Pro, lô hàng 800 kg, thể tích 2.8 m³, kho Quảng Châu về Hà Nội, 3 mặt hàng gom, trị giá 120 triệu VND.
* **Các bước AI tính:**
  1. Quy đổi khối: $800 / 250 = 3.2\text{ m}^3 > 2.8\text{ m}^3 \rightarrow K = 3.2\text{ m}^3$.
  2. Bảng VIP Pro (QC-HN):
     * M3: $2.8 \times 1.665.000 = 4.662.000$ đ.
     * KG: $800 \times 8.100 = 6.480.000$ đ.
     * Cước VIP = $\max(4.662.000, 6.480.000) = 6.480.000$ đ.
  3. Bảng Linh hoạt mốc:
     * M3 (mốc 2–5 m³): $2.8 \times 1.600.000 = 4.480.000$ đ.
     * KG (mốc 500–1.500 kg): $800 \times 7.000 = 5.600.000$ đ.
     * Cước Linh Hoạt = $\max(4.480.000, 5.600.000) = 5.600.000$ đ.
  4. Cước VC áp dụng: $\min(6.480.000, 5.600.000) = \mathbf{5.600.000}$ đ (Áp dụng Bảng Linh hoạt).
  5. Phí ủy thác gom: $3 \times 400.000 = \mathbf{1.200.000}$ đ.
  6. Phí rủi ro: $3.2 \times 100\text{tr} = 320\text{tr} > 120\text{tr} \rightarrow$ Phí rủi ro = $\mathbf{0}$ đ.
  7. **Tổng chi phí dịch vụ vận chuyển:** $5.600.000 + 1.200.000 = \mathbf{6.800.000}$ VNĐ.