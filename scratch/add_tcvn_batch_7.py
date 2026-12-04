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

tcvn_batch_7 = [
    {
        'tcvn': 'TCVN 6154:1996',
        'ten': 'Bình chịu áp lực - Quy chuẩn kỹ thuật về an toàn - Quy tắc kiểm tra',
        'pham_vi': 'Áp dụng cho các hoạt động nghiệm thu, kiểm tra định kỳ, kiểm tra sau cải tạo đối với các bình chứa chịu áp lực lắp đặt trên phương tiện thủy nội địa.',
        'loai_tru': 'Không áp dụng cho các nồi hơi ống lò hoặc thiết bị gia nhiệt sử dụng khí nóng của động cơ chính.',
        'yeu_cau': '• Tần suất kiểm định kỹ thuật an toàn (thử nghiệm bên trong và bên ngoài 2 năm/lần; thử áp lực thủy lực 6 năm/lần).\n• Quy trình chuẩn bị bình trước kiểm tra (xả sạch chất chứa, làm mát, làm sạch bề mặt).\n• Phương pháp siêu âm mối hàn kiểm tra khuyết tật.',
        'qcvn': 'QCVN 67:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6155:1996',
        'ten': 'Bình chịu áp lực - Yêu cầu an toàn về lắp đặt, sử dụng, sửa chữa',
        'pham_vi': 'Áp dụng đối với các hoạt động vận hành, lắp đặt và sửa chữa bình chịu áp lực trong quá trình khai thác phương tiện thủy nội địa.',
        'loai_tru': 'Không áp dụng đối với bình chịu áp lực phục vụ cứu sinh khẩn cấp (như bình khí nén của bè tự thổi).',
        'yeu_cau': '• Vị trí lắp đặt bình thông thoáng, chống va đập, tránh nguồn nhiệt trực tiếp lớn.\n• Yêu cầu đào tạo huấn luyện vận hành an toàn cho người sử dụng.\n• Cấm tuyệt đối sửa chữa hàn vá thân bình khi bình đang chịu áp lực.\n• Lập hồ sơ kỹ thuật theo dõi sửa chữa và nhật ký vận hành.',
        'qcvn': 'QCVN 67:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6211:2003\n(ISO 3833:1977)',
        'ten': 'Phương tiện giao thông đường bộ - Kiểu - Thuật ngữ và định nghĩa',
        'pham_vi': 'Áp dụng để định nghĩa, phân loại thống nhất các loại phương tiện giao thông đường bộ cơ giới (ô tô con, ô tô khách, xe tải, xe máy chuyên dùng, rơ moóc, xe mô tô, xe gắn máy).',
        'loai_tru': 'Không áp dụng cho các phương tiện giao thông đường sắt, đường thủy nội địa hoặc tàu bay.',
        'yeu_cau': '• Phân loại kiểu xe cơ giới để làm cơ sở áp dụng các quy chuẩn kỹ thuật tương ứng.\n• Định nghĩa chi tiết xe ô tô chở người (M1, M2, M3), xe chở hàng (N1, N2, N3), xe mô tô 2 bánh (L3) và xe gắn máy 2 bánh (L1) dung tích xi lanh ≤ 50 cm3.',
        'qcvn': 'QCVN 09:2024/BGTVT, QCVN 14:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6305-1:2007\n(ISO 6182-1:2004)',
        'ten': 'Phòng cháy chữa cháy - Hệ thống sprinkler tự động - Phần 1: Yêu cầu và phương pháp thử đối với sprinkler',
        'pham_vi': 'Áp dụng cho các đầu phun nước sprinkler tự động của hệ thống chữa cháy công trình dân dụng, thương mại và công nghiệp.',
        'loai_tru': 'Không áp dụng cho các đầu phun sương áp lực cao (water mist) hoặc đầu phun bọt foam đặc chủng.',
        'yeu_cau': '• Đầu phun chịu được thử nghiệm độ bền áp suất thủy lực 3.0 MPa trong 1 phút không rò rỉ.\n• Nhiệt độ kích hoạt định mức của cơ cấu nhạy cảm nhiệt (bình thủy tinh/hợp kim dễ nóng chảy) có sai lệch ≤ ±3.5%.\n• Thử nghiệm sự phân bố lưu lượng nước phun và độ bền chịu va đập cơ học.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6438:2018',
        'ten': 'Phương tiện giao thông đường bộ - Giới hạn lớn nhất cho phép của khí thải',
        'pham_vi': 'Áp dụng đối với các loại xe ô tô, xe máy chuyên dùng, xe mô tô, xe gắn máy lắp động cơ đốt trong khi đăng kiểm kỹ thuật an toàn hoặc lưu thông.',
        'loai_tru': 'Không áp dụng cho phương tiện sử dụng động cơ điện hoàn toàn hoặc động cơ chạy bằng năng lượng hydro.',
        'yeu_cau': '• Giới hạn nồng độ khí độc hại CO (% thể tích) và HC (ppm) trong khí thải động cơ xăng ở chế độ không tải (CO tối đa từ 2.0% đến 4.5%, HC tối đa từ 600 ppm đến 1200 ppm tùy năm sản xuất).\n• Giới hạn độ khói lớn nhất cho phép đối với động cơ diesel (độ khói HSU tối đa từ 50% đến 72% ở chế độ gia tốc tự do).',
        'qcvn': 'QCVN 09:2024/BGTVT, QCVN 14:2024/BGTVT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_7):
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
print(f"Successfully added Batch 7 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
