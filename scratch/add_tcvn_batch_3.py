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

tcvn_batch_3 = [
    {
        'tcvn': 'TCVN 7226:2003',
        'ten': 'Phương tiện giao thông đường bộ - Lốp hơi xe ô tô - Yêu cầu và phương pháp thử',
        'pham_vi': 'Áp dụng cho các loại lốp hơi mới thiết kế để lắp đặt trên các loại xe ô tô chở người, ô tô chở hàng và rơ moóc.',
        'loai_tru': 'Không áp dụng đối với các loại lốp đặc, lốp xe mô tô xe gắn máy, lốp xe đạp.',
        'yeu_cau': '• Kiểm tra sai lệch kích thước mặt ngoài lốp (đường kính ngoài, chiều rộng mặt lốp).\n• Thử nghiệm độ bền chịu tải và tốc độ trên tang trống thử nghiệm quay liên tục dưới tải trọng tương đương 80% đến 100% tải cực đại trong thời gian quy định.\n• Thử nghiệm đo chỉ số mài mòn cao su gai lốp.',
        'qcvn': 'QCVN 34:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7531:2005\n(UNECE R30)',
        'ten': 'Lốp hơi dùng cho ô tô con và rơ moóc của chúng - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng đối với các loại lốp hơi mới dùng cho ô tô chở người dưới 9 chỗ ngồi và rơ moóc kéo theo.',
        'loai_tru': 'Không áp dụng cho lốp xe tải hạng nặng, lốp dùng cho xe đua thể thao chuyên dụng.',
        'yeu_cau': '• Ký hiệu chỉ số chịu tải (Load Index), ký hiệu cấp tốc độ (từ Q, S, T, H, V, W đến Y tương ứng dải tốc độ 160–300 km/h).\n• Thử nghiệm độ bền chịu tải ở tốc độ cao trên thiết bị tang trống ở mức tốc độ tăng dần.\n• Đo áp suất bơm hơi định mức tối đa.',
        'qcvn': 'QCVN 34:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 11727:2016',
        'ten': 'Phương tiện giao thông cơ giới đường bộ - Vành xe ô tô - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng cho các loại vành xe (vành thép dập, vành hợp kim nhẹ đúc) dùng cho ô tô con, ô tô tải và xe chuyên dùng.',
        'loai_tru': 'Không áp dụng đối với vành xe mô tô, xe gắn máy hoặc bánh xe xích.',
        'yeu_cau': '• Thử nghiệm mỏi uốn xoay mô phỏng lực ly tâm khi vào cua trong 100.000 chu kỳ.\n• Thử nghiệm mỏi hướng tâm mô phỏng tải trọng đứng khi xe di chuyển trong 500.000 chu kỳ (không được nứt, gãy gá vành).\n• Thử nghiệm va đập ở góc 13 độ dưới quả nặng rơi tự do để kiểm tra độ bền chống nứt vỡ cơ học.',
        'qcvn': 'QCVN 78:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6909:2001\n(UNECE R113)',
        'ten': 'Phương tiện giao thông đường bộ - Đèn chiếu sáng phía trước của xe cơ giới và rơ moóc - Yêu cầu và phương pháp thử',
        'pham_vi': 'Áp dụng đối với đèn chiếu sáng phía trước (đèn pha) của các phương tiện giao thông cơ giới đường bộ và rơ moóc.',
        'loai_tru': 'Không áp dụng đối với đèn sương mù, đèn hậu, đèn xi nhan báo rẽ.',
        'yeu_cau': '• Đo cường độ sáng chùm sáng xa (pha) tại tiêu điểm trung tâm đạt tối thiểu 20.000 cd và tối đa 225.000 cd.\n• Cường độ sáng chùm sáng gần (code) tại các vùng và điểm kiểm tra quy định trên màn đo quang học để tránh gây lóa mắt.\n• Kiểm tra độ lệch chùm sáng theo phương ngang và phương thẳng đứng.',
        'qcvn': 'QCVN 125:2024/BGTVT, QCVN 59:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 2622:1995',
        'ten': 'Phòng cháy, chống cháy cho nhà và công trình - Yêu cầu thiết kế',
        'pham_vi': 'Áp dụng khi thiết kế mới hoặc cải tạo các loại nhà và công trình công nghiệp, dân dụng tại Việt Nam để đảm bảo an toàn PCCC.',
        'loai_tru': 'Không áp dụng cho các công trình sản xuất vật liệu nổ hoặc kho chứa vật liệu nổ lớn chuyên biệt.',
        'yeu_cau': '• Phân loại bậc chịu lửa của nhà (từ bậc I đến bậc V).\n• Yêu cầu giới hạn chịu lửa của các bộ phận kết cấu xây dựng (cột chịu lực, tường ngăn cháy từ 30 phút đến 150 phút).\n• Quy định lối thoát nạn và khoảng cách thoát nạn an toàn tối đa; lưu lượng nước chữa cháy ngoài nhà và trong nhà.',
        'qcvn': 'QCVN 04:2021/BCA',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_3):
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
print(f"Successfully added Batch 3 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
