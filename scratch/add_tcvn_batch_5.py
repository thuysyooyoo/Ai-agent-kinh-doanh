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

tcvn_batch_5 = [
    {
        'tcvn': 'TCVN 13316-1:2021',
        'ten': 'Bình chữa cháy xách tay - Phần 1: Tính năng và cấu tạo',
        'pham_vi': 'Áp dụng đối với các loại bình chữa cháy xách tay có tổng khối lượng ≤ 20 kg (bình bột BC/ABC, bình khí CO2, bình bọt).',
        'loai_tru': 'Không áp dụng cho các bình chữa cháy di động có bánh xe kéo tay (tổng khối lượng > 20 kg).',
        'yeu_cau': '• Vỏ bình chịu áp lực thử nghiệm thủy tĩnh tối thiểu bằng 1.5 lần áp suất làm việc tối đa (thường ≥ 2.5 MPa).\n• Van an toàn phải tự động xả áp khi áp suất trong bình vượt quá giới hạn thiết kế.\n• Thời gian phun hiệu quả tối thiểu từ 8 đến 15 giây tùy dung tích bình.\n• Hiệu quả dập tắt các đám cháy thử nghiệm tiêu chuẩn lớp A và lớp B.',
        'qcvn': 'QCVN 10:2021/BCA, QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5209:1990',
        'ten': 'Thiết bị nâng - Ghi nhãn, bao gói, vận chuyển và bảo quản',
        'pham_vi': 'Áp dụng cho các loại cần trục, cổng trục, cần cẩu chân đế, pa-lăng điện và xích khi xuất xưởng, vận chuyển và lưu kho bảo quản.',
        'loai_tru': 'Không áp dụng cho các thiết bị nâng phụ trợ nhỏ cầm tay hoặc các phụ kiện nâng hạ độc lập (sling, móc cẩu, mã khóa).',
        'yeu_cau': '• Bắt buộc gắn nhãn mác kim loại bền chống rỉ sét hiển thị rõ tải trọng nâng định mức (SWL), hãng sản xuất, số chế tạo, năm sản xuất.\n• Quy trình bôi trơn bảo quản chống gỉ cho cáp thép, bánh răng, ổ đỡ.\n• Yêu cầu gia cố chống va đập cơ học khi vận chuyển đường dài.',
        'qcvn': 'QCVN 22:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5712:1999',
        'ten': 'Thiết bị âm thanh, video và thiết bị nghe nhìn tương tự - Yêu cầu an toàn',
        'pham_vi': 'Áp dụng đối với các thiết bị giải mã tín hiệu truyền hình (Set-top box DVB-T2), máy thu hình (TV) và thiết bị nghe nhìn gia dụng hoạt động dưới nguồn điện lưới.',
        'loai_tru': 'Không áp dụng đối với các thiết bị viễn thông công nghiệp hoặc thiết bị y tế chẩn đoán hình ảnh.',
        'yeu_cau': '• Chống điện giật khi chạm vào vỏ máy.\n• Độ bền cách điện chịu điện áp thử phóng điện 2000V AC.\n• Giới hạn tăng nhiệt độ của các linh kiện bên trong dưới điều kiện hoạt động bình thường và điều kiện lỗi mô phỏng.\n• Khả năng tự dập tắt lửa của vỏ nhựa thiết bị.',
        'qcvn': 'QCVN 63:2020/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7722-1:2017\n(IEC 60598-1:2014)',
        'ten': 'Đèn điện - Phần 1: Yêu cầu chung và thử nghiệm',
        'pham_vi': 'Áp dụng đối với các loại đèn điện (đèn LED chiếu sáng đường, đèn LED nhà xưởng, đèn LED âm trần) hoạt động ở nguồn điện ≤ 1000 V.',
        'loai_tru': 'Không áp dụng đối với các nguồn sáng độc lập (bóng đèn LED tháo rời) hoặc đèn điện chuyên dụng trên tàu bay, tàu thủy.',
        'yeu_cau': '• Bảo vệ chống điện giật; độ bền cách điện và độ bền điện môi.\n• Thử nghiệm khả năng chịu nhiệt, chống cháy của các chi tiết nhựa nâng đỡ bộ phận mang điện (thử ép viên bi ở 125 độ C và thử sợi dây nóng đỏ ở 650 độ C).\n• Cấp bảo vệ chống bụi và nước IP tối thiểu; khoảng cách rò và khe hở không khí.',
        'qcvn': 'QCVN 19:2025/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8782:2011\n(IEC 62031:2008)',
        'ten': 'Môđun LED dùng cho chiếu sáng thông dụng - Quy định an toàn',
        'pham_vi': 'Áp dụng đối với các môđun LED (bao gồm môđun LED tự ổn lưu hoạt động ở điện áp ≤ 250V và môđun LED dùng driver ngoài) dùng cho chiếu sáng thông dụng.',
        'loai_tru': 'Không áp dụng đối với các bóng đèn LED hoàn chỉnh đui xoáy hoặc đèn trang trí nhấp nháy quảng cáo.',
        'yeu_cau': '• Ghi nhãn các thông số định mức của môđun.\n• Yêu cầu bảo vệ chống tiếp xúc ngẫu nhiên với các bộ phận mang điện.\n• Thử nghiệm độ bền chịu ẩm và điện trở cách điện ≥ 2 MΩ.\n• Thử nghiệm điều kiện lỗi quá tải nhiệt độ; độ bền cơ học của các mối nối dây dẫn.',
        'qcvn': 'QCVN 19:2025/BKHCN',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_5):
    current_row = start_row + i
    stt_num = current_row - 1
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
print(f"Successfully added Batch 5 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
