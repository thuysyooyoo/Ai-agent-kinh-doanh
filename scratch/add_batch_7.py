import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_7_data = [
    {
        'stt': 63,
        'qcvn': 'QCVN 116:2017/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị trạm mặt đất di động hoạt động trong băng tần Ku',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật về phổ tần số vô tuyến điện, công suất phát xạ tạp và tương thích điện từ đối với các thiết bị trạm mặt đất di động (MES - Mobile Earth Station) hoạt động trong dải tần Ku (11/14 GHz) thuộc dịch vụ cố định qua vệ tinh FSS.',
        'loai_tru': 'Không áp dụng đối với các trạm mặt đất lắp đặt trên tàu bay hoặc trạm mặt đất viễn thông cố định cỡ lớn.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 427, CISPR 16-1, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn quốc tế ETSI EN 301 427 về trạm mặt đất di động Ku-band và tiêu chuẩn CISPR 16-1 về máy đo bức xạ nhiễu.',
        'linh_vuc': 'Viễn thông / Thiết bị thông tin vệ tinh và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 35/2017/TT-BTTTT ngày 29/12/2017 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 116:2017/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 64,
        'qcvn': 'QCVN 40:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Trạm đầu cuối di động mặt đất của hệ thống thông tin di động toàn cầu qua vệ tinh phi địa tĩnh',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật đối với trạm đầu cuối di động mặt đất (thiết bị vệ tinh cầm tay, điện thoại vệ tinh di động) hoạt động trong băng tần 1 GHz - 3 GHz thuộc các hệ thống vệ tinh phi địa tĩnh (NGSO).',
        'loai_tru': 'Không áp dụng đối với trạm vệ tinh địa tĩnh GEO hoặc trạm thu phát truyền hình vệ tinh DTH.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 301 441, TCVN 7909',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ (QCVN 18:2022), quy chuẩn phổ tần số vô tuyến (QCVN 47:2015) và tiêu chuẩn kỹ thuật quốc tế ETSI EN 301 441 cho trạm vệ tinh di động phi địa tĩnh (GMPCS).',
        'linh_vuc': 'Viễn thông / Thông tin vệ tinh di động toàn cầu (GMPCS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 40:2011/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 65,
        'qcvn': 'QCVN 26:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị điện thoại VHF hai chiều lắp đặt cố định trên tàu cứu nạn',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật và an toàn đối với các thiết bị điện thoại vô tuyến VHF hai chiều lắp đặt cố định trên tàu cứu nạn và phương tiện cứu sinh hàng hải, hoạt động trong băng tần 156 MHz đến 174 MHz.',
        'loai_tru': 'Không áp dụng đối với điện thoại VHF cầm tay không cố định hoặc bộ đàm cá nhân hàng hải dân dụng.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, IEC 61097-12, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ cho thiết bị hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015) và tiêu chuẩn quốc tế IEC 61097-12 đối với thiết bị VHF cố định trên tàu cứu nạn.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải (Hệ thống an toàn GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 26:2011/BTTTT; Luật Tần số vô tuyến điện.'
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

for i, item in enumerate(batch_7_data):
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
print(f"Successfully added Batch 7 (QCVNs 63-65) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_7_data:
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

print(f"Successfully appended Batch 7 to RAG TXT: {txt_path}")
