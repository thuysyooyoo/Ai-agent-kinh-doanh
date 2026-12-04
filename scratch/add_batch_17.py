import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_17_data = [
    {
        'stt': 93,
        'qcvn': 'QCVN 36:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về lốp hơi dùng cho xe mô tô, xe gắn máy',
        'pham_vi': 'Áp dụng đối với các loại lốp hơi mới dùng cho xe mô tô 2 bánh, xe mô tô 3 bánh, xe gắn máy 2 bánh và xe gắn máy 3 bánh sản xuất, lắp ráp và nhập khẩu. Quy chuẩn quy định chi tiết: cấu trúc lốp (mành chéo Bias hoặc hướng tâm Radial), ký hiệu kích cỡ lốp (chiều rộng mặt lốp danh định, tỷ lệ chiều cao/chiều rộng, đường kính danh nghĩa của vành), chỉ số khả năng chịu tải (Load Index), ký hiệu cấp tốc độ (Speed Category), độ sâu rãnh hoa lốp tối thiểu, và thử nghiệm độ bền chịu tải/tốc độ cao trên tang trống thử nghiệm liên tục.',
        'loai_tru': 'Không áp dụng đối với các loại lốp hơi dùng cho xe đạp điện, xe lăn, hoặc các loại lốp xe mô tô chuyên dùng cho đua thể thao địa hình đặc chủng không lưu hành trên đường bộ công cộng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 14:2024/BGTVT, TCVN 6211, TCVN 6529, TCVN 6528',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn xe mô tô xe máy (QCVN 14:2024), các tiêu chuẩn quốc gia về phân loại kiểu xe và thông số kích thước hình học lốp xe.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe mô tô, xe gắn máy (Lốp hơi)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 36:2024/BGTVT (thay thế QCVN 36:2010/BGTVT).'
    },
    {
        'stt': 94,
        'qcvn': 'QCVN 37:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về động cơ xe mô tô, xe gắn máy',
        'pham_vi': 'Áp dụng đối với động cơ đốt trong (động cơ xăng 2 kỳ, 4 kỳ hoặc động cơ diesel) lắp trên xe mô tô, xe gắn máy sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết các thông số vô tuyến và cơ khí: công suất phát định mức lớn nhất của động cơ (đo bằng kW tại số vòng quay xác định), giới hạn momen xoắn cực đại (Nm), dung tích xi lanh (cm3), tiêu hao nhiên liệu đặc trưng, và các chỉ tiêu thử nghiệm khí thải động cơ đo theo chu trình thử nghiệm khí thải tiêu chuẩn.',
        'loai_tru': 'Không áp dụng đối với các loại động cơ điện lắp trên xe máy điện, xe đạp điện hoặc động cơ đốt trong lắp trên máy kéo nông nghiệp.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 14:2024/BGTVT, TCVN 6211, TCVN 6529, TCVN 6438:2018',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn xe mô tô xe máy (QCVN 14:2024), tiêu chuẩn quốc gia về động cơ đốt trong và giới hạn khí thải cho phép đối với xe cơ giới đường bộ (TCVN 6438).',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe mô tô, xe gắn máy (Động cơ đốt trong)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 37:2024/BGTVT (thay thế QCVN 37:2010/BGTVT).'
    },
    {
        'stt': 95,
        'qcvn': 'QCVN 41:2016/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm gốc thông tin di động GSM',
        'pham_vi': 'Áp dụng đối với thiết bị trạm gốc thu phát vô tuyến (BTS) thuộc hệ thống thông tin di động toàn cầu GSM hoạt động trong các dải tần số 900 MHz (băng thu trạm gốc 890 - 915 MHz, băng phát 935 - 960 MHz) và dải tần 1800 MHz. Quy chuẩn quy định chi tiết: giới hạn sai số tần số máy phát vô tuyến không vượt quá ± 0,05 ppm (đối với trạm gốc thông thường) và ± 0,1 ppm (đối với trạm gốc Micro/Pico), giới hạn phát xạ tạp ngoài băng tại cổng anten trong các dải tần số khác nhau phải ≤ -36 dBm, mặt nạ phổ phát xạ vô tuyến (Spectrum Mask), và độ nhạy máy thu.',
        'loai_tru': 'Không áp dụng đối với thiết bị trạm lặp (Repeater) GSM hoặc thiết bị đầu cuối cầm tay của người sử dụng (User Equipment) GSM.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 908-1, ETSI TS 145 005',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 301 908-1 và các yêu cầu kỹ thuật giao diện vô tuyến GSM ETSI TS 145 005.',
        'linh_vuc': 'Viễn thông / Thiết bị hạ tầng mạng di động 2G GSM và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 35/2016/TT-BTTTT của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 41:2016/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_17_data):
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
print(f"Successfully added Batch 17 (QCVNs 93-95) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_17_data:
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

print(f"Successfully appended Batch 17 to RAG TXT: {txt_path}")
