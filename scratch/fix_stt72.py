import openpyxl

excel_dst = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
wb = openpyxl.load_workbook(excel_dst)
ws = wb['Chi tiết TCVN']

# Fix STT 72 (Row 73): TCVN 8684:2011 - Tương thích điện từ thiết bị vô tuyến cực ngắn
# Current bug: body talks about phụ gia khoáng mịn bê tông. Need to replace with correct EMC content.
ws.cell(row=73, column=2).value = 'TCVN 8684:2011'
ws.cell(row=73, column=3).value = 'Tương thích điện từ của thiết bị vô tuyến điện cực ngắn - Yêu cầu kỹ thuật và phương pháp đo'
ws.cell(row=73, column=4).value = 'Áp dụng cho các thiết bị vô tuyến điện cự ly ngắn (SRD) hoạt động trong các dải tần số quy định (ví dụ: 13.56 MHz, 433 MHz, 868 MHz, 2.4 GHz) với công suất bức xạ đẳng hướng tương đương (e.i.r.p) thấp, bao gồm thiết bị điều khiển từ xa, cảm biến không dây, thẻ RFID, thiết bị IoT.'
ws.cell(row=73, column=5).value = '• Thiết bị phát sóng vô tuyến công suất lớn (trạm gốc, trạm thu phát sóng viễn thông).\n• Thiết bị radar quân sự hoặc hàng không.\n• Thiết bị vô tuyến hàng hải trên tàu biển.'
ws.cell(row=73, column=6).value = '• Giới hạn công suất bức xạ e.i.r.p tối đa cho phép (ví dụ: ≤ 25 mW hoặc ≤ 500 mW tùy dải tần).\n• Giới hạn phát xạ giả (spurious emissions) ngoài băng tần hoạt động.\n• Yêu cầu về độ ổn định tần số và sai lệch tần số phát cho phép.\n• Thử nghiệm miễn nhiễm điện từ (ESD, bức xạ RF, đột biến xung nhanh EFT/B) theo các tiêu chuẩn TCVN 8241.'
ws.cell(row=73, column=7).value = 'QCVN 117:2023/BTTTT, QCVN 54:2020/BTTTT, QCVN 65:2021/BTTTT, QCVN 55:2023/BTTTT'

wb.save(excel_dst)
print("Successfully fixed STT 72 (TCVN 8684:2011) - replaced wrong bê tông content with correct EMC/SRD content!")
