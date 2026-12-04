import openpyxl
from openpyxl.styles import Font, Alignment

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

updated_data = {
    1: {
        'pham_vi': 'Quy định các mức giới hạn chỉ tiêu kỹ thuật và yêu cầu quản lý bắt buộc chứng nhận hợp quy (Phương thức 1, 5 hoặc 7) cho 10 nhóm vật liệu xây dựng. Cụ thể: Xi măng poóc lăng cường độ nén ≥ 40 MPa; cát tự nhiên dùng cho bê tông có hàm lượng bùn bụi sét ≤ 1.5%; gạch gốm ốp lát độ hút nước ≤ 0.5% hoặc ≤ 10% tùy nhóm; kính xây dựng (kính nổi, kính tôi) sai lệch chiều dày ±0.2 mm đến ±0.6 mm và thử nghiệm va đập con lắc; sơn tường nhũ tương hàm lượng VOC ≤ 150 g/L, độ bền nước và độ bền rửa lớn; ống nhựa PVC-U, PP, PE dùng cấp thoát nước chịu áp suất thủy tĩnh trong 100 giờ không bị nứt vỡ.',
        'loai_tru': 'Không áp dụng đối với sản phẩm nhập khẩu dưới dạng mẫu thử nghiệm kích thước nhỏ (< 5 mẫu/kiểu), hàng triển lãm tạm thời hoặc sản phẩm phục vụ quốc phòng, an ninh.'
    },
    2: {
        'pham_vi': 'Áp dụng đối với 13 nhóm thiết bị điện gia dụng hoạt động ở điện áp danh định từ 50 V đến 250 V (đối với AC xoay chiều) hoặc từ 75 V đến 1500 V (đối với DC một chiều). Quy chuẩn quy định chi tiết chỉ tiêu an toàn: điện trở cách điện tối thiểu ≥ 2 MΩ, độ bền điện môi chịu điện áp thử nghiệm 1000 V đến 3750 V AC trong 1 phút không phóng điện, giới hạn độ tăng nhiệt độ bề mặt bên ngoài, khả năng chống cháy nổ hạt nhựa (chịu nhiệt độ quả cầu thử nghiệm 125 độ C), và bảo vệ chống chạm vào bộ phận mang điện.',
        'loai_tru': 'Không áp dụng đối với thiết bị điện có điện áp danh định dưới 50V AC hoặc 75V DC, thiết bị dùng trong y tế, hoặc linh kiện điện tử rời chưa tạo thành sản phẩm gia dụng hoàn chỉnh.'
    },
    3: {
        'pham_vi': 'Áp dụng cho các thiết bị điện - điện tử gia dụng (điều hòa, máy giặt, bóng đèn LED, ấm đun nước). Quy chuẩn quy định giới hạn tương thích điện từ (EMC): điện áp nhiễu dẫn trên cổng nguồn AC dải tần 150 kHz đến 30 MHz (giới hạn từ 50 đến 66 dBμV đối với trị số trung bình), công suất nhiễu dải tần 30 MHz đến 300 MHz, và giới hạn nhiễu bức xạ không gian từ 30 MHz đến 1000 MHz.',
        'loai_tru': 'Không áp dụng đối với thiết bị phát sóng vô tuyến viễn thông chuyên dụng (như trạm gốc vô tuyến), thiết bị điện tử lắp trên phương tiện giao thông vận tải, hoặc hàng nhập khẩu phi thương mại cá nhân.'
    },
    4: {
        'pham_vi': 'Thiết bị chiếu sáng sử dụng công nghệ LED (bóng đèn LED balát liền, đèn đường LED, LED dây) có điện áp nguồn ≤ 250V AC. Quy chuẩn quy định chi tiết chỉ tiêu an toàn và tương thích điện từ: điện trở cách điện ≥ 2 MΩ, độ bền điện môi chịu áp 1500V AC trong 1 phút, nhiễu điện từ dẫn trên cổng nguồn dải tần 9 kHz đến 30 MHz, giới hạn dòng hài bậc cao (bậc 3, 5, 7, 9), và giới hạn an toàn quang sinh học (bức xạ ánh sáng xanh Blue Light đạt mức miễn trừ RG0 hoặc thấp hơn RG1).',
        'loai_tru': 'Không áp dụng đối với bóng đèn LED dùng trong màn hình hiển thị điện tử (tivi, điện thoại, máy tính), đèn LED y tế chuyên sâu, hoặc chip LED rời chưa tích hợp driver cấp nguồn.'
    },
    5: {
        'pham_vi': 'Công tắc, ổ cắm cố định/di động, phích cắm điện, áptômát (CB, MCB, RCCB, RCBO) có điện áp danh định không quá 440V và dòng điện danh định ≤ 125A. Quy chuẩn quy định chi tiết: lực cắm rút phích cắm khỏi ổ cắm (tối đa 40N đến 80N tùy loại), khả năng chịu nhiệt của vật liệu polyme cách điện (thử va đập viên bi thép ở nhiệt độ 125 độ C), khả năng chống cháy (thử nghiệm sợi dây nóng đỏ ở 650 độ C hoặc 850 độ C), dòng điện rò của áptômát chống rò RCD đạt ngưỡng tác động nhạy 15 mA đến 30 mA trong thời gian ngắt ≤ 0,04 giây.',
        'loai_tru': 'Không áp dụng đối với thiết bị đóng cắt công nghiệp điện áp cao trên 1000 V AC hoặc phụ kiện lắp đặt điện trên tàu bay, tàu thủy.'
    },
    6: {
        'pham_vi': 'Thiết bị đầu cuối viễn thông kết nối vào mạng di động công cộng mặt đất (GSM, WCDMA, LTE/4G, 5G NR) sử dụng anten tích hợp hoặc anten ngoài. Quy chuẩn quy định chi tiết chỉ tiêu kỹ thuật vô tuyến: sai số tần số phát ≤ ±0,1 ppm đối với đầu cuối cầm tay, giới hạn công suất phát cực đại (đối với LTE/5G đạt 23 dBm +2/-3 dB), giới hạn phát xạ tạp trong dải tần số từ 30 MHz đến 26 GHz (hoặc đến 40 GHz đối với 5G), mặt nạ phổ phát xạ vô tuyến (Spectrum Mask), và độ nhạy máy thu vô tuyến.',
        'loai_tru': 'Không áp dụng đối với các thiết bị thu phát vô tuyến phục vụ quốc phòng, an ninh hoặc các thiết bị chỉ thu không phát sóng di động (chỉ nhận tín hiệu GPS đơn thuần).'
    },
    7: {
        'pham_vi': 'Thiết bị máy tính (để bàn, laptop, tablet), thiết bị mạng gia dụng (router, switch, modem GPON), điện thoại IP. Quy chuẩn quy định giới hạn an toàn điện: điện trở cách điện ≥ 2 MΩ ở điện áp 500V DC, độ bền điện môi chịu điện áp thử nghiệm phóng điện 1500 V AC / 2500 V DC, giới hạn dòng điện rò chạm vỏ ≤ 0.25 mA đối với thiết bị cầm tay và ≤ 3.5 mA đối với thiết bị cố định, an toàn bức xạ laser nhóm Class 1 đối với cổng quang, và an toàn chống cháy lan đối với vỏ nhựa (đạt cấp chống cháy UL94 V-1 hoặc cao hơn).',
        'loai_tru': 'Không áp dụng đối với thiết bị CNTT sử dụng điện áp cực thấp an toàn (SELV < 60V DC hoặc < 42.4V AC peak) hoạt động bằng pin hoặc adapter rời mà bản thân adapter đó đã được chứng nhận riêng biệt.'
    },
    8: {
        'pham_vi': 'Áp dụng cho các sản phẩm dệt may sản xuất, nhập khẩu và kinh doanh tại Việt Nam. Quy chuẩn quy định hàm lượng tối đa cho phép của Formaldehyt tự do: Nhóm trẻ em < 36 tháng tuổi ≤ 30 mg/kg; nhóm tiếp xúc trực tiếp da ≤ 75 mg/kg; nhóm không tiếp xúc trực tiếp da ≤ 300 mg/kg. Giới hạn hàm lượng của 22 loại amin thơm độc hại chuyển hóa từ thuốc nhuộm Azo (như benzidine, o-toluidine) không được vượt quá 30 mg/kg cho mỗi loại amin thơm.',
        'loai_tru': 'Không áp dụng đối với sợi dệt thô chưa qua công đoạn xử lý nhuộm màu/in hoa, vải mộc chưa hoàn thiện hóa chất, hoặc sản phẩm dệt may quá cảnh/tạm nhập tái xuất.'
    },
    9: {
        'pham_vi': 'Hoạt động sản xuất, kinh doanh, sử dụng, bảo quản kho bãi và vận chuyển các hóa chất nguy hiểm (dễ cháy, ăn mòn, độc hại). Quy chuẩn quy định chi tiết: yêu cầu khoảng cách ly an toàn đối với kho hóa chất dễ cháy nổ, tường kho phải làm bằng vật liệu không cháy có giới hạn chịu lửa ≥ 2 giờ, sàn kho chống thấm hóa chất và có đê ngăn đọng tràn sự cố có dung tích chứa tối thiểu ≥ 110% thể tích của bồn chứa lớn nhất, lắp đặt hệ thống vòi rửa mắt khẩn cấp trong phạm vi di chuyển < 15 m từ vị trí có nguy cơ tiếp xúc hóa chất.',
        'loai_tru': 'Hóa chất là mẫu thí nghiệm nghiên cứu dung tích cực nhỏ (< 100 ml), hóa chất bảo vệ thực vật/phân bón nông nghiệp, hoặc hóa chất y tế/dược phẩm.'
    },
    10: {
        'pham_vi': 'Thuốc nổ công nghiệp (ANFO, nhũ tương), kíp nổ (điện, phi điện Nonel, điện tử), dây nổ, mồi nổ. Quy chuẩn quy định chi tiết: giới hạn độ nhạy va đập của thuốc nổ (tỷ lệ nổ ≤ 4% ở chiều cao rơi búa quy định), độ nhạy ma sát (tỷ lệ nổ ≤ 10%), độ ổn định hóa học chịu nhiệt độ cao 75 độ C trong 48 giờ không bị phân hủy tỏa nhiệt, tốc độ nổ định mức (m/s), và độ kín nước đối với thuốc nổ dùng dưới nước.',
        'loai_tru': 'Vật liệu nổ quân dụng dùng cho quốc phòng, an ninh, pháo hoa và pháo tín hiệu dân dụng.'
    },
    11: {
        'pham_vi': 'Xe lu, xe gạt, xe xúc, xe đào, xe nâng hàng dùng động cơ đốt trong có sức nâng > 1 tấn di chuyển trên đường bộ công cộng. Quy chuẩn quy định chi tiết: chiều rộng bao của xe không vượt quá 2,5 m, chiều cao không vượt quá 4,0 m, hiệu quả phanh chính đạt gia tốc chậm dần tối thiểu từ 2,5 m/s2 đến 4,0 m/s2 tùy nhóm xe, giới hạn độ ồn ngoài phát ra khi vận hành ≤ 110 dBA, độ khói khí thải động cơ diesel ≤ 50% HSU ở chế độ gia tốc tự do, và cabin bảo vệ chống lật ROPS/FOPS chịu lực tĩnh đạt tiêu chuẩn ISO 3471.',
        'loai_tru': 'Xe máy chuyên dùng phục vụ mục đích quốc phòng, an ninh, hoặc xe nâng hàng nâng hạ bằng tay kích thủy lực thủ công.'
    },
    12: {
        'pham_vi': 'Xăng không chì (RON 92, 95, 97), xăng sinh học (E5 RON 92, E10 RON 95), dầu diesel (DO 0.05S, DO 0.001S-V). Quy chuẩn quy định chi tiết giới hạn: hàm lượng lưu huỳnh đối với mức Euro 4 ≤ 50 mg/kg và mức Euro 5 ≤ 10 mg/kg, hàm lượng benzen tối đa ≤ 1,0% thể tích, hàm lượng chì trong xăng ≤ 0,013 g/L, trị số octan (RON) của xăng đạt đúng định mức công bố, và hàm lượng este metyl của axit béo (FAME) trong dầu diesel sinh học đạt 4% đến 5% thể tích.',
        'loai_tru': 'Dầu đốt lò công nghiệp FO, dầu hỏa thắp sáng KO, nhiên liệu máy bay hàng không Jet A-1.'
    },
    13: {
        'pham_vi': 'Mũ bảo hiểm nửa đầu, mũ 3/4, mũ cả đầu (Full-face). Quy chuẩn quy định chi tiết chỉ tiêu thử nghiệm cơ lý: gia tốc dội lại cực đại khi rơi tự do từ độ cao 1,3 m đến 1,8 m trên đe thép phẳng hoặc đe hình vòm không được vượt quá 150g (g: gia tốc trọng trường), độ bền đâm xuyên của vỏ mũ chống lại mũi đâm thép 3,0 kg rơi từ độ cao 1,0 m không được chạm vào mô hình đầu người thử nghiệm, góc nhìn hai bên tối thiểu đạt 105 độ, góc nhìn phía trên ≥ 7 độ và phía dưới ≥ 45 độ.',
        'loai_tru': 'Mũ bảo hiểm dùng cho vận động viên đua xe chuyên nghiệp tham gia các giải đấu quốc tế, mũ bảo hiểm xe đạp, mũ an toàn công nghiệp công nhân.'
    },
    14: {
        'pham_vi': 'Đồ chơi cho trẻ em dưới 14 tuổi. Quy chuẩn quy định chi tiết: giới hạn thôi nhiễm của 8 kim loại nặng độc hại (Chì ≤ 90 mg/kg, Cadimi ≤ 75 mg/kg, Thủy ngân ≤ 60 mg/kg, Selen ≤ 500 mg/kg, Crom ≤ 60 mg/kg, Asen ≤ 25 mg/kg, Antimon ≤ 60 mg/kg, Bari ≤ 1000 mg/kg), giới hạn hàm lượng các chất hóa dẻo Phthalate (DEHP, DBP, BBP, DINP, DIDP, DNOP) không vượt quá 0,1% khối lượng hạt nhựa, tốc độ cháy lan của đồ chơi dệt may/nhồi bông ≤ 30 mm/s, và nguồn điện dùng cho đồ chơi điện có điện áp danh định ≤ 24 V.',
        'loai_tru': 'Mô hình sưu tầm cho người lớn trên 14 tuổi, súng hơi nén khí hoặc cung tên thể thao lực kéo lớn, và thiết bị sân chơi công viên thương mại ngoài trời.'
    },
    15: {
        'pham_vi': 'Chai lọ nhựa PP/PE đựng nước, khay hộp nhựa PET/PS đựng thực phẩm, màng bọc thực phẩm PE/PVC. Quy chuẩn quy định mức giới hạn thôi nhiễm: cặn khô dung môi (thôi nhiễm cặn trong nước, axit axetic 4%, cồn 20%, heptan) không vượt quá 30 μg/ml (hoặc 30 mg/kg), giới hạn thôi nhiễm kim loại nặng (như Chì ≤ 1 μg/ml), hàm lượng monome dư thừa trong nhựa như vinyl clorua (đối với PVC) ≤ 1 mg/kg.',
        'loai_tru': 'Bao bì, dụng cụ tiếp xúc thực phẩm chế tạo từ cao su hoặc kim loại, màng nhựa bảo vệ dùng cho công nghiệp điện tử hoặc nông nghiệp.'
    },
    16: {
        'pham_vi': 'Núm vú giả, núm vú bình sữa trẻ em làm bằng cao su (silicon, latex), găng tay cao su chế biến thực phẩm, gioăng cao su của thiết bị gia dụng đun nấu. Quy chuẩn quy định chi tiết giới hạn thôi nhiễm: cặn khô dung môi thôi nhiễm (nước, axit axetic 4%, cồn 20%) ≤ 30 μg/ml, hàm lượng kẽm thôi nhiễm ≤ 15 μg/ml, giới hạn thôi nhiễm kim loại nặng độc hại (Chì ≤ 1 μg/ml), không phát hiện các chất phụ gia lưu hóa cao su độc hại (như các amin thơm tự do).',
        'loai_tru': 'Găng tay cao su cách điện an toàn lao động, săm lốp cao su xe cơ giới hoặc cao su kỹ thuật công nghiệp không tiếp xúc thực phẩm.'
    },
    17: {
        'pham_vi': 'Lon nhôm/sắt tráng vecni đựng đồ uống, nồi chảo ấm đun nước bằng inox, nhôm chống dính, bát đũa thìa kim loại. Quy chuẩn quy định chi tiết: giới hạn thôi nhiễm kim loại nặng độc hại (Chì ≤ 0,4 μg/ml, Cadimi ≤ 0,1 μg/ml, Antimon ≤ 0,05 μg/ml), độ bền thử nghiệm của lớp màng sơn vecni phủ bảo vệ bề mặt trong lòng lon kim loại (ngâm trong axit axetic 4% đun sôi 30 phút không bị bong tróc hay rỗ bề mặt).',
        'loai_tru': 'Vật liệu kim loại kết cấu xây dựng, vỏ máy móc linh kiện cơ khí, hoặc dụng cụ kim loại không tiếp xúc thực phẩm.'
    },
    18: {
        'pham_vi': 'Pin Lithium rời và Bộ pin Lithium (Lithium-ion, Lithium-polymer) dùng cho điện thoại di động, máy tính bảng, máy tính xách tay. Quy chuẩn quy định chi tiết các chỉ tiêu an toàn cơ lý và điện môi: thử nghiệm ngắn mạch ngoài ở nhiệt độ 55 độ C với điện trở mạch ngoài < 100 mΩ mà pin không cháy nổ, thử nghiệm rơi tự do từ độ cao 1,0 m xuống bề mặt bê tông, thử nghiệm sạc quá mức ở dòng điện gấp 2 lần dòng sạc định mức tối đa, thử nghiệm ép cơ học ở lực ép 13 kN ± 1 kN mà pin không bị rò rỉ hay bốc cháy.',
        'loai_tru': 'Pin Lithium lắp cố định trên xe máy điện, xe đạp điện hoặc ô tô điện, pin Nickel-Cadmium (Ni-Cd) hoặc các loại pin axit-chì thông thường.'
    },
    19: {
        'pham_vi': 'Thép không gỉ dạng tấm, lá, cuộn, dây cán nóng hoặc cán nguội (các mác phổ biến SUS 304, 304L, 316, 316L, 201, 430). Quy chuẩn quy định chi tiết giới hạn thành phần hóa học tối thiểu: hàm lượng Crom (Cr) đạt tối thiểu 10,5% khối lượng, hàm lượng Cacbon (C) đạt tối đa 1,2% khối lượng, hàm lượng Niken (Ni) tương ứng với từng mác thép để đảm bảo khả năng chống ăn mòn và độ bền cơ lý (độ bền kéo, giới hạn chảy, độ giãn dài khi đứt).',
        'loai_tru': 'Thép không gỉ dưới dạng phôi đúc dầm thô chưa qua cán, thép không gỉ nhập khẩu để chế tạo sản phẩm gia công xuất khẩu.'
    },
    20: {
        'pham_vi': 'Thiết bị Wi-Fi 2.4 GHz (802.11b/g/n), thiết bị Bluetooth (4.0/5.0/5.3), thiết bị Zigbee hoạt động ở băng tần 2,4 GHz. Quy chuẩn quy định chi tiết chỉ tiêu kỹ thuật vô tuyến: giới hạn công suất bức xạ đẳng hướng tương đương cực đại (EIRP) không vượt quá 100 mW (20 dBm) đối với Wi-Fi và Bluetooth thông thường, mật độ phổ công suất cực đại ≤ 10 mW/MHz, giới hạn phát xạ tạp trong dải tần số từ 30 MHz đến 12,75 GHz.',
        'loai_tru': 'Thiết bị vô tuyến chuyên dùng phục vụ quốc phòng, an ninh hoặc các thiết bị chỉ thu không phát sóng vô tuyến.'
    },
    21: {
        'pham_vi': 'Thiết bị Wi-Fi băng tần 5 GHz (802.11a/n/ac/ax - Wi-Fi 5, Wi-Fi 6) tích hợp trên Router, Access Point, laptop, điện thoại. Quy chuẩn quy định chi tiết chỉ tiêu kỹ thuật vô tuyến: hoạt động trong dải tần số 5150 MHz đến 5350 MHz và 5470 MHz đến 5725 MHz, giới hạn công suất phát EIRP tối đa không quá 200 mW (23 dBm) đối với sử dụng trong nhà và tối đa 1 W (30 dBm) đối với sử dụng ngoài trời, bắt buộc hỗ trợ tính năng chọn tần số động (DFS) và điều khiển công suất phát tự động (TPC) để tránh nhiễu hệ thống radar thời tiết.',
        'loai_tru': 'Radar thời tiết quốc gia, thiết bị vô tuyến cố định vệ tinh vi ba chuyên dụng.'
    },
    22: {
        'pham_vi': 'Thiết bị RFID LF/HF, đầu đọc thẻ RFID/NFC 13.56 MHz, sạc không dây, cảnh báo chống trộm vô tuyến cự ly ngắn. Quy chuẩn quy định chi tiết: giới hạn cường độ từ trường phát cực đại không vượt quá 42 dBμA/m đo ở khoảng cách 10 m đối với dải tần 13.56 MHz, giới hạn phát xạ tạp ngoài băng tại đầu nối anten ≤ -36 dBm, và độ ổn định tần số phát vô tuyến.',
        'loai_tru': 'Các thiết bị y tế cấy ghép điện tử trong cơ thể người sử dụng sóng vô tuyến chuyên dụng, thiết bị chỉ thu đơn thuần.'
    },
    23: {
        'pham_vi': 'Ti vi, màn hình máy tính, đầu đĩa DVD, loa vi tính, amply âm thanh, thiết bị đa phương tiện khác hoạt động ở điện áp ≤ 600V AC/DC. Quy chuẩn quy định giới hạn tương thích điện từ (EMC): giới hạn điện áp nhiễu dẫn trên cổng nguồn AC dải tần 150 kHz đến 30 MHz (trị số trung bình từ 46 đến 56 dBμV), giới hạn nhiễu bức xạ vỏ máy dải tần 30 MHz đến 6 GHz, và giới hạn điện áp nhiễu trên các cổng tín hiệu mạng Ethernet/viễn thông.',
        'loai_tru': 'Thiết bị vô tuyến viễn thông có chức năng phát sóng vô tuyến trực tiếp (áp dụng các quy chuẩn RF chuyên biệt), thiết bị y tế đa phương tiện.'
    },
    24: {
        'pham_vi': 'Mũ an toàn công nghiệp bằng nhựa HDPE, ABS, FRP dùng trong xây dựng, cơ khí, hầm lò, ngành điện lực. Quy chuẩn quy định chi tiết chỉ tiêu thử nghiệm cơ học: lực truyền tối đa lên mô hình đầu người khi quả nặng rơi tự do 5,0 kg từ độ cao 1,0 m xuống mũ không được vượt quá 5,0 kN, đai mũ không bị đứt hoặc tuột dưới lực kéo 150N đến 250N, khả năng chịu thử nghiệm đâm xuyên bằng mũi nhọn thép nặng 3,0 kg rơi tự do từ độ cao 1,0 m không chạm vào mô hình đầu người, và khả năng cách điện đối với mũ ngành điện lực ở điện áp thử nghiệm xoay chiều 1200V.',
        'loai_tru': 'Mũ bảo hiểm cho người đi mô tô xe máy (áp dụng QCVN 02:2021/BKHCN), mũ bảo hộ cho người leo núi thể thao hoặc mũ bảo hiểm xe đạp.'
    },
    25: {
        'pham_vi': 'Mắt kính lọc ánh sáng hàn bảo vệ mắt, mặt nạ hàn cầm tay, mũ hàn tự động tối (Auto-darkening) cho hàn hơi hoặc hàn hồ quang điện. Quy chuẩn quy định chi tiết: số thang bảo vệ của mắt kính lọc từ 1,2 đến 16 tương ứng với độ truyền sáng ở dải tia tử ngoại UV (200-313 nm) và dải bức xạ hồng ngoại IR, độ truyền sáng ở dải ánh sáng nhìn thấy đạt yêu cầu quang học Class 1 hoặc Class 2, khả năng chịu lực va đập cơ học của mắt kính (chống lại viên bi thép đường kính 6,0 mm bắn vào ở tốc độ 45 m/s mà kính không bị vỡ vụn).',
        'loai_tru': 'Kính râm mát thời trang chống nắng thông thường, kính mát thể thao dã ngoại không có chức năng lọc tia bức xạ hàn.'
    },
    26: {
        'pham_vi': 'Giày, ủng bảo hộ lao động bằng da hoặc vật liệu tổng hợp có lót mũi thép/composite. Quy chuẩn quy định chi tiết: đế giày chịu lực đâm xuyên tối thiểu 1100N, mũi giày bảo vệ chịu va đập với mức năng lượng 200 Joule, chống trơn trượt trên sàn gạch men và sàn thép có chất bôi trơn, khả năng chống điện giật hoặc chống tĩnh điện.',
        'loai_tru': 'Giày dép thời trang thông thường, giày thể thao du lịch, giày chuyên dùng cho vận động viên chuyên nghiệp, giày quân trang.'
    },
    27: {
        'pham_vi': 'Thiết bị bảo vệ đường hô hấp - Bộ lọc dùng trong mặt nạ phòng độc để chống hơi độc, khí độc hại. Quy chuẩn quy định chi tiết chỉ tiêu: hiệu suất lọc khí độc đối với các loại phin lọc (loại A, B, E, K), thời gian sử dụng có hiệu lực tối thiểu (thời gian phá hủy phin lọc khi tiếp xúc dòng khí độc ở nồng độ quy định), độ trở lực hít vào không quá 250 Pa và trở lực thở ra không quá 300 Pa ở lưu lượng dòng khí thử nghiệm 95 lít/phút.',
        'loai_tru': 'Khẩu trang y tế thông thường dùng chống bụi môi trường mỏng, thiết bị thở độc lập dùng bình khí nén cách ly SCBA của lính cứu hỏa.'
    },
    28: {
        'pham_vi': 'Găng tay cách điện dùng cho thợ điện hoặc người làm việc gần thiết bị mang điện. Quy chuẩn quy định chi tiết phân cấp cách điện: Cấp 00 (điện áp sử dụng ≤ 500V AC, áp thử nghiệm cách điện 2500V AC), Cấp 0 (≤ 1000V AC, áp thử 5000V AC), Cấp 1 (≤ 7500V AC, áp thử 10000V AC), Cấp 2 (≤ 17000V AC, áp thử 20000V AC), Cấp 3 (≤ 26500V AC, áp thử 30000V AC), Cấp 4 (≤ 36000V AC, áp thử 40000V AC). Dòng điện rò qua găng tay ở điện áp thử nghiệm cực đại không được vượt quá 2 mA đến 18 mA tùy theo cấp cách điện.',
        'loai_tru': 'Găng tay bảo hộ chống hóa chất hoặc găng tay y tế thông thường không có chức năng cách điện.'
    },
    29: {
        'pham_vi': 'Giày và ủng cách điện bằng da hoặc cao su cách điện chuyên dùng cho người vận hành thiết bị điện. Quy chuẩn quy định chi tiết phân cấp và thông số cách điện: Cấp 00 (sử dụng ở điện áp ≤ 500V AC, áp thử nghiệm cách điện 2500V AC), Cấp 0 (≤ 1000V AC, áp thử 5000V AC), Cấp 1 (≤ 7500V AC, áp thử 10000V AC), Cấp 2 (≤ 17000V AC, áp thử 20000V AC), Cấp 3 (≤ 26500V AC, áp thử 30000V AC), Cấp 4 (≤ 36000V AC, áp thử 40000V AC). Dòng điện rò qua giày ủng cách điện ở điện áp thử nghiệm không vượt quá 2 mA đến 10 mA.',
        'loai_tru': 'Giày ủng bảo hộ lao động thông thường có đế thép nhưng không cách điện (QCVN 08:2012/BLĐTBXH), giày ủng thời trang đi mưa thông thường.'
    },
    30: {
        'pham_vi': 'Giày bảo vệ (Ký hiệu P), giày công việc (Ký hiệu O) dùng trong môi trường có rủi ro cơ học trung bình. Quy chuẩn quy định chi tiết: đế giày chịu lực đâm xuyên tối thiểu 1100N, mũi giày bảo vệ (Ký hiệu P) chịu va đập với mức năng lượng 100 Joule (và chịu lực nén 10 kN), giày công việc (Ký hiệu O) không yêu cầu mũi thép nhưng phải đạt khả năng chống trượt ngã trên sàn gạch men tráng dung dịch natri lauryl sunfat hoặc sàn thép có glycerol.',
        'loai_tru': 'Giày an toàn lao động tải trọng nặng (Safety footwear - Ký hiệu S va đập 200 Joule và chịu lực nén 15 kN theo QCVN 08:2012/BLĐTBXH).'
    },
    31: {
        'pham_vi': 'Dây đai an toàn toàn thân, dây buộc hấp thụ năng lượng, hộp dây tự co hãm rơi, khóa trượt an toàn làm việc trên cao. Quy chuẩn quy định chi tiết thông số chịu lực cơ học: dây đai toàn thân và dây buộc phải chịu được lực kéo đứt tĩnh tối thiểu 15 kN (đối với vật liệu dệt) và 22 kN (đối với bộ phận kim loại), thử nghiệm rơi động (thử nghiệm rơi tự do với hình nộm nặng 100 kg từ độ cao quy định mà lực hãm rơi ngã cực đại tác động lên cơ thể không được vượt quá 6,0 kN và khoảng cách rơi tự do hãm lại tối đa ≤ 1,75 m).',
        'loai_tru': 'Dây chằng hàng cố định trên xe tải, lưới an toàn công trình xây dựng, thiết bị leo núi thể thao giải trí.'
    },
    32: {
        'pham_vi': 'Trang phục bảo hộ chống lửa, nhiệt bức xạ, nhiệt tiếp xúc, nhiệt đối lưu dùng cho công nhân lò luyện thép, đúc kim loại, lò hơi. Quy chuẩn quy định chi tiết: chỉ số truyền nhiệt bức xạ (RHTI 24) ở mật độ dòng nhiệt 20 kW/m2 phải đạt thời gian tối thiểu ≥ 9 giây, chỉ số truyền nhiệt tiếp xúc ở nhiệt độ 250 độ C đạt thời gian ≥ 5 giây, tính chống cháy (khi thử nghiệm ngọn lửa tiếp xúc trực tiếp bề mặt vải trong 10 giây, thời gian cháy tiếp tục và cháy âm ỉ sau khi tắt ngọn lửa phải ≤ 2 giây, không bị tạo lỗ thủng trên vải hay chảy giọt nhựa).',
        'loai_tru': 'Trang phục chữa cháy chuyên dụng của lực lượng cảnh sát PCCC, quần áo dệt may mặc lót thông dụng.'
    },
    33: {
        'pham_vi': 'Thang máy chở người, chở người kèm hàng trong nhà cao tầng, chung cư, khách sạn, bệnh viện. Quy chuẩn quy định chi tiết chỉ tiêu an toàn: bộ khống chế vượt tốc (Governor) phải tác động ngắt điện kích hoạt bộ hãm bảo hiểm cơ học bám ray cabin khi tốc độ cabin vượt quá 115% tốc độ định mức, khe hở giữa mép cabin và ngưỡng cửa tầng ≤ 35 mm, độ bền điện môi cách điện cuộn dây động cơ chịu điện áp thử nghiệm 1000V AC trong 1 phút, giảm chấn cabin đạt hành trình giảm tốc êm ái, bộ cứu hộ tự động ARD đưa cabin về tầng gần nhất khi mất điện lưới.',
        'loai_tru': 'Thang máy gia đình (áp dụng QCVN 32:2018/BLĐTBXH), vận thăng nâng vật liệu xây dựng tạm thời trong công trường công trình.'
    },
    34: {
        'pham_vi': 'Thang máy gia đình kiểu thủy lực, dẫn động cáp không phòng máy, trục vít dùng trong nhà biệt thự, nhà lô phố tư nhân. Quy chuẩn quy định các giới hạn thông số kỹ thuật đặc thù: tốc độ di chuyển định mức không vượt quá 0,4 m/s (đối với thang máy không có cửa cabin tốc độ ≤ 0,3 m/s), hành trình nâng tối đa không quá 15 m, diện tích sàn cabin hữu ích tối đa ≤ 1,6 m2, tải trọng định mức tối đa ≤ 400 kg.',
        'loai_tru': 'Thang máy chở khách thông thường trong các tòa nhà cao tầng thương mại, chung cư công cộng (áp dụng QCVN 02:2019/BLĐTBXH).'
    },
    35: {
        'pham_vi': 'Thang cuốn, băng tải chở người lắp đặt tại trung tâm thương mại, nhà ga, sân bay. Quy chuẩn quy định chi tiết chỉ tiêu an toàn vận hành: góc nghiêng thang cuốn tối đa không vượt quá 30 độ (hoặc tối đa 35 độ nếu chiều cao nâng ≤ 6m và tốc độ ≤ 0,5 m/s), góc nghiêng băng tải chở người tối đa 12 độ, tốc độ định mức tối đa của thang cuốn ≤ 0,75 m/s, cơ cấu hãm dừng khẩn cấp tự động ngắt điện khi xích kéo bị đứt, tấm lược cửa tầng phải có cảm biến tự ngắt khi bị kẹt vật cản.',
        'loai_tru': 'Băng tải công nghiệp dùng để vận chuyển hàng hóa, thùng hàng thuần túy không chở người.'
    },
    36: {
        'pham_vi': 'Nồi hơi công nghiệp (steam boilers), bình chịu áp lực có áp suất làm việc định mức p > 0,7 bar (như bồn chứa gas LPG, bình tích khí nén, bình ngưng tụ). Quy chuẩn quy định chi tiết: thử nghiệm áp suất thủy lực chịu đựng bằng 1,25 đến 1,5 lần áp suất thiết kế lớn nhất, bắt buộc lắp đặt tối thiểu 2 van an toàn độc lập (với công suất xả của van an toàn đảm bảo áp suất trong nồi hơi không vượt quá 1,1 lần áp suất làm việc định mức), trang bị áp kế đo áp suất có sai số lớp chính xác ≤ 1,5 hoặc ≤ 2,5.',
        'loai_tru': 'Bình chịu áp lực có dung tích chứa nhỏ dưới 25 lít và tích số áp suất nhân dung tích p.V ≤ 200 bar.lít.'
    },
    37: {
        'pham_vi': 'Hệ thống máy lạnh làm lạnh nhanh IQF, kho lạnh bảo quan nông thủy sản, hệ thống chiller điều hòa trung tâm sử dụng môi chất lạnh độc hại/dễ cháy (như Amoniac NH3, gas R22, R134a, R32, R410A). Quy chuẩn quy định chi tiết: thử nghiệm áp suất rò rỉ hệ thống đường ống và bình áp lực ở áp suất thử kín, giới hạn nồng độ rò rỉ môi chất trong không khí phòng máy lạnh, bắt buộc trang bị cảm biến rò rỉ liên động kích hoạt quạt thông gió sự cố có lưu lượng xả đạt định mức, van an toàn chống quá áp trên bình ngưng.',
        'loai_tru': 'Tủ lạnh gia đình, máy điều hòa không khí cục bộ gia dụng công suất lạnh nhỏ ≤ 12 kW (hoặc ≤ 45.000 BTU/h).'
    },
    38: {
        'pham_vi': 'Pa-lăng điện, pa-lăng xích kéo tay, tời kéo có tải trọng nâng từ 0,5 tấn trở lên, xe nâng dùng động cơ nâng hạ từ 1,0 tấn trở lên. Quy chuẩn quy định chi tiết: thử tải tĩnh ở mức 1,25 lần tải trọng thiết kế và thử tải động ở mức 1,1 lần tải trọng thiết kế, bộ giới hạn chiều cao nâng hạ tự động ngắt điện khi móc cẩu chạm giới hạn hành trình cách tang cuốn tối thiểu 0,05 m, hệ thống phanh hãm cơ học giữ tải trọng tự động bám khi mất điện.',
        'loai_tru': 'Thiết bị nâng thủ công kéo tay có tải trọng nâng nhỏ dưới 0,5 tấn, hoặc xe nâng tay thủy lực kéo đẩy thuần túy.'
    },
    39: {
        'pham_vi': 'Cần trục bánh lốp, bánh xích, cần trục tháp thi công xây dựng công trình, cần trục chân đế bốc xếp cảng biển. Quy chuẩn quy định chi tiết: thiết bị hạn chế mô men tải trọng (LMI) tự động cảnh báo và khóa chuyển động khi tải trọng nâng vượt quá 110% tải trọng cho phép ở bán kính tương ứng, độ ổn định chống lật ngang của cần trục tự hành khi thử tải tĩnh, phanh hãm nâng hạ và phanh quay toa đạt mô men phanh an toàn gấp 1,5 lần mô men tải định mức.',
        'loai_tru': 'Cầu trục và cổng trục di chuyển trên ray cố định nhà xưởng (áp dụng QCVN 30:2016/BLĐTBXH), thiết bị nâng quân sự.'
    },
    40: {
        'pham_vi': 'Cầu trục dầm đơn/dầm đôi trong nhà xưởng, cổng trục di chuyển trên ray bãi vật liệu, cổng trục container RTG/RMG tại cảng biển. Quy chuẩn quy định chi tiết: độ võng đàn hồi tối đa của dầm cầu trục dưới tải trọng định mức không vượt quá 1/700 đến 1/1000 khẩu độ dầm (L), thử tải tĩnh 125% và thử tải động 110%, giảm chấn hành trình di chuyển xe con và xe lớn chịu lực va đập đạt yêu cầu cơ học, hệ thống công tắc ngắt hành trình giới hạn cuối ray.',
        'loai_tru': 'Cần trục tháp di động, cần trục bánh lốp tự hành (QCVN 29:2016/BLĐTBXH), thiết bị nâng hạ thủ công dưới 0,5 tấn.'
    },
    41: {
        'pham_vi': 'Vận thăng lồng chở người và hàng, vận thăng bàn nâng chở hàng có/không kèm người dùng trong công trường công trình xây dựng. Quy chuẩn quy định chi tiết chỉ tiêu an toàn: bộ hãm phòng rơi bảo hiểm cơ học phải tự động kích hoạt khóa lồng nâng bám vào thanh ray tháp hướng dẫn khi tốc độ rơi vượt quá 1,15 lần tốc độ định mức (hoặc tốc độ rơi tự do đạt 0.4 m/s), công tắc giới hạn hành trình cuối đỉnh và cuối đáy tháp, độ bền cáp nâng đạt hệ số an toàn kéo đứt tối thiểu ≥ 8 đối với vận thăng chở người.',
        'loai_tru': 'Thang máy chở khách cố định trong tòa nhà (QCVN 02:2019/BLĐTBXH), máy tời vật liệu xây dựng quy mô nhỏ tời tay dưới 500 kg.'
    },
    42: {
        'pham_vi': 'Xe nâng hàng dùng động cơ đốt trong (diesel, xăng, gas LPG), xe nâng điện (Electric Forklift, Reach Truck) có tải trọng nâng ≥ 1,0 tấn. Quy chuẩn quy định chi tiết: hệ thống phanh di chuyển phải đảm bảo dừng xe nâng trong quãng đường phanh định mức ở tốc độ di chuyển tối đa, thử nghiệm độ ổn định chống lật ngang và lật dọc dưới tải trọng nâng cực đại ở độ dốc sàn quy định, mái che bảo vệ người lái (FOPS/ROPS) chịu được lực rơi vật nặng tĩnh theo tiêu chuẩn ISO 6055, trang bị còi báo lùi tự động kích hoạt liên động khi gạt cần lùi.',
        'loai_tru': 'Xe nâng tay thủy lực kéo đẩy bằng cơ tay thủ công (không động cơ), xe nâng hàng tải trọng nhỏ dưới 1,0 tấn.'
    },
    43: {
        'pham_vi': 'Sàn nâng người tự hành cần sên/cắt kéo (Boom lifts, Scissor lifts), sàn nâng treo thi công bao che tòa nhà (Gondola). Quy chuẩn quy định chi tiết chỉ tiêu an toàn: van khóa thủy lực bám chặt trên xi lanh nâng hạ ngăn sàn nâng sụt áp rơi tự do khi vỡ đường ống dầu, hệ thống hạ sàn nâng khẩn cấp bằng van xả tay thủ công khi mất điện/hỏng động cơ, cảm biến báo quá tải trọng nâng tự động khóa cơ cấu khi tải trọng vượt quá 110% định mức, và độ ổn định chống lật ở độ nghiêng sàn làm việc tối đa cho phép.',
        'loai_tru': 'Giàn giáo lắp dựng thi công thông thường không có cơ cấu chuyển động nâng hạ dùng điện/thủy lực.'
    },
    44: {
        'pham_vi': 'Pa-lăng cáp điện, pa-lăng xích điện treo cố định hoặc di chuyển trên dầm I có sức nâng từ 0,5 tấn trở lên. Quy chuẩn quy định chi tiết: thiết bị phanh hãm điện từ hoặc phanh cơ thủy lực bám tự động bám giữ tải trọng khi ngắt điện nguồn, bộ giới hạn hành trình nâng hạ tự động cắt nguồn động cơ khi móc cẩu đạt vị trí giới hạn cách tang cuốn ≤ 0,05 m, độ bền thử tải tĩnh 125% và thử tải động 110% tải định mức, xích nâng hoặc cáp nâng thép đạt hệ số an toàn kéo đứt tối thiểu ≥ 5.',
        'loai_tru': 'Pa-lăng kéo tay hoặc lắc tay thủ công di chuyển bằng sức người, pa-lăng điện gia dụng mini công suất nhỏ tải nâng < 500 kg.'
    }
}

wb = openpyxl.load_workbook(my_excel)
ws = wb['QCVN & TCVN liên quan']

# We need to find the rows where STT is 1 to 44
for r in range(2, ws.max_row + 1):
    stt_val = ws.cell(row=r, column=1).value
    try:
        stt_num = int(stt_val)
        if stt_num in updated_data:
            # Update columns 4 and 5 (index 4 and 5 in 1-based index)
            # Column 4: Phạm vi áp dụng chi tiết (QCVN)
            # Column 5: Đối tượng / Trường hợp loại trừ (QCVN)
            ws.cell(row=r, column=4).value = updated_data[stt_num]['pham_vi']
            ws.cell(row=r, column=5).value = updated_data[stt_num]['loai_tru']
            # Align and wrap text
            ws.cell(row=r, column=4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws.cell(row=r, column=5).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    except Exception as e:
        continue

wb.save(my_excel)
print("Successfully updated first 44 QCVN details in source Excel file!")
