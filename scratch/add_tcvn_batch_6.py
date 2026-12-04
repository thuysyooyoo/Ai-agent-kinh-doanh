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

tcvn_batch_6 = [
    {
        'tcvn': 'TCVN 11850:2020',
        'ten': 'Thiết bị camera giám sát sử dụng giao thức Internet (Camera IP) - Yêu cầu kỹ thuật về an ninh mạng',
        'pham_vi': 'Áp dụng đối với các thiết bị camera giám sát IP và thiết bị phụ trợ (như đầu ghi hình NVR) có kết nối mạng Internet.',
        'loai_tru': 'Không áp dụng đối với camera analog CCTV truyền tín hiệu bằng cáp đồng trục truyền thống, không kết nối trực tiếp Internet.',
        'yeu_cau': '• Yêu cầu bắt buộc thay đổi mật khẩu mặc định ngay lần đăng nhập đầu tiên.\n• Cơ chế khóa tài khoản tạm thời sau 5 lần nhập sai liên tiếp.\n• Mã hóa dữ liệu truyền tải hình ảnh bằng giao thức HTTPS/TLS.\n• Không lưu mật khẩu ở dạng rõ (clear text).',
        'qcvn': 'QCVN 11:2026/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5739:2023',
        'ten': 'Thiết bị chữa cháy - Đầu nối vòi chữa cháy - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng đối với các loại đầu nối kiểu ren, đầu nối kiểu ngàm nhanh dùng để nối vòi chữa cháy với lăng phun hoặc thiết bị chữa cháy khác.',
        'loai_tru': 'Không áp dụng cho các đầu nối dùng trong công nghiệp hóa chất hoặc ống dẫn khí gas.',
        'yeu_cau': '• Sai lệch kích thước hình học bước ren hoặc ngàm nối.\n• Đầu nối phải chịu được áp suất thử nghiệm thủy tĩnh tối thiểu là 2.0 MPa trong thời gian 2 phút không rò rỉ.\n• Lực liên kết cơ học ngàm nối bằng tay.\n• Độ bền chống ăn mòn phun sương muối.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5740:2023',
        'ten': 'Thiết bị chữa cháy - Lăng phun nước chữa cháy cầm tay - Yêu cầu kỹ thuật và phương pháp thử',
        'pham_vi': 'Áp dụng cho các lăng phun nước chữa cháy cầm tay (lăng phun thẳng, lăng phun đa năng phun sương và phun thẳng).',
        'loai_tru': 'Không áp dụng đối với lăng phun bọt chuyên dụng công suất lớn hoặc lăng phun cố định gắn trên xe chữa cháy.',
        'yeu_cau': '• Lăng phun chịu áp lực thử nghiệm thủy lực tối thiểu 2.0 MPa không bị rò rỉ nước qua thân.\n• Lưu lượng phun định mức; tầm phun xa hiệu quả (tầm xa chùm tia nước thẳng đạt ≥ 15m ở áp suất 0.6 MPa).\n• Khả năng điều chỉnh kiểu phun (thẳng sang phun sương mù góc ≥ 120 độ).',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6102:2020\n(ISO 7202:2018)',
        'ten': 'Phòng cháy chữa cháy - Chất chữa cháy - Bột',
        'pham_vi': 'Áp dụng đối với các chất chữa cháy dạng bột khô (bột BC, bột ABC) dùng để dập tắt các đám cháy chất rắn, chất lỏng và chất khí.',
        'loai_tru': 'Không áp dụng đối với các chất chữa cháy dạng khí hóa lỏng hoặc bọt chữa cháy.',
        'yeu_cau': '• Hàm lượng chất hoạt tính dập cháy tối thiểu (monoamoni photphat MAP ≥ 40% đối với bột ABC).\n• Cỡ hạt bột (tỷ lệ hạt đi qua sàng 40 μm).\n• Độ bền chống vón cục và hút ẩm (độ tăng khối lượng khi hút ẩm ≤ 3%).\n• Độ cách điện của bột khi phun.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6153:1996',
        'ten': 'Bình chịu áp lực - Yêu cầu an toàn về thiết kế, chế tạo',
        'pham_vi': 'Áp dụng cho thiết kế, chế tạo các bình chịu áp lực làm việc ở áp suất p > 0.7 bar lắp đặt trên các phương tiện thủy nội địa.',
        'loai_tru': 'Không áp dụng cho các bình chứa chịu áp lực dung tích nhỏ hoặc bình lắp đặt trên tàu biển quốc tế.',
        'yeu_cau': '• Tính toán độ bền thành thiết bị chịu lực.\n• Thử nghiệm áp suất thủy tĩnh bằng 1.5 lần áp suất thiết kế.\n• Yêu cầu lắp đặt thiết bị đo áp suất (áp kế), thiết bị chỉ mức nước trực quan, van xả áp an toàn tự động.',
        'qcvn': 'QCVN 67:2018/BGTVT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_6):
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
print(f"Successfully added Batch 6 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
