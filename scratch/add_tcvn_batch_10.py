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

tcvn_batch_10 = [
    {
        'tcvn': 'TCVN 7716:2011',
        'ten': 'Nhiên liệu sinh học - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng cho các loại nhiên liệu sinh học như xăng sinh học E5, E10 (xăng không chì pha ethanol sinh học biến tính) và điêzen sinh học B5, B10 lưu hành tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với cồn công nghiệp chưa biến tính hoặc dầu thực vật thô chưa qua chế biến este hóa.',
        'yeu_cau': '• Hàm lượng ethanol sinh học trong xăng E5 từ 4% đến 5% thể tích.\n• Hàm lượng este metyl axit béo (FAME) trong điêzen sinh học B5 từ 4% đến 5% thể tích.\n• Hàm lượng nước tối đa ≤ 0.1% thể tích; giới hạn tạp chất nhựa và trị số axit cho phép.',
        'qcvn': 'QCVN 1:2022/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6705:2018',
        'ten': 'Xăng không chì - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng đối với xăng không chì dùng cho động cơ đốt trong kỳ nạp xăng của phương tiện giao thông đường bộ (RON 92, RON 95).',
        'loai_tru': 'Không áp dụng cho nhiên liệu hàng không, khí dầu mỏ hóa lỏng (LPG) hoặc xăng chuyên dùng cho động cơ xe đua tính năng đặc biệt.',
        'yeu_cau': '• Chỉ số octan nghiên cứu (RON) tối thiểu đạt 92 hoặc 95.\n• Hàm lượng chì tối đa cho phép ≤ 0.013 g/l.\n• Hàm lượng benzen tối đa ≤ 1.0% thể tích.\n• Hàm lượng lưu huỳnh tối đa ≤ 10 mg/kg (mức 5 - Euro 5) và ≤ 50 mg/kg (mức 4).',
        'qcvn': 'QCVN 1:2022/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6989-1-1:2008\n(CISPR 16-1-1:2006)',
        'ten': 'Quy định kỹ thuật đối với thiết bị đo và phương pháp đo nhiễu và miễn nhiễm vô tuyến - Phần 1-1: Thiết bị đo nhiễu và miễn nhiễm vô tuyến - Thiết bị đo',
        'pham_vi': 'Áp dụng cho đặc tính kỹ thuật của máy đo nhiễu (máy thu đo), các đầu dò và thiết bị đo miễn nhiễm trong dải tần số từ 9 kHz đến 18 GHz.',
        'loai_tru': 'Không áp dụng cho các thiết bị đo dòng điện lưới công nghiệp thông thường không dùng tần số vô tuyến.',
        'yeu_cau': '• Quy định đặc tính bộ phát hiện của máy thu đo (quá đỉnh, trung bình, hiệu dụng rms).\n• Băng thông của máy thu đo tại các dải tần số khác nhau (băng thông 9 kHz ở dải 0.15–30 MHz).\n• Độ chính xác đo lường điện áp nhiễu.',
        'qcvn': 'QCVN 72:2013/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8241-4-6:2009\n(IEC 61000-4-6:2008)',
        'ten': 'Tương thích điện từ (EMC) - Phần 4-6: Phương pháp đo và thử nghiệm - Miễn nhiễm đối với nhiễu dẫn do các trường tần số vô tuyến cảm ứng',
        'pham_vi': 'Áp dụng cho kiểm tra tính kháng nhiễu dẫn của các thiết bị điện - điện tử đối với các trường điện từ phát ra từ máy phát RF trong dải tần số 150 kHz đến 80 MHz qua đường cáp nguồn, cáp tín hiệu.',
        'loai_tru': 'Không áp dụng cho thiết bị điện không có kết nối cáp bên ngoài nào.',
        'yeu_cau': '• Mức thử nghiệm điện áp nhiễu dẫn (Mức 1: 1V, Mức 2: 3V, Mức 3: 10V hiệu dụng).\n• Quy định sử dụng mạng ghép/tách (CDN) tiêu chuẩn.\n• Phương pháp hiệu chuẩn hệ thống đo trước khi thử nghiệm.',
        'qcvn': 'QCVN 72:2013/BTTTT, QCVN 112:2017/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6156:1996',
        'ten': 'Bình chịu áp lực - Quy chuẩn kỹ thuật về an toàn - Quy trình thử siêu âm mối hàn',
        'pham_vi': 'Áp dụng đối với phương pháp kiểm tra không phá hủy bằng siêu âm các mối hàn nóng chảy của các bình chịu áp lực lắp đặt trên phương tiện thủy nội địa.',
        'loai_tru': 'Không áp dụng đối với kiểm tra mối hàn đinh tán hoặc mối hàn của kim loại màu có tính dị hướng âm học cao.',
        'yeu_cau': '• Quy định thiết bị siêu âm (đầu dò góc, khối chuẩn kim loại).\n• Phương pháp quét siêu âm mối hàn giáp mối.\n• Đánh giá kích thước khuyết tật mối hàn dựa trên biên độ tín hiệu dội lại.\n• Phân cấp khuyết tật mối hàn (đạt/không đạt) theo tiêu chuẩn chấp nhận.',
        'qcvn': 'QCVN 67:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6008:2010',
        'ten': 'Thiết bị áp lực - Mối hàn - Yêu cầu kỹ thuật và phương pháp kiểm tra',
        'pham_vi': 'Áp dụng cho kiểm tra chất lượng các mối hàn liên kết của nồi hơi, bình chịu áp lực và đường ống dẫn hơi nóng, nước nóng trong quá trình chế tạo, lắp đặt.',
        'loai_tru': 'Không áp dụng cho mối hàn các kết cấu thép thông thường không chịu áp lực.',
        'yeu_cau': '• Yêu cầu về tay nghề thợ hàn phải có chứng chỉ hợp lệ.\n• Thử nghiệm cơ tính mối hàn (thử kéo đứt mối hàn đạt ≥ giới hạn bền kéo tối thiểu của kim loại cơ bản; thử uốn mối hàn đạt góc uốn quy định).\n• Kiểm tra khuyết tật bằng mắt (VT), chụp ảnh bức xạ (RT) hoặc siêu âm (UT).',
        'qcvn': 'QCVN 67:2018/BGTVT, QCVN 13:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 12791:2020',
        'ten': 'Pháo hoa - Yêu cầu an toàn trong sản xuất, bảo quản và vận chuyển',
        'pham_vi': 'Áp dụng đối với các hoạt động thiết kế cơ sở sản xuất, kho chứa, phương tiện chuyên chở và quy trình công nghệ sản xuất pháo hoa, pháo hoa nổ tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với pháo hoa đồ chơi cầm tay không chứa thuốc nổ mạnh hoặc thuốc súng công nghiệp.',
        'yeu_cau': '• Khoảng cách an toàn tối thiểu từ nhà xưởng sản xuất pháo hoa đến khu dân cư lân cận (từ 100m đến 500m tùy lượng thuốc pháo).\n• Yêu cầu chống tĩnh điện cho công nhân (mặc quần áo cotton 100%, đi giày khử tĩnh điện, điện trở đất hệ thống sàn ≤ 10^6 Ω).\n• Yêu cầu kiểm soát nhiệt độ kho bảo quản ≤ 35 độ C và độ ẩm ≤ 75%.',
        'qcvn': 'QCVN 04:2021/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 12792:2020',
        'ten': 'Pháo hoa - Phương pháp thử kiểm tra chất lượng và an toàn',
        'pham_vi': 'Áp dụng đối với thử nghiệm kiểm tra tính năng kỹ thuật và độ an toàn của sản phẩm pháo hoa hoàn chỉnh.',
        'loai_tru': 'Không áp dụng đối với nguyên liệu thuốc súng dạng bột rời chưa ép nén thành phẩm.',
        'yeu_cau': '• Thử nghiệm chịu va đập rơi tự do từ độ cao 1.0 m không tự kích nổ.\n• Thử độ nhạy nhiệt (không tự cháy nổ ở 75 độ C trong 48 giờ).\n• Thử nghiệm đo chiều cao phóng nổ (đạt ≥ 50m đối với pháo hoa nổ tầm thấp).\n• Đo nồng độ khí độc phát ra khi nổ.',
        'qcvn': 'QCVN 04:2021/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8665:2011',
        'ten': 'Sợi quang dùng cho mạng viễn thông - Yêu cầu kỹ thuật chung',
        'pham_vi': 'Áp dụng cho các sợi quang đơn mốt (single-mode) và đa mốt (multi-mode) bằng thạch anh dùng cho thiết bị và đường truyền dẫn viễn thông sợi quang.',
        'loai_tru': 'Không áp dụng cho sợi quang dùng để dẫn năng lượng laser công nghiệp cường độ cao.',
        'yeu_cau': '• Đường kính trường mốt (MFD) ở bước sóng 1310 nm đạt 8.6–9.5 μm.\n• Độ nghiêng lệch tâm giữa lõi và vỏ ≤ 0.5 μm.\n• Hệ số suy hao sợi quang cực đại ở bước sóng 1310 nm ≤ 0.35 dB/km và ở 1550 nm ≤ 0.21 dB/km.\n• Độ phân tán sắc của sợi quang.',
        'qcvn': 'QCVN 134:2024/BTTTT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 8696:2011',
        'ten': 'Cáp quang viễn thông - Cáp quang treo phi kim loại - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng cho các loại cáp quang treo hoàn toàn phi kim loại (cáp ADSS) dùng trên các tuyến đường dây truyền tải điện lực hoặc cột viễn thông.',
        'loai_tru': 'Không áp dụng cho cáp quang đi dưới nước chịu áp lực thủy tĩnh cao hoặc cáp quang có giáp thép bảo vệ.',
        'yeu_cau': '• Khả năng chịu lực kéo căng tối đa (MAT) mà sợi quang không bị tăng suy hao.\n• Thử nghiệm độ bền chịu nén cơ học (lực nén tĩnh 2000N/100mm).\n• Thử va đập cơ học (năng lượng 10 Joule).\n• Thử nghiệm chu kỳ nhiệt độ từ -10 độ C đến +60 độ C; chống thấm nước dọc lõi cáp.',
        'qcvn': 'QCVN 134:2024/BTTTT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_10):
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
print(f"Successfully added Batch 10 (10 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
