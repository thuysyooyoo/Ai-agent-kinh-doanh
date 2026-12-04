import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_10_data = [
    {
        'stt': 72,
        'qcvn': 'QCVN 52:2020/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị điện thoại vô tuyến VHF sử dụng cho nghiệp vụ di động hàng hải',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật tối thiểu đối với thiết bị điện thoại vô tuyến VHF có đầu nối ăng ten ngoài, hoạt động trong băng tần hàng hải (156 MHz - 174 MHz) dùng cho thoại và gọi chọn số (DSC) lớp D.',
        'loai_tru': 'Không áp dụng đối với thiết bị điện thoại VHF cầm tay dùng cho cứu sinh hoặc thiết bị không có chức năng hàng hải.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 162, ITU-R M.493',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 300 162 và Khuyến nghị ITU-R M.493 cho thiết bị VHF hàng hải.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện thoại hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 20/2020/TT-BTTTT ngày 25/08/2020 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 52:2020/BTTTT (thay thế QCVN 52:2011/BTTTT).'
    },
    {
        'stt': 73,
        'qcvn': 'QCVN 59:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị điện thoại vô tuyến MF và HF',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với máy phát và máy thu vô tuyến sử dụng trên tàu thuyền hoạt động ở băng tần số trung bình (MF) hoặc kết hợp MF/HF phân bổ cho nghiệp vụ di động hàng hải.',
        'loai_tru': 'Không áp dụng đối với thiết bị vi ba số điểm - điểm hoặc thiết bị vô tuyến mặt đất cố định.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 373, ITU-R M.493',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 300 373 cho thiết bị MF/HF và các Khuyến nghị kỹ thuật của ITU.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện thoại hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 59:2011/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 74,
        'qcvn': 'QCVN 61:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị điện thoại vô tuyến UHF',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với thiết bị điện thoại vô tuyến hoạt động ở băng tần cực cao (UHF - Ultra High Frequency) trong dải tần 450 MHz - 470 MHz được phân bổ cho nghiệp vụ di động hàng hải sử dụng trên tàu thuyền.',
        'loai_tru': 'Không áp dụng đối với thiết bị vô tuyến đàm thoại UHF dân dụng trên bờ hoặc bộ đàm cá nhân.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 720, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015) và tiêu chuẩn kỹ thuật châu Âu ETSI EN 300 720 đối với thiết bị điện thoại vô tuyến UHF hàng hải.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện thoại hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 61:2011/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_10_data):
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
print(f"Successfully added Batch 10 (QCVNs 72-74) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_10_data:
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

print(f"Successfully appended Batch 10 to RAG TXT: {txt_path}")
