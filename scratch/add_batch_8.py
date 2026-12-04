import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_8_data = [
    {
        'stt': 66,
        'qcvn': 'QCVN 57:2018/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về phao vô tuyến chỉ vị trí khẩn cấp hàng hải (EPIRB) hoạt động ở băng tần 406,0 MHz đến 406,1 MHz',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật về phổ tần số vô tuyến điện, công suất phát và khả năng phát tín hiệu cấp cứu đối với phao vô tuyến chỉ vị trí khẩn cấp hàng hải (EPIRB) hoạt động qua hệ thống vệ tinh Cospas-Sarsat ở băng tần 406,0 MHz - 406,1 MHz.',
        'loai_tru': 'Không áp dụng đối với phao cá nhân PLB hoạt động trên mặt đất không phục vụ công tác an toàn hàng hải.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, IEC 61097-2, ITU-R M.633',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015) và tiêu chuẩn quốc tế IEC 61097-2 về phao EPIRB 406 MHz.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện tìm kiếm cứu nạn hàng hải (GMDSS)',
        'van_ban': 'Thông tư số 03/2018/TT-BTTTT ngày 15/03/2018 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 57:2018/BTTTT (thay thế QCVN 57:2011/BTTTT).'
    },
    {
        'stt': 67,
        'qcvn': 'QCVN 60:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Bộ phát đáp Ra đa tìm kiếm và cứu nạn (SART)',
        'pham_vi': 'Quy định các chỉ tiêu kỹ thuật thiết yếu, công suất phản xạ sóng radar và tương thích điện từ đối với Bộ phát đáp Ra đa tìm kiếm và cứu nạn (SART - Search and Rescue Transponder) hoạt động trong băng tần 9200 MHz – 9500 MHz.',
        'loai_tru': 'Không áp dụng đối với thiết bị phát đáp radar hàng không hoặc thiết bị định vị AIS-SART hoạt động ở dải tần VHF.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, IEC 61097-1, ITU-R M.628',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015) và tiêu chuẩn quốc tế IEC 61097-1 đối với thiết bị SART 9 GHz.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện tìm kiếm cứu nạn hàng hải (GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 60:2011/BTTTT (sắp thay thế bởi QCVN 60:2023/BTTTT từ 01/07/2026).'
    },
    {
        'stt': 68,
        'qcvn': 'QCVN 50:2020/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị điện thoại VHF sử dụng trên phương tiện cứu sinh',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật tối thiểu, độ bền môi trường biển, khả năng chống nước và tương thích vô tuyến đối với thiết bị điện thoại VHF cầm tay dùng trên các phương tiện cứu sinh (xuồng cứu sinh, phao cứu sinh) trong băng tần 156 MHz - 174 MHz.',
        'loai_tru': 'Không áp dụng đối với bộ đàm cố định trên cabin tàu hoặc máy đàm thoại thương mại dân dụng trên bờ.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, IEC 61097-12, IMO Resolution A.809',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần vô tuyến (QCVN 47:2015), tiêu chuẩn IEC 61097-12 và Nghị quyết IMO A.809 cho VHF cứu sinh.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải và phương tiện cứu sinh',
        'van_ban': 'Thông tư số 20/2020/TT-BTTTT ngày 25/08/2020 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 50:2020/BTTTT (thay thế QCVN 50:2011/BTTTT).'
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

for i, item in enumerate(batch_8_data):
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
print(f"Successfully added Batch 8 (QCVNs 66-68) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_8_data:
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

print(f"Successfully appended Batch 8 to RAG TXT: {txt_path}")
