# CƠ CHẾ TÍNH GIÁ KHAI BÁO VÀ GIÁ XUẤT HÓA ĐƠN THEO PHƯƠNG ÁN 1 SỔ - EUREKA LOGISTICS
> **Mã tài liệu:** `KNOWLEDGE-SALES-02`  
> **Cơ sở dữ liệu tham chiếu:** File `CSDL_Bang_Gia_Va_Bieu_Phi_Eureka_2026.xlsx` và `Bang_Phan_Tich_Cong_Thuc_Tinh_Gia_1_So_Eureka_Logistics.xlsx`.  
> **Áp dụng cho:** Agent Sales, Agent Customs, Agent Finance (WF-01 Đơn mới, WF-08 Thanh toán, WF-43 EPR).

---

## PHẦN 1: NGUYÊN TẮC HẠCH TOÁN 1 SỔ - PHÂN LOẠI PHÍ THEO TÍNH CHẤT HÓA ĐƠN

Bản chất của **Hệ thống 1 Sổ Eureka Logistics** là hợp nhất toàn bộ dòng tiền mua hàng gốc từ nhà cung cấp Trung Quốc, chi phí vận chuyển quốc tế/nội địa, phí dịch vụ ủy thác và thuế cửa khẩu vào **DUY NHẤT 01 HÓA ĐƠN GTGT** xuất cho khách hàng.

Để bảo toàn tính hợp pháp về thuế và tối ưu chi phí cho khách hàng, AI Agent bắt buộc phải phân loại các khoản phí theo nguyên tắc sống còn sau:

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│              NGUYÊN TẮC PHÂN LUỒNG CHI PHÍ THEO TÍNH CHẤT HÓA ĐƠN (PHƯƠNG ÁN 1 SỔ)               │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                                 │
│  [NHÓM 1: CHI PHÍ KHÔNG CÓ HÓA ĐƠN GTGT ĐẦU VÀO TẠI VN]                                         │
│  ├── Gồm: Phí vận chuyển nội địa TQ, Cước VC chặng quốc tế TQ (C6), Bốc xếp TQ, Thủ tục TQ.      │
│  ├── NGUYÊN TẮC BẮT BUỘC: ĐƯỢC CỘNG VÀO GIÁ KHAI BÁO HẢI QUAN (GIÁ TÍNH THUẾ CIF/DAP)!          │
│  └── MỤC ĐÍCH TÀI CHÍNH: Hợp thức hóa chi phí không có hóa đơn thành chi phí hợp lệ được trừ    │
│      thông qua Tờ khai Hải quan nhập khẩu và Biên lai nộp thuế nộp vào Ngân sách Nhà nước.      │
│                                                                                                 │
│  [NHÓM 2: CHI PHÍ CÓ HÓA ĐƠN GTGT ĐẦU VÀO TẠI VIỆT NAM]                                         │
│  ├── Gồm: Cước kéo xe/vận chuyển nội địa VN (C7/C6), Local Charges cảng VN (THC, nâng hạ, D/O), │
│  │        Phí dịch vụ ủy thác của Eureka (có xuất hóa đơn VAT), Phí thủ tục thông quan VN.      │
│  ├── NGUYÊN TẮC BẮT BUỘC: TUYỆT ĐỐI KHÔNG CỘNG VÀO GIÁ KHAI BÁO HẢI QUAN (CIF/DAP)!             │
│  └── MỤC ĐÍCH TÀI CHÍNH: Giữ lại ở đầu Việt Nam để hạch toán trực tiếp vào Giá thành Nhập kho   │
│      (TK 1561) và Thuế VAT được khấu trừ (TK 1331). Tránh bị đánh thuế 2 lần (thuế chồng thuế).│
│                                                                                                 │
│  [ĐẶC THÙ RIÊNG: PHÍ PHÒNG NGỪA RỦI RO HÀNG GIÁ TRỊ CAO (1%)]                                   │
│  └── Là khoản thu bảo hiểm nội bộ của Eureka. ĐƯỢC PHÂN BỔ VÀO GIÁ VỐN NHƯNG LOẠI BỎ KHỎI CIF! │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## PHẦN 2: MÔ HÌNH HÀNG GOM CONT (LCL) - TÍNH GIÁ KHAI BÁO & XUẤT HÓA ĐƠN

Áp dụng cho các lô hàng đóng chung container (LCL Gom cont) hoặc xe tải gom tiểu ngạch chuyển đổi sang chính ngạch.

### 2.1. Phân loại Phí Trong Mô Hình LCL
1. **Phí KHÔNG CÓ HÓA ĐƠN (Cộng vào Giá tính thuế CIF/DAP):**
   * Tiền mua hàng gốc ($C1$).
   * Phí VC chặng Quốc tế TQ ($C6$): **$900.000$ đ/m³ (tuyến QC)** hoặc **$600.000$ đ/m³ (tuyến BT)**.
   * Phí khác chặng TQ ($C5$): Bốc xếp, vận chuyển nội địa TQ không có hóa đơn VN.
   * $ightarrow$ **Giá tính thuế Hải quan (CIF/DAP):**
     $$CIF = C1 + C5 + C6$$
2. **Phí CÓ HÓA ĐƠN (Giữ lại tính Giá thành tại đầu VN):**
   * Phí VC chặng Nội địa VN ($C7$): Cước vận chuyển từ kho biên giới/kho trung chuyển về kho khách.
   * Phí khác chặng VN ($C8$): Nâng hạ, bốc dỡ nội địa VN có hóa đơn GTGT.
   * Phí dịch vụ ủy thác LCL ($C3$): $400.000$ đ/mục (Bộ) hoặc $500.000$ đ/mục (Biển) — Eureka xuất hóa đơn VAT dịch vụ.
   * $ightarrow$ **Các khoản này KHÔNG đưa vào CIF, được tính thẳng vào tổng chi phí chưa VAT ($C15$).**

---

### 2.2. Ma Trận Cột Phân Bổ Chi Tiết Hàng LCL (C1 đến C17)

| Mã Cột | Tên Thuật Ngữ | Tính Chất Hóa Đơn | Công Thức Tính Toán Chi Tiết | Quy Tắc Phân Bổ & Nghiệp Vụ |
| :---: | :--- | :---: | :--- | :--- |
| **$C1$** | **Trị giá hàng mua gốc** | Hợp đồng ngoại | $C1_i = \text{Số lượng}_i \times \text{Đơn giá RMB}_i \times \text{Tỷ giá RMB}$ | Căn cứ tính tỷ lệ phân bổ: $Ratio_i = C1_i / \sum C1$. |
| **$C2$** | **Cước VC TQ-VN (sau CK)** | Phí tổng hợp | $C2_i = \text{Tổng Cước VC} \times Ratio_i$ | Phân bổ theo tỷ lệ giá trị hàng $C1$. |
| **$C3$** | **Phí ủy thác LCL gom** | **Có HĐ GTGT** | $C3_i = \text{Tổng Phí UT} / \text{Số lượng mục hàng}$ | **CHIA ĐỀU theo dòng hàng** ($400$k hoặc $500$k/mục). Giữ lại đầu VN. |
| **$C4$** | **Phí rủi ro 1%** | Thu nội bộ | $C4_i = \text{Tổng Phí RR} \times Ratio_i$ | Phân bổ theo $C1$. Chịu VAT dịch vụ, **tuyệt đối loại khỏi CIF**. |
| **$C5$** | **Phí khác TQ** | **Không HĐ VN** | $C5_i = \text{Tổng Phí Khác TQ} \times Ratio_i$ | **CỘNG VÀO GIÁ KHAI BÁO CIF/DAP** để hợp thức hóa. |
| **$C6$** | **Phí VC TQ (chặng QT)** | **Không HĐ VN** | $C6_i = (\text{CBM} \times [900\text{k QC / } 600\text{k BT}]) \times Ratio_i$ | **CỘNG VÀO GIÁ KHAI BÁO CIF/DAP** để làm căn cứ tính thuế. |
| **$C7$** | **Phí VC VN (nội địa)** | **Có HĐ GTGT** | $C7_i = C2_i - C6_i$ (Phần cước chặng VN) | **GIỮ LẠI ĐẦU VN**, không cộng vào CIF, chịu VAT dịch vụ. |
| **$C8$** | **Phí khác VN** | **Có HĐ GTGT** | $C8_i = \text{Tổng Phí Khác VN} \times Ratio_i$ | **GIỮ LẠI ĐẦU VN**, không cộng vào CIF, chịu VAT dịch vụ. |
| **$C9$** | **Giá khai báo Hải quan (CIF)** | **Tờ khai HQ** | **$C9_i = C1_i + C5_i + C6_i$** | **Trị giá tính thuế Hải quan trên tờ khai.** |
| **$C10$** | **Thuế Nhập khẩu (%)** | Biểu thuế | Tra cứu theo mã HS | Áp dụng trên giá khai báo $C9$. |
| **$C11$** | **Thuế Khác (%)** | Biểu thuế | Thuế TTĐB / Tự vệ (nếu có) | $(C9_i + \text{Thuế NK}) \times \text{Thuế suất TTĐB}$. |
| **$C12$** | **Thuế VAT (%)** | Luật Thuế | 8% hoặc 10% | Áp dụng trên $(CIF + \text{Thuế NK} + \text{Thuế TTĐB})$. |
| **$C13$** | **Tiền Thuế Trực Tiếp** | Biên lai HQ | $C13_i = C9_i \times C10_i + \text{Thuế khác}$ | Thuế nhập khẩu phải nộp trực tiếp tại cửa khẩu. |
| **$C14$** | **Tiền Thuế VAT Tổng** | Nộp NSNN | $C14_i = (C9_i + C13_i) \times C12_i + (C7_i + C8_i + C3_i + C4_i) \times C12_i$ | Gồm VAT hàng nhập khẩu + VAT các dịch vụ nội địa VN. |
| **$C15$** | **Tổng Chi Phí Chưa VAT** | Giá thành | $C15_i = C1_i + C2_i + C3_i + C4_i + C5_i + C8_i + C13_i$ | **Giá thành nhập kho thực tế (chưa bao gồm VAT).** |
| **$C16$** | **Tổng Giá Trị Xuất HĐ 1 Sổ** | **Hóa đơn GTGT** | $C16_i = C15_i + C14_i$ | **Tổng số tiền ghi trên Hóa đơn GTGT xuất cho khách.** |
| **$C17$** | **Khách Chuyển Thêm (Đợt 3)** | Dòng tiền | $C17_i = C16_i - \text{Tiền đã cọc Đợt 1 và Đợt 2}$ | Số tiền quyết toán cuối cùng khi nhận hàng tại kho. |

---

### 2.3. Công Thức Đơn Giá Sản Phẩm Trên Hóa Đơn LCL (1 Sổ)
* **Đơn giá chưa VAT xuất trên Hóa đơn:**
  $$\text{Đơn giá 1 Sổ Chưa VAT} = \frac{C15_i}{\text{Số lượng sản phẩm}_i}$$
* **Đơn giá đã có thuế VAT (Landed Cost trọn gói đến tay khách):**
  $$\text{Đơn giá Có VAT} = \frac{C16_i}{\text{Số lượng sản phẩm}_i} = \text{Đơn giá Chưa VAT} \times (1 + \text{Thuế suất VAT})$$

---

## PHẦN 3: MÔ HÌNH HÀNG NGUYÊN CONTAINER (FCL) - TÍNH GIÁ KHAI BÁO & XUẤT HÓA ĐƠN

Áp dụng cho các lô hàng nguyên container 20GP, 40GP, 40HQ đi đường biển (Cảng TQ -> Cảng Hải Phòng/Cát Lái) hoặc đường bộ nguyên xe cont.

### 3.1. Phân loại Phí Trong Mô Hình FCL
1. **Phí KHÔNG CÓ HÓA ĐƠN VN (Cộng vào Giá tính thuế CIF):**
   * Tiền mua hàng gốc ($C1$).
   * Phí Nội địa Trung Quốc ($C2$): Kéo cont xưởng TQ, bốc xếp, thông quan xuất khẩu TQ (không có hóa đơn VN).
   * Phí Quốc tế & Cước vận chuyển Quốc tế FCL ($C5$): Cước cont đường biển/bộ chặng TQ-VN (không có hóa đơn VN).
   * $ightarrow$ **Giá tính thuế Hải quan CIF của hàng FCL:**
     $$CIF_{\text{FCL}} = C1 + C2 + C5$$
2. **Phí CÓ HÓA ĐƠN VN (Giữ lại tính Giá thành tại đầu VN):**
   * Phí Nội địa VN ($C3$): Local Charges tại Cảng VN (THC, D/O, Seal, CIC, vệ sinh cont), phí nâng hạ depot — các hãng tàu và cảng biển tại VN có xuất hóa đơn GTGT.
   * Phí Vận chuyển Nội địa VN ($C6$): Cước xe đầu kéo container từ cảng về kho khách tại VN — nhà xe VN có hóa đơn GTGT.
   * Phí Dịch vụ Ủy thác FCL ($C4$): **Tỷ lệ 1% - 3% trị giá hàng, tối thiểu 2.000.000 VNĐ** — Eureka xuất hóa đơn GTGT dịch vụ ủy thác.
   * $ightarrow$ **Các khoản này KHÔNG đưa vào CIF, giữ lại đầu VN hạch toán vào Giá thành nhập kho ($C14$) và kê khai VAT đầu vào.**
3. **Phí Rủi Ro 1% trong FCL:**
   * **KHÔNG ÁP DỤNG RIÊNG** đối với hàng FCL nguyên cont (do đã bao trọn gói trong điều kiện bảo hiểm của hợp đồng vận tải nguyên cont).

---

### 3.2. Ma Trận Cột Phân Bổ Chi Tiết Hàng FCL (C1 đến C16)

| Mã Cột | Tên Thuật Ngữ | Tính Chất Hóa Đơn | Công Thức Tính Toán Chi Tiết | Quy Tắc Phân Bổ & Nghiệp Vụ |
| :---: | :--- | :---: | :--- | :--- |
| **$C1$** | **Trị giá hàng mua gốc** | Hợp đồng ngoại | $C1_i = \text{Số lượng}_i \times \text{Đơn giá RMB}_i \times \text{Tỷ giá RMB}$ | Gốc phân bổ: $Ratio_i = C1_i / \sum C1$. |
| **$C2$** | **Phí Nội địa TQ** | **Không HĐ VN** | $C2_i = \text{Tổng Phí Kéo Cont/Bốc Xếp TQ} \times Ratio_i$ | **CỘNG VÀO GIÁ CIF** để hợp thức hóa chi phí TQ. |
| **$C3$** | **Phí Nội địa VN (Local)** | **Có HĐ GTGT** | $C3_i = \text{Tổng Phí Local Port + Nâng Hạ} \times Ratio_i$ | **GIỮ LẠI ĐẦU VN**, không cộng vào CIF, có hóa đơn cảng. |
| **$C4$** | **Phí Ủy Thác FCL** | **Có HĐ GTGT** | $C4_i = \max(2.000.000\text{ đ}, \sum C1 \times [1\%-3\%]) \times Ratio_i$ | **Phân bổ theo $C1$** (tỷ lệ 1%-3%, min 2tr). Eureka xuất HĐ. |
| **$C5$** | **Phí QT & Cước VC QT** | **Không HĐ VN** | $C5_i = \text{Tổng Cước Cont Biển/Bộ TQ-VN} \times Ratio_i$ | **CỘNG VÀO GIÁ CIF** làm căn cứ tính thuế HQ. |
| **$C6$** | **Phí VC Nội địa VN** | **Có HĐ GTGT** | $C6_i = \text{Tổng Cước Kéo Cont Về Kho Khách} \times Ratio_i$ | **GIỮ LẠI ĐẦU VN**, không cộng vào CIF, có hóa đơn nhà xe. |
| **$C7$** | **Giá EXW Xưởng TQ** | Giá tại xưởng | $C7_i = C1_i$ | Trị giá xuất xưởng của lô hàng. |
| **$C8$** | **Giá khai báo Hải quan (CIF)** | **Tờ khai HQ** | **$C8_i = C1_i + C2_i + C5_i$** | **Trị giá tính thuế Hải quan hàng FCL trên tờ khai.** |
| **$C9$** | **Thuế Nhập khẩu (%)** | Biểu thuế | Tra cứu theo mã HS từng mặt hàng | Áp dụng trên giá CIF $C8_i$. |
| **$C10$** | **Thuế Khác (%)** | Biểu thuế | Thuế TTĐB / Tự vệ (nếu có) | $(C8_i + \text{Thuế NK}) \times \text{Thuế suất TTĐB}$. |
| **$C11$** | **Thuế VAT (%)** | Luật Thuế | 8% hoặc 10% | Áp dụng trên $(CIF + \text{Thuế NK} + \text{Thuế TTĐB})$. |
| **$C12$** | **Tiền Thuế Trực Tiếp** | Biên lai HQ | $C12_i = C8_i \times C9_i + \text{Thuế khác}$ | Thuế nhập khẩu phải nộp tại cửa khẩu cảng. |
| **$C13$** | **Tiền Thuế VAT Tổng** | Nộp NSNN | $C13_i = (C8_i + C12_i) \times C11_i + (C3_i + C4_i + C6_i) \times C11_i$ | Gồm VAT hàng nhập khẩu + VAT dịch vụ nội địa cảng/xe. |
| **$C14$** | **Tổng Chi Phí Chưa VAT** | Giá thành | $C14_i = C1_i + C2_i + C3_i + C4_i + C5_i + C6_i + C12_i$ | **Giá thành nhập kho FCL thực tế chưa VAT.** |
| **$C15$** | **Tổng Giá Trị Xuất HĐ 1 Sổ** | **Hóa đơn GTGT** | $C15_i = C14_i + C13_i$ | **Tổng số tiền ghi trên Hóa đơn GTGT xuất cho khách.** |
| **$C16$** | **Khách Chuyển Thêm (Đợt 3)** | Dòng tiền | $C16_i = C15_i - \text{Tiền đã cọc Đợt 1 và Đợt 2}$ | Số tiền quyết toán cuối cùng khi hạ rỗng trả vỏ cont. |

---

## PHẦN 4: BẢNG SO SÁNH ĐỐI CHIẾU TRỰC DIỆN ĐẶC THÙ LCL VS FCL

| Tiêu Chí So Sánh | Mô Hình Hàng Gom Cont (LCL) | Mô Hình Hàng Nguyên Container (FCL) | Ý Nghĩa Nghiệp Vụ Cho AI & Kế Toán |
| :--- | :--- | :--- | :--- |
| **Cơ chế phân bổ Phí Ủy Thác** | **CHIA ĐỀU** theo số lượng dòng mặt hàng ($C3 = \text{Tổng UT} / \text{Số mục}$). | **PHÂN BỔ THEO GIÁ TRỊ HÀNG** $C1$ ($C4 = \text{Tổng UT} \times Ratio_i$). | LCL bảo vệ mặt hàng nhỏ; FCL tính theo tỷ lệ giá trị lô hàng ($1\% - 3\%$, tối thiểu 2tr). |
| **Phí Rủi Ro Hàng Giá Trị Cao** | **CÓ ÁP DỤNG** ($1\%$ phần vượt $K \times 100$tr). **Loại khỏi CIF**. | **KHÔNG ÁP DỤNG RIÊNG** (đã gộp trong giá cước cont). | Tránh tính trùng phí bảo hiểm cho khách đi nguyên cont. |
| **Xác định Giá tính thuế CIF** | **$CIF = C1 + C5 + C6$** (Tiền hàng + Phí khác TQ + Phí VC TQ). | **$CIF = C1 + C2 + C5$** (Tiền hàng + Phí NĐ TQ + Cước cont QT). | Đều chỉ cộng các khoản **KHÔNG CÓ HÓA ĐƠN VN** vào giá CIF. |
| **Phí dịch vụ đầu VN (Có HĐ)** | Phí VC VN ($C7$) + Phí khác VN ($C8$) + Phí UT ($C3$). | Phí Local cảng ($C3$) + Phí cước kéo xe ($C6$) + Phí UT ($C4$). | Đều **GIỮ LẠI ĐẦU VN** để tính giá thành, không cộng vào CIF hải quan. |
| **Hóa đơn GTGT xuất cho khách** | Hợp nhất toàn bộ chi phí vào đơn giá từng dòng hàng LCL. | Hợp nhất toàn bộ chi phí vào đơn giá từng dòng hàng FCL. | Khách hàng đều nhận được hóa đơn GTGT đầu vào hợp pháp $100\%$. |

---

## PHẦN 5: TIẾN TRÌNH DÒNG TIỀN THANH TOÁN 3 ĐỢT (CHUNG CHO CẢ LCL VÀ FCL)

1. **Đợt 1 (Cọc tiền mua hàng):**
   * Khách hàng thanh toán tiền mua hàng cho nhà cung cấp Trung Quốc ($C1$).
   * Tỷ lệ cọc chuẩn: $80\% - 100\%$; khách sỉ uy tín có thể được duyệt hạ cọc $50\%$.
2. **Đợt 2 (Thanh toán khi mở tờ khai / xuất hóa đơn):**
   $$\text{Thanh toán Đợt 2} = (\text{Trị giá khai báo CIF} + \text{Tổng thuế}) \times 102\% - \text{Tiền đã cọc Đợt 1}$$
   *(Đảm bảo thu đủ tiền thuế để Eureka nộp ngay vào Kho bạc Nhà nước khi thông quan).*
3. **Đợt 3 (Quyết toán khi giao hàng tại kho VN):**
   $$\text{Thanh toán Đợt 3} = \text{Tổng giá trị hóa đơn xuất ra (C16 LCL / C15 FCL)} - (\text{Tiền Đợt 1} + \text{Tiền Đợt 2})$$
   *(Tất toán toàn bộ chi phí cước vận chuyển, phí ủy thác và phụ phí phát sinh trước khi phát hàng).*