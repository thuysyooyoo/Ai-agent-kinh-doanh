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

tcvn_batch_2 = [
    {
        'tcvn': 'TCVN 7305-2:2008\n(ISO 4427-2:2007)',
        'ten': 'Hệ thống đường ống bằng chất dẻo dùng cho hệ thống cấp nước và dùng cho thoát nước và nước thải có áp - Polyetylen (PE) - Phần 2: Ống',
        'pham_vi': 'Áp dụng cho các ống nhựa polyethylene (PE 80, PE 100) dùng để dẫn nước uống sinh hoạt dưới áp suất cao, hoặc thoát nước thải có áp lực đặt ngầm dưới đất hoặc đi nổi.',
        'loai_tru': 'Không áp dụng cho ống nhựa PE không chịu áp lực (ống thoát nước tự chảy thông thường) hoặc ống dùng dẫn khí đốt y tế.',
        'yeu_cau': '• Đo kích thước hình học (đường kính ngoài, chiều dày thành ống).\n• Thử áp suất thủy tĩnh trong 100 giờ ở 20 độ C (ứng suất vòng 12.4 MPa với PE 100) và 165 giờ ở 80 độ C không nứt vỡ.\n• Đo thời gian cảm ứng oxy hóa (OIT) đạt tối thiểu ≥ 20 phút ở 200 độ C.\n• Chỉ số chảy dòng (MFR) biến thiên không quá 20% so với hạt nhựa nguyên liệu.',
        'qcvn': 'QCVN 16:2023/BXD',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7909-3-2:2015\n(IEC 61000-3-2:2014)',
        'ten': 'Tương thích điện từ (EMC) - Phần 3-2: Giới hạn - Giới hạn phát xạ dòng điện hài (dòng điện vào thiết bị ≤ 16 A mỗi pha)',
        'pham_vi': 'Áp dụng cho các thiết bị điện - điện tử gia dụng (điều hòa, máy giặt, lò vi sóng, đèn LED, adapter nguồn) có dòng điện vào định mức ≤ 16 A mỗi pha nối vào lưới điện công cộng hạ áp.',
        'loai_tru': 'Không áp dụng cho các thiết bị công nghiệp có dòng điện định mức > 16 A hoặc thiết bị sử dụng nguồn điện một chiều DC thuần túy.',
        'yeu_cau': '• Quy định giới hạn dòng điện hài bậc cao (bậc lẻ từ 3 đến 39, bậc chẵn từ 2 đến 40) đối với 4 phân nhóm thiết bị (Nhóm A, B, C, D).\n• Đo lường dòng điện hài trong các điều kiện tải định mức tối đa hoạt động ổn định nhằm tránh méo dạng sóng điện áp của lưới điện.',
        'qcvn': 'QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7909-3-3:2015\n(IEC 61000-3-3:2013)',
        'ten': 'Tương thích điện từ (EMC) - Phần 3-3: Giới hạn - Giới hạn sự biến động điện áp, sự dao động điện áp và nhấp nháy trong các hệ thống cấp điện hạ áp công cộng, đối với thiết bị có dòng điện định mức ≤ 16 A mỗi pha',
        'pham_vi': 'Áp dụng đối với thiết bị điện - điện tử gia dụng kết nối vào lưới điện hạ áp công cộng 220V/380V tần số 50Hz có dòng điện vào định mức ≤ 16 A.',
        'loai_tru': 'Không áp dụng đối với thiết bị điện nối có điều kiện đặc biệt vào nguồn điện có trở kháng rất thấp.',
        'yeu_cau': '• Giới hạn độ nhấp nháy điện áp ngắn hạn (Pst ≤ 1.0) và giới hạn nhấp nháy điện áp dài hạn (Plt ≤ 0.65) sinh ra do quá trình đóng cắt tải liên tục.\n• Giới hạn độ sụt giảm điện áp tương đối trong quá trình chuyển mạch đột ngột của thiết bị.',
        'qcvn': 'QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5756:2017',
        'ten': 'Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng cho các loại mũ bảo hiểm dùng cho người đi xe mô tô, xe gắn máy, xe máy điện khi tham gia giao thông đường bộ.',
        'loai_tru': 'Không áp dụng cho mũ bảo hiểm chuyên dùng đua xe thể thao địa hình chuyên nghiệp, mũ bảo hộ lao động, mũ cho người đi xe đạp.',
        'yeu_cau': '• Thử nghiệm hấp thụ xung động (gia tốc dội lại cực đại truyền lên mô hình đầu ≤ 150g khi rơi từ độ cao quy định).\n• Thử độ bền đâm xuyên của vỏ mũ (mũi đâm thép 3 kg rơi từ 1.0 m không chạm vào mô hình đầu).\n• Độ bền quai đeo dưới lực thử tải tĩnh và động (quai không đứt, khóa không tuột); góc nhìn hai bên ≥ 105 độ.',
        'qcvn': 'QCVN 2:2021/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6886:2001',
        'ten': 'Phương tiện giao thông đường bộ - Gương chiếu hậu của xe ô tô - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng đối với các gương chiếu hậu trong khoang lái và ngoài cabin lắp đặt trên xe ô tô cơ giới chở người, xe ô tô chở hàng.',
        'loai_tru': 'Không áp dụng đối với gương chiếu hậu dùng cho xe mô tô 2 bánh, xe gắn máy (áp dụng TCVN 6770:2001).',
        'yeu_cau': '• Bán kính cong (r) bề mặt phản xạ (gương cầu lồi chính r ≥ 1200 mm, gương cầu lồi nhỏ quan sát điểm mù r ≥ 300 mm).\n• Thử nghiệm va đập con lắc với năng lượng va đập tĩnh 25 Joule tác động lên mặt trước và sau gương (vỏ gương không vỡ vụn sắc nhọn).\n• Thử nghiệm uốn cong uốn gập gá đỡ gương.',
        'qcvn': 'QCVN 33:2024/BGTVT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_2):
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
print(f"Successfully added Batch 2 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
