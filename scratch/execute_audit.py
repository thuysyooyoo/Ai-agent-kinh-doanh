import os
import shutil
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

FILE_PATH = r"C:\Users\thuyn\Downloads\Lọc xe nhanh.xlsx"
DIR_NAME, BASE_NAME = os.path.split(FILE_PATH)
NAME_PART, EXT_PART = os.path.splitext(BASE_NAME)
BACKUP_PATH = os.path.join(DIR_NAME, f"{NAME_PART}_backup{EXT_PART}")

# 1. Create Backup
shutil.copyfile(FILE_PATH, BACKUP_PATH)
print(f"Backup created at: {BACKUP_PATH}")

wb = openpyxl.load_workbook(FILE_PATH)
ws = wb.active

# Clean helper
def clean_code(val):
    if val is None: return ''
    s = str(val).strip().replace('.', '')
    if s.endswith('.0'): s = s[:-2]
    return s

import re
def extract_brand(desc):
    desc_l = desc.lower()
    if any(k in desc_l for k in ['không hiệu', 'ko hiệu', 'k hiệu', 'không nhãn hiệu', 'k nhãn', 'k brand', 'no brand']):
        return 'Không hiệu'
    m = re.search(r'(?:nhãn hiệu|thương hiệu|hiệu|brand)\s*[:\s]*([a-zA-Z0-9\s\.\-_]+?)(?=[,\.\;\n]|$|\s+kt|\s+mới|\s+nsx|\s+model|\s+mã)', desc, re.IGNORECASE)
    if m:
        b = m.group(1).strip()
        if not b or b.lower() in ['không', 'ko', 'k', 'không hiệu', 'ko hiệu', 'k hiệu', 'không có', 'none', 'k có', 'khong', 'no brand', 'oem']:
            return 'Không hiệu'
        return b
    return 'Không rõ nhãn hiệu'

# 2. Setup Headers
HEADER_ROW = 8
ws.cell(row=HEADER_ROW, column=11, value="Mô tả chi tiết tiếng Việt & Thông số kỹ thuật")

audit_headers = [
    "Thương hiệu / Nhãn hiệu",
    "TH1: GPXK MOFCOM / ODS",
    "TH2: Lưỡng dụng & TB 77/2026 GACC (HS 8456-8466)",
    "TH3: Thời trang / May mặc / Giày dép / IPR",
    "TH4: Pin & Thiết bị dùng điện / An toàn cháy nổ",
    "TH5: Mất thuế hoàn XK (Hoàn < VAT)",
    "Chi tiết Đánh giá Rủi ro (Căn cứ NotebookLM & HQ Trung Quốc)",
    "Tư vấn Hồ sơ giải trình & Hướng dẫn khai báo Hải quan TQ"
]

header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
yellow_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
red_flag_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
bright_yellow = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

# Apply header format to all cols 1 to 19
for col_idx, h_text in enumerate(audit_headers, 12):
    cell = ws.cell(row=HEADER_ROW, column=col_idx, value=h_text)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for c in range(1, 12):
    cell = ws.cell(row=HEADER_ROW, column=c)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

ws.row_dimensions[HEADER_ROW].height = 32

total_scanned = 0
flagged_count = 0

for r in range(HEADER_ROW + 1, ws.max_row + 1):
    c1 = ws.cell(row=r, column=1).value
    c2 = str(ws.cell(row=r, column=2).value or '').strip()
    c3 = str(ws.cell(row=r, column=3).value or '').strip()
    c9 = clean_code(ws.cell(row=r, column=9).value)
    c11 = str(ws.cell(row=r, column=11).value or '').strip()

    if not c2 and not c11:
        continue

    total_scanned += 1
    full_text = f"{c2} {c3} {c11}".strip()
    full_l = full_text.lower()
    brand = extract_brand(c11 if c11 else full_text)

    th1_gpxk = 'Bình thường'
    th2_luongdung = 'Bình thường'
    th3_thoitrang = 'Bình thường'
    th4_pin = 'Bình thường'
    th5_thue = 'Bình thường'
    
    details = []
    advisory = []
    is_severe = False

    # --- RULE CHECKING ---

    # 1. HS 8456 Laser marking
    if '8456' in c9 or 'khắc laser' in full_l or 'cắt laser' in full_l or 'fiber laser' in full_l:
        th2_luongdung = 'Báo động: HS 8456 & Lưỡng dụng Laser'
        details.append('Máy gia công bằng tia laser (HS 8456.11) thuộc nhóm công nghệ cao, Hải quan TQ kiểm soát nghiêm ngặt mã Lưỡng dụng 6A205/2B001 (soi công suất W và hệ thống điều khiển)')
        advisory.append('BẮT BUỘC: 1) Cung cấp DataSheet/Catalogue thể hiện rõ công suất nhỏ (30W), dùng in date dân dụng; 2) Trên tờ khai HQ TQ bắt buộc ghi rõ cam kết: "Không thuộc mặt hàng kiểm soát xuất khẩu" (不属于出口管制物项).')
        is_severe = True

    # 2. Taro ren (HS 8207)
    elif 'taro' in full_l or '8207' in c9:
        th2_luongdung = 'Báo động: Dụng cụ cắt gọt/Taro (HS 8207)'
        details.append('Mũi taro tạo ren hợp kim phủ TiCN (HS 8207) - Hải quan TQ kiểm tra độ cứng hợp kim/lớp phủ & mục đích dân dụng')
        advisory.append('Chuẩn bị: DataSheet TSKT vật liệu thép không gỉ/carbide và Bản cam kết hàng không phục vụ mục đích quân sự/lưỡng dụng.')

    # 3. Máy vát mép bo góc tròn thủy tinh SANGYE (HS 8464)
    elif 'vát mép' in full_l and 'thủy tinh' in full_l:
        th2_luongdung = 'Báo động TRỌNG ĐIỂM: TB 77/2026 GACC (Máy gia công thủy tinh 8464)'
        details.append('Thuộc phạm vi điều chỉnh trực tiếp của Thông báo số 77/2026 GACC về quy chuẩn khai báo xuất khẩu máy mài/đánh bóng/gia công vật liệu (HS 8464)')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: 1) Khai báo đầy đủ tham số quản lý cấm/hạn chế (máy khí nén cơ học, không CNC, R2-R50); 2) Ghi rõ cam kết: "Không thuộc mặt hàng kiểm soát xuất khẩu" (不属于出口管制物项); 3) Khai đầy đủ tên người nhận hàng nước ngoài.')
        is_severe = True

    # 4. Máy mài dây đai mini để bàn (HS 8460)
    elif 'máy mài dây đai' in full_l or ('máy mài' in full_l and 'dây đai' in full_l):
        th2_luongdung = 'Báo động TRỌNG ĐIỂM: TB 77/2026 GACC (Máy mài kim loại 8460)'
        details.append('Thuộc phạm vi kiểm soát trực tiếp ngặt nghèo của Thông báo 77/2026 GACC đối với máy tiện, phay, mài kim loại (HS 8460)')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: 1) Khai rõ máy mài dây đai để bàn mini DIY, công suất 100W, không CNC; 2) Ghi rõ câu cam kết trên tờ khai: "Không thuộc mặt hàng kiểm soát xuất khẩu" (不属于出口管制物项).')
        is_severe = True

    # 5. Máy đánh bóng kim loại KT2000, KT6808 (HS 8460)
    elif 'đánh bóng kim loại' in full_l:
        th2_luongdung = 'Báo động TRỌNG ĐIỂM: TB 77/2026 GACC (Máy đánh bóng kim loại 8460)'
        details.append('Thuộc phạm vi kiểm soát trực tiếp của Thông báo 77/2026 GACC đối với máy mài, đánh bóng kim loại (HS 8460). Hiệu KYNGTY')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: 1) Khai báo máy đánh bóng rung cơ học công suất nhỏ (35W/60W), ghi rõ cam kết: "Không thuộc mặt hàng kiểm soát xuất khẩu"; 2) Kiểm tra nhãn hiệu KYNGTY có ủy quyền từ NSX Putian Congrui.')
        is_severe = True

    # 6. Thước quang WTB5-0550MM (HS 90318090)
    elif 'thước quang' in full_l or ('optical scale' in full_l and '9031' in c9):
        th2_luongdung = 'BÁO ĐỘNG ĐỎ: Lưỡng dụng Thước quang CNC (Mã KS 2B006)'
        details.append('CỰC KỲ NHẠY CẢM: Thước quang đo tọa độ bàn trượt CNC thuộc Danh mục Lưỡng dụng 2026 (mã 2B006) & TB 77/2026 GACC')
        advisory.append('RỦI RO RẤT CAO: Bắt buộc NSX Guangzhou Yibang cung cấp Technical DataSheet chứng minh độ phân giải/độ chính xác ngoài khoảng kiểm soát lưỡng dụng (sai số > 5μm), chỉ dùng cho máy cơ/CNC thông thường; nếu vượt ngưỡng bắt buộc phải xin GP Lưỡng dụng MOFCOM.')
        is_severe = True

    # 7. Bơm bánh răng Gear pump 84138119
    elif '841381' in c9 or ('bơm bánh răng' in full_l and '8413' in c9):
        th2_luongdung = 'Cảnh báo: Trùng tiền tố HS Lưỡng dụng hạt nhân (841381)'
        details.append('Tiền tố 841381 trùng với mã Lưỡng dụng hạt nhân 8413810020 (Bơm nhiều tầng sản xuất nước nặng theo Danh mục Lưỡng dụng 2026)')
        advisory.append('Cung cấp DataSheet/Catalogue thể hiện rõ bơm bánh răng cấp dầu bôi trơn máy CNC dân dụng thông thường, lưu lượng 900L/h, vật liệu gang đúc, kèm Cam kết phi lưỡng dụng.')

    # 8. Thiết bị thử cao áp 50kV (Row 16, 17)
    elif '50kv' in full_l or ('máy biến áp thử nghiệm' in full_l and '50kv' in full_l):
        th2_luongdung = 'Cảnh báo: Thiết bị thử cao áp 50kV (Soi chiếu Lưỡng dụng 3A225)'
        details.append('Thông số "50kV" kích hoạt bộ lọc rủi ro tự động của Hải quan TQ (nghi vấn nguồn cao áp xung Lưỡng dụng hạt nhân 3A225 theo NotebookLM)')
        advisory.append('Khuyên khách hàng nên đăng ký đi luồng nhanh; bắt buộc NSX cung cấp Technical DataSheet thể hiện dòng thử nghiệm nhỏ (mA), phục vụ kiểm tra dầu biến áp dân dụng, không phải nguồn cao áp xung đặc chủng.')

    # 9. Máy đóng nắp chai Vacxin (Row 34)
    elif 'vacxin' in full_l or 'vaccine' in full_l:
        th2_luongdung = 'Cảnh báo: Tên hàng nhạy cảm Lưỡng dụng sinh học (Từ khóa "Vacxin")'
        details.append('Từ khóa "Vacxin" dễ kích hoạt cảnh báo rủi ro Danh mục Lưỡng dụng 2B352 (Thiết bị sinh học/vắc-xin)')
        advisory.append('TUYỆT ĐỐI KHÔNG dùng từ "vắc-xin" (疫苗) khi dịch tờ khai tiếng Trung; chỉ khai: "Máy đóng nắp chai lọ bằng khí nén dân dụng" (气动压盖机).')

    # 10. Bộ thực hành khâu vết thương (Row 65)
    elif 'khâu vết thương' in full_l or 'sinh viên ngành y' in full_l:
        th2_luongdung = 'Cảnh báo: Dụng cụ y tế có dao kéo sắc nhọn'
        details.append('Bộ kit thực hành y khoa chứa dao mổ sắc nhọn, kéo, kẹp phẫu thuật inox và túi da - Dễ bị hải quan soi chiếu an toàn')
        advisory.append('Khai báo rõ ràng: "Bộ mô hình dụng cụ tập thực hành khâu vết thương cho sinh viên, không dùng trong phẫu thuật lâm sàng người".')

    # 11. Mắt camera lùi AHD1080P (Row 104)
    elif 'camera' in full_l and 'lùi' in full_l:
        th2_luongdung = 'Cảnh báo: Thiết bị quang điện tử / Camera lùi'
        details.append('Mắt camera AHD1080P gắn cabin ô tô - Cần tránh bị hệ thống nghi ngờ camera nhìn đêm quân sự 6A203')
        advisory.append('Khai báo rõ: "Camera analog AHD hỗ trợ quan sát lùi xe dân dụng, không kèm bộ nhớ ghi hình độc lập, không có ống kính nhìn đêm quân sự".')

    # 12. Máy làm mát tủ điện R32 (84158391)
    if 'r32' in full_l or ('môi chất' in full_l and 'làm mát tủ điện' in full_l):
        th1_gpxk = 'Lưu ý kiểm soát ODS/HFCs (Khí R32)'
        details.append('Môi chất R32 (HFC-32) thuộc kiểm soát Nghị định thư Montreal & MOFCOM; Mô tả ghi rõ "chưa bơm dung môi" (Dry unit)')
        advisory.append('Khai báo trên Tờ khai HQ Trung Quốc BẮT BUỘC ghi rõ: "未充注制冷剂" (Chưa nạp môi chất lạnh) kèm DataSheet xác nhận máy khô để không bị yêu cầu GP ODS/HFCs.')

    # 13. Chăn chống cháy sợi thủy tinh (HS 7019)
    if 'chăn chống cháy' in full_l or ('sợi thủy tinh' in full_l and 'chăn' in full_l):
        th5_thue = 'Báo động: MẤT THUẾ HOÀN XK (Hoàn 9% < VAT 13%)'
        details.append('Vải/chăn sợi thủy tinh (HS 7019.64/7019.90) bị cắt giảm thuế hoàn xuất khẩu còn 9% (thấp hơn VAT 13% -> Bên bán TQ MẤT 4% THUẾ HOÀN theo NotebookLM & Danh mục hoàn thuế)')
        advisory.append('Lưu ý đàm phán giá FOB/chi phí với NCC do bị mất 4% thuế hoàn; chuẩn bị DataSheet khẳng định vải thủy tinh PCCC dân dụng (tránh bị nghi ngờ là sợi carbon 6815).')

    # 14. Pin & Thiết bị dùng điện
    if any(k in full_l for k in ['pin aa', 'dùng pin', 'kèm hộp đựng pin', '3.7v', 'chân sạc usb', 'remote', 'điều khiển từ xa', 'qx-w19', 'dc-918', 'ly-22', 'cygm-2229', 'ds-7701']):
        if 'pin aa' in full_l or ('đồng hồ báo thức' in full_l and 'pin' in full_l):
            th4_pin = 'Báo động: Chứa/Dùng pin AA (Nguy cơ kiểm tra pin)'
            details.append('Sản phẩm chạy pin AA (Đồng hồ báo thức) - Hải quan TQ kiểm soát gắt gao pin rời/pin kiềm (bị giảm hoàn thuế và an toàn cháy nổ)')
            advisory.append('QUY TẮC BẮT BUỘC: Đóng gói KHÔNG KÈM PIN RỜI (tháo bỏ pin AA khỏi hộp sản phẩm), chỉ xuất vỏ đồng hồ máy cơ/điện tử để thông quan trơn tru.')
        elif 'kèm hộp đựng pin' in full_l:
            th4_pin = 'Lưu ý: Kèm hộp đựng pin'
            details.append('Dây đèn LED kèm hộp pin - Kiểm tra đảm bảo không chứa pin rời bên trong hộp')
            advisory.append('Đảm bảo xuất khẩu không kèm pin khô bên trong hộp pin.')
        elif any(k in full_l for k in ['3.7v', 'chân sạc usb', 'qx-w19', 'dc-918', 'ly-22', 'cygm-2229', 'ds-7701', 'đèn hậu', 'đèn xe đạp', 'máy cạo râu']):
            th4_pin = 'Báo động: Tích hợp Pin sạc Lithium (3.7V / Sạc USB)'
            details.append('Thiết bị có pin sạc Lithium tích hợp bên trong (3.7V / Sạc USB) - Phải tuân thủ quy định an toàn vận chuyển hàng có pin và kiểm tra thuế hoàn pin')
            advisory.append('1) Khai báo rõ "Thiết bị có pin lithium gắn trong"; 2) Chuẩn bị sẵn tài liệu kiểm định an toàn pin (MSDS, UN38.3) nếu hải quan/hãng vận chuyển yêu cầu.')

    # 15. Thời trang / May mặc / Giày dép / IPR
    is_fashion = False
    if any(k in full_l for k in ['chân váy', 'áo len', 'giày', 'túi gắn sườn', 'túi đựng bút', 'quần tất', 'kính mắt', 'thời trang', 'kính râm', 'thú bông']):
        is_fashion = True
    elif c9.startswith(('42', '61', '62', '64', '9004')):
        is_fashion = True

    if is_fashion:
        th3_thoitrang = 'Báo động: Thời trang / May mặc / Giày dép / IPR'
        details.append(f'Thuộc nhóm thời trang/may mặc/giày dép/kính mắt (Chương 42/61/62/64/9004) - Trọng điểm kiểm tra Bản quyền Sở hữu Trí tuệ (IPR) của HQ Trung Quốc')
        advisory.append('Khai báo trung thực "Không hiệu" (No Brand) nếu hàng trơn; nếu có logo phải có Giấy ủy quyền thương hiệu chính hãng; khai chi tiết đầy đủ % tỷ lệ thành phần sợi vải.')

    # Check if this row has any risk flagged
    has_risk = any(v != 'Bình thường' for v in [th1_gpxk, th2_luongdung, th3_thoitrang, th4_pin, th5_thue])

    # Populate cell values
    ws.cell(row=r, column=12, value=brand)
    ws.cell(row=r, column=13, value=th1_gpxk)
    ws.cell(row=r, column=14, value=th2_luongdung)
    ws.cell(row=r, column=15, value=th3_thoitrang)
    ws.cell(row=r, column=16, value=th4_pin)
    ws.cell(row=r, column=17, value=th5_thue)
    ws.cell(row=r, column=18, value=' || '.join(details) if details else 'Bình thường, không dính 5 trường hợp rủi ro chính sách TQ')
    ws.cell(row=r, column=19, value=' || '.join(advisory) if advisory else '')

    # Apply row styling
    total_cols = 19
    if has_risk:
        flagged_count += 1
        current_fill = bright_yellow if is_severe else yellow_fill
        for col_idx in range(1, total_cols + 1):
            cell = ws.cell(row=r, column=col_idx)
            cell.fill = current_fill
            cell.border = thin_border
    else:
        for col_idx in range(1, total_cols + 1):
            cell = ws.cell(row=r, column=col_idx)
            cell.fill = PatternFill(fill_type=None)
            cell.border = thin_border

# Set column widths
ws.column_dimensions['A'].width = 6
ws.column_dimensions['B'].width = 28
ws.column_dimensions['C'].width = 20
ws.column_dimensions['D'].width = 8
ws.column_dimensions['E'].width = 10
ws.column_dimensions['F'].width = 12
ws.column_dimensions['G'].width = 14
ws.column_dimensions['H'].width = 12
ws.column_dimensions['I'].width = 14
ws.column_dimensions['J'].width = 10
ws.column_dimensions['K'].width = 45
ws.column_dimensions['L'].width = 18
ws.column_dimensions['M'].width = 25
ws.column_dimensions['N'].width = 38
ws.column_dimensions['O'].width = 32
ws.column_dimensions['P'].width = 32
ws.column_dimensions['Q'].width = 32
ws.column_dimensions['R'].width = 55
ws.column_dimensions['S'].width = 58

# Save workbook
try:
    wb.save(FILE_PATH)
    saved_path = FILE_PATH
except PermissionError:
    saved_path = os.path.join(DIR_NAME, f"{NAME_PART}_audited{EXT_PART}")
    wb.save(saved_path)
    print(f"Excel file was open. Saved to: {saved_path}")

print(f"SUCCESS: Audited {total_scanned} items. Flagged {flagged_count} risk items highlighted in '{saved_path}'.")
