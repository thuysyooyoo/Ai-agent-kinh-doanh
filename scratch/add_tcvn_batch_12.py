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

tcvn_batch_12 = [
    {
        'tcvn': 'TCVN 6758:2015',
        'ten': 'Phương tiện giao thông đường bộ - Kính an toàn - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng cho các loại kính chắn gió dán nhiều lớp và kính tôi nhiệt lắp ráp trên xe ô tô và rơ moóc.',
        'loai_tru': 'Không áp dụng đối với kính dùng cho tàu hỏa, tàu thủy hoặc các công trình xây dựng.',
        'yeu_cau': '• Thử nghiệm va đập đầu mô hình rơi tự do để kiểm tra độ bền uốn.\n• Thử nghiệm va đập quả cầu thép 226g rơi từ độ cao quy định.\n• Độ truyền sáng của kính chắn gió ≥ 70%.\n• Thử độ bền chịu nhiệt ở 100 độ C trong 2 giờ.',
        'qcvn': 'QCVN 32:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6770:2001',
        'ten': 'Phương tiện giao thông đường bộ - Gương chiếu hậu của xe mô tô và xe gắn máy - Yêu cầu và phương pháp thử',
        'pham_vi': 'Áp dụng đối với các gương chiếu hậu lắp đặt trên xe mô tô 2 bánh, xe mô tô 3 bánh và xe gắn máy.',
        'loai_tru': 'Gương chiếu hậu lắp đặt trên ô tô (áp dụng TCVN 6886:2001).',
        'yeu_cau': '• Bán kính cong (r) bề mặt phản xạ gương lồi phải đạt từ 1000 mm đến 1500 mm.\n• Kích thước bề mặt phản xạ hữu ích tối thiểu.\n• Thử nghiệm va đập con lắc với tải trọng cơ học thiết kế.',
        'qcvn': 'QCVN 33:2024/BGTVT, QCVN 14:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6824:2001',
        'ten': 'Cần trục - Móc cẩu - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng cho các loại móc cẩu chế tạo bằng phương pháp rèn hoặc dập nóng dùng trong cơ cấu nâng hạ của cần trục, cổng trục.',
        'loai_tru': 'Không áp dụng cho móc cẩu đúc từ gang thông thường hoặc móc cẩu xích cầm tay nhỏ dưới 0.5 tấn.',
        'yeu_cau': '• Kiểm tra khuyết tật bề mặt bằng phương pháp bột từ (MT) hoặc thẩm thấu chất lỏng (PT).\n• Thử nghiệm kéo quá tải ở mức 1.5 đến 2.0 lần tải trọng làm việc định mức mà không được biến dạng dư.\n• Yêu cầu bắt buộc lắp đặt chốt khóa an toàn miệng móc cẩu.',
        'qcvn': 'QCVN 22:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6989-1-2:2008\n(CISPR 16-1-2:2006)',
        'ten': 'Quy định kỹ thuật đối với thiết bị đo và phương pháp đo nhiễu và miễn nhiễm vô tuyến - Phần 1-2: Thiết bị đo nhiễu và miễn nhiễm vô tuyến - Thiết bị phụ trợ - Nhiễu dẫn',
        'pham_vi': 'Áp dụng cho các thiết bị phụ trợ đo nhiễu dẫn như mạng nguồn giả (AMN/LISN), đầu dò điện áp, đầu dò dòng điện trong dải 9 kHz đến 30 MHz.',
        'loai_tru': 'Không áp dụng cho các dây dẫn điện nối nguồn thông thường.',
        'yeu_cau': '• Trở kháng danh định của mạng nguồn giả LISN (50 Ω / 50 μH).\n• Kiểm tra hệ số suy hao ghép nối.\n• Yêu cầu về cách điện và suy hao truyền dẫn của cáp đồng trục kết nối thiết bị đo.',
        'qcvn': 'QCVN 72:2013/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7161-1:2022\n(ISO 14520-1:2015)',
        'ten': 'Hệ thống chữa cháy bằng khí - Tính chất vật lý và thiết kế hệ thống - Phần 1: Yêu cầu chung',
        'pham_vi': 'Áp dụng đối với thiết kế, lắp đặt, thử nghiệm và bảo dưỡng các hệ thống chữa cháy bằng khí sạch (như Nitơ, IG-55, FM200, Novec 1230).',
        'loai_tru': 'Không áp dụng cho hệ thống chữa cháy bằng khí CO2 (áp dụng TCVN 6101:1996).',
        'yeu_cau': '• Nồng độ thiết kế dập cháy tối thiểu cho từng loại khí và từng loại đám cháy.\n• Áp suất nạp bình chứa khí ở 20 độ C.\n• Thời gian phun khí hiệu quả để dập tắt đám cháy (≤ 10 giây đối với khí hóa lỏng và ≤ 60 giây đối với khí nén).\n• Thử độ kín phòng chữa cháy.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7326-1:2003\n(IEC 60950-1:2001)',
        'ten': 'Thiết bị công nghệ thông tin - An toàn - Phần 1: Yêu cầu chung',
        'pham_vi': 'Áp dụng cho thiết bị văn phòng chạy bằng điện lưới hoặc pin, bao gồm thiết bị truyền dữ liệu, máy tính, modem, router có điện áp định mức ≤ 600V.',
        'loai_tru': 'Không áp dụng cho thiết bị CNTT lắp đặt ngoài trời chịu thời tiết khắc nghiệt không có vỏ bảo vệ phụ trợ.',
        'yeu_cau': '• Khoảng cách rò và khe hở không khí trong mạch điện.\n• Bảo vệ chống điện giật; độ bền cơ học vỏ máy (thử va đập cơ học quả cầu thép rơi tự do).\n• Độ bền cách điện chịu áp 1500V AC; dòng rò chạm vỏ ≤ 3.5 mA đối với thiết bị cố định.',
        'qcvn': 'QCVN 132:2022/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7336:2021',
        'ten': 'Phòng cháy chữa cháy - Hệ thống sprinkler tự động - Yêu cầu thiết kế và lắp đặt',
        'pham_vi': 'Áp dụng đối với thiết kế và lắp đặt các hệ thống chữa cháy tự động bằng nước (hệ thống sprinkler) cho nhà và công trình xây dựng.',
        'loai_tru': 'Không áp dụng cho hệ thống chữa cháy bằng bọt hoặc hệ thống chữa cháy bằng khí.',
        'yeu_cau': '• Cường độ phun nước chữa cháy tối thiểu (từ 0.08 l/s.m2 đến 0.30 l/s.m2 tùy thuộc mức độ nguy hiểm cháy của công trình).\n• Diện tích bảo vệ tối đa của một đầu phun sprinkler (từ 9 m2 đến 12 m2).\n• Áp suất làm việc tối thiểu tại đầu phun bất lợi nhất ≥ 0.05 MPa; dung tích bể nước dự phòng.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7882:2008',
        'ten': 'Máy làm đất - Xe lu rung - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng cho các loại xe lu rung tự hành bánh thép dùng lu lèn đất, đá, bê tông nhựa trong xây dựng đường bộ.',
        'loai_tru': 'Không áp dụng cho xe lu tĩnh chân cừu nhỏ dắt tay.',
        'yeu_cau': '• Lực kích thích rung động cơ học cực đại (kN); tần số rung định mức (Hz); biên độ rung định nghĩa.\n• Hiệu quả phanh chính dừng lu trên dốc.\n• Giới hạn độ phát thải tiếng ồn tại cabin lái và xung quanh.',
        'qcvn': 'QCVN 13:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7909-1-1:2018\n(IEC 61000-1-1)',
        'ten': 'Tương thích điện từ (EMC) - Phần 1-1: Khái quát - Ứng dụng và giải thích các thuật ngữ và định nghĩa cơ bản',
        'pham_vi': 'Thiết lập cơ sở thuật ngữ kỹ thuật thống nhất về tương thích điện từ, phát xạ nhiễu, miễn nhiễm điện từ để áp dụng cho thiết bị điện - điện tử.',
        'loai_tru': 'Không áp dụng cho các phép đo lường vật lý phi điện từ.',
        'yeu_cau': '• Định nghĩa chi tiết các khái niệm: phát xạ bức xạ, phát xạ dẫn, độ chống chịu điện từ (miễn nhiễm), nhiễu điện từ trường.\n• Quy định tiêu chí đánh giá khả năng tương thích của thiết bị với môi trường điện từ xung quanh.',
        'qcvn': 'QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7909-4-2:2015\n(IEC 61000-4-2:2008)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-2: Phương pháp đo và thử nghiệm - Thử nghiệm miễn nhiễm đối với hiện tượng phóng điện tĩnh điện (ESD)',
        'pham_vi': 'Áp dụng kiểm tra tính kháng phóng tĩnh điện của thiết bị điện gia dụng kết nối lưới điện hạ áp.',
        'loai_tru': 'Thiết bị không sử dụng điện hoặc các linh kiện thụ động không nhạy cảm với ESD.',
        'yeu_cau': '• Thử nghiệm ESD đồng nhất với TCVN 8241-4-2.\n• Quy định sơ đồ bố trí thử nghiệm trên bàn gỗ cách điện có tấm mặt đất tham chiếu.\n• Số lần phóng điện tối thiểu 10 lần tiếp xúc và 10 lần không khí tại các điểm nhạy cảm.',
        'qcvn': 'QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_12):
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
print(f"Successfully added Batch 12 (10 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
