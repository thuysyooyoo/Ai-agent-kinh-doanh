import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_22_data = [
    {
        'stt': 108,
        'qcvn': 'QCVN 66:2018/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị lặp thông tin di động W-CDMA FDD - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng đối với thiết bị lặp (Repeater) vô tuyến sử dụng trong mạng thông tin di động W-CDMA FDD (3G) hoạt động ở các băng tần 900 MHz và 2100 MHz tại Việt Nam. Quy chuẩn quy định chi tiết: giới hạn sai số tần số phát lại không vượt quá ± 0,01 ppm, độ phẳng hệ số khuếch đại (gain flatness) không vượt quá 3 dB trong dải tần hoạt động, giới hạn phát xạ tạp ngoài băng tại cổng anten phải ≤ -36 dBm, xuyên điều chế máy phát và khả năng chống nhiễu kề băng.',
        'loai_tru': 'Không áp dụng đối với thiết bị trạm gốc W-CDMA (NodeB) hoặc các thiết bị trạm lặp sử dụng công nghệ khác ngoài W-CDMA FDD như GSM, LTE, 5G.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 103:2016/BTTTT, ETSI TS 125 143',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), quy chuẩn EMC trạm gốc/lặp di động (QCVN 103:2016) và tiêu chuẩn kỹ thuật thiết bị lặp W-CDMA ETSI TS 125 143.',
        'linh_vuc': 'Viễn thông / Thiết bị hạ tầng mạng di động 3G W-CDMA và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 08/2018/TT-BTTTT ngày 25/06/2018 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 66:2018/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 109,
        'qcvn': 'QCVN 96:2015/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ đối với thiết bị vô tuyến cự ly ngắn dải tần từ 9 kHz đến 40 GHz',
        'pham_vi': 'Áp dụng đối với các thiết bị vô tuyến cự ly ngắn (Short Range Devices - SRD như thiết bị RFID, điều khiển từ xa, cảnh báo không dây) hoạt động trong dải tần số từ 9 kHz đến 40 GHz. Quy chuẩn quy định chi tiết giới hạn tương thích điện từ (EMC) gồm: giới hạn phát xạ dẫn tại cổng nguồn AC (0,15 MHz đến 30 MHz), phát xạ bức xạ tạp vỏ máy từ 30 MHz đến 40 GHz, thử nghiệm miễn nhiễm điện từ (ESD phóng tĩnh điện tiếp xúc ±4 kV / không khí ±8 kV, miễn nhiễm trường bức xạ vô tuyến dải tần 80 MHz đến 2,7 GHz với cường độ trường điện 3 V/m).',
        'loai_tru': 'Không áp dụng đối với các thiết bị truyền dẫn vô tuyến băng rộng (như Wi-Fi, 4G, 5G) hoặc thiết bị vô tuyến điện hàng hải có quy chuẩn EMC riêng.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 489-3, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC chung cho thiết bị vô tuyến (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 301 489-3 chuyên biệt cho thiết bị cự ly ngắn và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện cự ly ngắn và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 46/2015/TT-BTTTT ngày 31/12/2015 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 96:2015/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 110,
        'qcvn': 'QCVN 11:2026/BCA',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị camera giám sát sử dụng giao thức Internet (Camera IP) - Các yêu cầu an ninh mạng cơ bản',
        'pham_vi': 'Áp dụng đối với thiết bị camera giám sát sử dụng giao thức Internet (Camera IP) sản xuất trong nước hoặc nhập khẩu vào Việt Nam. Quy chuẩn quy định chi tiết các yêu cầu an ninh mạng cơ bản: yêu cầu bảo mật xác thực (bắt buộc thay đổi mật khẩu mặc định khi thiết lập ban đầu, độ dài mật khẩu tối thiểu 8 ký tự gồm chữ hoa, chữ thường, số, ký tự đặc biệt), yêu cầu bảo mật truyền thông (sử dụng giao thức mã hóa HTTPS/TLS 1.2 hoặc cao hơn để truyền dữ liệu hình ảnh/điều khiển), yêu cầu quản lý cập nhật phần mềm (Firmware phải được ký số bảo mật), và kiểm soát việc lưu trữ dữ liệu.',
        'loai_tru': 'Không áp dụng đối với camera analog thông thường sử dụng cáp đồng trục (CCTV Analog) không kết nối Internet hoặc camera chuyên dụng phục vụ quốc phòng đặc biệt của Bộ Quốc phòng.',
        'bo_quan_ly': 'Bộ Công an',
        'tcvn': 'QCVN 118:2018/BTTTT, TCVN 11850, ISO/IEC 27001',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ cho thiết bị đa phương tiện (QCVN 118:2018), tiêu chuẩn quốc gia TCVN 11850 về an toàn thông tin mạng và tiêu chuẩn an toàn thông tin ISO/IEC 27001.',
        'linh_vuc': 'An ninh mạng / Thiết bị camera giám sát và an toàn thông tin mạng',
        'van_ban': 'Thông tư ban hành QCVN 11:2026/BCA của Bộ trưởng Bộ Công an (áp dụng bắt buộc kể từ ngày 01 tháng 07 năm 2026); Luật An ninh mạng.'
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

for i, item in enumerate(batch_22_data):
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
print(f"Successfully added Batch 22 (QCVNs 108-110) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_22_data:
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

print(f"Successfully appended Batch 22 to RAG TXT: {txt_path}")
