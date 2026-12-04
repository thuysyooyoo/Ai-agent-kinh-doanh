import openpyxl
import re

wb = openpyxl.load_workbook(r'C:\Users\thuyn\Downloads\Lọc xe nhanh.xlsx', data_only=True)
ws = wb.active

def clean_code(val):
    if val is None: return ''
    s = str(val).strip().replace('.', '')
    if s.endswith('.0'): s = s[:-2]
    return s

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

# Check all rows
audited = []
for r in range(9, ws.max_row + 1):
    c2 = str(ws.cell(r, 2).value or '').strip()
    c3 = str(ws.cell(r, 3).value or '').strip()
    c9 = clean_code(ws_items.cell(r, 9).value if 'ws_items' in locals() else ws.cell(r, 9).value)
    c11 = str(ws.cell(r, 11).value or '').strip()
    if not c2 and not c11:
        continue
    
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
    
    # 1. TB 77/2026 GACC & Dual Use
    # Row 9: Fiber laser marking machine 84561190
    if '8456' in c9 or 'khắc laser' in full_l or 'cắt laser' in full_l:
        th2_luongdung = 'Báo động: HS 8456 & Lưỡng dụng Laser'
        details.append('Máy gia công bằng tia laser (HS 8456) - Hải quan TQ kiểm soát mã Lưỡng dụng 6A205/2B001 (soi công suất W và hệ thống điều khiển)')
        advisory.append('BẮT BUỘC: 1) DataSheet/Catalogue thể hiện công suất nhỏ (30W), dùng in date dân dụng; 2) Tờ khai ghi cam kết: "Không thuộc mặt hàng kiểm soát xuất khẩu" (不属于出口管制物项).')
        
    # Row 32, 33: Taro cắt ren (8207)
    elif 'taro' in full_l or '8207' in c9:
        th2_luongdung = 'Báo động: Dụng cụ cắt gọt/Taro (HS 8207)'
        details.append('Mũi taro tạo ren hợp kim phủ TiCN (HS 8207) - Hải quan TQ kiểm tra độ cứng hợp kim/lớp phủ & mục đích dân dụng')
        advisory.append('Chuẩn bị: DataSheet TSKT vật liệu hợp kim và Bản cam kết hàng không phục vụ mục đích quân sự/lưỡng dụng.')

    # Row 53: Máy vát mép bo góc tròn thủy tinh (HS 8464)
    elif 'vát mép' in full_l and 'thủy tinh' in full_l:
        th2_luongdung = 'Báo động: TB 77/2026 GACC (Máy gia công thủy tinh 8464)'
        details.append('Thuộc phạm vi Thông báo 77/2026 GACC về quy chuẩn khai báo xuất khẩu máy mài/đánh bóng/gia công vật liệu (HS 8464)')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: Khai báo đầy đủ tham số cấm/hạn chế, số trục, và cam kết "Không thuộc mặt hàng kiểm soát xuất khẩu".')

    # Row 100: Máy mài dây đai mini để bàn (HS 8460)
    elif 'máy mài dây đai' in full_l or 'máy mài' in full_l:
        th2_luongdung = 'Báo động: TB 77/2026 GACC (Máy mài kim loại 8460)'
        details.append('Thuộc phạm vi trọng điểm Thông báo 77/2026 GACC đối với máy tiện, phay, mài kim loại (HS 8460)')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: Khai rõ máy cơ để bàn DIY không CNC, cam kết "Không thuộc mặt hàng kiểm soát xuất khẩu" (不属于出口管制物项).')

    # Row 102, 103: Máy đánh bóng kim loại KT2000, KT6808 (HS 8460)
    elif 'đánh bóng kim loại' in full_l:
        th2_luongdung = 'Báo động: TB 77/2026 GACC (Máy đánh bóng kim loại 8460)'
        details.append('Thuộc phạm vi trọng điểm Thông báo 77/2026 GACC đối với máy mài, đánh bóng kim loại (HS 8460)')
        advisory.append('BẮT BUỘC THEO TB 77/2026 GACC: Khai rõ máy đánh bóng rung cơ học công suất nhỏ (35W/60W), cam kết "Không thuộc mặt hàng kiểm soát xuất khẩu".')

    # Row 90: Thước quang WTB5-0550MM (HS 90318090)
    elif 'thước quang' in full_l or ('optical scale' in full_l and '9031' in c9):
        th2_luongdung = 'Báo động ĐỎ: Lưỡng dụng Thước quang CNC (Mã KS 2B006)'
        details.append('CỰC KỲ NHẠY CẢM: Thước quang đo tọa độ bàn trượt CNC thuộc Danh mục Lưỡng dụng 2026 (mã 2B006) & TB 77/2026 GACC')
        advisory.append('RỦI RO RẤT CAO: Bắt buộc cung cấp DataSheet chứng minh độ phân giải/độ chính xác ngoài khoảng kiểm soát lưỡng dụng (sai số > 5μm), chỉ dùng cho máy thông thường; nếu vượt ngưỡng phải xin GP Lưỡng dụng MOFCOM.')

    # Row 91: Bơm bánh răng Gear pump 84138119
    elif '841381' in c9 or ('bơm bánh răng' in full_l and '8413' in c9):
        th2_luongdung = 'Cảnh báo: Trùng tiền tố HS Lưỡng dụng hạt nhân (841381)'
        details.append('Tiền tố 841381 trùng với mã Lưỡng dụng hạt nhân 8413810020 (Bơm nhiều tầng sản xuất nước nặng)')
        advisory.append('Cung cấp DataSheet/Catalogue thể hiện rõ bơm bánh răng cấp dầu bôi trơn máy CNC thông thường, kèm Cam kết phi lưỡng dụng.')

    # Row 16, 17: Thiết bị thử cao áp 50kV
    elif '50kv' in full_l or 'cao áp' in full_l:
        th2_luongdung = 'Cảnh báo: Thiết bị thử cao áp 50kV (Soi chiếu Lưỡng dụng 3A225)'
        details.append('Thông số điện áp 50kV kích hoạt bộ lọc rủi ro tự động của Hải quan TQ (nghi vấn nguồn cao áp xung Lưỡng dụng 3A225)')
        advisory.append('Cung cấp DataSheet NSX chứng minh dòng thử nhỏ (mA), công suất thử dầu biến áp dân dụng, không phải nguồn cao áp xung đặc chủng.')

    # Row 27: Máy làm mát tủ điện R32 (84158391)
    if 'r32' in full_l or 'môi chất' in full_l:
        th1_gpxk = 'Lưu ý kiểm soát ODS/HFCs (Khí R32)'
        details.append('Môi chất R32 (HFC-32) thuộc kiểm soát Nghị định thư Montreal & MOFCOM; Mô tả ghi "chưa bơm dung môi" (Dry unit)')
        advisory.append('Khai báo Tờ khai TQ BẮT BUỘC ghi rõ: "未充注制冷剂" (Chưa nạp môi chất lạnh) kèm DataSheet xác nhận máy khô để không bị đòi GPXK ODS.')

    # Row 45, 46, 47, 48: Chăn chống cháy sợi thủy tinh (HS 7019)
    if 'chăn chống cháy' in full_l or 'sợi thủy tinh' in full_l:
        th5_thue = 'Báo động: Mất thuế XK (Hoàn 9% < VAT 13%)'
        details.append('Vải/chăn sợi thủy tinh (HS 7019.64/7019.90) bị cắt giảm thuế hoàn xuất khẩu còn 9% (thấp hơn VAT 13% -> Thiệt 4% thuế)')
        advisory.append('Lưu ý đàm phán giá FOB/chi phí với NCC do bị mất 4% thuế hoàn; kèm DataSheet khẳng định vải thủy tinh PCCC dân dụng (không phải sợi carbon 6815).')

    # Battery check
    if any(k in full_l for k in ['pin aa', 'dùng pin', 'kèm hộp đựng pin', '3.7v', 'chân sạc usb', 'điều khiển từ xa', 'remote']):
        if 'pin aa' in full_l:
            th4_pin = 'Báo động: Chứa/Dùng pin AA'
            details.append('Sản phẩm chạy pin AA (Đồng hồ báo thức) - Hải quan TQ kiểm soát gắt gao pin rời/pin kiềm (bị giảm hoàn thuế và an toàn cháy nổ)')
            advisory.append('QUY TẮC VÀNG: Bắt buộc tháo bỏ pin, xuất khẩu KHÔNG KÈM PIN RỜI bên trong hộp để tránh bị giữ hàng kiểm tra.')
        elif any(k in full_l for k in ['3.7v', 'chân sạc usb', 'ly-22', 'dc-918', 'cygm-2229', 'qx-w19', 'ds-7701']):
            th4_pin = 'Báo động: Tích hợp Pin sạc Lithium'
            details.append('Thiết bị có pin sạc tích hợp bên trong (3.7V / Sạc USB) - Phải tuân thủ quy định vận chuyển hàng có pin và kiểm soát thuế hoàn pin')
            advisory.append('Yêu cầu nhà xưởng cung cấp chứng chỉ kiểm định an toàn pin (MSDS, UN38.3) nếu hải quan hoặc hãng vận chuyển yêu cầu.')

    # Fashion / Textile check
    is_fashion = False
    if any(k in full_l for k in ['chân váy', 'áo len', 'giày', 'túi gắn sườn', 'túi đựng bút', 'quần tất', 'kính mắt', 'thời trang', 'kính râm']):
        is_fashion = True
    elif c9.startswith(('42', '61', '62', '64', '9004')):
        is_fashion = True
        
    if is_fashion:
        th3_thoitrang = 'Báo động: Thời trang / May mặc / Giày dép / IPR'
        details.append(f'Thuộc nhóm thời trang/may mặc/giày dép/kính mắt (Chương 42/61/62/64/9004) - Trọng điểm kiểm tra Bản quyền Sở hữu Trí tuệ (IPR)')
        advisory.append('Khai báo rõ ràng "Không hiệu" (No Brand) nếu hàng trơn; nếu có logo phải có Giấy ủy quyền thương hiệu chính hãng; khai đủ % thành phần sợi vải.')

    # Medical kit check
    if 'khâu vết thương' in full_l or 'sinh viên ngành y' in full_l:
        th2_luongdung = 'Cảnh báo: Dụng cụ phẫu thuật/khâu y tế'
        details.append('Bộ thực hành y khoa chứa dao mổ sắc nhọn, kéo, kẹp phẫu thuật inox - Dễ bị hải quan soi chiếu hàng lưỡng dụng y tế/vũ khí sắc nhọn')
        advisory.append('Khai báo rõ: "Bộ mô hình dụng cụ tập thực hành khâu vết thương cho sinh viên, không dùng trong phẫu thuật lâm sàng người".')

    has_risk = any(v != 'Bình thường' for v in [th1_gpxk, th2_luongdung, th3_thoitrang, th4_pin, th5_thue])
    audited.append({
        'row': r,
        'hs': c9,
        'name': c2,
        'model': c3,
        'vn': c11,
        'brand': brand,
        'th1': th1_gpxk,
        'th2': th2_luongdung,
        'th3': th3_thoitrang,
        'th4': th4_pin,
        'th5': th5_thue,
        'details': ' || '.join(details) if details else 'Bình thường, không dính cảnh báo chính sách rủi ro TQ',
        'advisory': ' || '.join(advisory) if advisory else '',
        'has_risk': has_risk
    })

print(f"Total scanned: {len(audited)}")
risk_items = [x for x in audited if x['has_risk']]
print(f"Total flagged RISK items: {len(risk_items)}")
for it in risk_items:
    print(f"Row {it['row']:3d} | HS: {it['hs']:8s} | Brand: {it['brand']:15s} | Risk: {it['details'][:70]}")
