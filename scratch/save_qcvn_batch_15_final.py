import os
import sys
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
txt_output_path = r"C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
txt_workspace_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"

sys.path.append(r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch')
from generate_standards_perfect_final_v9 import qcvn_data, details_data

qcvn_reviewed = {}

# Batch 1 (1-3)
qcvn_reviewed[1] = {
    "scope": "Quy định các mức giới hạn chỉ tiêu kỹ thuật và yêu cầu quản lý bắt buộc chứng nhận hợp quy (Phương thức 1, 5 hoặc 7) và công bố hợp quy cho 10 nhóm sản phẩm, hàng hóa vật liệu xây dựng sản xuất trong nước, nhập khẩu, lưu thông trên thị trường và sử dụng vào công trình xây dựng tại Việt Nam:\n1. Xi măng, phụ gia cho xi măng và bê tông.\n2. Cốt liệu cho bê tông và vữa (cát, đá dăm, sỏi).\n3. Gạch, đá ốp lát.\n4. Sứ vệ sinh.\n5. Kính xây dựng.\n6. Vật liệu xây (gạch nung, gạch không nung, gạch AAC).\n7. Vật liệu lợp (ngói nung, ngói bê tông, tấm lợp xi măng sợi).\n8. Thiết bị vệ sinh và đường ống cấp thoát nước (ống nhựa PVC-U, PP, PE, hố ga...).\n9. Vật liệu sơn, chống thấm và làm kín (Sơn tường nhũ tương, màng chống thấm bitum, vật liệu trám khe...).\n10. Các sản phẩm hàng hóa vật liệu xây dựng khác.",
    "excl": "• Vật liệu xây dựng tạm thời dùng cho công trình thi công chưa đưa vào vận hành thương mại.\n• Sản phẩm, hàng hóa vật liệu xây dựng nhập khẩu dưới dạng mẫu thử nghiệm, hàng triển lãm hội chợ, hàng quá cảnh, chuyển khẩu.\n• Sản phẩm phục vụ an ninh, quốc phòng.",
    "legal": "• Thông tư 04/2023/TT-BXD ngày 30/06/2023 ban hành QCVN 16:2023/BXD (Có hiệu lực từ 01/01/2024, thay thế QCVN 16:2019/BXD).\n• Luật Chất lượng sản phẩm, hàng hóa 2007; Luật Xây dựng 2014 (Sửa đổi 2020); Nghị định 09/2021/NĐ-CP."
}

qcvn_reviewed[2] = {
    "scope": "Quy định các yêu cầu an toàn điện (chống điện giật, nguy cơ cháy nổ, phát nhiệt quá ngưỡng, phát bức xạ) bắt buộc phải chứng nhận hợp quy và gắn dấu hợp quy (CR) cho 13 nhóm thiết bị điện - điện tử gia dụng có điện áp danh định từ 50V - 250V (AC) hoặc 75V - 1500V (DC):\n1. Dụng cụ điện đun nước nóng tức thời.\n2. Dụng cụ điện đun nước nóng có chứa nước.\n3. Dụng cụ điện làm khô tóc và tạo kiểu tóc.\n4. Bàn ủi điện.\n5. Lò vi sóng.\n6. Nồi cơm điện.\n7. Quạt điện gia dụng.\n8. Bếp điện.\n9. Dụng cụ điện đun chất lỏng (ấm đun nước, bình thủy điện).\n10. Dây cáp điện cách điện PVC.\n11. Dụng cụ đun nước nóng tích tụ.\n12. Máy sấy tay.\n13. Thiết bị gia nhiệt điện tử tương tự.",
    "excl": "• Thiết bị điện sử dụng chuyên dùng trên tàu thủy, máy bay, toa xe đường sắt.\n• Thiết bị điện sử dụng trong y tế (áp dụng quy chuẩn BYT).\n• Thiết bị điện công nghiệp có công suất lớn và điện áp vượt quá 250V gia dụng.\n• Linh kiện rời chưa hoàn chỉnh chưa tạo thành thiết bị hoàn chỉnh.",
    "legal": "• Thông tư 21/2009/TT-BKHCN ngày 30/09/2009 ban hành QCVN 4:2009/BKHCN.\n• Thông tư 27/2016/TT-BKHCN ngày 26/12/2016 ban hành Sửa đổi 1:2016 QCVN 4:2009/BKHCN.\n• Quyết định 2711/QĐ-BKHCN công bố Danh mục hàng hóa Nhóm 2 của BKHCN."
}

qcvn_reviewed[3] = {
    "scope": "Quy định giới hạn nhiễu phát xạ điện từ (Emissions) gây ra trên đường dây nguồn điện lưới và nhiễu bức xạ không gian, bảo đảm thiết bị điện tử khi hoạt động không gây can nhiễu sóng radio, truyền hình và hệ thống viễn thông lân cận. Áp dụng cho:\n1. Dụng cụ đun nước nóng tức thời.\n2. Điều hòa không khí gia dụng.\n3. Máy giặt gia dụng.\n4. Dụng cụ đun chất lỏng xách tay.\n5. Thiết bị chiếu sáng bằng công nghệ LED và đèn huỳnh quang.\n6. Bàn ủi điện.\n7. Máy hút bụi gia dụng.\n8. Máy xay, máy ép hoa quả điện.",
    "excl": "• Thiết bị phát sóng viễn thông cố định (áp dụng QCVN Bộ TTTT).\n• Thiết bị điện tử lắp đặt trên phương tiện giao thông vận tải ô tô, tàu hỏa.\n• Hàng hóa nhập khẩu phi thương mại, quà biếu cá nhân, hàng tạm nhập tái xuất.",
    "legal": "• Thông tư 11/2012/TT-BKHCN ngày 12/04/2012 ban hành QCVN 9:2012/BKHCN.\n• Thông tư 04/2018/TT-BKHCN ngày 15/05/2018 ban hành Sửa đổi 1:2018 QCVN 9:2012/BKHCN."
}

# Batch 2 (4-6)
qcvn_reviewed[4] = {
    "scope": "Quy định chỉ tiêu an toàn điện (chống giật, chịu nhiệt, độ bền cơ học), chỉ tiêu tương thích điện từ EMC (nhiễu phát xạ dải 150kHz - 300MHz, nhiễu sóng hài) và giới hạn quang sinh học (ánh sáng xanh) bắt buộc chứng nhận hợp quy cho các sản phẩm chiếu sáng LED:\n1. Bóng đèn LED có balát liền (Búp LED, Tuýp LED) chiếu sáng thông dụng.\n2. Đèn điện LED chiếu sáng đường phố, đường giao thông.\n3. Đèn điện LED chiếu sáng thông dụng cố định và di động.\n4. Đèn điện LED dải linh hoạt (LED dây).",
    "excl": "• Đèn LED hiển thị trong màn hình máy tính, ti vi, điện thoại.\n• Đèn LED chuyên dùng trong phòng thí nghiệm y tế, đèn LED chụp ảnh, đèn tín hiệu giao thông.\n• Linh kiện chip LED chưa đóng vỏ/mạch driver rời.",
    "legal": "• Thông tư ban hành QCVN 19:2025/BKHCN của Bộ Khoa học và Công nghệ (Thay thế QCVN 19:2019/BKHCN).\n• Quyết định 2711/QĐ-BKHCN công bố danh mục sản phẩm hàng hóa nhóm 2."
}

qcvn_reviewed[5] = {
    "scope": "Quy định an toàn bắt buộc chứng nhận hợp quy (CR) về chịu nhiệt, khả năng chống cháy nổ, chống điện giật và lực cắm/rút đối với các thiết bị đóng cắt và phụ kiện lắp đặt điện có điện áp danh định không quá 440V:\n1. Công tắc điện gia dụng.\n2. Ổ cắm điện cố định và ổ cắm kéo dài di động.\n3. Phích cắm điện.\n4. Áptômát (Cầu đao tự động CB, MCB, RCCB, RCBO bảo vệ chống rò điện).",
    "excl": "• Thiết bị đóng cắt trung thế và cao thế (> 1.000V) dùng cho trạm biến áp công nghiệp.\n• Linh kiện đóng cắt điện chuyên dùng trên tàu thủy, máy bay hay thiết bị quân sự.",
    "legal": "• Thông tư ban hành QCVN 25:2025/BKHCN của Bộ Khoa học và Công nghệ.\n• Quyết định công bố danh mục sản phẩm, hàng hóa Nhóm 2 của BKHCN."
}

qcvn_reviewed[6] = {
    "scope": "Quy định chỉ tiêu kỹ thuật vô tuyến (RF emission, công suất phát truyền dẫn, độ nhạy thu, phát xạ giả) bắt buộc chứng nhận hợp quy và công bố hợp quy cho các thiết bị đầu cuối thông tin di động mặt đất (4G LTE và 5G NR tại Việt Nam):\n1. Điện thoại di động thông minh (Smartphones), điện thoại phím bấm.\n2. Máy tính bảng (Tablets), máy tính xách tay (Laptops) có SIM 4G/5G.\n3. Bộ phát Wi-Fi di động từ SIM 4G/5G.\n4. Thiết bị IoT, thiết bị định vị GPS, đồng hồ thông minh có module di động.",
    "excl": "• Thiết bị điện thoại chỉ hỗ trợ mạng 2G GSM / 3G WCDMA (Đã dừng công nghệ cũ không cho phép nhập khẩu).\n• Thiết bị thu phát vô tuyến dùng trong an ninh quốc phòng.",
    "legal": "• Thông tư 04/2023/TT-BTTTT ngày 31/05/2023 ban hành QCVN 117:2023/BTTTT (Có hiệu lực từ 01/03/2024, thay thế QCVN 117:2020/BTTTT).\n• Quyết định công bố danh mục hàng hóa Nhóm 2 của Bộ TTTT."
}

# Batch 3 (7-9)
qcvn_reviewed[7] = {
    "scope": "Quy định các mức giới hạn chỉ tiêu an toàn điện (chống nguy cơ điện giật, chống nguồn năng lượng nguy hiểm), an toàn phát nhiệt cháy nổ, an toàn bức xạ laser/tử ngoại và an toàn cơ học bắt buộc phải chứng nhận hợp quy và công bố hợp quy (dán tem ICT) cho các sản phẩm:\n1. Máy tính để bàn (Desktop computers): Máy tính đồng bộ, máy tính All-in-One.\n2. Máy tính xách tay (Laptop, Notebooks) và Máy tính bảng (Tablets).\n3. Thiết bị đầu cuối mạng viễn thông gia dụng: Modem ADSL/GPON, Router Wi-Fi, Switch Ethernet, Router định tuyến, Bộ chuyển đổi quang điện, Gateway.\n4. Thiết bị điện thoại IP (IP Phone): Điện thoại để bàn kết nối mạng VoIP.\n5. Thiết bị Hội nghị truyền hình (Video conference terminals).\n6. Thiết bị lưu trữ dữ liệu mạng (NAS) và Máy chủ cỡ nhỏ (Entry-level servers).",
    "excl": "• Thiết bị công nghệ thông tin và viễn thông chuyên dùng trong hạ tầng mạng công cộng cốt lõi của các nhà mạng viễn thông.\n• Thiết bị CNTT chuyên dùng cho mục đích an ninh, quốc phòng.\n• Các thiết bị CNTT chỉ sử dụng nguồn điện áp siêu thấp an toàn (SELV có điện áp < 42.4V AC peak hoặc < 60V DC) không kết nối trực tiếp nguồn điện lưới 220V.\n• Thiết bị nhập khẩu dạng phi thương mại, hàng mẫu thử nghiệm phòng thí nghiệm, hàng trưng bày hội chợ.",
    "legal": "• Thông tư 24/2022/TT-BTTTT ngày 30/11/2022 ban hành QCVN 132:2022/BTTTT (Bắt buộc áp dụng từ 01/01/2024).\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 của Bộ TTTT."
}

qcvn_reviewed[8] = {
    "scope": "Quy định mức giới hạn tối đa cho phép đối với hàm lượng Formaldehyd và 22 loại Amin thơm chuyển hóa từ thuốc nhuộm Azo bắt buộc phải chứng nhận và công bố hợp quy (gắn dấu CR) trước khi lưu thông trên thị trường:\n1. Nhóm 1 - Sản phẩm dệt may cho trẻ em dưới 36 tháng tuổi (Quần áo sơ sinh, tã lót, chăn gối sơ sinh): Formaldehyd ≤ 30 mg/kg.\n2. Nhóm 2 - Sản phẩm dệt may tiếp xúc trực tiếp với da (Quần áo mặc lót, áo phông, ga trải giường, khăn mặt): Formaldehyd ≤ 75 mg/kg.\n3. Nhóm 3 - Sản phẩm dệt may không tiếp xúc trực tiếp với da (Áo khoác ngoài, rèm cửa, thảm bọc ghế): Formaldehyd ≤ 300 mg/kg.\n4. Đối với 22 loại Amin thơm chuyển hóa từ thuốc nhuộm Azo (Áp dụng chung cho cả 3 nhóm): Hàm lượng mỗi loại Amin thơm ≤ 30 mg/kg.",
    "excl": "• Sợi dệt thô, vải mộc chưa qua xử lý nhuộm màu hoặc hoàn thiện hóa chất.\n• Sản phẩm dệt may tạm nhập tái xuất, hàng quá cảnh.\n• Trang phục dệt may chuyên dùng cho lực lượng an ninh, quốc phòng.\n• Hàng dệt may là hành lý cá nhân nhập khẩu trong định mức miễn thuế, hàng mẫu thử nghiệm.",
    "legal": "• Thông tư 23/2017/TT-BCT ngày 23/10/2017 ban hành QCVN 01:2017/BCT (Có hiệu lực từ 01/01/2019).\n• Thông tư sửa đổi 1:2026/TT-BCT về quy trình kiểm tra nhà nước và công bố hợp quy dệt may."
}

qcvn_reviewed[9] = {
    "scope": "Quy định các yêu cầu kỹ thuật an toàn bắt buộc trong sản xuất, kinh doanh, sử dụng, bảo quản kho bãi và vận chuyển các hóa chất nguy hiểm:\n1. Phân loại GHS và Phiếu an toàn hóa chất (MSDS): Lập MSDS đầy đủ 16 mục bằng tiếng Việt và dán nhãn hóa chất cảnh báo có hình đồ nguy hiểm GHS.\n2. Yêu cầu Thiết kế Kho chứa: Kho làm bằng vật liệu không cháy, tường chịu lửa ≥ 2.0 giờ, sàn chống thấm hóa chất và có đê thu gom hóa chất đọng tràn sự cố có dung tích tối thiểu ≥ 110% thể tích bồn chứa lớn nhất.\n3. Trang bị An toàn Khẩn cấp: Lắp đặt Vòi rửa mắt khẩn cấp và vòi tắm cứu hộ với khoảng cách di chuyển từ vị trí làm việc đến vòi cứu hộ < 15 mét. Trang bị bảo hộ cá nhân (mặt nạ phòng độc, quần áo chống hóa chất).\n4. Quy định Xếp dỡ: Không xếp chung các hóa chất phản ứng mãnh liệt với nhau (axit đậm đặc với kiềm, chất oxy hóa với chất dễ cháy).",
    "excl": "• Hóa chất làm nguyên liệu sản xuất thuốc chữa bệnh, dược phẩm (áp dụng quy chuẩn BYT).\n• Hóa chất bảo vệ thực vật, phân bón hóa học (áp dụng quy chuẩn Bộ NN&PTNT).\n• Vật liệu nổ công nghiệp (áp dụng QCVN 12-1 đến 12-31 của BCT).\n• Hóa chất phục vụ an ninh, quốc phòng.\n• Hóa chất mẫu nhỏ < 100ml trong phòng thí nghiệm trường học.",
    "legal": "• Thông tư 48/2020/TT-BCT ngày 31/12/2020 ban hành QCVN 05A:2020/BCT (Có hiệu lực từ 01/01/2022).\n• Thông tư ban hành Sửa đổi 1:2024 QCVN 05A:2020/BCT cập nhật phân loại GHS và tiêu chuẩn đê chứa."
}

# Batch 4 (10-12)
qcvn_reviewed[10] = {
    "scope": "Quy định các yêu cầu an toàn kỹ thuật nghiêm ngặt về chỉ tiêu nổ, độ nhạy va đập, độ nhạy ma sát, tính ổn định hóa học, khả năng chịu nước và thử nghiệm an toàn cháy nổ trong sản xuất, nhập khẩu, bảo quản, vận chuyển và sử dụng toàn bộ danh mục vật liệu nổ công nghiệp:\n1. Thuốc nổ công nghiệp: Thuốc nổ Anfo, thuốc nổ nhũ tương, thuốc nổ dẻo, thuốc nổ bột amonit.\n2. Kíp nổ: Kíp nổ điện, kíp nổ vi sai phi điện (Nonel), kíp nổ điện tử.\n3. Phụ kiện nổ: Mồi nổ tăng cường (Booster), dây nổ chịu nước, dây cháy chậm.",
    "excl": "• Vật liệu nổ quân sự, vũ khí đạn dược phục vụ trực tiếp cho quốc phòng và an ninh.\n• Pháo hoa, pháo tín hiệu cứu hộ (áp dụng quy chuẩn an toàn riêng của Bộ Công an).",
    "legal": "• Bộ Thông tư của Bộ Công Thương ban hành các QCVN từ QCVN 12-1:2021/BCT đến QCVN 12-31:2024/BCT.\n• Luật Quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ 2017 (sửa đổi 2024); Nghị định 71/2018/NĐ-CP."
}

qcvn_reviewed[11] = {
    "scope": "Quy định các yêu cầu an toàn kỹ thuật (hệ thống phanh, hệ thống lái, khung gầm, cabin bảo vệ, cơ cấu nâng hạ xếp dỡ) và chỉ tiêu bảo vệ môi trường (nồng độ khí thải CO, HC, khói đen, độ ồn ngoài) bắt buộc kiểm định chứng nhận hợp quy khi nhập khẩu hoặc sản xuất lắp ráp xe máy chuyên dùng:\n1. Xe máy thi công công trình đường bộ: Xe lu, xe gạt, xe xúc lật, xe đào dầm, xe trải bê tông nhựa.\n2. Xe máy nâng xếp dỡ công nghiệp: Xe nâng hàng dùng động cơ diesel/LPG có sức nâng > 1.0 tấn, xe cẩu bánh lốp, xe cẩu bánh xích.\n3. Xe máy chuyên dùng nông nghiệp và lâm nghiệp: Xe máy kéo, xe gặt đầm liên hợp.",
    "excl": "• Xe máy chuyên dùng phục vụ mục đích quân sự, quốc phòng của Bộ Quốc phòng.\n• Xe máy chuyên dùng chỉ hoạt động nội bộ trong khuôn viên hẹp nhà xưởng không di chuyển ra đường giao thông công cộng.",
    "legal": "• Thông tư ban hành QCVN 13:2024/BGTVT của Bộ trưởng Bộ Giao thông vận tải (Bắt buộc áp dụng từ 2024).\n• Luật Giao thông đường bộ 2008 và Luật Trật tự, an toàn giao thông đường bộ 2024."
}

qcvn_reviewed[12] = {
    "scope": "Quy định mức giới hạn các chỉ tiêu chất lượng kỹ thuật, an toàn hóa lý và bảo vệ môi trường bắt buộc chứng nhận hợp quy (CR) trước khi thông quan nhập khẩu hoặc xuất xưởng pha chế kinh doanh trên thị trường Việt Nam cho các loại nhiên liệu động cơ:\n1. Xăng không chì (Xăng RON 92, RON 95, RON 97 tuân thủ mức chất lượng Euro 3, Euro 4, Euro 5).\n2. Xăng sinh học (Xăng E5 RON 92, Xăng E10 RON 95 phối trộn Ethanol sinh học).\n3. Nhiên liệu điêzen (Dầu DO 0.05S, DO 0.001S-V dùng cho động cơ ô tô).\n4. Nhiên liệu sinh học gốc (Ethanol nhiên liệu biến tính E100, Nhiên liệu điêzen sinh học B100).",
    "excl": "• Dầu nhiên liệu đốt lò công nghiệp heavy fuel oil (Dầu FO).\n• Dầu hỏa thắp sáng (Dầu KO), nhiên liệu hàng không (Jet A-1).\n• Mẫu nhiên liệu nhập khẩu phục vụ nghiên cứu thí nghiệm trong phòng LAB.",
    "legal": "• Thông tư 16/2022/TT-BKHCN ngày 30/12/2022 ban hành QCVN 1:2022/BKHCN (Thay thế QCVN 1:2015/BKHCN).\n• Quyết định 49/2011/QĐ-TTg của Thủ tướng Chính phủ về lộ trình áp dụng tiêu chuẩn khí thải Euro 4, Euro 5."
}

# Batch 5 (13-15)
qcvn_reviewed[13] = {
    "scope": "Quy định chỉ tiêu an toàn bắt buộc chứng nhận hợp quy (Phương thức 1 hoặc Phương thức 5) và công bố hợp quy (dán tem CR) trước khi thông quan nhập khẩu hoặc sản xuất lưu thông đối với mũ bảo hiểm cho người đi mô tô, xe máy:\n1. Mũ bảo hiểm che nửa đầu (Half-face helmet).\n2. Mũ bảo hiểm che cả đầu và tai (Open-face 3/4 helmet).\n3. Mũ bảo hiểm che cả đầu, tai và cằm (Full-face helmet).",
    "excl": "• Mũ an toàn công nghiệp công nhân xây dựng (QCVN 06:2012/BLĐTBXH).\n• Mũ bảo hiểm chuyên dùng cho vận động viên thể thao đua xe chuyên nghiệp, mũ chữa cháy PCCC.\n• Mũ bảo hiểm cho người đi xe đạp.",
    "legal": "• Thông tư 04/2021/TT-BKHCN ngày 15/06/2021 ban hành QCVN 2:2021/BKHCN (Thay thế QCVN 2:2008/BKHCN).\n• Nghị định 100/2019/NĐ-CP (Sửa đổi bởi Nghị định 123/2021/NĐ-CP) về xử phạt vi phạm giao thông."
}

qcvn_reviewed[14] = {
    "scope": "Quy định các yêu cầu an toàn cơ lý (chống sắc nhọn, chống mảnh vỡ gây nghẹt thở), tính cháy (tốc độ cháy lan ≤ 30 mm/s), mức giới hạn thôi nhiễm kim loại nặng và hợp chất Phthalate bắt buộc chứng nhận hợp quy (dán tem CR) cho đồ chơi trẻ em dưới 14 tuổi:\n1. Đồ chơi nhựa (nhựa đúc, nhựa thổi, nhựa dẻo).\n2. Đồ chơi gỗ, đồ chơi giấy, đồ chơi dệt may nhồi bông.\n3. Đồ chơi dùng pin/điện áp siêu thấp (≤ 24V).\n4. Đồ chơi vận động di chuyển (xe chòi chân, xe đạp trẻ em).",
    "excl": "• Thiết bị sân chơi công cộng thương mại (cầu trượt công viên, xích đu lớn).\n• Mô hình sưu tầm cho người lớn (> 14 tuổi).\n• Đồ chơi dùng pin có điện áp danh định > 24V.\n• Súng hơi, thiết bị thể thao trẻ em.",
    "legal": "• Thông tư 09/2019/TT-BKHCN ngày 30/09/2019 ban hành QCVN 3:2019/BKHCN (Thay thế QCVN 3:2009/BKHCN).\n• Quyết định 2711/QĐ-BKHCN công bố danh mục hàng hóa Nhóm 2."
}

qcvn_reviewed[15] = {
    "scope": "Quy định chỉ tiêu an toàn vệ sinh thực phẩm, giới hạn độ thôi nhiễm kim loại nặng và cặn khô dung môi bắt buộc tự công bố sản phẩm/đăng ký bản công bố hợp quy đối với bao bì, dụng cụ chứa đựng tiếp xúc trực tiếp thực phẩm chế tạo từ chất dẻo nhựa tổng hợp:\n1. Chai lọ, hộp nhựa PE, PP đựng nước uống, sữa, dầu ăn.\n2. Khay nhựa, bát đĩa nhựa PET, PS, PVC dùng cho thực phẩm.\n3. Màng bọc thực phẩm PE, PVC.\n4. Túi ni lông nhựa tiếp xúc thực phẩm.",
    "excl": "• Bao bì, dụng cụ tiếp xúc thực phẩm bằng cao su (QCVN 12-2) hoặc kim loại (QCVN 12-3).\n• Màng nhựa bao gói linh kiện điện tử, thùng nhựa công nghiệp không dùng đựng thực phẩm.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-1:2011/BYT.\n• Luật An toàn thực phẩm 2010 và Nghị định 15/2018/NĐ-CP."
}

# Batch 6 (16-18)
qcvn_reviewed[16] = {
    "scope": "Quy định các mức giới hạn an toàn vệ sinh thực phẩm, giới hạn thôi nhiễm hóa chất lưu hóa, kim loại nặng độc hại đối với bao bì, dụng cụ chứa đựng tiếp xúc trực tiếp thực phẩm chế tạo từ cao su tự nhiên hoặc cao su tổng hợp:\n1. Núm vú giả, núm vú bình sữa trẻ em làm bằng cao su (Silicon, Latex).\n2. Găng tay cao su dùng trong chế biến thực phẩm.\n3. Gioăng cao su (gasket), vòng đệm cao su của nồi áp suất, bình giữ nhiệt, máy xay sinh tố, hộp đựng thực phẩm.\n4. Ống dẫn cao su dùng cho thiết bị chế biến thực phẩm.",
    "excl": "• Bao bì, dụng cụ tiếp xúc thực phẩm bằng nhựa tổng hợp (QCVN 12-1) hoặc kim loại (QCVN 12-3).\n• Găng tay cao su cách điện an toàn lao động (QCVN 24:2014/BLĐTBXH).\n• Lốp xe, săm xe giao thông, sản phẩm cao su kỹ thuật công nghiệp.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-2:2011/BYT.\n• Luật An toàn thực phẩm 2010 và Nghị định 15/2018/NĐ-CP."
}

qcvn_reviewed[17] = {
    "scope": "Quy định mức giới hạn thôi nhiễm các kim loại nặng độc hại (Chì, Cadimi, Arsen) và độ bền của lớp sơn vecni phủ bảo vệ nội màng đối với bao bì, dụng cụ đun nấu chứa đựng tiếp xúc trực tiếp thực phẩm chế tạo từ kim loại và hợp kim:\n1. Lon kim loại, hộp thiếc tráng vecni đựng đồ hộp thực phẩm, nước giải khát, sữa bột.\n2. Nồi, chảo, ấm đun nước bằng inox (Inox 304, 316), nhôm, hợp kim nhôm tráng men/chống dính.\n3. Bát, đĩa, thìa, dĩa, đũa bằng kim loại tiếp xúc thực phẩm.\n4. Thùng chứa, téc chứa bằng inox dùng trong chế biến thực phẩm công nghiệp.",
    "excl": "• Vật liệu xây dựng bằng kim loại (QCVN 16:2023/BXD).\n• Kim loại dùng làm vỏ linh kiện điện tử, dây cáp điện.\n• Thiết bị kim loại không tiếp xúc trực tiếp với thực phẩm.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-3:2011/BYT.\n• Luật An toàn thực phẩm 2010 và Nghị định 15/2018/NĐ-CP."
}

qcvn_reviewed[18] = {
    "scope": "Quy định chỉ tiêu an toàn điện, an toàn hóa lý (chống quá sạc, chống ngắn mạch ngoài, chống quá nhiệt cháy nổ, chống rơi va đập, chống va đập áp suất thấp) bắt buộc phải chứng nhận hợp quy và công bố hợp quy (dán tem ICT) cho các sản phẩm Pin Lithium:\n1. Pin Lithium rời và Bộ pin Lithium (Lithium-ion, Lithium-polymer) dùng cho điện thoại di động cầm tay.\n2. Pin Lithium dùng cho máy tính bảng (Tablets).\n3. Pin Lithium dùng cho máy tính xách tay (Laptops, Notebooks).",
    "excl": "• Pin Lithium tích hợp dùng cho xe điện (ô ô điện, xe máy điện, xe đạp điện - áp dụng quy chuẩn Bộ Giao thông vận tải).\n• Pin Lithium công nghiệp dung lượng lớn dùng cho hệ thống lưu trữ điện mặt trời (ESS), UPS công nghiệp cố định.\n• Pin Nickel-Cadmium (Ni-Cd), Pin Nickel-Metal Hydride (Ni-MH), Pin kiềm chì thông thường.",
    "legal": "• Thông tư 11/2020/TT-BTTTT ngày 14/05/2020 ban hành QCVN 101:2020/BTTTT (Có hiệu lực từ 01/07/2021).\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 thuộc Bộ TTTT."
}

# Batch 7 (19-21)
qcvn_reviewed[19] = {
    "scope": "Quy định mức giới hạn hàm lượng thành phần hóa học (Crom, Niken, Cacbon) và yêu cầu quản lý bắt buộc chứng nhận hợp quy (Phương thức 1, 5 hoặc 7) và công bố hợp quy (dán tem CR) cho sản phẩm thép không gỉ (Inox) nhập khẩu, sản xuất trong nước và lưu thông trên thị trường:\n1. Thép không gỉ dạng tấm, lá, dải cán nóng hoặc cán nguội.\n2. Thép không gỉ dạng cuộn, thanh, que, dây.\n3. Thép không gỉ các mác phổ biến: Inox 304, 304L, 316, 316L, 201, 430, 410.",
    "excl": "• Thép không gỉ dưới dạng phôi đúc dầm thô chưa cán mỏng.\n• Thép không gỉ nhập khẩu để chế tạo sản phẩm xuất khẩu, hàng quá cảnh.\n• Thép hợp kim chuyên dùng chế tạo khí tài quân sự quốc phòng.",
    "legal": "• Thông tư 08/2019/TT-BKHCN ngày 25/09/2019 ban hành QCVN 20:2019/BKHCN.\n• Thông tư 09/2021/TT-BKHCN ban hành Sửa đổi 1:2021 QCVN 20:2019/BKHCN."
}

qcvn_reviewed[20] = {
    "scope": "Quy định chỉ tiêu kỹ thuật vô tuyến (dải tần hoạt động, công suất phát bức xạ, mật độ phổ công suất, phát xạ giả) bắt buộc chứng nhận hợp quy và công bố hợp quy cho thiết bị vô tuyến phát đường rộng dải tần 2.4 GHz:\n1. Thiết bị truy nhập vô tuyến Wi-Fi 2.4 GHz (Wi-Fi 802.11b/g/n) trên Router, Access Point.\n2. Thiết bị phát sóng Bluetooth (Bluetooth 4.0, 5.0, BLE).\n3. Thiết bị vô tuyến Zigbee, điều khiển từ xa dùng băng tần 2.4 GHz.",
    "excl": "• Thiết bị phát sóng vô tuyến viễn thông chuyên dùng của nhà mạng băng tần rộng riêng biệt.\n• Thiết bị vô tuyến phục vụ mục đích an ninh quốc phòng.\n• Thiết bị thu đơn thuần không có chức năng phát sóng.",
    "legal": "• Thông tư 11/2020/TT-BTTTT ngày 14/05/2020 ban hành QCVN 54:2020/BTTTT.\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 thuộc Bộ TTTT."
}

qcvn_reviewed[21] = {
    "scope": "Quy định chỉ tiêu an toàn bức xạ vô tuyến và kỹ thuật quản lý tần số (tính năng tự chọn tần số DFS, điều khiển công suất phát TPC) bắt buộc chứng nhận hợp quy đối với thiết bị truy nhập vô tuyến băng tần 5 GHz:\n1. Thiết bị Wi-Fi băng tần 5 GHz (Wi-Fi 802.11a/n/ac/ax - Wi-Fi 5, Wi-Fi 6) tích hợp trên Router, Access Point.\n2. Máy tính, điện thoại thông minh có kết nối Wi-Fi 5 GHz.\n3. Bộ truyền dẫn vô tuyến dữ liệu tốc độ cao băng tần 5 GHz.",
    "excl": "• Rada vô tuyến thời tiết, rada hàng hải chuyên dụng.\n• Thiết bị viễn thông cố định vệ tinh.\n• Thiết bị vô tuyến chuyên dùng quốc phòng an ninh.",
    "legal": "• Thông tư 08/2021/TT-BTTTT ngày 14/10/2021 ban hành QCVN 65:2021/BTTTT.\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 thuộc Bộ TTTT."
}

# Batch 8 (22-24)
qcvn_reviewed[22] = {
    "scope": "Quy định các chỉ tiêu kỹ thuật vô tuyến (cường độ từ trường phát cực đại, phát xạ giả ngoài băng, độ ổn định tần số) bắt buộc chứng nhận hợp quy và công bố hợp quy cho thiết bị vô tuyến cự ly ngắn phát sóng trong dải tần 9 kHz đến 25 MHz:\n1. Thiết bị nhận dạng tần số vô tuyến RFID dải tần LF/HF (thẻ từ RFID, đầu đọc thẻ RFID 13.56 MHz).\n2. Thiết bị giao tiếp tầm ngắn NFC (Near Field Communication) tích hợp trên điện thoại, máy quẹt thẻ POS.\n3. Hệ thống sạc không dây không tiếp xúc (Wireless power transfer).\n4. Thiết bị cảnh báo chống trộm vô tuyến cự ly ngắn.",
    "excl": "• Thiết bị y tế cấy ghép trong cơ thể phát sóng vô tuyến.\n• Thiết bị thu vô tuyến đơn thuần không phát sóng.\n• Thiết bị vô tuyến chuyên dùng quốc phòng, an ninh.",
    "legal": "• Thông tư 04/2023/TT-BTTTT ngày 31/05/2023 ban hành QCVN 55:2023/BTTTT.\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 thuộc Bộ TTTT."
}

qcvn_reviewed[23] = {
    "scope": "Quy định mức giới hạn nhiễu phát xạ dẫn trên cổng nguồn điện AC, cổng mạng viễn thông/Ethernet và nhiễu bức xạ không gian bắt buộc công bố hợp quy (dán tem ICT) cho các thiết bị đa phương tiện (Multimedia equipment):\n1. Ti vi (Televisions), màn hình máy tính (Monitors).\n2. Đầu đĩa DVD/Blu-ray, bộ giải mã truyền hình (Set-top box), loa vi tính, amply âm thanh.\n3. Máy thu thanh radio, thiết bị ghi âm kỹ thuật số.\n4. Thiết bị điều khiển chiếu sáng sân khấu/điện ảnh chuyên dụng.",
    "excl": "• Thiết bị phát sóng vô tuyến viễn thông chuyên dụng (áp dụng QCVN chuyên ngành vô tuyến).\n• Thiết bị đa phương tiện dùng trong xe ô tô (áp dụng quy chuẩn BGTVT).\n• Thiết bị y tế đa phương tiện.",
    "legal": "• Thông tư 15/2018/TT-BTTTT ngày 15/11/2018 ban hành QCVN 118:2018/BTTTT.\n• Thông tư 02/2024/TT-BTTTT ban hành Danh mục sản phẩm hàng hóa Nhóm 2 thuộc Bộ TTTT."
}

qcvn_reviewed[24] = {
    "scope": "Quy định các chỉ tiêu an toàn cơ học (hấp thụ va đập, đâm xuyên), khả năng chống cháy, chống văng bắn kim loại nóng chảy và chống điện giật bắt buộc phải chứng nhận hợp quy (CR) trước khi lưu thông trên thị trường đối với mũ an toàn công nghiệp:\n1. Mũ an toàn công nghiệp nhựa HDPE, ABS, FRP dùng cho công nhân xây dựng, cơ khí.\n2. Mũ an toàn cho công nhân ngành điện lực (có khả năng cách điện).\n3. Mũ an toàn cho công nhân khai thác mỏ hầm lò (tích hợp gá lắp đèn thợ mỏ).",
    "excl": "• Mũ bảo hiểm cho người đi mô tô xe máy (QCVN 2:2021/BKHCN).\n• Mũ chữa cháy chuyên dùng của lực lượng PCCC (Bộ Công an).\n• Mũ bảo hiểm thể thao, mũ bảo hiểm leo núi.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 06:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015 và Nghị định 44/2016/NĐ-CP."
}

# Batch 9 (25-27)
qcvn_reviewed[25] = {
    "scope": "Quy định các yêu cầu an toàn quang học (độ truyền ánh sáng, số thang bảo vệ lọc bức xạ tử ngoại UV/hồng ngoại IR), an toàn cơ học (khả năng va đập, chống mảnh vỡ) bắt buộc chứng nhận hợp quy (CR) cho kính bảo vệ mắt dùng cho thợ hàn:\n1. Kính bảo vệ mắt dạng đeo có gọng dùng cho thợ hàn hơi, hàn cắt oxy-acetylen.\n2. Mặt nạ hàn cầm tay, mũ bảo vệ đầu tích hợp kính hàn tự động làm tối (Auto-darkening welding helmet) dùng cho hàn hồ quang điện.",
    "excl": "• Kính mát thời trang chống nắng thông thường.\n• Kính bảo hộ lao động thông thường không có chức năng lọc tia bức xạ hàn.\n• Kính mắt y tế sửa tật khúc xạ.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 07:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015 và Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[26] = {
    "scope": "Quy định các chỉ tiêu an toàn cơ học (chịu lực nén mũi giày, chống đâm xuyên lót đế), chống trơn trượt, chống thấm nước, khả năng chống điện giật hoặc chống tĩnh điện bắt buộc chứng nhận hợp quy (CR) cho giày bảo hộ lao động:\n1. Giày, ủng bảo hộ lao động bằng da hoặc vật liệu tổng hợp có lót mũi thép/composite.\n2. Ủng bảo hộ lao động bằng cao su hoặc polyme đúc nguyên khối.\n3. Giày bảo hộ cách điện chuyên dùng cho thợ điện.",
    "excl": "• Giày dép thời trang thông thường, giày thể thao du lịch.\n• Giày chuyên dùng cho vận động viên thể thao chuyên nghiệp.\n• Giày quân trang của lực lượng an ninh quốc phòng.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 08:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015 và Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[27] = {
    "scope": "Quy định chỉ tiêu hiệu suất lọc bụi hạt, thời gian có hiệu lực lọc hơi khí độc nguy hiểm (axit, clo, amoniac, hơi hữu cơ), độ trở lực hít vào/thở ra bắt buộc chứng nhận hợp quy (CR) cho các bộ lọc phòng độc:\n1. Phin lọc hơi khí độc (Gas filters) lắp cho bán mặt nạ/mặt nạ phòng độc (Phin lọc Loại A, B, E, K).\n2. Phin lọc hạt bụi độc hại (Particle filters Loại P1, P2, P3).\n3. Phin lọc kết hợp hơi khí độc và hạt bụi độc (Combined filters).",
    "excl": "• Khẩu trang y tế thông thường dùng chống bụi môi trường mỏng.\n• Thiết bị thở tự do dùng bình khí nén cách ly SCBA của thợ lặn hoặc thợ chữa cháy PCCC.\n• Bộ lọc dùng cho mục đích phòng hóa quân sự.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 10:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015 và Nghị định 44/2016/NĐ-CP."
}

# Batch 10 (28-30)
qcvn_reviewed[28] = {
    "scope": "Quy định chỉ tiêu an toàn cách điện (điện áp thử nghiệm, dòng điện rò cực đại), độ bền cơ học và chịu nhiệt bắt buộc chứng nhận hợp quy (CR) cho giày và ủng cách điện dùng cho người làm việc với thiết bị điện hoặc gần bộ phận mang điện:\n1. Giày cách điện bằng da hoặc cao su cách điện (Cấp 00: ≤ 500V, Cấp 0: ≤ 1.000V, Cấp 1: ≤ 7.500V, Cấp 2: ≤ 17.000V, Cấp 3: ≤ 26.500V, Cấp 4: ≤ 36.000V).\n2. Ủng cao su cách điện đúc nguyên khối chịu điện áp cao áp đến 30.000V.",
    "excl": "• Giày ủng bảo hộ lao động thông thường không có chức năng cách điện (QCVN 08:2012/BLĐTBXH).\n• Giày dép thời trang, giày đi mưa thông thường.",
    "legal": "• Thông tư 36/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 15:2013/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015 và Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[29] = {
    "scope": "Quy định các yêu cầu kỹ thuật an toàn đối với các loại giày, ủng bảo vệ cá nhân trang bị cho người lao động trong môi trường làm việc có rủi ro va đập nhẹ, vật rơi nén ngón chân hoặc trượt ngã:\n1. Giày bảo vệ (Protective footwear - Ký hiệu P) có lót mũi chống va đập mức năng lượng 100 Joule.\n2. Giày công việc (Occupational footwear - Ký hiệu O) chống trượt, chống dầu mỡ không lót mũi thép.\n3. Ủng nhựa/cao su bảo vệ chống hóa chất nhẹ.",
    "excl": "• Giày an toàn lao động tải trọng nặng (Safety footwear - Ký hiệu S va đập 200 Joule theo QCVN 08:2012).\n• Giày cách điện chuyên dùng cho thợ điện (QCVN 15:2013).",
    "legal": "• Thông tư 20/2019/TT-BLĐTBXH ngày 27/11/2019 ban hành QCVN 36:2019/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

qcvn_reviewed[30] = {
    "scope": "Quy định các chỉ tiêu an toàn tĩnh và an toàn động (chịu lực kéo đứt, lực hãm rơi ngã cực đại, độ bền mài mòn) bắt buộc chứng nhận hợp quy (CR) cho các thiết bị thuộc hệ thống chống rơi ngã cá nhân làm việc trên cao:\n1. Dây buộc an toàn toàn thân (Full body harness).\n2. Dây cứu sinh hấp thụ năng lượng (Energy absorbers / Lanyards).\n3. Thiết bị hãm rơi ngã tự giật (Self-retracting lifelines).\n4. Thiết bị khóa cám cứu sinh trên dây cáp/dây đu (Guided type fall arresters).",
    "excl": "• Dây thừng neo giữ hàng hóa trên xe tải.\n• Thiết bị dây leo núi chuyên dùng thể thao mạo hiểm.\n• Lưới an toàn hứng rơi ngã công trình.",
    "legal": "• Thông tư 20/2014/TT-BLĐTBXH ngày 26/08/2014 ban hành QCVN 23:2014/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

# Batch 11 (31-33)
qcvn_reviewed[31] = {
    "scope": "Quy định chỉ tiêu an toàn chịu nhiệt (chống nhiệt bức xạ, nhiệt tiếp xúc, nhiệt đối lưu) và tính năng chống cháy (tốc độ cháy lan, thời gian cháy tiếp tục) bắt buộc chứng nhận hợp quy (CR) cho trang phục bảo vệ chống nhiệt và lửa:\n1. Quần áo bảo hộ chống lửa chịu nhiệt dùng cho thợ đúc kim loại, thợ luyện thép, thợ lò hơi.\n2. Trang phục bảo vệ chống văng bắn kim loại nóng chảy (nhôm, thép lỏng).\n3. Trang phục cách nhiệt tráng nhôm bảo vệ làm việc môi trường nhiệt độ cực cao.",
    "excl": "• Trang phục chữa cháy chuyên dụng của lực lượng PCCC (áp dụng quy chuẩn Bộ Công an).\n• Quần áo dệt may mặc lót gia dụng thông thường (QCVN 01:2017/BCT).",
    "legal": "• Thông tư 20/2019/TT-BLĐTBXH ngày 27/11/2019 ban hành QCVN 37:2019/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

qcvn_reviewed[32] = {
    "scope": "Quy định các chỉ tiêu an toàn kỹ thuật (hệ thống hãm bảo hiểm cabin, bộ khống chế vượt tốc OGS, cửa tầng, giảm chấn, hệ thống cứu hộ tự động ARD) bắt buộc kiểm định chứng nhận hợp quy khi sản xuất, nhập khẩu và trước khi đưa vào vận hành sử dụng:\n1. Thang máy chở người và thang máy chở người kèm hàng trong tòa nhà cao tầng, chung cư, khách sạn, bệnh viện.\n2. Thang máy tải hàng có người đi kèm dùng trong nhà máy, kho bãi.\n3. Thang máy chở bệnh nhân (thang máy y tế).",
    "excl": "• Thang máy gia đình (áp dụng QCVN 32:2018/BLĐTBXH).\n• Thang nâng vật liệu thi công công trình xây dựng tạm thời (QCVN 16:2013/BLĐTBXH).\n• Thiết bị nâng phục vụ mục đích an ninh quốc phòng.",
    "legal": "• Thông tư 42/2019/TT-BLĐTBXH ngày 30/12/2019 ban hành QCVN 02:2019/BLĐTBXH (Thay thế QCVN 02:2011/BLĐTBXH).\n• Nghị định 44/2016/NĐ-CP quy định chi tiết hoạt động kiểm định an toàn."
}

qcvn_reviewed[33] = {
    "scope": "Quy định chỉ tiêu an toàn thiết kế đặc thù (tốc độ di chuyển ≤ 0.4 m/s, hành trình nâng ≤ 15m, diện tích sàn cabin ≤ 1.6 m², tải trọng định mức ≤ 400kg) bắt buộc chứng nhận hợp quy cho thang máy gia đình:\n1. Thang máy thủy lực gia đình (Hydraulic home lifts).\n2. Thang máy gia đình dẫn động bằng cáp nâng/tắt máy kéo không phòng máy (MRL).\n3. Thang máy gia đình dẫn động bằng trục vít (Screw home lifts).",
    "excl": "• Thang máy chở người tòa nhà thương mại cao tầng (QCVN 02:2019/BLĐTBXH).\n• Thiết bị nâng ghế cho người khuyết tật di chuyển theo cầu thang bộ.",
    "legal": "• Thông tư 15/2018/TT-BLĐTBXH ngày 12/10/2018 ban hành QCVN 32:2018/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

# Batch 12 (34-36)
qcvn_reviewed[34] = {
    "scope": "Quy định chỉ tiêu an toàn vận hành, cơ cấu hãm dừng khẩn cấp, thiết bị chống vấp chân viền lề và cảm biến an toàn bắt buộc kiểm định chứng nhận hợp quy khi nhập khẩu hoặc lắp đặt vận hành thang cuốn và băng tải chở người:\n1. Thang cuốn (Escalators) lắp đặt tại các trung tâm thương mại, siêu thị, nhà ga, sân bay.\n2. Băng tải chở người nằm ngang hoặc nghiêng (Moving walks / Passenger conveyors).",
    "excl": "• Băng tải vận chuyển hàng hóa công nghiệp không chở người.\n• Thang máy vận chuyển hành khách (QCVN 02:2019/BLĐTBXH).",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 11:2012/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[35] = {
    "scope": "Quy định yêu cầu an toàn thiết kế, chế tạo, kiểm tra không phá hủy (NDT), thử nghiệm áp suất thủy lực và trang bị van an toàn/áp kết bắt buộc kiểm định kỹ thuật an toàn trước khi đưa vào sử dụng nồi hơi và bình chịu áp lực:\n1. Nồi hơi công nghiệp (Boilers), nồi hơi tầng sôi, nồi nước nóng áp suất cao.\n2. Bình chịu áp lực có áp suất làm việc định mức > 0.7 bar (như bình chứa khí nén, bồn chứa gas LPG, bình ngưng tụ hệ thống lạnh).\n3. Chai chứa khí nén di động (bình oxy, bình axetylen, bình nitơ).",
    "excl": "• Bình chứa dung tích nhỏ dưới 25 lít có tích số p.V ≤ 200 bar.lít.\n• Nồi hơi và bình áp lực lắp trên tàu thủy, tàu hỏa hay phương tiện quốc phòng.",
    "legal": "• Quyết định 64/2008/QĐ-BLĐTBXH ngày 27/11/2008 ban hành QCVN 01-2008/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

qcvn_reviewed[36] = {
    "scope": "Quy định các chỉ tiêu an toàn chống rò rỉ môi chất lạnh độc hại/dễ cháy (như Amoniac NH3, Freon R22, R134a, R410A, R32), chỉ tiêu chịu áp lực đường ống và hệ thống quạt thông gió sự cố bắt buộc kiểm định an toàn cho hệ thống lạnh công nghiệp:\n1. Hệ thống lạnh kho lạnh bảo quản nông sản, thủy hải sản.\n2. Hệ thống máy điều hòa không khí trung tâm (Chiller, VRV/VRF công nghiệp).\n3. Hệ thống làm lạnh nhanh, băng chuyền cấp đông (IQF).",
    "excl": "• Tủ lạnh gia dụng, điều hòa không khí dạng tủ đứng/treo tường gia dụng nhỏ (≤ 12 kW).\n• Thiết bị lạnh lắp đặt trên tàu biển di chuyển quốc tế.",
    "legal": "• Thông tư 29/2015/TT-BLĐTBXH ngày 31/07/2015 ban hành QCVN 21:2015/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động 2015."
}

# Batch 13 (37-39)
qcvn_reviewed[37] = {
    "scope": "Quy định chỉ tiêu an toàn kết cấu thép chịu lực, cơ cấu phanh hãm nâng hạ, bộ giới hạn chiều cao nâng, bộ giới hạn tải trọng nâng và thiết bị bảo vệ bắt buộc kiểm định kỹ thuật an toàn trước khi đưa vào sử dụng đối với các thiết bị nâng:\n1. Pa-năng điện, pa-năng xích kéo tay có tải trọng nâng từ 0.5 tấn trở lên.\n2. Tời điện, tời kéo tay dùng trong thi công xây dựng và công nghiệp.\n3. Xe nâng hàng dùng động cơ có sức nâng từ 1.0 tấn trở lên.",
    "excl": "• Pa-năng nhỏ, tời tay có tải trọng nâng < 0.5 tấn.\n• Xe nâng hàng dùng tay (xe nâng kích thủy lực tay).\n• Thiết bị nâng lắp trên phương tiện giao thông đường sắt hay tàu thủy.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 7:2012/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[38] = {
    "scope": "Quy định chỉ tiêu an toàn kết cấu chân đế, độ ổn định chống lật, bộ báo bán kính tầm với và tải trọng (LMI), phanh hãm quay và phanh nâng hạ bắt buộc kiểm định chứng nhận hợp quy đối với các loại cần trục:\n1. Cần trục tự hành: Cần trục bánh lốp, cần trục bánh xích, cần trục ô tô.\n2. Cần trục tháp (Tower cranes) dùng trong thi công công trình xây dựng cao tầng.\n3. Cần trục chân đế, cần trục nổi dùng tại cảng biển/cảng sông xếp dỡ container.",
    "excl": "• Cầu trục và cổng trục di chuyển trên ray cố định (áp dụng QCVN 30:2016/BLĐTBXH).\n• Cần trục chuyên dùng phục vụ quân sự quốc phòng.",
    "legal": "• Thông tư 48/2016/TT-BLĐTBXH ngày 28/12/2016 ban hành QCVN 29:2016/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[39] = {
    "scope": "Quy định chỉ tiêu an toàn kết cấu dầm chính, độ võng cho phép của dầm nâng, cơ cấu di chuyển xe con, hệ thống điện cấp nguồn và phanh hãm dừng bắt buộc kiểm định kỹ thuật an toàn đối với cầu trục và cổng trục:\n1. Cầu trục dầm đơn, cầu trục dầm đôi lắp đặt trong nhà xưởng công nghiệp.\n2. Cổng trục, bán cổng trục di chuyển trên đường ray mặt đất tại bãi kho vật liệu, nhà máy bê tông.\n3. Cổng trục container (RTG/RMG) tại cảng biển và depot ICD.",
    "excl": "• Cần trục tháp, cần trục bánh lốp tự hành (QCVN 29:2016/BLĐTBXH).\n• Thiết bị nâng hạ thủ công tải trọng dưới 0.5 tấn.",
    "legal": "• Thông tư 49/2016/TT-BLĐTBXH ngày 28/12/2016 ban hành QCVN 30:2016/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

# Batch 14 (40-42)
qcvn_reviewed[40] = {
    "scope": "Quy định các chỉ tiêu an toàn kết cấu tháp hướng dẫn, bộ phòng rơi hãm bảo hiểm bàn nâng/lồng chở, hệ thống cáp nâng/bánh răng thanh răng và công tắc hạn chế hành trình đỉnh/đáy bắt buộc kiểm định an toàn trước khi đưa vào vận hành đối với vận thăng thi công công trình:\n1. Vận thăng chở người và hàng (Construction hoists / Personnel and material hoists).\n2. Vận thăng chở hàng có người đi kèm dùng trong công trường xây dựng.\n3. Vận thăng chở hàng không có người đi kèm (tải trọng nâng > 500 kg).",
    "excl": "• Thang máy vận chuyển công trình cố định (QCVN 02:2019/BLĐTBXH).\n• Thiết bị tời nâng vật liệu xây dựng quy mô nhỏ tời tay dưới 500 kg.",
    "legal": "• Thông tư 37/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 16:2013/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[41] = {
    "scope": "Quy định chỉ tiêu an toàn hệ thống phanh di chuyển và phanh dừng, độ bền càng nâng, khả năng chống lật ngang/lật dọc, mái che bảo vệ người lái (FOPS/ROPS) và còi báo lùi bắt buộc kiểm định chứng nhận hợp quy cho các loại xe nâng hàng:\n1. Xe nâng hàng dùng động cơ đốt trong (động cơ Diesel, Xăng, Gas LPG) sức nâng từ 1.0 tấn trở lên.\n2. Xe nâng hàng dùng động cơ điện (Electric Forklifts, Reach trucks) hoạt động nhà kho.\n3. Xe nâng hàng có cơ cấu di chuyển nâng hạ container (Reach stackers, Side loaders).",
    "excl": "• Xe nâng tay thủy lực di chuyển bằng cơ tay kéo thủ công không dùng động cơ.\n• Xe máy chuyên dùng giao thông đường bộ (QCVN 13:2024/BGTVT).",
    "legal": "• Thông tư 51/2015/TT-BLĐTBXH ngày 16/12/2015 ban hành QCVN 25:2015/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[42] = {
    "scope": "Quy định chỉ tiêu an toàn kết cấu giàn nâng, độ ổn định chống lật, van chống tụt thủy lực khẩn cấp, thiết bị báo quá tải và hệ thống hạ khẩn cấp bằng tay bắt buộc kiểm định an toàn trước khi đưa vào vận hành đối với thiết bị sàn nâng người di động:\n1. Sàn nâng người dạng tự hành cần sên/cần gấp khúc (Boom lifts / Articulated boom lifts).\n2. Sàn nâng người dạng cắt kéo (Scissor lifts).\n3. Sàn nâng người gắn trên ô tô tải, sàn nâng treo thi công bao che tòa nhà (BMU / Gondola).",
    "excl": "• Giàn giáo thi công xây dựng thông thường không có cơ cấu nâng hạ cơ khí.\n• Thang máy vận chuyển hành khách tòa nhà (QCVN 02:2019/BLĐTBXH).",
    "legal": "• Thông tư 33/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 12:2013/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

# Batch 15 (43-44)
qcvn_reviewed[43] = {
    "scope": "Quy định chỉ tiêu an toàn kết cấu sàn làm việc bàn nâng, hệ thống xi lanh nâng hạ thủy lực, bộ van khóa chống lụt áp và thiết bị khống chế hạ bàn nâng bắt buộc kiểm định kỹ thuật an toàn cho các loại bàn nâng người:\n1. Bàn nâng người nâng bằng thủy lực cố định hoặc di động (Scissors lift tables).\n2. Bàn nâng người lắp trên xe ô tô tải chuyên dùng.\n3. Bàn nâng phục vụ sửa chữa, bảo dưỡng công nghiệp và làm việc trên cao.",
    "excl": "• Bàn nâng nâng hàng thuần túy không có người làm việc trên bàn nâng.\n• Sàn nâng người di động dạng cần sên (QCVN 12:2013/BLĐTBXH).",
    "legal": "• Thông tư 28/2015/TT-BLĐTBXH ngày 31/07/2015 ban hành QCVN 20:2015/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

qcvn_reviewed[44] = {
    "scope": "Quy định chỉ tiêu an toàn điện (chống điện giật, rò điện), phanh hãm giữ tải trọng, bộ giới hạn hành trình nâng/hạ và kiểm tra độ bền dây cáp/xích nâng bắt buộc kiểm định kỹ thuật an toàn đối với các loại pa-lăng điện:\n1. Pa-lăng cáp điện treo cố định hoặc di chuyển trên dầm I (Electric wire rope hoists) sức nâng từ 0.5 tấn trở lên.\n2. Pa-lăng xích điện (Electric chain hoists).\n3. Bộ pa-lăng điện dùng tích hợp trong cầu trục, cổng trục, cần trục tháp.",
    "excl": "• Pa-lăng kéo tay, pa-lăng lắc tay thủ công không dùng điện.\n• Pa-lăng điện mini gia dụng tải trọng nhỏ < 500 kg.",
    "legal": "• Thông tư 34/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 13:2013/BLĐTBXH.\n• Nghị định 44/2016/NĐ-CP."
}

# Apply to qcvn_data
for idx, item in enumerate(qcvn_data, 1):
    if idx in qcvn_reviewed:
        item["Phạm vi áp dụng chi tiết (QCVN)"] = qcvn_reviewed[idx]["scope"]
        item["Đối tượng / Trường hợp loại trừ (QCVN)"] = qcvn_reviewed[idx]["excl"]
        item["Văn bản pháp luật ban hành / liên quan"] = qcvn_reviewed[idx]["legal"]

df_qcvn_clean = pd.DataFrame(qcvn_data)
df_tcvn_clean = pd.DataFrame(details_data)

df_qcvn_clean.insert(0, "STT", range(1, len(df_qcvn_clean) + 1))
df_tcvn_clean.insert(0, "STT", range(1, len(df_tcvn_clean) + 1))

# Write clean DataFrames to both Excel files
for path in [original_excel_path, new_excel_path]:
    try:
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            df_qcvn_clean.to_excel(writer, sheet_name="QCVN & TCVN liên quan", index=False)
            df_tcvn_clean.to_excel(writer, sheet_name="Chi tiết TCVN", index=False)
            
        wb = openpyxl.load_workbook(path)
        font_name = "Segoe UI"
        header_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
        body_font = Font(name=font_name, size=10)
        bold_body_font = Font(name=font_name, size=10, bold=True)
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        zebra_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")
        thin_border = Border(left=Side(style='thin', color='D9D9D9'), right=Side(style='thin', color='D9D9D9'), top=Side(style='thin', color='D9D9D9'), bottom=Side(style='thin', color='D9D9D9'))
        
        ws1 = wb["QCVN & TCVN liên quan"]
        ws1.views.sheetView[0].showGridLines = True
        ws1.row_dimensions[1].height = 32
        for col_idx in range(1, ws1.max_column + 1):
            cell = ws1.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        for row in range(2, ws1.max_row + 1):
            is_zebra = (row % 2 == 1)
            desc_val = str(ws1.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws1.row_dimensions[row].height = max(28, lines_cnt * 18 + 15)
            for col in range(1, ws1.max_column + 1):
                cell = ws1.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                if is_zebra: cell.fill = zebra_fill
                if col in [1, 2, 6, 9]: cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                if col == 2: cell.font = bold_body_font
        widths1 = {1: 8, 2: 24, 3: 30, 4: 45, 5: 40, 6: 22, 7: 25, 8: 50, 9: 20, 10: 30}
        for col_idx, w in widths1.items(): ws1.column_dimensions[get_column_letter(col_idx)].width = w
        
        ws2 = wb["Chi tiết TCVN"]
        ws2.views.sheetView[0].showGridLines = True
        ws2.row_dimensions[1].height = 28
        for col_idx in range(1, ws2.max_column + 1):
            cell = ws2.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        for row in range(2, ws2.max_row + 1):
            is_zebra = (row % 2 == 1)
            desc_val = str(ws2.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws2.row_dimensions[row].height = max(24, lines_cnt * 18 + 15)
            for col in range(1, ws2.max_column + 1):
                cell = ws2.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                if is_zebra: cell.fill = zebra_fill
                if col in [1, 2, 7]: cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                if col == 2: cell.font = bold_body_font
        widths2 = {1: 8, 2: 24, 3: 35, 4: 45, 5: 40, 6: 45, 7: 22}
        for col_idx, w in widths2.items(): ws2.column_dimensions[get_column_letter(col_idx)].width = w
        
        wb.save(path)
        print(f"Cập nhật thành công Excel QCVN Đợt 15 (STT 43-44) tại: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Write Master TXT File
lines_txt = []
lines_txt.append("====================================================================================================")
lines_txt.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines_txt.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines_txt.append("Ngày cập nhật: 2026-08-03")
lines_txt.append("====================================================================================================\n")
lines_txt.append("PHẦN I: DANH MỤC QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN)")
lines_txt.append("====================================================================================================\n")

for idx, row in df_qcvn_clean.iterrows():
    stt = row.get("STT", idx + 1)
    qcvn_code = str(row.get("Quy chuẩn (QCVN)", "")).strip()
    qcvn_name = str(row.get("Tên Quy chuẩn (QCVN)", "")).strip()
    scope = str(row.get("Phạm vi áp dụng chi tiết (QCVN)", "")).strip()
    exclusion = str(row.get("Đối tượng / Trường hợp loại trừ (QCVN)", "")).strip()
    ministry = str(row.get("Bộ quản lý chuyên ngành", "")).strip()
    tcvn_ref = str(row.get("Tiêu chuẩn liên quan (TCVN)", "")).strip()
    tcvn_desc = str(row.get("Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", "")).strip()
    domain = str(row.get("Lĩnh vực quản lý", "")).strip()
    legal_doc = str(row.get("Văn bản pháp luật ban hành / liên quan", "")).strip()

    lines_txt.append(f"[MỤC {stt}] QUY CHUẨN: {qcvn_code}")
    lines_txt.append(f"• TÊN QUY CHUẨN: {qcvn_name}")
    lines_txt.append(f"• BỘ QUẢN LÝ CHUYÊN NGÀNH: {ministry}")
    lines_txt.append(f"• LĨNH VỰC QUẢN LÝ: {domain}")
    lines_txt.append(f"• VĂN BẢN PHÁP LUẬT BAN HÀ NH / LIÊN QUAN:\n{legal_doc}")
    lines_txt.append(f"• PHẠM VI ÁP DỤNG CHI TIẾT:\n{scope}")
    lines_txt.append(f"• ĐỐI TƯỜNG / TRƯỜNG HỢP LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• TIÊU CHUẨN LIÊN QUAN (TCVN): {tcvn_ref}")
    lines_txt.append(f"• MÔ TẢ VÀ NỘI DUNG VIỆN DẪN TCVN:\n{tcvn_desc}")
    lines_txt.append("-" * 80 + "\n")

lines_txt.append("\n====================================================================================================")
lines_txt.append("PHẦN II: CHI TIẾT CÁC TIÊU CHUẨN QUỐC GIA (TCVN) ĐƯỢC VIỆN DẪN CHI TIẾT")
lines_txt.append("====================================================================================================\n")

for idx, row in df_tcvn_clean.iterrows():
    stt = row.get("STT", idx + 1)
    tcvn_code = str(row.get("Tiêu chuẩn quốc gia (TCVN)", "")).strip()
    tcvn_name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    exclusion = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    tech_req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn_ref = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()

    lines_txt.append(f"[MỤC TCVN {stt}] TIÊU CHUẨN: {tcvn_code}")
    lines_txt.append(f"• TÊN TIÊU CHUẨN: {tcvn_name}")
    lines_txt.append(f"• QUY CHUẨN (QCVN) DẪN CHIẾU: {qcvn_ref}")
    lines_txt.append(f"• PHẠM VI ĐIỀU CHỈNH CHI TIẾT:\n{scope}")
    lines_txt.append(f"• TRƯỜNG HỢP / ĐỐI TƯỜNG LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• YÊU CẦU KỸ THUẬT TÓM TẮT (ĐỊNH MỨC & THÔNG SỐ):\n{tech_req}")
    lines_txt.append("-" * 80 + "\n")

content_txt = "\n".join(lines_txt)
with open(txt_output_path, "w", encoding="utf-8") as f: f.write(content_txt)
with open(txt_workspace_path, "w", encoding="utf-8") as f: f.write(content_txt)

print("HOÀN TẤT LƯU TOÀN BỘ 44 QCVN (STT 1-44) VÀ 73 TCVN (STT 1-73) VÀO EXCEL VÀ MASTER TXT!")
print("SUCCESS_FLAG")
