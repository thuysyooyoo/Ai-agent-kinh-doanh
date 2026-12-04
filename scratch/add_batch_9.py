import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_9_data = [
    {
        'stt': 69,
        'qcvn': 'QCVN 58:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị Gọi chọn số (DSC) MF, MF/HF và/hay VHF',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật tối thiểu đối với thiết bị tạo, truyền và thu tín hiệu Gọi chọn số (DSC - Digital Selective Calling) sử dụng trong nghiệp vụ vô tuyến di động hàng hải ở các dải tần MF, MF/HF và VHF.',
        'loai_tru': 'Không áp dụng đối với các thiết bị vô tuyến điện thoại thông thường không tích hợp chức năng DSC.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 338, ITU-R M.541-5',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 300 338 và Khuyến nghị ITU-R M.541-5 về giao thức phát tín hiệu cấp cứu DSC.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 58:2011/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 70,
        'qcvn': 'QCVN 62:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị Radiotelex sử dụng trong nghiệp vụ MF/HF hàng hải',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với thiết bị In trực tiếp băng hẹp (NBDP / Radiotelex) sử dụng trên tàu thuyền để truyền phát điện báo/văn bản tự động trong nghiệp vụ MF/HF hàng hải.',
        'loai_tru': 'Không áp dụng đối với thiết bị Fax hàng hải hoặc máy in viễn thông cố định trên bờ.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI ETS 300 067, ITU-R M.625',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI ETS 300 067 và Khuyến nghị ITU-R M.625 cho thiết bị Radiotelex.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 62:2011/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 71,
        'qcvn': 'QCVN 107:2016/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị nhận dạng tự động phát báo tìm kiếm cứu nạn (AIS-SART)',
        'pham_vi': 'Quy định các yêu cầu về phổ tần số vô tuyến điện, công suất phát xạ, định vị GPS/GNSS và tương thích điện từ đối với Thiết bị nhận dạng tự động phát báo tìm kiếm cứu nạn (AIS-SART) dùng trên tàu thuyền và phương tiện cứu sinh.',
        'loai_tru': 'Không áp dụng đối với bộ phát đáp Radar SART 9GHz truyền thống hoặc thiết bị AIS cố định Class A/B trên cabin tàu.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, IEC 61097-14, IEC 60945',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), tiêu chuẩn quốc tế IEC 61097-14 cho thiết bị AIS-SART và tiêu chuẩn môi trường biển IEC 60945.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện tìm kiếm cứu nạn hàng hải (GMDSS)',
        'van_ban': 'Thông tư số 26/2016/TT-BTTTT ngày 27/10/2016 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 107:2016/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_9_data):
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
print(f"Successfully added Batch 9 (QCVNs 69-71) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_9_data:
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

print(f"Successfully appended Batch 9 to RAG TXT: {txt_path}")
