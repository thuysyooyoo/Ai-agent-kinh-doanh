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

tcvn_batch_13 = [
    {
        'tcvn': 'TCVN 7909-4-3:2015\n(IEC 61000-4-3:2010)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-3: Phương pháp đo và thử nghiệm - Thử nghiệm miễn nhiễm đối với trường điện từ bức xạ tần số vô tuyến',
        'pham_vi': 'Áp dụng đối với thiết bị điện - điện tử gia dụng kết nối lưới hạ áp để thử nghiệm khả năng chống nhiễu bức xạ điện từ dải tần 80 MHz đến 6 GHz.',
        'loai_tru': 'Thiết bị không sử dụng linh kiện bán dẫn điện tử hoạt động ở điện thế DC tĩnh.',
        'yeu_cau': '• Đồng nhất thông số với TCVN 8241-4-3.\n• Thử nghiệm trong buồng FAC trường điện từ đồng đều.\n• Kiểm tra tính ổn định hiệu năng thiết bị dưới trường điện từ bức xạ có cường độ từ 1 V/m, 3 V/m đến 10 V/m.',
        'qcvn': 'QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8241:2009',
        'ten': 'Tương thích điện từ (EMC) - Tiêu chuẩn sản phẩm chung cho thiết bị vô tuyến điện và dịch vụ vô tuyến điện',
        'pham_vi': 'Thiết lập các yêu cầu chung về tương thích điện từ (EMC) cho tất cả các thiết bị thu phát vô tuyến thương mại và dân dụng.',
        'loai_tru': 'Không áp dụng cho các thiết bị công nghiệp nặng hoạt động không phát sóng vô tuyến hoặc thiết bị quân sự.',
        'yeu_cau': '• Quy định các chỉ tiêu đo kiểm phát xạ bức xạ và phát xạ dẫn.\n• Quy định các chỉ tiêu thử nghiệm miễn nhiễm điện từ.\n• Phân loại môi trường sử dụng thiết bị vô tuyến (môi trường khu dân cư/thương mại và môi trường công nghiệp).',
        'qcvn': 'QCVN 112:2017/BTTTT, QCVN 130:2022/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8241-4-5:2009\n(IEC 61000-4-5:2005)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-5: Phương pháp đo và thử nghiệm - Thử nghiệm miễn nhiễm đối với xung',
        'pham_vi': 'Áp dụng cho đánh giá khả năng miễn nhiễm của thiết bị điện - điện tử đối với các xung điện áp/dòng điện quá áp đột ngột (xung sét lan truyền) do sét đánh hoặc đóng cắt lưới điện.',
        'loai_tru': 'Không áp dụng đối với thiết bị điện di động chỉ chạy bằng pin cự ly ngắn không kết nối trực tiếp lưới điện AC.',
        'yeu_cau': '• Dạng sóng xung sét tiêu chuẩn (1.2/50 μs đối với điện áp hở mạch và 8/20 μs đối với dòng điện ngắn mạch).\n• Cấp thử nghiệm điện áp xung (từ ±0.5 kV, ±1.0 kV, ±2.0 kV đến ±4.0 kV tùy vị trí cổng kết nối).\n• Số lần phóng xung thử nghiệm tối thiểu 5 xung cho mỗi cực tính.',
        'qcvn': 'QCVN 18:2022/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 9385:2012',
        'ten': 'Chống sét cho công trình xây dựng - Hướng dẫn thiết kế, kiểm tra và bảo trì hệ thống',
        'pham_vi': 'Áp dụng đối với việc thiết kế hệ thống bảo vệ chống sét đánh trực tiếp và chống sét lan truyền cho các công trình xây dựng dân dụng và công nghiệp.',
        'loai_tru': 'Không áp dụng cho việc chống sét đối với các hệ thống đường dây truyền tải điện lực cao áp ngoài trời.',
        'yeu_cau': '• Tính toán vùng bảo vệ của kim thu sét (phương pháp góc bảo vệ hoặc phương pháp quả cầu lăn).\n• Trị số điện trở nối đất của hệ thống chống sét đánh trực tiếp phải ≤ 10 Ω (trong điều kiện bình thường).\n• Quy trình kiểm tra bảo trì định kỳ hệ thống chống sét tối thiểu 1 năm/lần trước mùa mưa bão.',
        'qcvn': 'QCVN 04:2021/BCA, QCVN 06:2022/BXD',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7336:2003',
        'ten': 'Phòng cháy chữa cháy - Hệ thống sprinkler tự động - Yêu cầu thiết kế và lắp đặt',
        'pham_vi': 'Áp dụng đối với thiết kế và lắp đặt các hệ thống chữa cháy tự động bằng nước (hệ thống sprinkler) cho nhà và công trình xây dựng.',
        'loai_tru': 'Không áp dụng cho hệ thống chữa cháy bằng bọt hoặc hệ thống chữa cháy bằng khí.',
        'yeu_cau': '• Quy định cường độ phun nước chữa cháy tối thiểu theo mức độ nguy cơ cháy (thấp, trung bình, cao).\n• Khoảng cách giữa các đầu phun sprinkler không vượt quá 3 m đến 4 m.\n• Áp suất làm việc tối thiểu tại đầu phun bất lợi nhất ≥ 0.05 MPa; dung tích bể chứa nước dự phòng.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_13):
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
print(f"Successfully added Batch 13 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
