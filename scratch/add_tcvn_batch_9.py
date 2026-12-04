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

tcvn_batch_9 = [
    {
        'tcvn': 'TCVN 6610-5:2014\n(IEC 60227-5:2011)',
        'ten': 'Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V - Phần 5: Cáp mềm (dây mềm)',
        'pham_vi': 'Áp dụng cho cáp mềm (dây mềm) cách điện PVC có từ 2 đến 5 lõi, dùng kết nối các thiết bị điện gia dụng di động (bàn là, nồi cơm, quạt, máy hút bụi).',
        'loai_tru': 'Không áp dụng cho cáp mềm thang máy chịu tải trọng cơ học kéo đứng lớn (áp dụng TCVN 6610-6).',
        'yeu_cau': '• Điện áp định mức 300/300V hoặc 300/500V.\n• Thử nghiệm uốn lặp đi lặp lại (uốn gập liên tục 60.000 chu kỳ dưới tải trọng thiết kế mà ruột đồng không đứt và vỏ không nứt).\n• Thử kéo giật đầu nối dây dẫn thiết bị.',
        'qcvn': 'QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 10355:2014',
        'ten': 'Thép không gỉ cán phẳng dạng cuộn hoặc tấm - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng cho các sản phẩm thép không gỉ cán nóng hoặc cán nguội dạng cuộn, tấm hoặc băng dùng cho các mục đích chế tạo cơ khí, đồ gia dụng và xây dựng thông thường.',
        'loai_tru': 'Không áp dụng cho thép không gỉ phục vụ chế tạo các bình chịu áp lực cao hạt nhân hoặc thiết bị y tế cấy ghép cơ thể.',
        'yeu_cau': '• Thành phần hóa học quy định đối với các mác thép Austenitic (SUS 304, SUS 316 có hàm lượng Crom ≥ 10.5% và Niken tương ứng).\n• Giới hạn bền kéo đứt ≥ 500 MPa; độ giãn dài sau khi đứt ≥ 40%; giới hạn chảy tối thiểu.',
        'qcvn': 'QCVN 20:2019/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 10356:2014',
        'ten': 'Thép không gỉ cán nóng - Kích thước và dung sai',
        'pham_vi': 'Áp dụng đối với các sản phẩm thép không gỉ cán nóng dạng tấm, băng hoặc cuộn để xác định dung sai kích thước.',
        'loai_tru': 'Không áp dụng cho thép không gỉ cán nguội hoặc thép hình thanh, ống.',
        'yeu_cau': '• Sai lệch cho phép về chiều dày thép tấm (dung sai từ ±0.15 mm đến ±0.30 mm tùy thuộc vào chiều dày danh nghĩa).\n• Sai lệch về chiều rộng và chiều dài tấm.\n• Độ không phẳng của tấm thép (độ cong vênh tối đa không quá 10 mm trên 1.0 m chiều dài).',
        'qcvn': 'QCVN 20:2019/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 6610-6:2014\n(IEC 60227-6:2001)',
        'ten': 'Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V - Phần 6: Cáp thang máy và cáp dùng cho các mối nối mềm',
        'pham_vi': 'Áp dụng cho cáp mềm dẹt và cáp tròn cách điện PVC dùng cho thang máy chở người, thiết bị nâng hạ tự hành có nhịp uốn dọc lớn dưới ứng suất cơ học cao.',
        'loai_tru': 'Không áp dụng cho cáp lắp đặt cố định ngầm dưới đất.',
        'yeu_cau': '• Cấu tạo lõi đồng bện mềm nhiều sợi nhỏ.\n• Độ bền kéo đứt của cáp hoàn chỉnh chịu lực treo tự do trong hố thang máy.\n• Thử nghiệm uốn lặp lại trên puli chuyên dụng.\n• Thử nghiệm kéo tĩnh/động của sợi chịu lực phi kim loại tích hợp bên trong lõi.',
        'qcvn': 'QCVN 4:2009/BKHCN',
        'pham_vi_ap_dung': ''
    },
    {
        'tcvn': 'TCVN 5689:2018',
        'ten': 'Nhiên liệu điêzen (DO) - Yêu cầu kỹ thuật',
        'pham_vi': 'Áp dụng đối với nhiên liệu điêzen dùng cho động cơ đốt trong dòng xe ô tô tải, xe ô tô chở khách, tàu thủy và máy móc cơ giới đường bộ.',
        'loai_tru': 'Không áp dụng cho nhiên liệu hàng không (Jet A-1) hoặc dầu đốt lò công nghiệp (FO).',
        'yeu_cau': '• Trị số xêtan (Cetane Number) tối thiểu từ 45 đến 47 tùy loại dầu.\n• Hàm lượng lưu huỳnh (Sulfur) tối đa ≤ 10 mg/kg (dầu DO 0,001S-V) và ≤ 500 mg/kg (dầu DO 0,05S-II).\n• Nhiệt độ chớp cháy cốc kín tối thiểu ≥ 55 độ C; độ nhớt động học ở 40 độ C.',
        'qcvn': 'QCVN 1:2022/BKHCN',
        'pham_vi_ap_dung': ''
    }
]

start_row = ws.max_row + 1

for i, item in enumerate(tcvn_batch_9):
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
print(f"Successfully added Batch 9 (5 TCVNs) to sheet 'Chi tiết TCVN'. Max rows: {ws.max_row}")
