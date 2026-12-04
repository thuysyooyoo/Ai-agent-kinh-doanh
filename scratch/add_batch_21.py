import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_21_data = [
    {
        'stt': 105,
        'qcvn': 'QCVN 28:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về gương chiếu hậu xe mô tô, xe gắn máy',
        'pham_vi': 'Áp dụng đối với gương chiếu hậu lắp trên xe mô tô 2 bánh, xe mô tô 3 bánh, xe gắn máy 2 bánh và xe gắn máy 3 bánh mới sản xuất, lắp ráp và nhập khẩu. Quy chuẩn quy định chi tiết: diện tích bề mặt phản xạ của gương tròn phải có đường kính danh nghĩa không nhỏ hơn 94 mm và không lớn hơn 150 mm; đối với gương không tròn thì bề mặt phản xạ phải chứa được một hình tròn nội tiếp đường kính 78 mm và nằm gọn trong một hình chữ nhật có kích thước 120 mm x 200 mm. Bán kính cong (r) của gương cầu phải đạt tối thiểu 1000 mm và tối đa 1500 mm để tránh méo hình, và thử nghiệm va đập cơ học bằng quả nặng rơi tự do.',
        'loai_tru': 'Không áp dụng đối với gương chiếu hậu dùng cho xe ô tô, rơ moóc (áp dụng QCVN 33:2024/BGTVT) hoặc gương trang trí nội thất trong xe máy.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 14:2024/BGTVT, TCVN 6770:2001, TCVN 6211, TCVN 6528',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn xe mô tô xe máy (QCVN 14:2024), tiêu chuẩn quốc gia TCVN 6770 về gương chiếu hậu mô tô xe máy và các tiêu chuẩn thuật ngữ kích thước xe cơ giới.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe mô tô, xe gắn máy (Gương chiếu hậu)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 28:2024/BGTVT (thay thế QCVN 28:2010/BGTVT).'
    },
    {
        'stt': 106,
        'qcvn': 'QCVN 28:2011/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm mặt đất Inmarsat-C sử dụng trên tàu biển',
        'pham_vi': 'Áp dụng cho các thiết bị trạm mặt đất Inmarsat-C Class 2 (thiết bị thu phát vệ tinh, anten đa hướng, thiết bị báo động an ninh tàu biển SSAS) sử dụng trong hệ thống thông tin an toàn và cứu nạn hàng hải toàn cầu (GMDSS). Quy chuẩn quy định chi tiết dải tần hoạt động: phát vệ tinh 1626,5 MHz đến 1646,5 MHz và thu 1530,0 MHz đến 1545,0 MHz. Yêu cầu công suất phát bức xạ đẳng hướng tương đương tối đa (EIRP) đạt từ 12 dBW đến 16 dBW, tốc độ truyền dữ liệu 600 bps sử dụng điều chế BPSK, phát xạ tạp ngoài băng ≤ -36 dBm, và độ nhạy máy thu (G/T) đạt tối thiểu -23 dB/K.',
        'loai_tru': 'Không áp dụng đối với thiết bị đầu cuối vệ tinh Inmarsat-B/M/F hoặc trạm mặt đất Inmarsat di động cầm tay (BGAN) sử dụng trên đất liền.',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 119:2019/BTTTT, QCVN 47:2015/BTTTT, ETSI ETS 300 460, IEC 61097-4',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ hàng hải (QCVN 119:2019), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI ETS 300 460 và tiêu chuẩn IEC 61097-4 đối với thiết bị Inmarsat-C.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến điện hàng hải (Hệ thống GMDSS)',
        'van_ban': 'Thông tư số 38/2011/TT-BTTTT ngày 30/12/2011 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 28:2011/BTTTT; Luật Tần số vô tuyến điện.'
    },
    {
        'stt': 107,
        'qcvn': 'QCVN 53:2017/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Thiết bị vi ba số điểm - điểm',
        'pham_vi': 'Áp dụng đối với các thiết bị truyền dẫn vi ba số điểm - điểm hoạt động theo phương thức song công phân chia theo tần số (FDD) ở dải tần số vô tuyến quy định từ 1,4 GHz đến 55 GHz (4 GHz, 6 GHz, 7 GHz, 8 GHz, 11 GHz, 13 GHz, 15 GHz, 18 GHz, 23 GHz, 38 GHz). Quy chuẩn quy định chi tiết: độ ổn định tần số máy phát (sai số không quá ±5 ppm đến ±20 ppm tùy dải tần), mặt nạ phổ công suất phát xạ (Spectrum Mask) đối với các chế độ điều chế kỹ thuật số QAM (từ 4 QAM đến 256 QAM hoặc cao hơn), hiệu suất phổ vô tuyến, công suất phát xạ tạp ngoài băng ≤ -50 dBc, và tỷ lệ lỗi bit (BER) tối đa.',
        'loai_tru': 'Không áp dụng đối với thiết bị vi ba số điểm - đa điểm (Point-to-Multipoint) hoặc hệ thống truyền hình quảng bá viba cự ly ngắn (MMDS).',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, QCVN 47:2015/BTTTT, ETSI EN 302 217, TCVN 8241',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến (QCVN 18:2022), quy chuẩn phổ tần (QCVN 47:2015), tiêu chuẩn ETSI EN 302 217 về hệ thống thiết bị vi ba vô tuyến và tiêu chuẩn đo kiểm EMC.',
        'linh_vuc': 'Viễn thông / Thiết bị vô tuyến truyền dẫn viba điểm-điểm và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 35/2017/TT-BTTTT ngày 29/12/2017 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 53:2017/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_21_data):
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
print(f"Successfully added Batch 21 (QCVNs 105-107) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_21_data:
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

print(f"Successfully appended Batch 21 to RAG TXT: {txt_path}")
