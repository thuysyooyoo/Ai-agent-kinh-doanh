import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_18_data = [
    {
        'stt': 96,
        'qcvn': 'QCVN 43:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị vô tuyến lưu động mặt đất có ăng ten rời dùng cho thoại tương tự',
        'pham_vi': 'Áp dụng cho các hệ thống vô tuyến di động mặt đất có điều chế góc (FM/PM) hoạt động trong dải tần số từ 30 MHz đến 1000 MHz với khoảng cách kênh 12,5 kHz và 25 kHz. Quy chuẩn quy định chi tiết: công suất máy phát định mức (lên đến 25 W), giới hạn công suất phát xạ tạp không mong muốn tại đầu nối ăng ten phải ≤ 0,25 μW (-36 dBm) ở trạng thái hoạt động và ≤ 2 nW (-57 dBm) ở trạng thái chờ, độ lệch tần số cực đại cho phép (±2,5 kHz đối với kênh 12,5 kHz và ±5 kHz đối với kênh 25 kHz).',
        'loai_tru': 'Không áp dụng đối với thiết bị vô tuyến di động mặt đất có tích hợp sẵn ăng ten liền cố định (không đầu nối RF ngoài) hoặc thiết bị vô tuyến truyền dẫn dữ liệu tốc độ cao băng rộng.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 300 086, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 300 086 cho thoại di động mặt đất và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến di động mặt đất và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 43:2011/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 97,
        'qcvn': 'QCVN 44:2018/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị vô tuyến di động mặt đất có ăng ten liền dùng cho truyền dữ liệu và thoại',
        'pham_vi': 'Áp dụng cho các thiết bị vô tuyến di động mặt đất (như bộ đàm cầm tay) có tích hợp sẵn ăng ten liền (ăng ten cố định) dùng cho truyền thoại và/hoặc truyền dữ liệu. Quy chuẩn quy định chi tiết: hoạt động trong dải tần số từ 30 MHz đến 1000 MHz, khoảng cách kênh 12,5 kHz, 20 kHz và 25 kHz. Giới hạn công suất bức xạ hiệu dụng (ERP) cực đại của máy phát không vượt quá 5 W, công suất kênh kề phải ≤ -60 dBc, giới hạn phát xạ bức xạ tạp không mong muốn phải ≤ 0,25 μW trong dải tần hoạt động.',
        'loai_tru': 'Không áp dụng đối với thiết bị vô tuyến di động mặt đất có ăng ten rời sử dụng đầu nối RF ngoài hoặc thiết bị truyền thanh, truyền hình quảng bá.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 300 390, TCVN 8241, TCVN 7909',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 300 390 cho thiết bị di động mặt đất anten liền và tiêu chuẩn tương thích điện từ.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến di động mặt đất và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 03/2018/TT-BTTTT ngày 15/03/2018 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 44:2018/BTTTT (thay thế QCVN 44:2011/BTTTT).'
    },
    {
        'stt': 98,
        'qcvn': 'QCVN 103:2016/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị trạm gốc, lặp và phụ trợ trong hệ thống thông tin di động GSM, W-CDMA FDD và LTE',
        'pham_vi': 'Áp dụng đối với thiết bị trạm gốc (Base Station), trạm lặp (Repeater) và các thiết bị phụ trợ sử dụng trong các mạng di động GSM, W-CDMA FDD và LTE tại Việt Nam. Quy chuẩn quy định chi tiết giới hạn tương thích điện từ (EMC) gồm: giới hạn phát xạ dẫn tại cổng nguồn AC/DC (0,15 MHz đến 30 MHz), phát xạ bức xạ tạp vỏ máy từ 30 MHz đến 12,75 GHz, thử nghiệm miễn nhiễm điện từ (ESD phóng tĩnh điện tiếp xúc ±4 kV / không khí ±8 kV, miễn nhiễm bức xạ vô tuyến dải tần 80 MHz đến 2,7 GHz với cường độ trường điện 3 V/m).',
        'loai_tru': 'Không áp dụng đối với thiết bị đầu cuối vô tuyến di động cá nhân của người sử dụng (User Equipment - UE) hoặc thiết bị phụ trợ không kết nối vật lý với trạm gốc/trạm lặp.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 908-1, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 301 908-1 và các phương pháp đo kiểm tương thích điện từ.',
        'linh_vuc': 'Viễn thông / Thiết bị hạ tầng mạng di động và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 26/2016/TT-BTTTT ngày 27/10/2016 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 103:2016/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_18_data):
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
print(f"Successfully added Batch 18 (QCVNs 96-98) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_18_data:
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

print(f"Successfully appended Batch 18 to RAG TXT: {txt_path}")
