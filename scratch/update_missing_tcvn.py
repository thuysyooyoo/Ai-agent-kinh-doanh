import openpyxl

excel_1 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

wb = openpyxl.load_workbook(excel_1)
ws = wb['QCVN & TCVN liên quan']

tcvn_updates = {
    1: {
        'tcvn': 'TCVN 2682:2020, TCVN 6260:2020, TCVN 6016:2011, TCVN 1450:2009, TCVN 1451:1998, TCVN 1452:2023, TCVN 1453:2023, TCVN 3113:2022, TCVN 3118:2022, TCVN 7959:2017, TCVN 8826:2011, TCVN 2090:2015, TCVN 2097:2015, TCVN 4732:2016, TCVN 8491-2:2011, TCVN 7305-2:2008',
        'desc': '• TCVN 2682 & 6260: Xi măng poóc lăng.\n• TCVN 6016: Thử cường độ xi măng.\n• TCVN 1450 & 1451: Gạch đất sét nung.\n• TCVN 1452 & 1453: Ngói đất sét nung / Ngói bê tông.\n• TCVN 3113 & 3118: Thử độ hút nước & chịu nén bê tông.\n• TCVN 7959: Bê tông khí chưng áp (AAC).\n• TCVN 8826: Phụ gia bê tông.\n• TCVN 2090 & 2097: Sơn và vecni.\n• TCVN 4732: Đá ốp lát tự nhiên.\n• TCVN 8491-2 (ISO 1452-2): Ống nhựa PVC-U cho cấp thoát nước.\n• TCVN 7305-2 (ISO 4427-2): Ống nhựa polyethylene (PE) cấp nước.'
    },
    3: {
        'tcvn': 'TCVN 7492-1, TCVN 7492-2, TCVN 7189, TCVN 7317, TCVN 7909-3-2 (IEC 61000-3-2), TCVN 7909-3-3 (IEC 61000-3-3)',
        'desc': '• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ.\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm.\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến.\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm.\n• TCVN 7909-3-2: Giới hạn phát xạ dòng hài cho thiết bị điện lưới.\n• TCVN 7909-3-3: Giới hạn nhấp nháy điện áp cho hệ thống lưới điện.'
    },
    4: {
        'tcvn': 'TCVN 11846:2017 (IEC 62560), TCVN 7722-1:2017, TCVN 8782:2011, QCVN 18:2022/BTTTT',
        'desc': '• TCVN 11846 (IEC 62560): An toàn đối với bóng đèn LED có balát liền cho chiếu sáng thông dụng.\n• TCVN 7722-1 (IEC 60598-1): Yêu cầu chung về an toàn đèn điện.\n• TCVN 8782 (IEC 62031): Môđun LED dùng cho chiếu sáng thông dụng - Quy định an toàn.\n• QCVN 18:2022/BTTTT: Viện dẫn quy chuẩn EMC cho thiết bị vô tuyến điện.'
    },
    7: {
        'tcvn': 'TCVN 13422:2022 (IEC 62368-1), TCVN 7326-1:2003 (IEC 60950-1), QCVN 118:2018/BTTTT',
        'desc': '• TCVN 13422 (IEC 62368-1): Tiêu chuẩn an toàn thiết bị âm thanh/video, công nghệ thông tin và truyền thông.\n• TCVN 7326-1 (IEC 60950-1): Tiêu chuẩn an toàn thiết bị công nghệ thông tin.\n• QCVN 118:2018/BTTTT: Viện dẫn quy chuẩn EMC cho thiết bị đa phương tiện.'
    },
    13: {
        'tcvn': 'TCVN 5756:2017, TCVN 6211, TCVN 6529',
        'desc': '• TCVN 5756: Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử.\n• TCVN 6211 & 6529: Tiêu chuẩn quốc gia về phân loại kiểu xe cơ giới và thông số cơ bản.'
    },
    18: {
        'tcvn': 'TCVN 11910:2017 (IEC 62133-2), UN 38.3, TCVN 8241',
        'desc': '• TCVN 11910 (IEC 62133-2): Yêu cầu an toàn đối với pin và bộ pin kiềm/chất điện phân không axit dùng trong thiết bị cầm tay.\n• UN 38.3: Tiêu chuẩn quốc tế thử nghiệm vận chuyển an toàn cho pin Lithium.\n• TCVN 8241: Phương pháp đo thử nghiệm tương thích điện từ.'
    },
    55: {
        'tcvn': 'QCVN 14:2024/BGTVT, TCVN 6770:2001, TCVN 6886:2001, UNECE R46',
        'desc': '• TCVN 6770: Gương chiếu hậu xe mô tô, xe máy.\n• TCVN 6886: Gương chiếu hậu ô tô - Yêu cầu kỹ thuật và phương pháp thử.\n• UNECE R46: Quy định quốc tế về phê duyệt gương chiếu hậu và thiết bị quan sát gián tiếp.'
    },
    56: {
        'tcvn': 'TCVN 7226:2003, TCVN 7531:2005, UNECE R30, UNECE R54',
        'desc': '• TCVN 7226: Lốp hơi xe ô tô - Yêu cầu và phương pháp thử.\n• TCVN 7531: Lốp hơi dùng cho ô tô con và rơ moóc.\n• UNECE R30 & R54: Tiêu chuẩn quốc tế về phê duyệt lốp hơi cho ô tô con và ô tô thương mại.'
    },
    57: {
        'tcvn': 'TCVN 11727:2016, TCVN 6211, TCVN 6529',
        'desc': '• TCVN 11727: Phương tiện giao thông cơ giới đường bộ - Vành xe ô tô - Yêu cầu kỹ thuật và phương pháp thử.\n• TCVN 6211/6529: Tiêu chuẩn định nghĩa thông số kích thước và khối lượng xe cơ giới.'
    },
    59: {
        'tcvn': 'TCVN 6909:2001, TCVN 6211, TCVN 6528, UNECE R113',
        'desc': '• TCVN 6909: Phương tiện giao thông đường bộ - Đèn chiếu sáng phía trước của xe cơ giới và rơ moóc.\n• UNECE R113: Quy định quốc tế về phê duyệt đèn pha xe cơ giới phát ra chùm sáng đối xứng.'
    }
}

updated_count = 0
for r in range(2, ws.max_row + 1):
    stt_val = ws.cell(row=r, column=1).value
    try:
        stt_num = int(stt_val)
        if stt_num in tcvn_updates:
            ws.cell(row=r, column=7).value = tcvn_updates[stt_num]['tcvn']
            ws.cell(row=r, column=8).value = tcvn_updates[stt_num]['desc']
            updated_count += 1
    except Exception as e:
        continue

wb.save(excel_1)
print(f"Successfully updated missing TCVN details for {updated_count} QCVNs!")
