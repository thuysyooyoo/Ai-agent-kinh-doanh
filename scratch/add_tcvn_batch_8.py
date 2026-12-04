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

tcvn_batch_8 = [
    {
        'tcvn': 'TCVN 6528:1999\n(ISO 6549:1999)',
        'ten': 'Phương tiện giao thông đường bộ - Thiết bị đo điểm H - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng đối với phương pháp đo và xác định tọa độ điểm H (điểm khớp hông của mô hình người lái) nhằm thiết kế cabin, vị trí ghế lái xe ô tô chở người và xe ô tô tải.',
        'loai_tru': 'Không áp dụng đối với xe máy 2 bánh, xe gắn máy hoặc xe máy chuyên dùng thi công công trình không có cabin khép kín.',
        'yeu_cau': '• Mô tả kết cấu cơ học của thiết bị đo điểm H dạng 3D (mô hình cơ thể người 50 phần trăm trọng lượng trung bình).\n• Lực nén và vị trí tác động lực; góc nghiêng lưng ghế thiết kế.\n• Khoảng cách từ điểm H đến các điểm tham chiếu sàn xe, vô lăng, bàn đạp ga.',
        'qcvn': 'QCVN 09:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6529:1999\n(ISO 1176:1990)',
        'ten': 'Phương tiện giao thông đường bộ - Khối lượng - Thuật ngữ định nghĩa và mã hiệu',
        'pham_vi': 'Áp dụng đối với phương pháp cân đo và xác định khối lượng các loại xe cơ giới đường bộ (ô tô con, tải, rơ moóc, mô tô).',
        'loai_tru': 'Không áp dụng cho các xe điện tự hành nội bộ không lưu thông đường bộ hoặc xe máy chuyên dùng nông nghiệp.',
        'yeu_cau': '• Định nghĩa chi tiết: khối lượng bản thân xe, khối lượng hàng hóa chuyên chở định mức, tải trọng trục thiết kế cực đại, khối lượng toàn bộ thiết kế lớn nhất (GVW).\n• Quy định sai số cho phép của thiết bị cân kiểm tra khối lượng (sai số ≤ 1%).',
        'qcvn': 'QCVN 09:2024/BGTVT, QCVN 14:2024/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6610-1:2014\n(IEC 60227-1:2007)',
        'ten': 'Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V - Phần 1: Yêu cầu chung',
        'pham_vi': 'Áp dụng cho cáp cứng và cáp mềm có cách điện và vỏ bọc (nếu có) bằng polyvinyl clorua (PVC), dùng cho các lưới điện xoay chiều có điện áp danh định Uo/U đến và bằng 450/750 V.',
        'loai_tru': 'Không áp dụng cho cáp cách điện XLPE, cáp cao su hoặc cáp truyền tín hiệu viễn thông tần số cao.',
        'yeu_cau': '• Quy định vật liệu cách điện PVC (loại PVC/C cho lắp đặt cố định, PVC/D cho cáp mềm).\n• Độ dày cách điện danh nghĩa tối thiểu (từ 0.6 mm đến 1.2 mm tùy tiết diện ruột đồng).\n• Điện trở ruột dẫn đồng ở 20 độ C; thử nghiệm độ bền kéo và độ dãn dài tương đối của vỏ và cách điện trước và sau lão hóa nhiệt.',
        'qcvn': 'QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6610-3:2014\n(IEC 60227-3:1997)',
        'ten': 'Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V - Phần 3: Cáp không có vỏ bọc dùng cho lắp đặt cố định',
        'pham_vi': 'Áp dụng cho cáp đơn lõi không có vỏ bọc bằng polyvinyl clorua dùng để đi dây cố định bên trong các ống bảo vệ hoặc tủ điện thiết bị gia dụng.',
        'loai_tru': 'Không áp dụng cho cáp mềm đi dây động hoặc cáp đi ngầm trực tiếp dưới đất không có ống bảo vệ.',
        'yeu_cau': '• Phân loại ký hiệu mã cáp (6610 TCVN 01 tương ứng vỏ cứng, 6610 TCVN 02 vỏ mềm).\n• Điện áp định mức 300/500V hoặc 450/750V.\n• Thử nghiệm điện áp xoay chiều chịu đựng trong nước ở 2000V hoặc 2500V AC trong 5 phút không bị đánh thủng.',
        'qcvn': 'QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6610-4:2014\n(IEC 60227-4:1997)',
        'ten': 'Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V - Phần 4: Cáp có vỏ bọc dùng cho lắp đặt cố định',
        'pham_vi': 'Áp dụng đối với cáp có vỏ bọc PVC (cáp tròn hoặc dẹt, 2 đến 5 lõi) dùng đi dây cố định cho hệ thống điện trong nhà và văn phòng.',
        'loai_tru': 'Không áp dụng cho cáp mềm kết nối thiết bị di động chịu ứng suất cơ học uốn gập liên tục.',
        'yeu_cau': '• Điện áp định mức 300/500 V; độ dày vỏ bọc PVC danh nghĩa tối thiểu.\n• Thử nghiệm điện áp xoay chiều chịu đựng 2000V AC trong 5 phút.\n• Thử nghiệm độ uốn cong và thử va đập ở nhiệt độ thấp (-15 độ C) không nứt vỏ.',
        'qcvn': 'QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_8):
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
print(f"Successfully added Batch 8 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
