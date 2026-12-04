import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_3_data = [
    {
        'stt': 51,
        'qcvn': 'QCVN 128:2021/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm gốc thông tin di động 5G - Phần truy nhập vô tuyến',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với phần truy nhập vô tuyến của thiết bị trạm gốc (gNodeB) thuộc hệ thống thông tin di động mặt đất thế hệ thứ 5 (5G NR) hoạt động trên các băng tần quy định tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với thiết bị đầu cuối di động 5G (User Equipment - UE) hoặc thiết bị lặp 5G.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 47:2015/BTTTT, TCVN 8241, TCVN 7909',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) cho thiết bị vô tuyến (QCVN 18:2022), phổ tần số vô tuyến điện (QCVN 47:2015) và các tiêu chuẩn quốc gia về tương thích điện từ cho thiết bị viễn thông.',
        'linh_vuc': 'Viễn thông / Tần số vô tuyến điện và Thiết bị hạ tầng viễn thông 5G',
        'van_ban': 'Thông tư số 05/2021/TT-BTTTT ngày 31/12/2021 của Bộ trưởng Bộ Thông tin và Truyền thông; Luật Viễn thông; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 52,
        'qcvn': 'QCVN 133:2024/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm gốc thông tin di động đa công nghệ NR và E-UTRA - Phần truy nhập vô tuyến',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với trạm gốc thông tin di động đa công nghệ hoạt động đồng thời hoặc linh hoạt giữa công nghệ 5G NR (New Radio) và 4G E-UTRA (LTE) tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với trạm gốc đơn công nghệ 2G/3G hoặc thiết bị đầu cuối vô tuyến cá nhân.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 128:2021/BTTTT, TCVN 8241, TCVN 7909',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ (QCVN 18:2022), quy chuẩn trạm gốc 5G NR (QCVN 128:2021) và các tiêu chuẩn kiểm thử EMC phát xạ/kháng nhiễu cho trạm gốc đa công nghệ.',
        'linh_vuc': 'Viễn thông / Hạ tầng mạng di động đa công nghệ 4G/5G',
        'van_ban': 'Thông tư số 20/2024/TT-BTTTT của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 133:2024/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 53,
        'qcvn': 'QCVN 68:2013/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị trong hệ thống nhận dạng tự động (AIS) sử dụng trên tàu biển',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phát xạ phổ tần số, công suất và tương thích điện từ đối với các thiết bị trong Hệ thống nhận dạng tự động (AIS - Automatic Identification System) lắp đặt trên tàu biển để bảo đảm an toàn hàng hải.',
        'loai_tru': 'Không áp dụng đối với phao EPIRB không có chức năng AIS hoặc các thiết bị định vị vệ tinh GPS dân dụng thông thường.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, TCVN 8241, IEC 61993-2',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn về tương thích điện từ cho thiết bị vô tuyến hàng hải (QCVN 119:2019), quy chuẩn phổ tần vô tuyến (QCVN 47:2015) và tiêu chuẩn kỹ thuật quốc tế IEC 61993-2 cho thiết bị AIS lớp A.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải và an toàn hàng hải',
        'van_ban': 'Thông tư số 26/2013/TT-BTTTT ngày 30/12/2013 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 68:2013/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_3_data):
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
print(f"Successfully added Batch 3 (QCVNs 51-53) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_3_data:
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

print(f"Successfully appended Batch 3 to RAG TXT: {txt_path}")
