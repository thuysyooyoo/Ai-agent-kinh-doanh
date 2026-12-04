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

tcvn_batch_11 = [
    {
        'tcvn': 'TCVN 7535-1:2010\n(ISO 14184-1:1998)',
        'ten': 'Vật liệu dệt - Xác định formaldehyt - Phần 1: Formaldehyt tự do và thủy phân (phương pháp chiết nước)',
        'pham_vi': 'Áp dụng cho sợi, vải và các sản phẩm dệt may khác để xác định lượng formaldehyt tự do và formaldehyt được sinh ra bằng cách thủy phân từng phần bằng phương pháp chiết nước.',
        'loai_tru': 'Không áp dụng cho các sản phẩm dệt may có tráng phủ lớp nhựa polyme dày hoặc vật liệu không dệt chuyên dụng trong xây dựng.',
        'yeu_cau': '• Chiết nước ở 40 độ C trong 60 phút.\n• Xác định hàm lượng bằng quang phổ hấp thụ.\n• Dải giới hạn phát hiện dưới 20 mg/kg.\n• Giới hạn tối đa cho phép từ ≤ 30 mg/kg (sản phẩm trẻ em) đến ≤ 300 mg/kg (sản phẩm không tiếp xúc trực tiếp da).',
        'qcvn': 'QCVN 01:2017/BCT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 11529:2016\n(ISO 24362-1:2014)',
        'ten': 'Vật liệu dệt - Phương pháp xác định một số amin thơm chuyển hóa từ thuốc nhuộm azo - Phần 1: Phát hiện việc sử dụng một số thuốc nhuộm azo có thể tiếp cận được bằng cách chiết sợi',
        'pham_vi': 'Áp dụng đối với các sợi dệt nhuộm màu từ bông, len, tơ tằm, sợi nhân tạo để phát hiện sự có mặt của các amin thơm độc hại chuyển hóa từ thuốc nhuộm azo.',
        'loai_tru': 'Không áp dụng đối với các sản phẩm dệt không có màu nhuộm (sợi tự nhiên mộc).',
        'yeu_cau': '• Chiết mẫu dệt bằng dung dịch đệm; phân hủy thuốc nhuộm azo bằng natri đithionit để giải phóng amin thơm.\n• Nhận dạng và định lượng amin bằng sắc ký khí khối phổ (GC-MS).\n• Giới hạn tối đa cho phép của mỗi amin thơm độc hại ≤ 30 mg/kg.',
        'qcvn': 'QCVN 01:2017/BCT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7189:2009\n(CISPR 22:2006)',
        'ten': 'Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến - Giới hạn và phương pháp đo',
        'pham_vi': 'Áp dụng cho các thiết bị công nghệ thông tin (máy tính, thiết bị ngoại vi, thiết bị truyền số liệu) có điện áp định mức không quá 600V.',
        'loai_tru': 'Không áp dụng cho các thiết bị điện gia dụng thông thường không có bộ vi xử lý hoặc mạch kỹ thuật số tần số cao.',
        'yeu_cau': '• Giới hạn phát xạ nhiễu dẫn tại cổng nguồn xoay chiều AC (dải 0.15 MHz đến 30 MHz) đối với thiết bị Nhóm A và Nhóm B.\n• Giới hạn phát xạ nhiễu bức xạ trường điện từ (dải 30 MHz đến 1000 MHz) đo tại khoảng cách 10 m hoặc 3 m trong buồng thử nghiệm tiêu chuẩn.',
        'qcvn': 'QCVN 118:2018/BTTTT, QCVN 9:2012/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 13079:2020\n(CISPR 32:2015)',
        'ten': 'Tương thích điện từ đối với thiết bị đa phương tiện - Yêu cầu phát xạ',
        'pham_vi': 'Áp dụng cho các thiết bị đa phương tiện (thiết bị nghe nhìn, thiết bị công nghệ thông tin, thiết bị thu phát thanh truyền hình, thiết bị điều khiển ánh sáng giải trí) có điện áp xoay chiều hiệu dụng hoặc một chiều định mức không quá 600 V.',
        'loai_tru': 'Không áp dụng cho các hệ thống truyền dẫn vô tuyến vi ba ngoài trời thuộc trạm phát sóng lớn.',
        'yeu_cau': '• Giới hạn phát xạ điện từ dẫn tại cổng mạng, cổng viễn thông, cổng anten và cổng nguồn AC.\n• Giới hạn bức xạ điện từ trường trong buồng không phản xạ hoàn toàn hoặc nửa phản xạ ở dải tần số lên đến 6 GHz.\n• Bố trí mẫu đo thử nghiệm chuẩn.',
        'qcvn': 'QCVN 118:2018/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 13080:2020\n(CISPR 35:2016)',
        'ten': 'Tương thích điện từ đối với thiết bị đa phương tiện - Yêu cầu miễn nhiễm',
        'pham_vi': 'Áp dụng cho các thiết bị đa phương tiện có điện áp định mức ≤ 600V nhằm đánh giá khả năng hoạt động ổn định chống lại các hiện tượng nhiễu điện từ.',
        'loai_tru': 'Không áp dụng đối với thiết bị y tế hoặc thiết bị hàng không.',
        'yeu_cau': '• Thử nghiệm miễn nhiễm phóng tĩnh điện ESD, miễn nhiễm bức xạ trường vô tuyến điện, miễn nhiễm đột biến điện xung nhanh EFT/B.\n• Thử miễn nhiễm xung sét, miễn nhiễm nhiễu dẫn tần số vô tuyến.\n• Tiêu chí đánh giá hiệu năng thiết bị sau thử nghiệm (Tiêu chí A, B, C).',
        'qcvn': 'QCVN 118:2018/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7571-15:2006',
        'ten': 'Thép hình cán nóng - Phần 15: Thép chữ I',
        'pham_vi': 'Áp dụng đối với các sản phẩm thép hình chữ I cán nóng bằng thép cacbon hoặc thép hợp kim thấp dùng cho kết cấu xây dựng và chế tạo cơ khí.',
        'loai_tru': 'Không áp dụng cho thép hình cán nguội hoặc thép hình chữ I ghép hàn từ thép tấm phẳng.',
        'yeu_cau': '• Sai lệch kích thước hình học cho phép (chiều cao h, chiều rộng cánh b, chiều dày bụng t).\n• Khối lượng định mức trên một mét dài thiết kế.\n• Giới hạn bền kéo đứt, giới hạn chảy và độ giãn dài tương đối của mác thép chế tạo.',
        'qcvn': 'QCVN 16:2023/BXD',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 7571-16:2017',
        'ten': 'Thép hình cán nóng - Phần 16: Thép chữ H',
        'pham_vi': 'Áp dụng cho các loại thép hình chữ H cán nóng dùng trong kết cấu công trình xây dựng (nhà xưởng, cầu thép, giàn khoan).',
        'loai_tru': 'Không áp dụng cho thép chữ H tổ hợp hàn từ các bản thép phẳng.',
        'yeu_cau': '• Ký hiệu kích thước H x B x t1 x t2; sai lệch chiều cao và chiều rộng mặt cắt.\n• Độ bền cơ học thử nghiệm kéo đứt.\n• Thành phần hóa học tối đa của cacbon, silic, mangan, photpho, lưu huỳnh để đảm bảo tính hàn tốt.',
        'qcvn': 'QCVN 16:2023/BXD',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8826:2011',
        'ten': 'Phụ gia hóa học cho bê tông',
        'pham_vi': 'Áp dụng cho các loại phụ gia hóa học (phụ gia hóa dẻo, phụ gia giảm nước, phụ gia cuốn khí, phụ gia chậm đông kết) dùng để chế tạo bê tông thương phẩm.',
        'loai_tru': 'Không áp dụng cho phụ gia khoáng hoạt tính (như tro bay, silica fume).',
        'yeu_cau': '• Độ giảm nước tối thiểu của phụ gia hóa dẻo (từ 5% đến 12% so với bê tông đối chứng).\n• Đông kết của bê tông (sai lệch cho phép).\n• Cường độ chịu nén của bê tông ở 3 ngày, 7 ngày và 28 ngày đạt tối thiểu 110% mẫu đối chứng; hàm lượng ion clorua Cl- trong phụ gia.',
        'qcvn': 'QCVN 16:2023/BXD',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8241-4-2:2009\n(IEC 61000-4-2:2008)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-2: Phương pháp đo và thử nghiệm - Thử nghiệm miễn nhiễm đối với hiện tượng phóng điện tĩnh điện (ESD)',
        'pham_vi': 'Áp dụng cho việc đánh giá khả năng miễn nhiễm đối với phóng điện tĩnh điện từ người vận hành hoặc giữa các vật thể của thiết bị điện - điện tử.',
        'loai_tru': 'Không áp dụng cho các thiết bị điện không tiếp xúc với con người hoặc vật dẫn điện.',
        'yeu_cau': '• Cấp thử nghiệm điện áp phóng điện (phóng điện tiếp xúc ±2/4/6/8 kV; phóng điện trong không khí ±2/4/8/15 kV).\n• Súng phóng tĩnh điện với tụ điện 150 pF và điện trở 330 Ω.\n• Vị trí và tần suất phóng thử nghiệm (tối thiểu 10 lần phóng cho mỗi cực tính).',
        'qcvn': 'QCVN 18:2022/BTTTT, QCVN 130:2022/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8241-4-3:2009\n(IEC 61000-4-3:2006)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-3: Phương pháp đo và thử nghiệm - Thử nghiệm miễn nhiễm đối với trường điện từ bức xạ tần số vô tuyến',
        'pham_vi': 'Áp dụng để thử nghiệm khả năng chống nhiễu bức xạ điện từ trường của thiết bị điện - điện tử trong dải tần số 80 MHz đến 6 GHz.',
        'loai_tru': 'Không áp dụng đối với thiết bị được bảo vệ hoàn toàn trong buồng Faraday kín không có kết nối dây tín hiệu.',
        'yeu_cau': '• Cấp thử nghiệm cường độ trường điện (Mức 1: 1 V/m, Mức 2: 3 V/m, Mức 3: 10 V/m).\n• Phương pháp điều chế sóng mang (điều chế biên độ AM 80% với sóng sin 1 kHz).\n• Thử nghiệm trong buồng không phản xạ (FAC) để tạo trường điện từ đồng đều.',
        'qcvn': 'QCVN 18:2022/BTTTT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_11):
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
print(f"Successfully added Batch 11 (10 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
