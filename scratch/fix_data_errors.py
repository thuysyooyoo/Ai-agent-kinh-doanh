import openpyxl

excel_dst = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
wb = openpyxl.load_workbook(excel_dst)
ws = wb['Chi tiết TCVN']

# 1. Correct STT 14 (Row 15): TCVN 11529:2016 (Azo)
ws.cell(row=15, column=2).value = 'TCVN 11529:2016'
ws.cell(row=15, column=3).value = 'Vật liệu dệt - Phương pháp xác định một số amin thơm chuyển hóa từ thuốc nhuộm azo - Phần 1: Phát hiện việc sử dụng một số thuốc nhuộm azo có thể tiếp cận được bằng cách chiết sợi'
ws.cell(row=15, column=4).value = 'Áp dụng đối với các sợi dệt nhuộm màu từ bông, len, tơ tằm, sợi nhân tạo để phát hiện sự có mặt của các amin thơm độc hại chuyển hóa từ thuốc nhuộm azo.'
ws.cell(row=15, column=5).value = 'Không áp dụng đối với các sản phẩm dệt không có màu nhuộm (sợi tự nhiên mộc).'
ws.cell(row=15, column=6).value = '• Chiết mẫu dệt bằng dung dịch đệm; phân hủy thuốc nhuộm azo bằng natri đithionit để giải phóng amin thơm.\n• Nhận dạng và định lượng amin bằng sắc ký khí khối phổ (GC-MS).\n• Giới hạn tối đa cho phép của mỗi amin thơm độc hại ≤ 30 mg/kg.'
ws.cell(row=15, column=7).value = 'QCVN 01:2017/BCT'

# 2. Correct STT 70 (Row 71): TCVN 7652:2007 (Giày ủng an toàn)
ws.cell(row=71, column=2).value = 'TCVN 7652:2007'
ws.cell(row=71, column=3).value = 'Phương tiện bảo vệ chân - Giày ủng an toàn'
ws.cell(row=71, column=4).value = 'Áp dụng cho các loại giày ủng an toàn bảo vệ chân người lao động khỏi nguy cơ va đập nặng, dập ngón chân, đinh nhọn đâm xuyên, trượt ngã và hóa chất.'
ws.cell(row=71, column=5).value = '• Giày dép thời trang thông thường.\n• Giày thi đấu thể thao.\n• Giày cách điện cao áp chuyên dụng (TCVN 5588).'
ws.cell(row=71, column=6).value = '• Chống va đập mũi giày: Nắp lót mũi thép chịu năng lượng va đập ≥ 200 J (khối lượng 20 kg rơi từ 1.0 m) khoảng trống an toàn ngón chân ≥ 14.0 mm.\n• Chống nén ép cố định: Mũi thép chịu lực nén tĩnh ≥ 15.0 kN (1.500 kg).\n• Chống đâm xuyên đế: Lót chống đâm xuyên chịu lực đâm đinh nhọn ≥ 1.100 N.\n• Độ bền uốn & chống trượt: Đế chịu uốn gập 30.000 lần không nứt vỡ; Chống trượt bề mặt gạch men phủ xà phòng.'
ws.cell(row=71, column=7).value = 'QCVN 36:2019/BLĐTBXH'

# 3. Correct STT 71 (Row 72): TCVN 7802-1:2007 (Dây đỡ cả người)
ws.cell(row=72, column=2).value = 'TCVN 7802-1:2007'
ws.cell(row=72, column=3).value = 'Hệ thống chống rơi ngã cá nhân - Phần 1: Dây đỡ cả người'
ws.cell(row=72, column=4).value = 'Áp dụng cho các loại dây đỡ cả người (dây đai an toàn toàn thân) dùng để giữ và bảo vệ người lao động làm việc trên cao khỏi nguy cơ rơi ngã tự do.'
ws.cell(row=72, column=5).value = '• Đai giữ bụng đơn giản (đai hông) không có dây đeo vai.\n• Thiết bị bảo vệ chống rơi ngã trong leo núi thể thao.'
ws.cell(row=72, column=6).value = '• Dây đai và các mối nối phải chịu được lực thử tải tĩnh tối thiểu là 15 kN trong 3 phút không bị đứt hoặc tuột khóa.\n• Thử rơi động (rơi mô hình người nặng 100 kg từ độ cao quy định) không giải phóng mô hình và khoảng cách trượt khóa đai không quá quy định.\n• Các khóa móc nối phải có chốt tự khóa.'
ws.cell(row=72, column=7).value = 'QCVN 23:2014/BLĐTBXH'

wb.save(excel_dst)
print("Successfully fixed data mismatch errors for STT 14, 70, and 71 in Excel!")
