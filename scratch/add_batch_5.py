import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_5_data = [
    {
        'stt': 57,
        'qcvn': 'QCVN 78:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về vành hợp kim nhẹ dùng cho xe ô tô',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với vành hợp kim nhẹ (vành đúc, vành rèn nhôm/magiê) dùng cho xe ô tô con, ô tô tải và ô tô khách.',
        'loai_tru': 'Không áp dụng đối với vành thép dập thông thường hoặc vành xe đút phục vụ mục đích đua xe thể thao địa hình đặc chủng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, TCVN 8528:2010 (ISO 3006), TCVN 8529:2010, TCVN 6211',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), các tiêu chuẩn quốc gia TCVN 8528/8529 tương đương ISO 3006 về thử nghiệm uốn mỏi cabin/vành, thử nghiệm va đập và thử nghiệm mỏi lăn.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe cơ giới (Vành hợp kim ô tô)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 78:2024/BGTVT (thay thế QCVN 78:2014/BGTVT).'
    },
    {
        'stt': 58,
        'qcvn': 'QCVN 124:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về khung xe mô tô, xe gắn máy',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với khung xe mô tô 2 bánh, xe mô tô 3 bánh, xe gắn máy 2 bánh và xe gắn máy 3 bánh sản xuất, lắp ráp và nhập khẩu mới.',
        'loai_tru': 'Không áp dụng đối với khung xe đạp, khung xe lăn hoặc khung xe thể thao đặc chủng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 14:2024/BGTVT, QCVN 28:2024/BGTVT, TCVN 6211, ISO 8644',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn xe mô tô xe gắn máy (QCVN 14:2024), tiêu chuẩn quốc tế ISO 8644 về thử nghiệm độ bền tĩnh, độ bền mỏi xoắn và tĩnh tải của kết cấu khung xe.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe mô tô, xe gắn máy (Khung xe)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 124:2024/BGTVT (thay thế QCVN 30:2024/BGTVT).'
    },
    {
        'stt': 59,
        'qcvn': 'QCVN 125:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về đèn chiếu sáng phía trước của phương tiện giao thông cơ giới đường bộ',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với các loại đèn chiếu sáng phía trước (đèn pha, đèn cốt sử dụng bóng đèn dây tóc, LED, Halogen, Xenon) lắp trên xe ô tô, xe mô tô, xe gắn máy.',
        'loai_tru': 'Không áp dụng đối với đèn sương mù, đèn xin đường (xi-nhan), đèn định vị hoặc đèn chiếu sáng xe máy nông nghiệp.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, QCVN 14:2024/BGTVT, TCVN 8588:2010, TCVN 7343:2003, ECE R112, ECE R128',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô/xe máy, tiêu chuẩn quốc gia TCVN 8588/7343 và quy chuẩn quốc tế ECE R112/R128 về đường ranh giới sáng tối, cường độ chiếu sáng pha/cốt, màu sắc ánh sáng và độ bền nhiệt học.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe cơ giới (Đèn chiếu sáng phía trước)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 125:2024/BGTVT (thay thế QCVN 35:2017/BGTVT).'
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

for i, item in enumerate(batch_5_data):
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
print(f"Successfully added Batch 5 (QCVNs 57-59) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_5_data:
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

print(f"Successfully appended Batch 5 to RAG TXT: {txt_path}")
