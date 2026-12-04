import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_20_data = [
    {
        'stt': 102,
        'qcvn': 'QCVN 129:2021/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối mạng thông tin di động 5G lai ghép (NSA) - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng đối với các thiết bị đầu cuối mạng thông tin di động 5G hoạt động ở chế độ lai ghép (Non-Standalone - NSA) kết nối đồng thời với mạng 4G LTE và 5G NR ở các băng tần vô tuyến n1, n3, n28, n41, n77, n78 tại Việt Nam. Quy chuẩn quy định chi tiết: giới hạn công suất phát cực đại của thiết bị đầu cuối (Class 3 là 23 dBm +2/-3 dB), giới hạn sai số tần số máy phát vô tuyến không vượt quá ± 0,1 ppm so với sóng mang, mặt nạ phổ truyền dẫn (Spectrum Emission Mask), giới hạn phát xạ tạp bức xạ vỏ máy ở dải tần số từ 30 MHz đến 40 GHz, và độ nhạy máy thu vô tuyến.',
        'loai_tru': 'Không áp dụng đối với thiết bị đầu cuối 5G hoạt động ở chế độ độc lập (Standalone - SA) hoặc các thiết bị hạ tầng trạm gốc vô tuyến 5G.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 127:2021/BTTTT, ETSI TS 138 101-3, 3GPP TS 38.521-3',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), quy chuẩn thiết bị đầu cuối 5G SA (QCVN 127:2021) và các tiêu chuẩn kiểm thử kỹ thuật đầu cuối 5G NSA của ETSI/3GPP.',
        'linh_vuc': 'Viễn thông / Thiết bị đầu cuối mạng di động 5G và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 05/2021/TT-BTTTT ngày 31/12/2021 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 129:2021/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 103,
        'qcvn': 'QCVN 131:2022/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối IoT băng hẹp E-UTRA (NB-IoT) - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng cho các thiết bị đầu cuối IoT băng hẹp E-UTRA (NB-IoT - bao gồm các thiết bị cảm biến thông minh, đồng hồ thông minh dùng công nghệ di động NB-IoT) hoạt động trên các băng tần số LTE quy định. Quy chuẩn quy định chi tiết: giới hạn công suất phát định mức lớn nhất của thiết bị NB-IoT (Class 3 là 23 dBm, Class 5 là 20 dBm), sai số tần số phát tối đa không quá ± 0,1 ppm, độ rộng băng thông kênh vô tuyến tối đa 200 kHz (sử dụng 1 khối tài nguyên PRB), giới hạn phát xạ mặt nạ phổ và phát xạ tạp ngoài băng tại cổng anten.',
        'loai_tru': 'Không áp dụng đối với thiết bị đầu cuối thông tin di động mặt đất thông thường hỗ trợ thoại/dữ liệu tốc độ cao (như smartphone thông thường) hoặc thiết bị trạm gốc NB-IoT.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 110:2023/BTTTT, ETSI TS 136 101, 3GPP TS 36.521-1',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC (QCVN 18:2022), quy chuẩn trạm gốc LTE (QCVN 110:2023) và bộ tài liệu kiểm thử kỹ thuật đầu cuối LTE/NB-IoT ETSI TS 136 101.',
        'linh_vuc': 'Viễn thông / Thiết bị đầu cuối vô tuyến điện NB-IoT và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 18/2022/TT-BTTTT ngày 29/11/2022 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 131:2022/BTTTT; Luật Viễn thông.'
    },
    {
        'stt': 104,
        'qcvn': 'QCVN 134:2024/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về mức hấp thụ riêng (SAR) đối với thiết bị vô tuyến cầm tay và đeo trên cơ thể người',
        'pham_vi': 'Áp dụng đối với các thiết bị vô tuyến cầm tay và đeo trên cơ thể người (điện thoại di động, điện thoại không dây DECT, laptop, máy tính bảng) hoạt động ở băng tần vô tuyến đến 6 GHz khi sử dụng ở khoảng cách sát cơ thể dưới 20 cm. Quy chuẩn quy định chi tiết: giới hạn tỷ lệ hấp thụ riêng (SAR) của sóng điện từ vào mô người không vượt quá 2,0 W/kg đối với đầu và thân (tính trung bình trên 10g mô liên tục) và giới hạn 4,0 W/kg đối với các chi (tay, chân).',
        'loai_tru': 'Không áp dụng đối với các thiết bị phát sóng vô tuyến cố định (như trạm gốc vô tuyến) hoặc thiết bị vô tuyến có công suất phát vô tuyến định mức cực đại dưới 20 mW (được miễn trừ đo kiểm SAR).',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 117:2023/BTTTT, QCVN 127:2021/BTTTT, IEC 62209-1, IEC 62209-2, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn đầu cuối di động (QCVN 117:2023), quy chuẩn đầu cuối 5G (QCVN 127:2021) và các tiêu chuẩn kiểm thử đo lường SAR quốc tế IEC 62209.',
        'linh_vuc': 'Viễn thông / Tiêu chuẩn an toàn bức xạ sóng vô tuyến điện đối với sức khỏe người dùng',
        'van_ban': 'Thông tư số 20/2024/TT-BTTTT của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 134:2024/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_20_data):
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
print(f"Successfully added Batch 20 (QCVNs 102-104) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_20_data:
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

print(f"Successfully appended Batch 20 to RAG TXT: {txt_path}")
