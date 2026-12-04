import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_11_data = [
    {
        'stt': 75,
        'qcvn': 'QCVN 47:2015/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về phổ tần số và bức xạ vô tuyến điện áp dụng cho các thiết bị thu phát vô tuyến điện',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật về phổ tần số vô tuyến điện, công suất phát xạ, độ lệch tần số và phát xạ tạp ngoài băng đối với các thiết bị thu phát vô tuyến điện hoạt động trong dải tần số từ 9 kHz đến 40 GHz (áp dụng trong trường hợp chưa có quy chuẩn kỹ thuật riêng).',
        'loai_tru': 'Không áp dụng đối với thiết bị đã được điều chỉnh bởi các quy chuẩn sản phẩm vô tuyến điện chuyên ngành cụ thể.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'TCVN 8241-4-3, TCVN 7909, ITU-R SM.329, CISPR 16-1-1',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn kiểm tra độ phát xạ tạp (ITU-R SM.329), tiêu chuẩn quốc gia về tương thích điện từ phát xạ (TCVN 8241) và các phép đo kiểm tần số vô tuyến.',
        'linh_vuc': 'Viễn thông / Tần số vô tuyến điện và Bức xạ điện từ vô tuyến',
        'van_ban': 'Thông tư số 46/2015/TT-BTTTT ngày 31/12/2015 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 47:2015/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 76,
        'qcvn': 'QCVN 119:2019/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ đối với thiết bị thông tin vô tuyến và dẫn đường hàng hải',
        'pham_vi': 'Quy định các yêu cầu và phương pháp đo thử nghiệm về tương thích điện từ (EMC) đối với các thiết bị thông tin vô tuyến điện và thiết bị dẫn đường (Radar hàng hải, thiết bị định vị vệ tinh, la bàn vô tuyến...) lắp đặt, sử dụng trên tàu thuyền.',
        'loai_tru': 'Không áp dụng đối với các thiết bị vô tuyến điện lắp đặt trên tàu bay hoặc các thiết bị viễn thông di động mặt đất thông thường.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'TCVN 6989-1-1 (CISPR 16-1-1), TCVN 7909-4-2, TCVN 7909-4-3, TCVN 8241-4-5, IEC 60945',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn kỹ thuật quốc tế IEC 60945 cho thiết bị hàng hải, tiêu chuẩn TCVN 6989 về đo kiểm phát xạ nhiễu vô tuyến, thử nghiệm miễn nhiễm phóng tĩnh điện (TCVN 7909-4-2), miễn nhiễm bức xạ vô tuyến (TCVN 7909-4-3) và thử nghiệm xung sét (TCVN 8241-4-5).',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 14/2019/TT-BTTTT ngày 22/11/2019 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 119:2019/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 77,
        'qcvn': 'QCVN 18:2022/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị thông tin vô tuyến điện',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật và phương pháp đo thử nghiệm tương thích điện từ (EMC) đối với các thiết bị truyền dẫn vô tuyến điện và thiết bị phụ trợ đi kèm.',
        'loai_tru': 'Không áp dụng đối với thiết bị y tế (ISM), thiết bị gia dụng có bức xạ vô tuyến điện không thuộc nhóm thiết bị thông tin viễn thông.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'TCVN 7189:2009 (CISPR 22), TCVN 7317 (CISPR 24), CISPR 32, CISPR 35',
        'mo_ta_tcvn': 'Viện dẫn các tiêu chuẩn quốc gia và quốc tế CISPR 32 (phát xạ nhiễu thiết bị đa phương tiện), CISPR 35 (kháng nhiễu thiết bị đa phương tiện) và TCVN 7189/7317 về phương pháp đo kiểm tương thích điện từ vô tuyến.',
        'linh_vuc': 'Viễn thông / Thiết bị thông tin vô tuyến điện và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 04/2022/TT-BTTTT của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 18:2022/BTTTT (thay thế QCVN 18:2014/BTTTT).'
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

for i, item in enumerate(batch_11_data):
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
print(f"Successfully added Batch 11 (QCVNs 75-77) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_11_data:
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

print(f"Successfully appended Batch 11 to RAG TXT: {txt_path}")
