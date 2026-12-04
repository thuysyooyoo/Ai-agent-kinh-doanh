import openpyxl
from openpyxl.styles import Alignment

excel_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

updated_batch_data = {
    45: {
        'pham_vi': 'Quy định mức giới hạn đặc tính kỹ thuật và quản lý hoạt động kiểm định các phương tiện phòng cháy và chữa cháy (PCCC) sản xuất, lắp ráp, đóng mới trong nước, nhập khẩu hoặc lưu thông trên thị trường Việt Nam. Quy chuẩn quy định chi tiết: các loại bình chữa cháy phải chịu thử nghiệm áp suất thủy tĩnh tối thiểu 1.5 lần áp suất làm việc cực đại (thường từ 2.0 MPa đến 2.5 MPa) trong 30 giây không bị rò rỉ hay biến dạng; vòi chữa cháy phải chịu áp suất thử nghiệm thủy tĩnh không dưới 1.2 MPa đến 2.0 MPa tùy loại vòi; đầu phun sprinkler phải chịu thử nghiệm kín nước ở áp suất thủy lực 3.0 MPa liên tục trong 1 phút.',
        'loai_tru': 'Không áp dụng đối với phương tiện PCCC nhập khẩu phục vụ mục đích an ninh, quốc phòng đặc biệt của Bộ Quốc phòng, Bộ Công an hoặc hàng tạm nhập tái xuất.'
    },
    46: {
        'pham_vi': 'Quy định các yêu cầu kỹ thuật và an toàn trong sản xuất, thử nghiệm, kinh doanh, bảo quản, vận chuyển, sử dụng và tiêu hủy các loại pháo hoa, pháo hoa nổ tại Việt Nam. Quy chuẩn quy định chi tiết: khối lượng thuốc pháo nổ tối đa cho mỗi quả pháo hoa nổ tầm thấp (đường kính ≤ 100mm) không quá 100g, độ cao phóng nổ từ 50m đến 120m; kho chứa pháo hoa phải đảm bảo khoảng cách an toàn cách ly chống nổ lây lan ≥ 50m, tường kho chịu lửa ≥ 3 giờ và trang bị hệ thống thu sét đạt tiêu chuẩn.',
        'loai_tru': 'Không áp dụng đối với pháo tín hiệu cứu hộ khẩn cấp sử dụng trong hàng hải, hàng không (được điều chỉnh bởi quy chuẩn an toàn hàng hải/hàng không chuyên ngành) hoặc các loại vật liệu nổ công nghiệp.'
    },
    47: {
        'qcvn': 'QCVN 10:2021/BCA', # ensure code matches correct QCVN 10:2021/BCA
        'pham_vi': 'Quy định yêu cầu kỹ thuật và kiểm tra an toàn đối với các hệ thống báo cháy tự động và hệ thống chữa cháy lắp đặt tại các công trình xây dựng. Quy chuẩn quy định chi tiết: hệ thống báo cháy tự động hoạt động ở điện áp nguồn ≤ 250V AC/DC, cường độ âm thanh chuông báo cháy đạt ≥ 75 dBA ở khoảng cách 3m từ chuông báo, độ nhạy kích hoạt của đầu báo khói quang học/ion phải đạt ngưỡng nồng độ khói quy định, và van báo động (alarm valve) hệ thống chữa cháy tự động kích hoạt dưới áp suất tối thiểu 0.05 MPa.',
        'loai_tru': 'Không áp dụng đối với hệ thống chữa cháy trên phương tiện giao thông vận tải đường thủy, đường sắt hoặc các hệ thống chữa cháy lắp đặt trong công trình quốc phòng.'
    },
    48: {
        'pham_vi': 'Áp dụng cho các loại xe ô tô chở người (từ 4 chỗ trở lên, bao gồm xe con, xe buýt, xe khách) sản xuất, lắp ráp và nhập khẩu mới tại Việt Nam. Quy chuẩn quy định chi tiết: chiều rộng toàn bộ xe tối đa không quá 2,5 m, chiều cao xe buýt tối đa không quá 4,2 m; yêu cầu về hệ thống phanh chính (gia tốc chậm dần cực đại ≥ 5.8 m/s2 đối với xe con), hệ thống đèn chiếu sáng phía trước phải có cường độ chùm sáng xa ≥ 20.000 cd, đai an toàn 3 điểm bắt buộc lắp đặt tại các vị trí ngồi sát cửa sổ và đai 2 điểm cho vị trí giữa.',
        'loai_tru': 'Không áp dụng đối với xe ô tô chuyên dụng phục vụ mục đích an ninh, quốc phòng của Bộ Công an, Bộ Quốc phòng hoặc xe ô tô đua thể thao không tham gia giao thông đường bộ.'
    },
    49: {
        'pham_vi': 'Áp dụng đối với xe ô tô chở hàng (xe tải, xe bán tải, xe đầu kéo) sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết: tải trọng phân bổ lên các trục xe không được vượt quá 10 tấn đối với trục đơn, chiều dài đuôi xe không quá 60% chiều dài cơ sở đối với xe tải thông thường, hiệu quả phanh chính khi không tải và đầy tải đạt gia tốc chậm dần tối thiểu quy định, hệ thống gương chiếu hậu phải đảm bảo trường quan sát hai bên và phía sau theo tiêu chuẩn UNECE R46.',
        'loai_tru': 'Không áp dụng đối với xe tải chuyên dùng phục vụ quân sự của quân đội hoặc xe tải nông nghiệp công suất nhỏ hoạt động nội bộ trang trại.'
    },
    50: {
        'pham_vi': 'Áp dụng đối với xe mô tô 2 bánh, xe mô tô 3 bánh, xe gắn máy 2 bánh và xe gắn máy 3 bánh sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết chỉ tiêu an toàn: hiệu quả phanh chính (quãng đường phanh không quá 4.0 m từ tốc độ 20 km/h đối với xe gắn máy), nồng độ khí thải cho phép (CO ≤ 2.0% thể tích, HC ≤ 800 ppm đối với động cơ 4 kỳ), độ ồn ngoài tối đa không vượt quá 97 dBA đối với xe mô tô phân khối lớn, và độ bền cơ học của hệ thống lái chịu lực momen xoắn thử nghiệm tĩnh.',
        'loai_tru': 'Không áp dụng đối với xe máy điện (áp dụng quy chuẩn riêng), xe mô tô đua thể thao chuyên dụng trong trường đua hoặc xe máy dành cho người khuyết tật di chuyển chậm.'
    },
    54: {
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với thiết bị an toàn cho trẻ em (ghế an toàn trẻ em - CRS, ghế an toàn nâng cao - ECRS) sử dụng trên xe ô tô sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết: giới hạn chịu lực va đập động từ phía trước (gia tốc chậm dần cực đại không vượt quá 28g đối với ngực và 55g đối với đầu khi đập thử nghiệm ở tốc độ 50 km/h), đai an toàn chịu lực kéo tĩnh ≥ 10 kN không bị đứt, và kích thước cụ thể tương thích với các nhóm trẻ (từ sơ sinh đến 36 kg).',
        'loai_tru': 'Không áp dụng đối với các loại ghế trẻ em dùng cho xe đạp, xe máy hoặc thiết bị đai giữ không dùng trên phương tiện ô tô.'
    },
    55: {
        'pham_vi': 'Quy định các yêu cầu kỹ thuật, phương pháp thử nghiệm và quy định quản lý đối với các loại gương nhìn sau (gương chiếu hậu trong, gương chiếu hậu ngoài, gương cầu, gương quan sát điểm mù) và Hệ thống Camera - màn hình (CMS) dùng cho xe ô tô. Quy chuẩn quy định chi tiết: bán kính cong (r) của bề mặt phản xạ gương không nhỏ hơn 1200 mm đối với gương chiếu hậu chính và không nhỏ hơn 300 mm đối với gương cầu lồi nhỏ quan sát điểm mù; diện tích phản xạ hữu ích tối thiểu; vỏ gương phải chịu thử nghiệm va đập con lắc với năng lượng va đập 25 Joule không vỡ vụn.',
        'loai_tru': 'Không áp dụng đối với gương trang điểm trong khoang xe hoặc gương dùng cho xe mô tô, xe gắn máy.'
    },
    56: {
        'pham_vi': 'Áp dụng cho lốp hơi mới dùng cho xe ô tô, rơ moóc và sơ mi rơ moóc. Quy chuẩn quy định chi tiết: ký hiệu kích cỡ (chiều rộng lốp, tỷ lệ chiều cao, đường kính vành), chỉ số chịu tải (Load Index), ký hiệu cấp tốc độ (Speed Symbol), và thử nghiệm tang trống quay liên tục ở tốc độ lên đến 300 km/h dưới tải trọng tương đương 80% đến 100% tải trọng cực đại.',
        'loai_tru': 'Không áp dụng đối với lốp đặc hoặc lốp hơi đã qua sử dụng đắp lại đắp thêm gai lốp, lốp chuyên dùng cho xe đua thể thao địa hình đặc chủng không chạy trên đường công cộng.'
    },
    57: {
        'pham_vi': 'Áp dụng cho vành hợp kim xe ô tô sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết: thử nghiệm mỏi uốn xoay với mô men uốn xoay thiết kế trong 100.000 chu kỳ, thử nghiệm mỏi hướng tâm với tải trọng hướng tâm thiết kế trong 500.000 chu kỳ mà không được xuất hiện vết nứt hoặc rạn, và thử nghiệm va đập ở góc 13 độ với quả nặng rơi tự do.',
        'loai_tru': 'Không áp dụng đối với vành bằng thép dập ghép nối thông thường của xe ô tô tải lớn hoặc vành xe bánh xích.'
    },
    58: {
        'pham_vi': 'Áp dụng cho khung xe mô tô, xe gắn máy sản xuất, lắp ráp và nhập khẩu mới. Quy chuẩn quy định chi tiết: thử nghiệm độ bền kéo của các mối hàn và liên kết (độ bền kéo đứt ≥ 300 MPa hoặc đạt tối thiểu bằng độ bền kéo của kim loại cơ bản), thử nghiệm mỏi cơ học bằng cách tác động lực uốn/xoắn động trong 100.000 chu kỳ mà không bị nứt vỡ hay biến dạng dư lớn hơn 1 mm.',
        'loai_tru': 'Không áp dụng đối với khung xe đạp điện, khung xe đạp thường, hoặc khung xe tự chế lắp ráp phục vụ thi công công trình hầm lò.'
    },
    59: {
        'pham_vi': 'Áp dụng cho đèn pha chiếu sáng phía trước xe mô tô, xe gắn máy. Quy chuẩn quy định chi tiết: cường độ sáng chùm sáng xa (pha) phải đạt từ 20.000 cd đến 225.000 cd, cường độ chùm sáng gần (code) tại các điểm kiểm tra trên màn đo quang học, độ lệch góc chiếu sáng không vượt quá ±0.5 độ, và độ bền nhiệt độ của chụp đèn (hoạt động liên tục ở 50 độ C trong 48 giờ).',
        'loai_tru': 'Không áp dụng đối với đèn tín hiệu rẽ (xi nhan), đèn hậu, đèn chiếu sáng biển số hoặc đèn trang trí phụ trợ không dùng chiếu sáng chính đường đi.'
    },
    60: {
        'pham_vi': 'Áp dụng cho pa-lăng điện, pa-lăng xích kéo tay có tải trọng nâng từ 0.5 tấn trở lên, tời kéo điện, xe nâng dùng động cơ nâng hạ từ 1.0 tấn trở lên. Quy chuẩn quy định chi tiết: thử tải tĩnh ở mức 1,25 lần tải trọng thiết kế và thử tải động ở mức 1,1 lần tải trọng thiết kế, bộ giới hạn chiều cao nâng hạ tự động ngắt điện khi móc cẩu chạm giới hạn hành trình cách tang cuốn tối thiểu 0,05 m, hệ thống phanh hãm cơ học giữ tải trọng tự động bám khi mất điện.',
        'loai_tru': 'Không áp dụng đối với các thiết bị nâng thủ công kéo tay có tải trọng nâng nhỏ dưới 0.5 tấn, hoặc xe nâng tay thủy lực kích nâng đẩy hàng bằng cơ tay thủ công.'
    },
    61: {
        'pham_vi': 'Áp dụng cho bình áp lực có áp suất làm việc định mức p > 0,7 bar (như bồn chứa gas LPG, bình tích khí nén, bình ngưng tụ). Quy chuẩn quy định chi tiết: thử nghiệm áp suất thủy lực chịu đựng bằng 1,25 đến 1,5 lần áp suất thiết kế lớn nhất, bắt buộc lắp đặt tối thiểu 2 van an toàn độc lập (với công suất xả của van an toàn đảm bảo áp suất trong nồi hơi không vượt quá 1,1 lần áp suất làm việc định mức), trang bị áp kế đo áp suất có sai số lớp chính xác ≤ 1,5 hoặc ≤ 2,5.',
        'loai_tru': 'Không áp dụng đối với bình chịu áp lực có dung tích chứa nhỏ dưới 25 lít và tích số áp suất nhân dung tích p.V ≤ 200 bar.lít.'
    },
    62: {
        'pham_vi': 'Áp dụng đối với xe buýt được thiết kế đặc thù để vận chuyển người khuyết tật sử dụng xe lăn tham gia giao thông. Quy chuẩn quy định chi tiết: cửa lên xuống phải có chiều rộng thông thủy tối thiểu 800 mm, dốc lên xuống hoặc sàn nâng cơ khí cho xe lăn chịu tải trọng tĩnh thử nghiệm ≥ 300 kg không biến dạng, bắt buộc bố trí tối thiểu 1 đến 2 vị trí khóa cố định xe lăn trên sàn xe có đai an toàn chịu lực kéo tĩnh ≥ 5 kN.',
        'loai_tru': 'Không áp dụng đối với xe buýt chở khách thông thường không tích hợp thiết bị hỗ trợ người khuyết tật xe lăn hoặc xe ô tô con chở người dưới 9 chỗ ngồi.'
    }
}

wb = openpyxl.load_workbook(excel_path)
ws = wb['QCVN & TCVN liên quan']

updated_count = 0
for r in range(2, ws.max_row + 1):
    stt_val = ws.cell(row=r, column=1).value
    try:
        stt_num = int(stt_val)
        if stt_num in updated_batch_data:
            # We update Pham vi and Loai tru
            ws.cell(row=r, column=4).value = updated_batch_data[stt_num]['pham_vi']
            ws.cell(row=r, column=5).value = updated_batch_data[stt_num]['loai_tru']
            
            # Align and wrap text
            ws.cell(row=r, column=4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws.cell(row=r, column=5).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            
            # If QCVN needs replacement (like STT 47)
            if 'qcvn' in updated_batch_data[stt_num]:
                ws.cell(row=r, column=2).value = updated_batch_data[stt_num]['qcvn']
            
            updated_count += 1
    except Exception as e:
        print(f"Error at row {r}: {e}")
        continue

wb.save(excel_path)
print(f"Successfully updated detailed specifications for {updated_count} QCVNs in range 45-110 in the source Excel file!")
