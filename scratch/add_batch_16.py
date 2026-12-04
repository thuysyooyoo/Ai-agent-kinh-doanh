import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_16_data = [
    {
        'stt': 90,
        'qcvn': 'QCVN 119:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe chở người bốn bánh có gắn động cơ',
        'pham_vi': 'Áp dụng cho các loại xe chở người bốn bánh có gắn động cơ (như xe điện chở khách tham quan, xe chơi golf, xe chở khách trong khu du lịch nội bộ hạn chế) chở dưới 15 người kể cả người lái. Quy chuẩn quy định chi tiết: giới hạn tốc độ thiết kế lớn nhất không vượt quá 30 km/h, yêu cầu hiệu quả hệ thống phanh chính đạt quãng đường phanh ≤ 8m từ tốc độ 20 km/h, đai an toàn 2 điểm hoặc 3 điểm tại các vị trí ngồi, và yêu cầu cách điện cao áp đối với xe điện (điện trở cách điện giữa hệ thống truyền động điện và khung gầm vỏ xe ≥ 100 Ω/V).',
        'loai_tru': 'Không áp dụng đối với các xe ô tô chở người thông thường tham gia giao thông tốc độ cao trên đường quốc lộ/cao tốc công cộng (áp dụng QCVN 09:2024/BGTVT).',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, TCVN 6211, TCVN 6529, TCVN 6438:2018',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), các tiêu chuẩn quốc gia TCVN 6211/6529 về thuật ngữ phân loại và kích thước/khối lượng xe cơ giới đường bộ.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Xe bốn bánh gắn động cơ)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 119:2024/BGTVT (thay thế QCVN 119:2018/BGTVT).'
    },
    {
        'stt': 91,
        'qcvn': 'QCVN 122:2020/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị vô tuyến mạng diện rộng công suất thấp (LPWAN) băng tần 920 MHz đến 923 MHz',
        'pham_vi': 'Áp dụng đối với các thiết bị vô tuyến mạng diện rộng công suất thấp (LPWAN - sử dụng công nghệ LoRa, Sigfox...) hoạt động trong dải tần số vô tuyến từ 920 MHz đến 923 MHz. Quy chuẩn quy định chi tiết: giới hạn công suất bức xạ đẳng hướng tương đương cực đại (EIRP) không vượt quá 25 mW (đối với các băng tần không cần cấp phép thông thường) hoặc tối đa 306 mW (đối với thiết bị có yêu cầu kỹ thuật đặc biệt phục vụ IoT/nhà thông minh), giới hạn chu kỳ hoạt động (Duty Cycle) dưới 1% hoặc 10% tùy theo phân kênh tần số để tránh gây nhiễu phổ vô tuyến.',
        'loai_tru': 'Không áp dụng đối với thiết bị truyền dữ liệu vô tuyến Wi-Fi thông thường ở băng tần 2.4/5 GHz hoặc các thiết bị di động sử dụng sóng di động GSM/WCDMA/LTE/5G.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 47:2015/BTTTT, ETSI EN 300 220, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn phổ tần số vô tuyến (QCVN 47:2015), tiêu chuẩn kỹ thuật châu Âu ETSI EN 300 220 cho thiết bị vô tuyến dải ngắn công suất thấp và các phương pháp đo kiểm tương thích điện từ.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện cự ly ngắn (LPWAN) và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 18/2020/TT-BTTTT ngày 20/08/2020 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 122:2020/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 92,
        'qcvn': 'QCVN 130:2022/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị âm thanh không dây dải tần 25 MHz đến 2000 MHz',
        'pham_vi': 'Áp dụng cho các thiết bị âm thanh không dây (micro vô tuyến, tai nghe vô tuyến, thiết bị giám sát âm thanh cá nhân đeo tai In-ear) hoạt động trong dải tần số từ 25 MHz đến 2000 MHz. Quy chuẩn quy định chi tiết chỉ tiêu tương thích điện từ (EMC), bao gồm: giới hạn phát xạ dẫn tại cổng nguồn AC từ 0,15 MHz đến 30 MHz, giới hạn bức xạ vỏ máy từ 30 MHz đến 6 GHz, và các thử nghiệm kháng nhiễu tĩnh điện (ESD tiếp xúc ±4 kV / không khí ±8 kV), kháng nhiễu bức xạ sóng vô tuyến với cường độ trường điện 3 V/m.',
        'loai_tru': 'Không áp dụng đối với hệ thống loa không dây cự ly ngắn sử dụng công nghệ Bluetooth thông thường (được điều chỉnh bởi quy chuẩn thiết bị cự ly ngắn băng rộng).',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 489-9, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn kỹ thuật châu Âu ETSI EN 301 489-9 chuyên biệt cho thiết bị âm thanh không dây và các phương pháp đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị âm thanh không dây và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 18/2022/TT-BTTTT ngày 29/11/2022 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 130:2022/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_16_data):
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
print(f"Successfully added Batch 16 (QCVNs 90-92) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_16_data:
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

print(f"Successfully appended Batch 16 to RAG TXT: {txt_path}")
