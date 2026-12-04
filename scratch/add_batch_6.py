import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_6_data = [
    {
        'stt': 60,
        'qcvn': 'QCVN 22:2018/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chế tạo và kiểm tra phương tiện, thiết bị xếp dỡ',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, thử nghiệm tải trọng và kiểm định an toàn đối với các phương tiện, thiết bị xếp dỡ (cần trục, cầu trục, cổng trục, cần trục di động, xe nâng hàng) lắp đặt, sử dụng trên phương tiện giao thông vận tải đường bộ, đường sắt.',
        'loai_tru': 'Không áp dụng đối với thiết bị nâng xếp dỡ sử dụng trong mục đích quốc phòng, an ninh hoặc thiết bị nâng trong hầm mỏ khai thác than.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 4244:2005, TCVN 5206, TCVN 5207, TCVN 5209, ISO 4301',
        'mo_ta_tcvn': 'Viện dẫn các tiêu chuẩn quốc gia TCVN 4244 về thiết bị nâng (thiết kế, chế tạo, kiểm tra an toàn), các tiêu chuẩn kết cấu thép, cáp thép tải, phanh hãm và hệ thống bảo vệ quá tải.',
        'linh_vuc': 'Giao thông vận tải / Thiết bị xếp dỡ và phương tiện nâng hạ giao thông',
        'van_ban': 'Thông tư số 41/2018/TT-BGTVT ngày 30/07/2018 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 22:2018/BGTVT; Luật Giao thông đường bộ.'
    },
    {
        'stt': 61,
        'qcvn': 'QCVN 67:2018/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị chịu áp lực trên phương tiện giao thông vận tải',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, chế tạo, thử nghiệm áp suất và đăng kiểm an toàn đối với các bình chịu áp lực (bình chứa khí nén phanh ô tô, bồn xi téc chở khí hóa lỏng LPG/CNG, bình khí nén tàu hỏa) có áp suất làm việc định mức cao hơn 0,7 bar lắp đặt trên phương tiện giao thông.',
        'loai_tru': 'Không áp dụng đối với các bình khí nén y tế nhỏ di động hoặc bình chữa cháy xách tay.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 8366:2010, TCVN 6153, TCVN 6154, TCVN 6155, ASME Section VIII',
        'mo_ta_tcvn': 'Viện dẫn các tiêu chuẩn quốc gia TCVN 8366 về bình chịu áp lực (yêu cầu thiết kế, chế tạo), phương pháp thử thủy lực, thử kín khí và tiêu chuẩn thiết bị áp lực quốc tế ASME.',
        'linh_vuc': 'Giao thông vận tải / Thiết bị chịu áp lực trên phương tiện giao thông',
        'van_ban': 'Thông tư số 41/2018/TT-BGTVT ngày 30/07/2018 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 67:2018/BGTVT (thay thế QCVN 67:2013/BGTVT).'
    },
    {
        'stt': 62,
        'qcvn': 'QCVN 82:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về ô tô khách thành phố để người khuyết tật tiếp cận sử dụng',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật chi tiết về kết cấu, lối lên xuống, sàn xe, cầu nâng/ram dốc, vị trí cố định xe lăn, đai an toàn giữ xe lăn và thiết bị trợ giúp đối với xe ô tô khách thành phố (xe buýt) để người khuyết tật tiếp cận sử dụng.',
        'loai_tru': 'Không áp dụng đối với xe ô tô con cá nhân, xe ô tô khách liên tỉnh không thiết kế riêng cho người khuyết tật.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 10:2024/BGTVT, QCVN 09:2024/BGTVT, TCVN 6528, ISO 10542',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn ô tô khách thành phố (QCVN 10:2024), quy chuẩn an toàn ô tô (QCVN 09:2024) và tiêu chuẩn quốc tế ISO 10542 về hệ thống neo giữ xe lăn và đai an toàn cho người ngồi trên xe lăn.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông công cộng hỗ trợ người khuyết tật',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 82:2024/BGTVT (thay thế QCVN 82:2019/BGTVT).'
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

for i, item in enumerate(batch_6_data):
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
print(f"Successfully added Batch 6 (QCVNs 60-62) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_6_data:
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

print(f"Successfully appended Batch 6 to RAG TXT: {txt_path}")
