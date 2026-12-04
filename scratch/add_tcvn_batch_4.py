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

tcvn_batch_4 = [
    {
        'tcvn': 'TCVN 4255:2008\n(IEC 60529:2001)',
        'ten': 'Cấp bảo vệ bằng vỏ ngoài (mã IP)',
        'pham_vi': 'Áp dụng cho việc phân loại các cấp bảo vệ bằng vỏ ngoài đối với các thiết bị điện có điện áp danh định không quá 72.5 kV.',
        'loai_tru': 'Không áp dụng cho bảo vệ thiết bị chống lại các ứng suất cơ học bên ngoài (IK), hoặc bảo vệ trong môi trường dễ cháy nổ (ATEX).',
        'yeu_cau': '• Định nghĩa ký hiệu mã IP (chữ số thứ nhất từ 0 đến 6 chỉ mức độ chống bụi và tiếp xúc vật thể rắn; chữ số thứ hai từ 0 đến 8 chỉ mức độ chống nước xâm nhập).\n• Quy định thiết bị đo thử nghiệm bằng ngón tay thử nghiệm tiêu chuẩn, đầu dò bụi và vòi phun nước áp lực ở các khoảng cách quy định.',
        'qcvn': 'QCVN 04:2021/BCA, QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5738:2001',
        'ten': 'Hệ thống báo cháy tự động - Yêu cầu thiết kế',
        'pham_vi': 'Áp dụng đối với việc thiết kế, lắp đặt, nghiệm thu và bảo dưỡng hệ thống báo cháy tự động cho các nhà và công trình dân dụng, công nghiệp.',
        'loai_tru': 'Không áp dụng cho các hệ thống báo cháy tự động lắp đặt trên tàu thủy, tàu bay hoặc công trình quân sự đặc biệt.',
        'yeu_cau': '• Khoảng cách tối đa từ các điểm trong phòng đến đầu báo cháy không vượt quá quy định tùy thuộc vào độ cao trần nhà.\n• Chuông báo cháy tự động phải phát ra âm thanh cường độ tối thiểu 75 dBA cách 3 m.\n• Trung tâm báo cháy phải duy trì nguồn điện ắc quy dự phòng hoạt động liên tục tối thiểu 24 giờ ở chế độ giám sát thường trực và 3 giờ ở chế độ báo động cháy.',
        'qcvn': 'QCVN 04:2021/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 4208:2009',
        'ten': 'Quần áo chữa cháy - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng đối với các bộ trang phục bảo hộ cá nhân (quần, áo, mũ, găng tay, ủng) dùng cho lực lượng dân phòng, lực lượng phòng cháy và chữa cháy cơ sở.',
        'loai_tru': 'Không áp dụng cho quần áo chữa cháy chuyên dụng tiếp cận trực tiếp ngọn lửa nhiệt độ cao (quần áo tráng nhôm chịu nhiệt áp lực bức xạ cao).',
        'yeu_cau': '• Chỉ tiêu kỹ thuật của vải chống cháy chịu ngọn lửa trực tiếp tối thiểu 5 giây không cháy lan hoặc nóng chảy rơi giọt.\n• Độ bền kéo đứt của vải theo chiều dọc và chiều ngang ≥ 500 N.\n• Khả năng chống thấm nước đạt tiêu chuẩn; trọng lượng bộ trang phục không quá 3.0 kg.',
        'qcvn': 'QCVN 03:2023/BCA',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5206:1990',
        'ten': 'Thiết bị nâng - Yêu cầu an toàn đối với thiết bị động lực và các bộ phận truyền động',
        'pham_vi': 'Áp dụng cho các cơ cấu dẫn động thủy lực, khí nén, động cơ điện và hệ thống truyền lực cơ học của các loại cần cẩu, cổng trục, thiết bị nâng hạ tại cảng biển và nhà xưởng.',
        'loai_tru': 'Không áp dụng cho các cơ cấu truyền động của thiết bị nâng cự ly ngắn hoạt động bằng cơ tay thủ công.',
        'yeu_cau': '• Các khớp nối truyền động, bánh răng, xích tải phải có lưới che chắn bảo vệ an toàn ngăn tiếp xúc ngẫu nhiên.\n• Hệ thống phanh hãm tự động kích hoạt khi ngắt nguồn động lực (hệ số an toàn phanh tối thiểu từ 1.5 đến 2.5 tùy chế độ).\n• Hệ thống thủy lực chịu được áp suất thử bằng 1.5 lần áp suất làm việc không rò rỉ dầu.',
        'qcvn': 'QCVN 22:2018/BGTVT',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5207:1990',
        'ten': 'Thiết bị nâng - Cáp thép, tang cuốn, đĩa ma sát và xích - Yêu cầu an toàn',
        'pham_vi': 'Áp dụng đối với cáp thép chịu lực kéo, tang cuốn cáp, ròng rọc dẫn hướng và xích tải sử dụng trong các cơ cấu nâng hạ của thiết bị nâng cẩu.',
        'loai_tru': 'Không áp dụng cho dây đai sợi tổng hợp (sling vải) hoặc cáp phi kim loại.',
        'yeu_cau': '• Hệ số an toàn kéo đứt của cáp thép nâng tải phải ≥ 5 đến 9 tùy thuộc vào chế độ làm việc.\n• Tang cuốn cáp có đường kính tối thiểu gấp 16 đến 30 lần đường kính cáp thép.\n• Tang cuốn phải đảm bảo giữ lại tối thiểu 1.5 đến 3 vòng cáp dự phòng trên tang khi móc cẩu ở vị trí thấp nhất.\n• Giới hạn số sợi thép đứt trên một bước bện cáp để tiến hành loại bỏ cáp hỏng.',
        'qcvn': 'QCVN 22:2018/BGTVT',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_4):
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
print(f"Successfully added Batch 4 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
