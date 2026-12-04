import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_14_data = [
    {
        'stt': 84,
        'qcvn': 'QCVN 110:2023/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm gốc thông tin di động E-UTRA - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng đối với các thiết bị trạm gốc thông tin di động E-UTRA (4G LTE) hoạt động trong các băng tần số di động quy định tại Việt Nam (bao gồm các băng tần B1, B3, B5, B8, B28, B40, B41). Quy chuẩn quy định chi tiết yêu cầu kỹ thuật về máy phát và máy thu vô tuyến: độ chính xác tần số (sai số không quá ±0.05 ppm đối với trạm gốc thông thường và ±0.1 ppm đối với trạm gốc tế bào nhỏ), giới hạn công suất đầu ra định mức của máy phát, phát xạ mặt nạ phổ truyền dẫn (Spectrum Emission Mask), bức xạ tạp ngoài băng tại cổng anten (-36 dBm đến -30 dBm tùy dải tần) và độ nhạy máy thu.',
        'loai_tru': 'Không áp dụng đối với thiết bị trạm lặp (Repeater) thông tin di động LTE hoặc thiết bị đầu cuối vô tuyến cá nhân của người sử dụng (User Equipment).',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 908-1, ETSI TS 136 141',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn quốc tế ETSI EN 301 908-1 và bộ tiêu chuẩn kiểm thử kỹ thuật trạm gốc LTE ETSI TS 136 141.',
        'linh_vuc': 'Viễn thông / Thiết bị hạ tầng mạng di động 4G LTE và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 15/2023/TT-BTTTT ngày 20/11/2023 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 110:2023/BTTTT (thay thế QCVN 110:2017/BTTTT).'
    },
    {
        'stt': 85,
        'qcvn': 'QCVN 111:2023/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm lặp thông tin di động E-UTRA FDD - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng cho các thiết bị trạm lặp (Repeater) thông tin di động E-UTRA FDD (4G LTE) hoạt động trên các băng tần số FDD quy định. Quy chuẩn quy định giới hạn các thông số kỹ thuật vô tuyến: sai số tần số phát lại, độ phẳng hệ số khuếch đại (gain flatness) trong dải tần số hoạt động, công suất phát xạ cực đại của bộ lặp, giới hạn phát xạ tạp ngoài băng tại cổng anten, suy hao xuyên điều chế máy phát và khả năng chống nhiễu kề băng.',
        'loai_tru': 'Không áp dụng đối với trạm gốc LTE trực tiếp hoặc các thiết bị trạm lặp hoạt động ở chế độ phân chia theo thời gian TDD.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI TS 136 143, ETSI TS 136 141',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn quốc tế đo kiểm trạm lặp LTE ETSI TS 136 143 và tiêu chuẩn kiểm thử chung.',
        'linh_vuc': 'Viễn thông / Thiết bị phụ trợ mạng di động 4G LTE và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 16/2023/TT-BTTTT ngày 23/11/2023 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 111:2023/BTTTT (thay thế QCVN 111:2017/BTTTT).'
    },
    {
        'stt': 86,
        'qcvn': 'QCVN 113:2017/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ đối với thiết bị DECT',
        'pham_vi': 'Áp dụng đối với các thiết bị điện thoại không dây loại kéo dài thuê bao vô tuyến sử dụng công nghệ DECT hoạt động trong băng tần số từ 1880 MHz đến 1900 MHz. Quy chuẩn quy định chi tiết yêu cầu về tương thích điện từ (EMC), bao gồm: giới hạn phát xạ tạp bức xạ vỏ máy từ 30 MHz đến 12,75 GHz, giới hạn phát xạ dẫn qua cổng nguồn AC từ 0,15 MHz đến 30 MHz và các thử nghiệm miễn nhiễm điện từ (phóng tĩnh điện ESD ±4 kV tiếp xúc / ±8 kV không khí, miễn nhiễm bức xạ vô tuyến dải tần 80 MHz đến 2,7 GHz, miễn nhiễm sụt áp cổng AC).',
        'loai_tru': 'Không áp dụng đối với thiết bị điện thoại không dây sử dụng công nghệ Wi-Fi hoặc thiết bị vô tuyến điện thoại di động mặt đất sử dụng sóng di động GSM/WCDMA/LTE thông thường.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 489-6, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn kỹ thuật châu Âu ETSI EN 301 489-6 chuyên biệt cho thiết bị DECT và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị đầu cuối vô tuyến điện DECT và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 18/2017/TT-BTTTT ngày 11/09/2017 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 113:2017/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_14_data):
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
print(f"Successfully added Batch 14 (QCVNs 84-86) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_14_data:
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

print(f"Successfully appended Batch 14 to RAG TXT: {txt_path}")
