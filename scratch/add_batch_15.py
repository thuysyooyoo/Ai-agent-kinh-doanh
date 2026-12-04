import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_15_data = [
    {
        'stt': 87,
        'qcvn': 'QCVN 70:2013/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về phổ tần số và tương thích điện từ đối với thiết bị truyền thanh không dây sử dụng kỹ thuật điều tần (FM) băng tần từ 54 MHz đến 68 MHz',
        'pham_vi': 'Áp dụng cho các thiết bị truyền thanh không dây hoạt động bằng kỹ thuật điều tần (FM) trong dải tần số vô tuyến từ 54 MHz đến 68 MHz. Quy chuẩn quy định chi tiết: độ lệch tần số cực đại không vượt quá ± 75 kHz, công suất phát xạ tạp ngoài băng (Spurious Emission) tại cổng anten phải thấp hơn ít nhất 60 dB so với công suất của sóng mang chính, và độ ổn định tần số phát xạ (sai số tần số không quá ± 2 kHz).',
        'loai_tru': 'Không áp dụng đối với thiết bị máy phát sóng FM thương mại dành cho đài phát thanh công cộng công suất lớn (dải tần 87 MHz - 108 MHz) hoặc máy đàm thoại VHF hàng hải.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 220, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 300 220 về thiết bị vô tuyến dải ngắn và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị truyền thanh không dây và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 26/2013/TT-BTTTT ngày 30/12/2013 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 70:2013/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 88,
        'qcvn': 'QCVN 77:2013/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về phổ tần số và tương thích điện từ của máy phát hình kỹ thuật số DVB-T2',
        'pham_vi': 'Áp dụng cho các máy phát sóng hình kỹ thuật số mặt đất sử dụng chuẩn DVB-T2 với độ rộng băng tần kênh là 8 MHz. Quy chuẩn quy định chi tiết giới hạn: dải sai số tần số trung tâm của sóng mang không quá ±100 Hz, giới hạn phát xạ không mong muốn ngoài băng (Out-of-band Emission) tuân theo mặt nạ phổ (Spectrum Mask) để tránh gây nhiễu kênh kề, công suất phát xạ tạp tại cổng anten phải ≤ -60 dBc.',
        'loai_tru': 'Không áp dụng đối với máy phát hình tương tự (analog) hoặc máy phát hình kỹ thuật số sử dụng các chuẩn phát sóng khác ngoài DVB-T2.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 118:2018/BTTTT, ETSI EN 302 755, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ thiết bị đa phương tiện (QCVN 118:2018), tiêu chuẩn quốc tế DVB-T2 ETSI EN 302 755 và tiêu chuẩn đo kiểm phát xạ điện từ.',
        'linh_vuc': 'Viễn thông / Máy phát sóng truyền hình số mặt đất DVB-T2',
        'van_ban': 'Thông tư số 26/2013/TT-BTTTT ngày 30/12/2013 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 77:2013/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 89,
        'qcvn': 'QCVN 11:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với rơ moóc và sơ mi rơ moóc',
        'pham_vi': 'Áp dụng đối với rơ moóc và sơ mi rơ moóc (bao gồm rơ moóc tải, sơ mi rơ moóc tải, sơ mi rơ moóc chở container...) sản xuất, lắp ráp và nhập khẩu mới tại Việt Nam. Quy chuẩn quy định chi tiết: giới hạn kích thước bao lớn nhất (chiều rộng tối đa 2,5 m, chiều cao tối đa 4,2 m), tải trọng phân bổ lên các trục xe, cấu trúc kết cấu và độ bền kéo của chốt kéo (Kingpin đường kính phi 50 hoặc phi 90 theo tiêu chuẩn ISO 337), hiệu quả phanh chính (phanh khí nén hoặc phanh thủy lực) đạt gia tốc chậm dần tối thiểu quy định, hệ thống chiếu sáng/tín hiệu cảnh báo phía sau.',
        'loai_tru': 'Không áp dụng đối với rơ moóc chuyên dùng phục vụ mục đích quốc phòng, an ninh hoặc rơ moóc phục vụ thi công công trình nội bộ trong khu vực giới hạn (không tham gia giao thông đường bộ).',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, TCVN 6211, TCVN 6529, ISO 337, TCVN 6438:2018',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), các tiêu chuẩn quốc tế ISO 337 về chốt kéo, tiêu chuẩn TCVN 6211/6529 về khối lượng và kích thước xe cơ giới.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Rơ moóc, sơ mi rơ moóc)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 11:2024/BGTVT (thay thế QCVN 11:2015/BGTVT).'
    }
]

# Update Excel
wb = openpyxl.load_workbook(my_excel)
ws = wb['QCVN & TCVN liên quan']

thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)
fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
font_main = Font(name="Segoe UI", size=10, color="1F2937")

start_row = ws.max_row + 1

for i, item in enumerate(batch_15_data):
    current_row = start_row + i
    row_vals = [
        item['stt'],
        item['qcvn'],
        item['ten_qcvn'],
        item['pham_vi'],
        item['loai_tru'],
        item['bo_quan_ly'],
        item['tcvn'],
        item['mo_ta_tcvn'],
        item['linh_vuc'],
        item['van_ban']
    ]
    ws.append(row_vals)
    
    fill = fill_zebra if item['stt'] % 2 == 1 else fill_white
    for c_idx in range(1, 11):
        cell = ws.cell(row=current_row, column=c_idx)
        cell.font = font_main
        cell.fill = fill
        cell.border = thin_border
        if c_idx in [1, 2, 6, 9]:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

wb.save(my_excel)
print(f"Successfully added Batch 15 (QCVNs 87-89) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_15_data:
        f.write(f"\n[MỤC {item['stt']}]\n")
        f.write(f"Bộ quản lý chuyên ngành: {item['bo_quan_ly']}\n")
        f.write(f"Quy chuẩn kỹ thuật (QCVN): {item['qcvn']}\n")
        f.write(f"Tên Quy chuẩn: {item['ten_qcvn']}\n")
        f.write(f"Phạm vi áp dụng chi tiết: {item['pham_vi']}\n")
        f.write(f"Đối tượng/Trường hợp loại trừ: {item['loai_tru']}\n")
        f.write(f"Tiêu chuẩn liên quan (TCVN): {item['tcvn']}\n")
        f.write(f"Mô tả TCVN & Nội dung viện dẫn: {item['mo_ta_tcvn']}\n")
        f.write(f"Lĩnh vực quản lý: {item['linh_vuc']}\n")
        f.write(f"Văn bản pháp luật ban hành/liên quan: {item['van_ban']}\n")
        f.write("-" * 60 + "\n")

print(f"Successfully appended Batch 15 to RAG TXT: {txt_path}")
