import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_4_data = [
    {
        'stt': 54,
        'qcvn': 'QCVN 123:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị an toàn cho trẻ em dùng trên xe ô tô',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với thiết bị an toàn cho trẻ em (ghế an toàn trẻ em - CRS, ghế an toàn nâng cao - ECRS) sử dụng trên xe ô tô sản xuất, lắp ráp và nhập khẩu mới.',
        'loai_tru': 'Không áp dụng đối với các loại ghế trẻ em dùng cho xe đạp, xe máy hoặc thiết bị đai giữ không dùng trên phương tiện ô tô.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, TCVN 6528, UNECE R44, UNECE R129, TCVN 6529',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn kỹ thuật xe ô tô (QCVN 09:2024), các tiêu chuẩn quốc tế UNECE R44 và UNECE R129 về phân loại nhóm cân nặng/chiều cao của trẻ em, độ bền đai giữ, móc khóa ISOFIX và thử nghiệm va đập.',
        'linh_vuc': 'Giao thông vận tải / Thiết bị an toàn phương tiện giao thông đường bộ',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 123:2024/BGTVT; Luật Trật tự, an toàn giao thông đường bộ 2024.'
    },
    {
        'stt': 55,
        'qcvn': 'QCVN 33:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về gương dùng cho xe ô tô',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với các loại gương nhìn sau (gương chiếu hậu trong, gương chiếu hậu ngoài, gương cầu, gương quan sát điểm mù) và Hệ thống Camera - màn hình (CMS) dùng cho xe ô tô.',
        'loai_tru': 'Không áp dụng đối với gương trang điểm trong khoang xe hoặc gương dùng cho xe mô tô, xe gắn máy.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, QCVN 28:2024/BGTVT, UNECE R46, TCVN 6211',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), tiêu chuẩn quốc tế UNECE R46 về trường quan sát, hệ số phản xạ, độ bền va đập gập mở gương và yêu cầu hiển thị của hệ thống Camera - Màn hình (CMS).',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe cơ giới (Gương chiếu hậu ô tô)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 33:2024/BGTVT (thay thế QCVN 33:2011/BGTVT).'
    },
    {
        'stt': 56,
        'qcvn': 'QCVN 34:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về lốp hơi dùng cho xe ô tô',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý chứng nhận chất lượng an toàn kỹ thuật đối với lốp hơi mới dùng cho xe ô tô, rơ moóc và sơ mi rơ moóc.',
        'loai_tru': 'Không áp dụng đối với lốp hơi dùng cho xe ô tô đua thể thao, lốp xe máy, lốp máy kéo nông nghiệp hoặc lốp xe đắp lại.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, UNECE R30, UNECE R54, TCVN 6211, TCVN 6529',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), tiêu chuẩn quốc tế UNECE R30 (lốp xe con) và UNECE R54 (lốp xe thương mại) về chỉ số tải trọng, cấp tốc độ, thử nghiệm tải trọng/tốc độ cao và độ bền bung tanh lốp.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe cơ giới (Lốp hơi ô tô)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 34:2024/BGTVT (thay thế QCVN 34:2011/BGTVT).'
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

for i, item in enumerate(batch_4_data):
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
print(f"Successfully added Batch 4 (QCVNs 54-56) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_4_data:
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

print(f"Successfully appended Batch 4 to RAG TXT: {txt_path}")
