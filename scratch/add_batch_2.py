import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_2_data = [
    {
        'stt': 48,
        'qcvn': 'QCVN 09:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe ô tô',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, kiểm tra, thử nghiệm và chứng nhận chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe ô tô (bao gồm ô tô con, ô tô tải, ô tô chuyên dùng...) sản xuất, lắp ráp và nhập khẩu mới tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với xe ô tô sử dụng cho mục đích quốc phòng, an ninh của Bộ Quốc phòng, Bộ Công an có quy định riêng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 6529, TCVN 6211, TCVN 6528, TCVN 6438:2018, QCVN 109:2024/BGTVT, QCVN 34:2024/BGTVT, QCVN 33:2024/BGTVT',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn về khối lượng, kích thước, thuật ngữ phân loại xe cơ giới, giới hạn lớn nhất cho phép của khí thải (TCVN 6438:2018), quy chuẩn mức khí thải mức 5 (QCVN 109:2024), lốp hơi và gương chiếu hậu ô tô.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Xe ô tô)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải (thay thế QCVN 09:2015/BGTVT); Luật Giao thông đường bộ.'
    },
    {
        'stt': 49,
        'qcvn': 'QCVN 10:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe ô tô khách thành phố',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, kiểm tra, thử nghiệm và chứng nhận chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe ô tô khách thành phố chở người từ 16 chỗ trở lên (bao gồm cả xe buýt, xe buýt điện, xe buýt hai tầng).',
        'loai_tru': 'Không áp dụng đối với xe ô tô khách chạy đường dài, xe du lịch không thuộc chủng loại xe ô tô khách thành phố.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 6529, TCVN 6211, TCVN 6528, TCVN 6438:2018, TCVN 7882, QCVN 09:2024/BGTVT',
        'mo_ta_tcvn': 'Viện dẫn các tiêu chuẩn quốc gia về phân loại xe, kích thước lối đi, cửa lên xuống, ghế ngồi, khoang hành khách, giới hạn khí thải và an toàn phanh/lái của xe ô tô khách thành phố.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Xe ô tô khách)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải (thay thế QCVN 10:2015/BGTVT); Luật Giao thông đường bộ.'
    },
    {
        'stt': 50,
        'qcvn': 'QCVN 14:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe mô tô, xe gắn máy',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật để kiểm tra, thử nghiệm và chứng nhận chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với các loại xe mô tô 2 bánh, xe mô tô 3 bánh, xe gắn máy 2 bánh và xe gắn máy 3 bánh sản xuất, lắp ráp và nhập khẩu.',
        'loai_tru': 'Không áp dụng đối với xe thể thao địa hình đặc chủng không lưu thông trên hệ thống giao thông đường bộ công cộng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 6211, TCVN 6824, TCVN 6529, TCVN 6438:2018, QCVN 28:2024/BGTVT, QCVN 124:2024/BGTVT',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn về hệ thống phanh (TCVN 6824), phân loại kiểu xe mô tô xe gắn máy, giới hạn khí thải, gương chiếu hậu và khung xe mô tô xe gắn máy.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Xe mô tô, xe gắn máy)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải (thay thế QCVN 14:2015/BGTVT); Luật Giao thông đường bộ.'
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

for i, item in enumerate(batch_2_data):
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
print(f"Successfully added Batch 2 (QCVNs 48-50) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_2_data:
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

print(f"Successfully appended Batch 2 to RAG TXT: {txt_path}")
