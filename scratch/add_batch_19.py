import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_19_data = [
    {
        'stt': 99,
        'qcvn': 'QCVN 13:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về chất lượng an toàn kỹ thuật và bảo vệ môi trường đối với xe máy chuyên dùng',
        'pham_vi': 'Áp dụng cho các loại xe máy chuyên dùng (xe gạt, xe đào, xe xúc, xe lu, xe nâng hàng, máy cơ giới thi công đường bộ...) sản xuất, lắp ráp, nhập khẩu và cải tạo tại Việt Nam. Quy chuẩn quy định chi tiết: giới hạn kích thước bao (chiều rộng tối đa 2,5 m, chiều cao tối đa 4,0 m), hiệu quả hệ thống phanh chính (gia tốc chậm dần cực đại, lực bàn đạp phanh), cabin bảo vệ chống lật đổ ROPS/FOPS (độ bền kết cấu cabin theo tiêu chuẩn ISO 3471), giới hạn khí thải động cơ diesel (độ khói HSU ≤ 50% ở chế độ gia tốc tự do), và giới hạn tiếng ồn tối đa cho phép là 110 dBA.',
        'loai_tru': 'Không áp dụng đối với xe cơ giới phục vụ mục đích quốc phòng, an ninh của Bộ Quốc phòng, Bộ Công an hoặc máy kéo nông nghiệp, lâm nghiệp chuyên dùng.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'TCVN 13219:2020, TCVN 7772:2007, ISO 3471, TCVN 6438:2018',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn máy làm đất TCVN 13219, tiêu chuẩn phân loại thiết bị thi công TCVN 7772, tiêu chuẩn cabin an toàn ISO 3471 và tiêu chuẩn giới hạn khí thải xe cơ giới TCVN 6438.',
        'linh_vuc': 'Giao thông vận tải / Phương tiện giao thông cơ giới đường bộ (Xe máy chuyên dùng)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 13:2024/BGTVT (thay thế QCVN 13:2023/BGTVT).'
    },
    {
        'stt': 100,
        'qcvn': 'QCVN 32:2024/BGTVT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về kính an toàn của xe ô tô',
        'pham_vi': 'Áp dụng đối với các loại kính an toàn (kính chắn gió dán nhiều lớp, kính cửa sổ kính tôi nhiệt) sử dụng trên xe ô tô, rơ moóc và sơ mi rơ moóc. Quy chuẩn quy định chi tiết: độ truyền sáng của kính chắn gió phải đạt tối thiểu 70%, thử nghiệm va đập đầu mô hình rơi tự do không được xuyên qua kính, thử nghiệm va đập quả cầu thép (quả cầu nặng 2,26 kg rơi từ độ cao quy định), thử nghiệm chịu nhiệt độ cao (100 độ C trong 2 giờ liên tục không bị rạn nứt hay nổi bọt khí), và khả năng chống bức xạ tử ngoại UV.',
        'loai_tru': 'Không áp dụng đối với kính an toàn dùng cho xe mô tô, xe gắn máy, xe đạp điện hoặc kính lắp trên tàu thủy, tàu hỏa.',
        'bo_quan_ly': 'Bộ Giao thông Vận tải',
        'tcvn': 'QCVN 09:2024/BGTVT, TCVN 6758:2015, UNECE R43, TCVN 6211',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn ô tô (QCVN 09:2024), tiêu chuẩn quốc gia về kính an toàn phương tiện giao thông TCVN 6758 và tiêu chuẩn quốc tế UNECE R43 về kính chắn gió cơ giới.',
        'linh_vuc': 'Giao thông vận tải / Phụ tùng, linh kiện xe cơ giới (Kính an toàn ô tô)',
        'van_ban': 'Thông tư số 48/2024/TT-BGTVT ngày 15/11/2024 của Bộ trưởng Bộ Giao thông vận tải ban hành QCVN 32:2024/BGTVT (thay thế QCVN 32:2017/BGTVT).'
    },
    {
        'stt': 101,
        'qcvn': 'QCVN 16:2018/BTTTT',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về thiết bị trạm gốc thông tin di động W-CDMA FDD - Phần truy nhập vô tuyến',
        'pham_vi': 'Áp dụng đối với thiết bị trạm gốc thu phát vô tuyến (NodeB) thuộc mạng di động 3G W-CDMA FDD hoạt động trong các dải tần số 900 MHz và 2100 MHz tại Việt Nam. Quy chuẩn quy định chi tiết các chỉ tiêu vô tuyến: sai số tần số máy phát vô tuyến không vượt quá ± 0,05 ppm (trạm gốc thông thường) và ± 0,1 ppm (trạm gốc tế bào nhỏ), giới hạn công suất đầu ra định mức, mặt nạ phổ phát xạ (Spectrum Mask), tỷ số công suất rò kênh lân cận (ACLR ≥ 45 dB), công suất phát xạ tạp tại cổng anten phải ≤ -30 dBm, và độ nhạy máy thu.',
        'loai_tru': 'Không áp dụng đối với thiết bị trạm lặp (Repeater) W-CDMA hoặc thiết bị đầu cuối vô tuyến di động cá nhân của người sử dụng (User Equipment).',
        'bo_quan_ly': 'Bộ Thông tin và Truyền thông',
        'tcvn': 'QCVN 18:2022/BTTTT, ETSI EN 301 908-1, ETSI TS 125 141',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn tương thích điện từ vô tuyến (QCVN 18:2022), tiêu chuẩn châu Âu ETSI EN 301 908-1 và bộ tài liệu kiểm thử trạm gốc W-CDMA ETSI TS 125 141.',
        'linh_vuc': 'Viễn thông / Thiết bị hạ tầng mạng di động 3G W-CDMA và tần số vô tuyến điện',
        'van_ban': 'Thông tư số 06/2018/TT-BTTTT ngày 25/05/2018 của Bộ trưởng Bộ Thông tin và Truyền thông ban hành QCVN 16:2018/BTTTT; Luật Viễn thông.'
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

for i, item in enumerate(batch_19_data):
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
print(f"Successfully added Batch 19 (QCVNs 99-101) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_19_data:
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

print(f"Successfully appended Batch 19 to RAG TXT: {txt_path}")
