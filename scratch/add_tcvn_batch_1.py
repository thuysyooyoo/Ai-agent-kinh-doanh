import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

excel_dst = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'

wb = openpyxl.load_workbook(excel_dst)
ws = wb['Chi tiết TCVN']

# Styles
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)
fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
font_main = Font(name="Segoe UI", size=10, color="1F2937")

tcvn_batch_1 = [
    {
        'tcvn': 'TCVN 11846:2017\n(IEC 62560:2011/AMD1:2015)',
        'ten': 'Bóng đèn LED có balát liền dùng cho chiếu sáng thông dụng ở điện áp lớn hơn 50 V - Quy định về an toàn',
        'pham_vi': 'Áp dụng đối với bóng đèn LED có balát liền (bóng đèn tự ổn lưu) công suất định mức đến 60 W, điện áp danh định từ 50 V đến 250 V dùng cho mục đích chiếu sáng thông dụng trong gia đình.',
        'loai_tru': 'Không áp dụng đối với bóng đèn LED có balát rời (sử dụng bộ chuyển đổi driver bên ngoài) hoặc bóng đèn LED chuyên dùng cho hiển thị quảng cáo hoặc nghiên cứu khoa học.',
        'yeu_cau': '• Kiểm tra bảo vệ chống tiếp xúc ngẫu nhiên với bộ phận mang điện.\n• Điện trở cách điện giữa các bộ phận mang điện và vỏ kim loại ≥ 4 MΩ ở điện áp thử 500V DC.\n• Độ bền điện môi chịu điện áp phóng điện 1500V AC trong 1 phút không đánh lửa.\n• Đầu bóng đèn phải có độ bền liên kết cơ học chịu lực momen xoắn xoay tối thiểu (3.0 Nm đối với đui E27).\n• Thử nghiệm chống cháy và chịu nhiệt ở ngọn lửa 650 độ C.',
        'qcvn': 'QCVN 19:2025/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 13422:2022\n(IEC 62368-1:2018)',
        'ten': 'Thiết bị âm thanh/video, công nghệ thông tin và truyền thông - Phần 1: Yêu cầu an toàn',
        'pham_vi': 'Áp dụng đối với các thiết bị công nghệ thông tin (máy tính, modem, router, gateway, IP phone), thiết bị âm thanh video hoạt động ở nguồn điện lưới xoay chiều ≤ 600 V.',
        'loai_tru': 'Không áp dụng cho hệ thống hạ tầng mạng viễn thông cốt lõi ngoài trời hoặc thiết bị sử dụng trong môi trường công nghiệp nặng, y tế chuyên biệt.',
        'yeu_cau': '• Phân loại nguồn năng lượng nguy hiểm gây thương tích cho cơ thể (ES1, ES2, ES3).\n• Điện trở cách điện tối thiểu ≥ 2 MΩ; dòng điện rò chạm vỏ ≤ 0.25 mA đối với thiết bị cầm tay.\n• Vỏ thiết bị làm bằng vật liệu polyme phải có khả năng tự dập tắt ngọn lửa (chống cháy lan đạt cấp UL94 V-1 hoặc cao hơn).\n• An toàn cơ học chống lật đổ, góc sắc nhọn, chịu lực ép tĩnh cơ học 250N.',
        'qcvn': 'QCVN 132:2022/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 11910:2017\n(IEC 62133-2:2017)',
        'ten': 'Pin kiềm hoặc các chất điện phân không axit khác - Yêu cầu an toàn đối với pin và bộ pin lithium cầm tay kín dùng trong thiết bị cầm tay',
        'pham_vi': 'Áp dụng cho các loại pin Lithium (Lithium-ion, Lithium-polymer) và bộ pin cầm tay sử dụng trong điện thoại di động, máy tính xách tay, máy tính bảng và các thiết bị cầm tay khác.',
        'loai_tru': 'Không áp dụng cho pin lithium dùng cho xe điện (xe máy điện, ô tô điện) hoặc các hệ thống lưu trữ điện năng tĩnh ESS công nghiệp.',
        'yeu_cau': '• Thử nghiệm ngắn mạch ngoài ở 55 độ C với điện trở mạch < 100 mΩ mà pin không cháy nổ.\n• Thử sạc quá mức ở dòng điện gấp 2 lần định mức liên tục.\n• Thử rơi tự do từ độ cao 1.0 m xuống bề mặt bê tông cứng.\n• Thử ép cơ học bằng lực 13 kN ± 1 kN mà không rò rỉ bốc cháy.\n• Thử nghiệm sốc nhiệt độ cao và rung động cơ học.',
        'qcvn': 'QCVN 101:2020/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 13219:2020\n(ISO 6016:2017)',
        'ten': 'Máy làm đất - Xe tự đổ - Thuật ngữ và đặc tính kỹ thuật',
        'pham_vi': 'Áp dụng đối với xe tự đổ dùng cho công trường xây dựng, máy làm đất (các loại xe ben công trường chở vật liệu, xe bánh xích đổ đá tự hành).',
        'loai_tru': 'Không áp dụng đối với xe ô tô tự đổ (xe ben) lưu hành thông thường trên đường giao thông công cộng chịu sự điều chỉnh của Bộ GTVT.',
        'yeu_cau': '• Xác định giới hạn khối lượng bản thân, tải trọng định mức xếp dỡ của xe tự đổ.\n• Giới hạn góc đổ tối đa của thùng xe (tối thiểu 50 độ đến 70 độ tùy loại thùng).\n• Yêu cầu cơ cấu khóa thùng xe an toàn chống lật ngẫu nhiên khi di chuyển.\n• Cabin bảo vệ chống lật đổ (ROPS/FOPS) chịu được lực nén tĩnh cơ học.',
        'qcvn': 'QCVN 13:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8491-2:2011\n(ISO 1452-2:2009)',
        'ten': 'Hệ thống đường ống bằng chất dẻo dùng cho hệ thống cấp nước, thoát nước và nước thải được đặt ngầm và đi nổi dưới áp suất - Poly(vinyl clorua) không hóa dẻo (PVC-U) - Phần 2: Ống',
        'pham_vi': 'Áp dụng cho các loại ống nhựa PVC-U dùng cho hệ thống phân phối nước uống dưới áp suất và hệ thống thoát nước thải sinh hoạt đặt ngầm hoặc đi nổi trong các tòa nhà.',
        'loai_tru': 'Không áp dụng cho ống nhựa PVC hóa dẻo (PVC mềm) hoặc ống dùng để dẫn dầu, khí hóa lỏng nguy hiểm.',
        'yeu_cau': '• Sai lệch độ dày thành ống và đường kính ngoài danh nghĩa nằm trong giới hạn cho phép.\n• Độ bền chịu áp suất thủy tĩnh trong 100 giờ ở 20 độ C và 60 độ C dưới các ứng suất vòng khác nhau mà không bị nứt vỡ.\n• Thử va đập bằng quả nặng rơi tự do ở 0 độ C.\n• Nhiệt độ hóa mềm vicat tối thiểu ≥ 80 độ C; độ co ngầm theo chiều dọc ≤ 5%.',
        'qcvn': 'QCVN 16:2023/BXD',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_1):
    current_row = start_row + i
    stt_num = current_row - 1 # STT starts from 1, rows from 2
    row_vals = [
        stt_num,
        item['tcvn'],
        item['ten'],
        item['pham_vi'],
        item['loai_tru'],
        item['yeu_cau'],
        item['qcvn'],
        item['pham_vi_ap_dung']
    ]
    ws.append(row_vals)
    
    # Styling
    fill = fill_zebra if stt_num % 2 == 1 else fill_white
    for c_idx in range(1, 9):
        cell = ws.cell(row=current_row, column=c_idx)
        cell.font = font_main
        cell.fill = fill
        cell.border = thin_border
        if c_idx in [1, 2, 7]:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

# Save
wb.save(excel_dst)
print(f"Successfully added Batch 1 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
