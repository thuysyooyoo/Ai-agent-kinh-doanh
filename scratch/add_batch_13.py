import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_13_data = [
    {
        'stt': 81,
        'qcvn': 'QCVN 112:2017/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị vô tuyến truyền dữ liệu băng rộng',
        'pham_vi': 'Áp dụng cho các thiết bị vô tuyến truyền dữ liệu băng rộng (thiết bị Wi-Fi, WAS/RLAN, mạng cục bộ không dây) hoạt động trong các dải tần 2,4 GHz và 5 GHz. Quy chuẩn quy định các yêu cầu kỹ thuật và phương pháp đo thử nghiệm tương thích điện từ (EMC) bao gồm: giới hạn phát xạ dẫn tại cổng nguồn AC (0,15 MHz đến 30 MHz), giới hạn bức xạ vỏ máy (30 MHz đến 6 GHz) và các thử nghiệm miễn nhiễm điện từ (phóng tĩnh điện ESD ±4 kV tiếp xúc và ±8 kV không khí, miễn nhiễm bức xạ vô tuyến dải 80 MHz đến 6 GHz, xung sét cổng nguồn).',
        'loai_tru': 'Không áp dụng cho các thiết bị đầu cuối vô tuyến thuộc mạng viễn thông di động mặt đất tế bào hoặc thiết bị vi ba truyền dẫn điểm-điểm cố định.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 489-17, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC chung cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 301 489-17 cho thiết bị truyền dẫn băng rộng và tiêu chuẩn quốc gia về tương thích điện từ TCVN 8241.',
        'linh_vuc': 'Viễn thông / Thiết bị truyền dữ liệu vô tuyến băng rộng và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 18/2017/TT-BTTTT ngày 11/09/2017 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 112:2017/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 82,
        'qcvn': 'QCVN 88:2015/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về phát xạ vô tuyến đối với thiết bị truy nhập vô tuyến tốc độ cao băng tần 60 GHz',
        'pham_vi': 'Áp dụng đối với các thiết bị truy nhập vô tuyến truyền dữ liệu tốc độ cao (WLAN/WPAN cự ly ngắn như Wi-Fi chuẩn 802.11ad/ay) hoạt động trong dải tần số từ 57 GHz đến 66 GHz. Quy chuẩn quy định giới hạn mật độ công suất bức xạ đẳng hướng tương đương tối đa (EIRP) không vượt quá 40 dBm (và mật độ phổ công suất EIRP tối đa là 13 dBm/MHz), giới hạn phát xạ tạp ngoài băng tại cổng anten hoặc bức xạ vỏ máy từ 30 MHz đến 40 GHz.',
        'loai_tru': 'Không áp dụng đối với các thiết bị truyền dẫn vô tuyến vi ba điểm - điểm ngoài trời dung lượng lớn hoạt động ở băng tần 60 GHz.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 47:2015/BTTTT, ETSI EN 302 567, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn phổ tần số vô tuyến (QCVN 47:2015), tiêu chuẩn kỹ thuật châu Âu ETSI EN 302 567 cho thiết bị vô tuyến băng tần 60 GHz và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị truy nhập vô tuyến tốc độ cao và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 12/2015/TT-BTTTT ngày 28/05/2015 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 88:2015/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 83,
        'qcvn': 'QCVN 56:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị vô tuyến nghiệp dư',
        'pham_vi': 'Áp dụng cho các thiết bị thu phát vô tuyến sử dụng cho nghiệp vụ di động vô tuyến nghiệp dư hoạt động trong các dải tần số HF, VHF, UHF được phân bổ. Quy chuẩn quy định chi tiết yêu cầu về độ ổn định tần số (sai lệch không quá 10 Hz đến 100 Hz tùy dải tần), giới hạn công suất phát xạ cực đại (PEP) đối với các loại điều chế AM, FM, SSB, CW và phát xạ tạp ngoài băng phải thấp hơn ít nhất 40 dB đến 60 dB so với công suất sóng mang chính.',
        'loai_tru': 'Không áp dụng đối với thiết bị vô tuyến phục vụ quốc phòng, an ninh hoặc các thiết bị thông tin vô tuyến thương mại chuyên dụng.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 47:2015/BTTTT, ETSI EN 301 783, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn phổ tần số vô tuyến (QCVN 47:2015), tiêu chuẩn kỹ thuật châu Âu ETSI EN 301 783 về thiết bị vô tuyến nghiệp dư và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện nghiệp dư và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 56:2011/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_13_data):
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
print(f"Successfully added Batch 13 (QCVNs 81-83) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_13_data:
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

print(f"Successfully appended Batch 13 to RAG TXT: {txt_path}")
