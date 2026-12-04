import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_12_data = [
    {
        'stt': 78,
        'qcvn': 'QCVN 118:2018/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ cho thiết bị đa phương tiện - Yêu cầu phát xạ',
        'pham_vi': 'Áp dụng đối với các thiết bị đa phương tiện (Multimedia Equipment - MME) có điện áp nguồn danh định xoay chiều hoặc một chiều không vượt quá 600 V và tần số hoạt động của tín hiệu truyền dẫn vô tuyến lên đến 400 GHz. Quy chuẩn quy định giới hạn phát xạ dẫn tại cổng nguồn xoay chiều AC trong dải tần từ 0,15 MHz đến 30 MHz (giới hạn trung bình từ 46 đến 56 dBμV, giới hạn giả đỉnh từ 56 đến 66 dBμV) và phát xạ bức xạ trong dải tần từ 30 MHz đến 6 GHz (giới hạn từ 30 đến 50 dBμV/m đo ở khoảng cách 3m hoặc 10m).',
        'loai_tru': 'Không áp dụng đối với các thiết bị đa phương tiện có yêu cầu phát xạ trong dải tần số vô tuyến đã được quy định cụ thể, chi tiết trong các tiêu chuẩn hoặc quy chuẩn kỹ thuật chuyên ngành riêng biệt cho từng sản phẩm vô tuyến điện cụ thể.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'TCVN 7189 (CISPR 22), CISPR 32, TCVN 6989-1-1',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn quốc tế CISPR 32 về phát xạ nhiễu thiết bị đa phương tiện và tiêu chuẩn đo kiểm nhiễu điện từ TCVN 6989.',
        'linh_vuc': 'Viễn thông / Thiết bị đa phương tiện và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 11/2018/TT-BTTTT ngày 15/10/2018 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 118:2018/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 79,
        'qcvn': 'QCVN 63:2020/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị thu truyền hình số mặt đất DVB-T2',
        'pham_vi': 'Áp dụng đối với thiết bị giải mã tín hiệu truyền hình số mặt đất DVB-T2 độc lập (Set Top Box DVB-T2) và máy thu hình tích hợp chức năng thu DVB-T2 (iDTV). Thiết bị phải hoạt động ổn định trong dải tần vô tuyến VHF băng III (174 MHz đến 230 MHz) và UHF băng IV/V (470 MHz đến 806 MHz). Hỗ trợ giải mã tín hiệu video chuẩn MPEG-2, MPEG-4 (H.264) và HEVC (H.265) với độ phân giải tối thiểu là SDTV và HDTV; giải mã âm thanh MPEG-1 Layer II, AAC và HE-AAC. Độ nhạy máy thu phải đạt tối thiểu từ -79 dBm đến -81 dBm đối với các cấu hình điều chế khác nhau.',
        'loai_tru': 'Không áp dụng đối với các thiết bị giải mã truyền hình số vệ tinh (DVB-S/S2), truyền hình số cáp (DVB-C/C2), thiết bị truyền hình Internet (IPTV/OTT) không có bộ dò kênh (tuner) thu sóng vô tuyến mặt đất DVB-T2.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 118:2018/BTTTT, ETSI EN 302 755, ETSI EN 300 468, TCVN 5712:1999',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ (QCVN 118:2018), tiêu chuẩn quốc tế ETSI EN 302 755 về cấu trúc khung mã hóa DVB-T2, thông tin dịch vụ ETSI EN 300 468 và bảng mã tiếng Việt TCVN 5712.',
        'linh_vuc': 'Viễn thông / Thiết bị đầu cuối truyền hình số mặt đất DVB-T2',
        'van_ban': 'Thông tư số 20/2020/TT-BTTTT ngày 25/08/2020 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 63:2020/BTTTT (thay thế QCVN 63:2012/BTTTT).'
    },
    {
        'stt': 80,
        'qcvn': 'QCVN 72:2013/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về tương thích điện từ của thiết bị trong hệ thống phân phối truyền hình cáp',
        'pham_vi': 'Áp dụng cho các thiết bị khuếch đại tín hiệu truyền hình cáp, bộ phân chia, bộ trộn và thiết bị đầu cuối hoạt động trong dải tần số định mức từ 5 MHz đến 1000 MHz (hoặc mở rộng đến 3000 MHz đối với thiết bị lai). Quy chuẩn quy định giới hạn tương thích điện từ (EMC), độ phẳng đáp ứng tần số (gain flatness) trong khoảng ±1.5 dB, hệ số suy hao phản xạ (return loss) ≥ 14 dB tại các cổng kết nối và hệ số nhiễu (noise figure) < 8 dB.',
        'loai_tru': 'Không áp dụng đối với các anten cá nhân độc lập thu sóng truyền hình mặt đất tự do, các thiết bị khuếch đại quang chuyên dụng hoạt động trong mạng truyền hình cáp sợi quang FTTH GPON.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'TCVN 8241-4-6 (IEC 61000-4-6), TCVN 6989-1 (CISPR 16-1), CISPR 22',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn kháng nhiễu dẫn tần số vô tuyến TCVN 8241-4-6, tiêu chuẩn thiết bị đo nhiễu điện từ TCVN 6989-1 và tiêu chuẩn CISPR 22.',
        'linh_vuc': 'Viễn thông / Hạ tầng truyền hình cáp và tương thích điện từ (EMC)',
        'van_ban': 'Thông tư số 26/2013/TT-BTTTT ngày 30/12/2013 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 72:2013/BTTTT; Luật Viễn thông.'
    }
]

# Write/Update Excel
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

# We append as clean rows
# Since the previous save failed, ws.max_row should be 68. Let's write after that.
start_row = ws.max_row + 1

for i, item in enumerate(batch_12_data):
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
print(f"Successfully added Batch 12 with deep technical details. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_12_data:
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

print(f"Successfully appended Batch 12 to RAG TXT: {txt_path}")
