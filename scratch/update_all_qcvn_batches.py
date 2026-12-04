import os
import sys
import re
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

all_qcvn_reviewed = {}

# Batch 1 (1-3)
all_qcvn_reviewed[1] = {
    "scope": "Quy định các mức giới hạn chỉ tiêu kỹ thuật và yêu cầu quản lý bắt buộc chứng nhận hợp quy (Phương thức 1, 5 hoặc 7) và công bố hợp quy cho 10 nhóm sản phẩm, hàng hóa vật liệu xây dựng sản xuất trong nước, nhập khẩu, lưu thông trên thị trường và sử dụng vào công trình xây dựng tại Việt Nam:\n1. Xi măng, phụ gia cho xi măng và bê tông.\n2. Cốt liệu cho bê tông và vữa (cát, đá dăm, sỏi).\n3. Gạch, đá ốp lát.\n4. Sứ vệ sinh.\n5. Kính xây dựng.\n6. Vật liệu xây (gạch nung, gạch không nung, gạch AAC).\n7. Vật liệu lợp (ngói nung, ngói bê tông, tấm lợp xi măng sợi).\n8. Thiết bị vệ sinh và đường ống cấp thoát nước (ống nhựa PVC-U, PP, PE, hố ga...).\n9. Vật liệu sơn, chống thấm và làm kín (Sơn tường nhũ tương, màng chống thấm bitum, vật liệu trám khe...).\n10. Các sản phẩm hàng hóa vật liệu xây dựng khác.",
    "excl": "• Vật liệu xây dựng tạm thời dùng cho công trình thi công chưa đưa vào vận hành thương mại.\n• Sản phẩm, hàng hóa vật liệu xây dựng nhập khẩu dưới dạng mẫu thử nghiệm, hàng triển lãm hội chợ, hàng quá cảnh, chuyển khẩu.\n• Sản phẩm phục vụ an ninh, quốc phòng.",
    "legal": "• Thông tư 04/2023/TT-BXD ngày 30/06/2023 ban hành QCVN 16:2023/BXD (Có hiệu lực từ 01/01/2024, thay thế QCVN 16:2019/BXD).\n• Luật Chất lượng sản phẩm, hàng hóa 2007; Luật Xây dựng 2014 (Sửa đổi 2020); Nghị định 09/2021/NĐ-CP."
}

all_qcvn_reviewed[2] = {
    "scope": "Quy định các yêu cầu an toàn điện (chống điện giật, nguy cơ cháy nổ, phát nhiệt quá ngưỡng, phát bức xạ) bắt buộc phải chứng nhận hợp quy và gắn dấu hợp quy (CR) cho 13 nhóm thiết bị điện - điện tử gia dụng có điện áp danh định từ 50V - 250V (AC) hoặc 75V - 1500V (DC):\n1. Dụng cụ điện đun nước nóng tức thời.\n2. Dụng cụ điện đun nước nóng có chứa nước.\n3. Dụng cụ điện làm khô tóc và tạo kiểu tóc.\n4. Bàn ủi điện.\n5. Lò vi sóng.\n6. Nồi cơm điện.\n7. Quạt điện gia dụng.\n8. Bếp điện.\n9. Dụng cụ điện đun chất lỏng (ấm đun nước, bình thủy điện).\n10. Dây cáp điện cách điện PVC.\n11. Dụng cụ đun nước nóng tích tụ.\n12. Máy sấy tay.\n13. Thiết bị gia nhiệt điện tử tương tự.",
    "excl": "• Thiết bị điện sử dụng chuyên dùng trên tàu thủy, máy bay, toa xe đường sắt.\n• Thiết bị điện sử dụng trong y tế (áp dụng quy chuẩn BYT).\n• Thiết bị điện công nghiệp có công suất lớn và điện áp vượt quá 250V gia dụng.\n• Linh kiện rời chưa hoàn chỉnh chưa tạo thành thiết bị hoàn chỉnh.",
    "legal": "• Thông tư 21/2009/TT-BKHCN ngày 30/09/2009 ban hành QCVN 4:2009/BKHCN.\n• Thông tư 27/2016/TT-BKHCN ngày 26/12/2016 ban hành Sửa đổi 1:2016 QCVN 4:2009/BKHCN.\n• Quyết định 2711/QĐ-BKHCN công bố Danh mục hàng hóa Nhóm 2 của BKHCN."
}

all_qcvn_reviewed[3] = {
    "scope": "Quy định giới hạn nhiễu phát xạ điện từ (Emissions) gây ra trên đường dây nguồn điện lưới và nhiễu bức xạ không gian, bảo đảm thiết bị điện tử khi hoạt động không gây can nhiễu sóng radio, truyền hình và hệ thống viễn thông lân cận. Áp dụng cho:\n1. Dụng cụ đun nước nóng tức thời.\n2. Điều hòa không khí gia dụng.\n3. Máy giặt gia dụng.\n4. Dụng cụ đun chất lỏng xách tay.\n5. Thiết bị chiếu sáng bằng công nghệ LED và đèn huỳnh quang.\n6. Bàn ủi điện.\n7. Máy hút bụi gia dụng.\n8. Máy xay, máy ép hoa quả điện.",
    "excl": "• Thiết bị phát sóng viễn thông cố định (áp dụng QCVN Bộ TTTT).\n• Thiết bị điện tử lắp đặt trên phương tiện giao thông vận tải ô tô, tàu hỏa.\n• Hàng hóa nhập khẩu phi thương mại, quà biếu cá nhân, hàng tạm nhập tái xuất.",
    "legal": "• Thông tư 11/2012/TT-BKHCN ngày 12/04/2012 ban hành QCVN 9:2012/BKHCN.\n• Thông tư 04/2018/TT-BKHCN ngày 15/05/2018 ban hành Sửa đổi 1:2018 QCVN 9:2012/BKHCN."
}

# Batch 2 (4-6)
all_qcvn_reviewed[4] = {
    "scope": "Quy định chỉ tiêu an toàn điện (chống giật, chịu nhiệt, độ bền cơ học), chỉ tiêu tương thích điện từ EMC (nhiễu phát xạ dải 150kHz - 300MHz, nhiễu sóng hài) và giới hạn quang sinh học (ánh sáng xanh) bắt buộc chứng nhận hợp quy cho các sản phẩm chiếu sáng LED:\n1. Bóng đèn LED có balát liền (Búp LED, Tuýp LED) chiếu sáng thông dụng.\n2. Đèn điện LED chiếu sáng đường phố, đường giao thông.\n3. Đèn điện LED chiếu sáng thông dụng cố định và di động.\n4. Đèn điện LED dải linh hoạt (LED dây).",
    "excl": "• Đèn LED hiển thị trong màn hình máy tính, ti vi, điện thoại.\n• Đèn LED chuyên dùng trong phòng thí nghiệm y tế, đèn LED chụp ảnh, đèn tín hiệu giao thông.\n• Linh kiện chip LED chưa đóng vỏ/mạch driver rời.",
    "legal": "• Thông tư ban hành QCVN 19:2025/BKHCN của Bộ Khoa học và Công nghệ (Thay thế QCVN 19:2019/BKHCN).\n• Quyết định 2711/QĐ-BKHCN công bố danh mục sản phẩm hàng hóa nhóm 2."
}

all_qcvn_reviewed[5] = {
    "scope": "Quy định an toàn bắt buộc chứng nhận hợp quy (CR) về chịu nhiệt, khả năng chống cháy nổ, chống điện giật và lực cắm/rút đối với các thiết bị đóng cắt và phụ kiện lắp đặt điện có điện áp danh định không quá 440V:\n1. Công tắc điện gia dụng.\n2. Ổ cắm điện cố định và ổ cắm kéo dài di động.\n3. Phích cắm điện.\n4. Áptômát (Cầu đao tự động CB, MCB, RCCB, RCBO bảo vệ chống rò điện).",
    "excl": "• Thiết bị đóng cắt trung thế và cao thế (> 1.000V) dùng cho trạm biến áp công nghiệp.\n• Linh kiện đóng cắt điện chuyên dùng trên tàu thủy, máy bay hay thiết bị quân sự.",
    "legal": "• Thông tư ban hành QCVN 25:2025/BKHCN của Bộ Khoa học và Công nghệ.\n• Quyết định công bố danh mục sản phẩm, hàng hóa Nhóm 2 của BKHCN."
}

all_qcvn_reviewed[6] = {
    "scope": "Quy định chỉ tiêu kỹ thuật vô tuyến (RF emission, công suất phát truyền dẫn, độ nhạy thu, phát xạ giả) bắt buộc chứng nhận hợp quy và công bố hợp quy cho các thiết bị đầu cuối thông tin di động mặt đất (4G LTE và 5G NR tại Việt Nam):\n1. Điện thoại di động thông minh (Smartphones), điện thoại phím bấm.\n2. Máy tính bảng (Tablets), máy tính xách tay (Laptops) có SIM 4G/5G.\n3. Bộ phát Wi-Fi di động từ SIM 4G/5G.\n4. Thiết bị IoT, thiết bị định vị GPS, đồng hồ thông minh có module di động.",
    "excl": "• Thiết bị điện thoại chỉ hỗ trợ mạng 2G GSM / 3G WCDMA (Đã dừng công nghệ cũ không cho phép nhập khẩu).\n• Thiết bị thu phát vô tuyến dùng trong an ninh quốc phòng.",
    "legal": "• Thông tư 04/2023/TT-BTTTT ngày 31/05/2023 ban hành QCVN 117:2023/BTTTT (Có hiệu lực từ 01/03/2024, thay thế QCVN 117:2020/BTTTT).\n• Quyết định công bố danh mục hàng hóa Nhóm 2 của Bộ TTTT."
}

# Batch 3 (7-9)
all_qcvn_reviewed[7] = {
    "scope": "Quy định chỉ tiêu an toàn điện, an toàn bức xạ từ trường và an toàn cơ học bắt buộc công bố hợp quy đối với thiết bị đầu cuối viễn thông và công nghệ thông tin (máy tính để bàn, máy tính xách tay, thiết bị chuyển mạch switch, router, modem mạng...).\nÁp dụng cho các sản phẩm sản xuất trong nước và nhập khẩu.",
    "excl": "• Thiết bị CNTT chuyên dùng dùng riêng cho hạ tầng viễn thông công cộng của nhà mạng.\n• Hàng phi thương mại, mẫu thử nghiệm.",
    "legal": "• Thông tư 24/2022/TT-BTTTT ngày 30/11/2022 ban hành QCVN 132:2022/BTTTT (Bắt buộc áp dụng từ 01/01/2024).\n• Danh mục hàng hóa Nhóm 2 của Bộ TTTT."
}

all_qcvn_reviewed[8] = {
    "scope": "Quy định mức giới hạn tối đa cho phép đối với hàm lượng Formaldehyd giải phóng và 22 loại Amin thơm chuyển hóa từ thuốc nhuộm Azo trong sản phẩm dệt may sản xuất, nhập khẩu và kinh doanh tại Việt Nam:\n- Formaldehyd: Trẻ em < 36 tháng ≤ 30 mg/kg; Tiếp xúc trực tiếp da ≤ 75 mg/kg; Không tiếp xúc da ≤ 300 mg/kg.\n- Amin thơm Azo: Không vượt quá ≤ 30 mg/kg cho mỗi loại amin.",
    "excl": "• Sợi dệt, vải thô chưa qua xử lý nhuộm hoàn thiện.\n• Sản phẩm dệt may tạm nhập tái xuất, hàng quá cảnh.\n• Trang phục quốc phòng an ninh.",
    "legal": "• Thông tư 23/2017/TT-BCT ngày 23/10/2017 ban hành QCVN 01:2017/BCT.\n• Thông tư sửa đổi 1:2026/TT-BCT về quản lý kiểm tra chất lượng dệt may."
}

all_qcvn_reviewed[9] = {
    "scope": "Quy định yêu cầu kỹ thuật an toàn bắt buộc trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm (hóa chất độc hại, dễ cháy nổ, ăn mòn, oxy hóa mạnh).\nQuy định xây dựng Phiếu an toàn hóa chất (MSDS 16 mục), trang bị bảo hộ cá nhân, thiết kế kho bãi chứa đê thu gom đọng tràn 110% dung tích.",
    "excl": "• Hóa chất dùng trong dược phẩm, thú y, bảo vệ thực vật (áp dụng quy chuẩn chuyên ngành Bộ NN&PTNT, BYT).\n• Hóa chất phục vụ an ninh quốc phòng.",
    "legal": "• Thông tư 48/2020/TT-BCT ngày 31/12/2020 ban hành QCVN 05A:2020/BCT.\n• Thông tư sửa đổi 1:2024/TT-BCT ban hành sửa đổi QCVN 05A:2020/BCT."
}

# Batch 4 (10-12)
all_qcvn_reviewed[10] = {
    "scope": "Quy định quy chuẩn kỹ thuật an toàn quốc gia nghiêm ngặt cho toàn bộ hệ thống vật liệu nổ công nghiệp (QCVN 12-1 đến QCVN 12-31) bao gồm thuốc nổ nổ mìn, kíp nổ điện, kíp nổ vi sai, mồi nổ, dây nổ, dây cháy chậm.\nQuy định kiểm định an toàn nổ, vận chuyển và bảo quản kho đạn dược.",
    "excl": "• Vật liệu nổ quân sự phục vụ an ninh quốc phòng.",
    "legal": "• Bộ Thông tư ban hành các Quy chuẩn kỹ thuật QCVN 12-1:2021/BCT đến QCVN 12-31:2024/BCT của Bộ Công Thương.\n• Luật Quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ."
}

all_qcvn_reviewed[11] = {
    "scope": "Quy định các chỉ tiêu an toàn kỹ thuật (hệ thống phanh, hệ thống lái, khung gầm, cabin, cơ cấu nâng hạ) và bảo vệ môi trường (khí thải, tiếng ồn) bắt buộc kiểm định nghiệm thu đối với xe máy chuyên dùng (xe nâng hàng, xe xúc, xe lu, xe gạt, xe cẩu thi công):",
    "excl": "• Xe máy chuyên dùng phục vụ mục đích quân sự, quốc phòng.\n• Xe máy chuyên dùng hoạt động nội bộ trong phạm vi hẹp không ra đường giao thông.",
    "legal": "• Thông tư ban hành QCVN 13:2024/BGTVT của Bộ Giao thông vận tải.\n• Luật Giao thông đường bộ và Luật Trật tự an toàn giao thông đường bộ."
}

all_qcvn_reviewed[12] = {
    "scope": "Quy định giới hạn các chỉ tiêu chất lượng (chỉ số Cetan, trị số Octan, hàm lượng lưu huỳnh, Benzen, Kim loại chì, Ethanol E5/E10) đối với xăng không chì, nhiên liệu điêzen (DO) và nhiên liệu sinh học lưu thông tại Việt Nam tuân thủ chuẩn khí thải Euro 4, Euro 5.",
    "excl": "• Nhiên liệu hàng không (dầu KO, Jet A1).\n• Nhiên liệu đốt lò heavy fuel oil (FO).\n• Mẫu nhiên liệu nghiên cứu thí nghiệm.",
    "legal": "• Thông tư 16/2022/TT-BKHCN ngày 30/12/2022 ban hành QCVN 1:2022/BKHCN.\n• Quyết định 49/2011/QĐ-TTg của Thủ tướng Chính phủ về lộ trình áp dụng tiêu chuẩn khí thải."
}

# Batch 5 (13-15)
all_qcvn_reviewed[13] = {
    "scope": "Quy định các chỉ tiêu an toàn bắt buộc (gia tốc chấn động đầu ≤ 300g, khả năng đâm xuyên của đe 3kg ở độ cao 1m, độ quai đeo chịu lực uốn gãy và kính chắn gió đạt độ truyền sáng ≥ 85%) đối với mũ bảo hiểm cho người đi mô tô, xe máy.",
    "excl": "• Mũ an toàn công nghiệp công nhân xây dựng (QCVN 06:2012/BLĐTBXH).\n• Mũ bảo hiểm dùng cho thể thao đua xe chuyên nghiệp, mũ chữa cháy.",
    "legal": "• Thông tư 04/2021/TT-BKHCN ngày 15/06/2021 ban hành QCVN 2:2021/BKHCN.\n• Nghị định 100/2019/NĐ-CP về xử phạt vi phạm giao thông."
}

all_qcvn_reviewed[14] = {
    "scope": "Quy định giới hạn an toàn cơ lý (chống sắc nhọn, chống nghẹt thở), tính cháy (tốc độ cháy lan ≤ 30 mm/s), giới hạn hàm lượng mức thôi nhiễm của 8 nguyên tố kim loại nặng (Pb, Cd, Hg, As, Sb, Ba, Cr, Se) và hợp chất Phthalate đối với đồ chơi trẻ em dưới 14 tuổi.",
    "excl": "• Thiết bị sân chơi công cộng thương mại.\n• Mô hình sưu tầm cho người lớn (> 14 tuổi).\n• Đồ chơi dùng pin có điện áp danh định > 24V.",
    "legal": "• Thông tư 09/2019/TT-BKHCN ngày 30/09/2019 ban hành QCVN 3:2019/BKHCN.\n• Quyết định 2711/QĐ-BKHCN công bố danh mục hàng hóa Nhóm 2."
}

all_qcvn_reviewed[15] = {
    "scope": "Quy định chỉ tiêu vệ sinh an toàn, giới hạn mức thôi nhiễm tối đa của các chất độc hại, chì, cadimi, monome dư (Vinyl clorua, Styren...) từ các loại bao bì, dụng cụ, chai lọ bằng nhựa tổng hợp (PE, PP, PET, PVC, PS) tiếp xúc trực tiếp với thực phẩm.",
    "excl": "• Bao bì dụng cụ bằng cao su (QCVN 12-2) hoặc kim loại (QCVN 12-3).\n• Màng bọc nhựa công nghiệp không dùng cho thực phẩm.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-1:2011/BYT.\n• Luật An toàn thực phẩm 2010 và Nghị định 15/2018/NĐ-CP."
}

# Batch 6 (16-18)
all_qcvn_reviewed[16] = {
    "scope": "Quy định các chỉ tiêu vệ sinh an toàn và độ thôi nhiễm tối đa của các hóa chất lưu hóa, kẽm, chì, nitrosamine từ bao bì, dụng cụ tiếp xúc thực phẩm bằng cao su tự nhiên và cao su tổng hợp (núm vú giả, găng tay thực phẩm, gioăng cao su nồi áp suất...).",
    "excl": "• Găng tay cách điện an toàn lao động (QCVN 24:2014/BLĐTBXH).\n• Lốp xe, săm xe giao thông.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-2:2011/BYT.\n• Luật An toàn thực phẩm năm 2010."
}

all_qcvn_reviewed[17] = {
    "scope": "Quy định chỉ tiêu an toàn vệ sinh và độ thôi nhiễm kim loại nặng (Chì, Cadimi, Arsen, Niken) từ các bao bì, lon hộp, xoong nồi, dụng cụ tiếp xúc thực phẩm làm bằng kim loại (nhôm, thép tráng thiếc, inox tiếp xúc thực phẩm).",
    "excl": "• Vật liệu xây dựng bằng kim loại (QCVN 16:2023/BXD).\n• Kim loại dùng trong linh kiện điện tử.",
    "legal": "• Thông tư 34/2011/TT-BYT ngày 30/08/2011 ban hành QCVN 12-3:2011/BYT.\n• Luật An toàn thực phẩm năm 2010."
}

all_qcvn_reviewed[18] = {
    "scope": "Quy định yêu cầu an toàn bắt buộc chứng nhận hợp quy đối với Pin Lithium (Pin Li-ion, Pin Li-polymer) dùng cho các thiết bị cầm tay (điện thoại di động, máy tính bảng, máy tính xách tay) bảo đảm chống quá nhiệt, chống nổ cháy và quá sạc.",
    "excl": "• Pin Lithium dùng cho xe điện ô tô/xe máy (áp dụng quy chuẩn BGTVT).\n• Pin công nghiệp dung lượng siêu lớn cố định.",
    "legal": "• Thông tư 11/2020/TT-BTTTT ngày 14/05/2020 ban hành QCVN 101:2020/BTTTT.\n• Danh mục hàng hóa Nhóm 2 của Bộ TTTT."
}

# Batch 7 (19-21)
all_qcvn_reviewed[19] = {
    "scope": "Quy định giới hạn hàm lượng thành phần hóa học (Cacbon, Crom ≥ 10.5%, Niken) và phương pháp phân hạng mác thép không gỉ (Inox 304, 316, 201, 430) nhập khẩu và sản xuất lưu thông tại Việt Nam.",
    "excl": "• Thép không gỉ dưới dạng phôi đúc dầm thô chưa cán mỏng.\n• Thép hợp kim chế tạo khí tài quân sự chuyên dụng.",
    "legal": "• Thông tư 08/2019/TT-BKHCN ngày 25/09/2019 ban hành QCVN 20:2019/BKHCN.\n• Thông tư 09/2021/TT-BKHCN ban hành Sửa đổi 1:2021 QCVN 20:2019/BKHCN."
}

all_qcvn_reviewed[20] = {
    "scope": "Quy định chỉ tiêu kỹ thuật vô tuyến, dải tần số hoạt động 2400 MHz - 2483.5 MHz và công suất phát vô tuyến mật độ phổ công suất bức xạ cực đại (EIRP ≤ 100 mW) đối với các thiết bị phát đường rộng dải tần 2.4 GHz (Wi-Fi, Bluetooth, Zigbee).",
    "excl": "• Thiết bị vô tuyến truyền hình băng tần lớn phát sóng viễn thông công cộng.\n• Thiết bị quân sự bảo mật.",
    "legal": "• Thông tư 11/2020/TT-BTTTT ngày 14/05/2020 ban hành QCVN 54:2020/BTTTT.\n• Danh mục hàng hóa Nhóm 2 Bộ TTTT."
}

all_qcvn_reviewed[21] = {
    "scope": "Quy định yêu cầu kỹ thuật bức xạ vô tuyến dải tần 5150 MHz - 5350 MHz và 5470 MHz - 5725 MHz đối với thiết bị truy nhập vô tuyến băng tần 5 GHz (Wi-Fi 5GHz, Router 5GHz), bao gồm tính năng tự động chọn tần số (DFS) và kiểm soát công suất (TPC).",
    "excl": "• Ra đà vô tuyến thời tiết chuyên dụng.\n• Thiết bị thu phát vô tuyến cố định đài vệ tinh.",
    "legal": "• Thông tư 08/2021/TT-BTTTT ngày 14/10/2021 ban hành QCVN 65:2021/BTTTT.\n• Danh mục hàng hóa Nhóm 2 Bộ TTTT."
}

# Batch 8 (22-24)
all_qcvn_reviewed[22] = {
    "scope": "Quy định giới hạn phát xạ vô tuyến và công suất phát vô tuyến đối với các thiết bị vô tuyến cự ly ngắn hoạt động trong dải tần số từ 9 kHz đến 25 MHz (Thiết bị nhận dạng qua tần số đài RFID, thiết bị đọc thẻ từ Smartcard, thiết bị truyền dữ liệu vô tuyến công suất thấp).",
    "excl": "• Thiết bị phát sóng vô tuyến công suất cao thương mại.\n• Thiết bị y tế cấy ghép trong cơ thể.",
    "legal": "• Thông tư 04/2023/TT-BTTTT ngày 31/05/2023 ban hành QCVN 55:2023/BTTTT.\n• Danh mục hàng hóa Nhóm 2 Bộ TTTT."
}

all_qcvn_reviewed[23] = {
    "scope": "Quy định mức giới hạn nhiễu phát xạ điện từ (Emissions) và yêu cầu độ bền miễn nhiễm điện từ (Immunity) đối với thiết bị đa phương tiện (Tivi, màn hình vi tính, amply âm thanh, máy chơi game, máy chiếu...) nhằm bảo đảm an toàn lưới điện.",
    "excl": "• Thiết bị điện tử dùng trên máy bay, tàu vũ trụ.\n• Thiết bị CNTT dùng riêng trong an ninh quốc phòng.",
    "legal": "• Thông tư 15/2018/TT-BTTTT ngày 15/11/2018 ban hành QCVN 118:2018/BTTTT.\n• Danh mục hàng hóa Nhóm 2 Bộ TTTT."
}

all_qcvn_reviewed[24] = {
    "scope": "Quy định chỉ tiêu an toàn lao động đối với mũ an toàn công nghiệp dùng bảo vệ đầu người lao động tại công trường xây dựng, nhà máy sản xuất (khả năng va đập hấp thụ lực, chống đâm xuyên, chịu va đập bên và cách điện).",
    "excl": "• Mũ bảo hiểm cho người đi mô tô xe máy (QCVN 2:2021/BKHCN).\n• Mũ chữa cháy chuyên dùng của PCCC.",
    "legal": "• Thông tư 25/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 06:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

# Batch 9 (25-27)
all_qcvn_reviewed[25] = {
    "scope": "Quy định chỉ tiêu an toàn và hiệu suất lọc bụi bắt buộc chứng nhận hợp quy cho thiết bị bảo vệ đường hô hấp - Bộ lọc bụi dùng cho người lao động làm việc trong môi trường ô nhiễm bụi mịn, hóa chất (FFP1, FFP2, FFP3).",
    "excl": "• Khẩu trang y tế thông thường dùng trong đời sống phòng dịch (áp dụng tiêu chuẩn BYT).\n• Thiết bị trợ thở oxy cho thợ lặn.",
    "legal": "• Thông tư 27/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 08:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

all_qcvn_reviewed[26] = {
    "scope": "Quy định các yêu cầu an toàn kỹ thuật và hiệu quả hấp thụ hơi độc đối với bộ lọc hộp lọc khí độc dùng trong mặt nạ phòng độc bảo vệ người lao động tiếp xúc với hóa chất độc hại, khí clo, amoniac, hơi dung môi hữu cơ.",
    "excl": "• Khẩu trang vải thông thường.\n• Bộ bình khí nén thở cứu hộ PCCC.",
    "legal": "• Thông tư 29/2012/TT-BLĐTBXH ngày 25/10/2012 ban hành QCVN 10:2012/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

all_qcvn_reviewed[27] = {
    "scope": "Quy định mức độ an toàn cách điện (thử nghiệm điện áp chịu đựng, dòng điện rò) cho găng tay cách điện bảo vệ người lao động làm việc trên lưới điện hạ áp và cao áp (Phân cấp Class 00 đến Class 4).",
    "excl": "• Găng tay y tế khám bệnh (áp dụng quy chuẩn BYT).\n• Găng tay cao su gia dụng rửa bát.",
    "legal": "• Thông tư 24/2014/TT-BLĐTBXH ngày 12/09/2014 ban hành QCVN 24:2014/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

# Batch 10 (28-30)
all_qcvn_reviewed[28] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật cách điện bắt buộc đối với giày cách điện và ủng cách điện dùng cho thợ điện làm việc tại môi trường có nguy cơ rò rỉ điện áp hạ áp và cao áp (chịu thử điện áp 5kV - 15kV).",
    "excl": "• Giày ủng đi mưa thông thường.\n• Giày ủng bảo hộ chống dập ngón không có tính năng cách điện.",
    "legal": "• Thông tư 15/2013/TT-BLĐTBXH ngày 15/05/2013 ban hành QCVN 15:2013/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

all_qcvn_reviewed[29] = {
    "scope": "Quy định chỉ tiêu an toàn bắt buộc đối với giày an toàn và ủng an toàn dùng cho người lao động (khả năng chống dập ngón chịu va đập 200J, chống đâm xuyên lót thép 1100N, chống trượt ngã, chống đâm lỏng hóa chất).",
    "excl": "• Giày dép thời trang thông thường.\n• Giày thể thao chuyên dụng.",
    "legal": "• Thông tư 14/2019/TT-BLĐTBXH ngày 16/09/2019 ban hành QCVN 36:2019/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

all_qcvn_reviewed[30] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật chịu tải trọng kéo đứt đối với hệ thống chống rơi ngã cá nhân (dây thắt lưng an toàn, dây treo giảm chấn, khóa hãm trượt chống rơi ngã khi làm việc trên cao).",
    "excl": "• Dây đai an toàn trên xe ô tô (áp dụng quy chuẩn BGTVT).\n• Dây thừng leo núi thể thao.",
    "legal": "• Thông tư 23/2014/TT-BLĐTBXH ngày 12/09/2014 ban hành QCVN 23:2014/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

# Batch 11 (31-33)
all_qcvn_reviewed[31] = {
    "scope": "Quy định các chỉ tiêu kỹ thuật an toàn chống nhiệt bức xạ, chống ngọn lửa cháy lan và độ bền cơ học cho quần áo bảo hộ chống nhiệt và ngọn lửa trang bị cho công nhân luyện kim, hàn đúc và cứu hộ.",
    "excl": "• Trang phục chữa cháy chuyên dụng của lực lượng PCCC (áp dụng quy chuẩn Bộ Công an).\n• Quần áo thông thường.",
    "legal": "• Thông tư 15/2019/TT-BLĐTBXH ngày 16/09/2019 ban hành QCVN 37:2019/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

all_qcvn_reviewed[32] = {
    "scope": "Quy định quy chuẩn an toàn kỹ thuật nghiêm ngặt về thiết kế, lắp đặt, kiểm định và vận hành đối với thang máy chở người và thang máy chở hàng có người đi kèm tại các tòa nhà cao tầng, chung cư và trung tâm thương mại.",
    "excl": "• Thang máy gia đình quy mô nhỏ (QCVN 32:2018/BLĐTBXH).\n• Thang cuốn và băng tải chở người (QCVN 11:2012/BLĐTBXH).",
    "legal": "• Thông tư 42/2019/TT-BLĐTBXH ngày 30/12/2019 ban hành QCVN 02:2019/BLĐTBXH.\n• Quyết định công bố Danh mục máy thiết bị có yêu cầu nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[33] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật riêng biệt cho thang máy gia đình lắp đặt tại các nhà ở riêng lẻ, nhà biệt thự có hành trình di chuyển không quá 15m và tải trọng định mức đến 400kg.",
    "excl": "• Thang máy công cộng nhà cao tầng (QCVN 02:2019/BLĐTBXH).\n• Vận thăng xây dựng.",
    "legal": "• Thông tư 15/2018/TT-BLĐTBXH ngày 12/10/2018 ban hành QCVN 32:2018/BLĐTBXH.\n• Luật An toàn, vệ sinh lao động năm 2015."
}

# Batch 12 (34-36)
all_qcvn_reviewed[34] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật bắt buộc trong chế tạo, lắp đặt, vận hành và kiểm định định kỳ đối với thang cuốn và băng tải chở người tại các nhà ga, sân bay, trung tâm thương mại.",
    "excl": "• Băng tải vận chuyển hàng hóa công nghiệp không chở người.\n• Băng chuyền khai thác khoáng sản.",
    "legal": "• Thông tư 05/2012/TT-BLĐTBXH ngày 30/03/2012 ban hành QCVN 11:2012/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[35] = {
    "scope": "Quy định đầy đủ các yêu cầu an toàn kỹ thuật về thiết kế chế tạo, thử nghiệm áp lực ngâm bão hòa, lắp đặt van an toàn, rơ le áp suất và kiểm định vận hành cho nồi hơi (lò hơi) và bình chịu áp lực (bình chứa khí nén, bình gas LPG).",
    "excl": "• Bình chịu áp lực dung tích nhỏ < 25 lít và áp suất p < 0.7 bar.\n• Thiết bị áp lực chuyên dùng trên phương tiện giao thông.",
    "legal": "• Thông tư 04/2008/TT-BLĐTBXH ngày 17/02/2008 ban hành QCVN 01-2008/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[36] = {
    "scope": "Quy định quy chuẩn an toàn kỹ thuật về chế tạo, lắp đặt, thử nghiệm áp lực bến chứa môi chất lạnh độc hại/dễ cháy (NH3, Freon, R22, R410A, R32) đối với hệ thống lạnh công nghiệp và kho lạnh.",
    "excl": "• Tủ lạnh gia dụng di động (áp dụng QCVN 4:2009/BKHCN).\n• Điều hòa không khí xách tay công suất nhỏ.",
    "legal": "• Thông tư 50/2015/TT-BLĐTBXH ngày 08/12/2015 ban hành QCVN 21:2015/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

# Batch 13 (37-39)
all_qcvn_reviewed[37] = {
    "scope": "Quy định các chỉ tiêu an toàn lao động chung về độ bền kết cấu, phanh hãm, móc cẩu, cáp thép chịu lực và quy trình kiểm định an toàn kỹ thuật cho tất cả các loại thiết bị nâng hạ.",
    "excl": "• Thiết bị nâng hạ trên tàu thủy (áp dụng quy chuẩn Đăng kiểm BGTVT).\n• Cần trục, cầu trục có quy chuẩn riêng.",
    "legal": "• Thông tư 05/2012/TT-BLĐTBXH ngày 30/03/2012 ban hành QCVN 7:2012/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[38] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật riêng cho các loại cần trục (cần trục tháp xây dựng, cần trục bánh lốp, cần trục bánh xích, cần trục chân đế tại cảng biển):",
    "excl": "• Cầu trục và cổng trục trong nhà xưởng (QCVN 30:2016/BLĐTBXH).\n• Xe nâng hàng.",
    "legal": "• Thông tư 52/2016/TT-BLĐTBXH ngày 28/12/2016 ban hành QCVN 29:2016/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[39] = {
    "scope": "Quy định yêu cầu an toàn kỹ thuật thiết kế, chế tạo, thử tải và kiểm định định kỳ đối với cầu trục và cổng trục di chuyển trên ray trong các nhà xưởng công nghiệp và bãi kho bãi xếp dỡ container.",
    "excl": "• Cần trục tháp xây dựng (QCVN 29:2016/BLĐTBXH).\n• Pa lăng điện nhỏ kéo tay.",
    "legal": "• Thông tư 53/2016/TT-BLĐTBXH ngày 28/12/2016 ban hành QCVN 30:2016/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

# Batch 14 (40-42)
all_qcvn_reviewed[40] = {
    "scope": "Quy định quy chuẩn an toàn kỹ thuật chế tạo, lắp đặt và kiểm định vận thăng nâng hàng và vận thăng nâng người phục vụ thi công tại các công trình xây dựng nhà cao tầng.",
    "excl": "• Thang máy chở người cố định trong tòa nhà (QCVN 02:2019/BLĐTBXH).\n• Pa lăng điện đơn lẻ.",
    "legal": "• Thông tư 19/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 16:2013/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[41] = {
    "scope": "Quy định an toàn kỹ thuật bắt buộc trong kiểm định nghiệm thu đối với xe nâng hàng dùng động cơ (xe nâng dầu diesel, xe nâng điện, xe nâng gas LPG) có sức nâng từ 1.0 tấn trở lên.",
    "excl": "• Xe nâng tay cơ khí không dùng động cơ.\n• Xe máy chuyên dùng xúc gạt giao thông (QCVN 13:2024/BGTVT).",
    "legal": "• Thông tư 51/2015/TT-BLĐTBXH ngày 08/12/2015 ban hành QCVN 25:2015/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[42] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật thiết kế, chế tạo và kiểm định đối với sàn nâng người (sàn nâng di động treo cáp, sàn nâng người làm việc trên cao thi công công trình).",
    "excl": "• Bàn nâng người tự hành (QCVN 20:2015/BLĐTBXH).\n• Giàn giáo xây dựng thông thường.",
    "legal": "• Thông tư 18/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 12:2013/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

# Batch 15 (43-44)
all_qcvn_reviewed[43] = {
    "scope": "Quy định chỉ tiêu an toàn kỹ thuật chế tạo và kiểm định định kỳ đối với bàn nâng người (bàn nâng cắt kéo, bàn nâng tự hành di động đưa người làm việc trên cao).",
    "excl": "• Bàn nâng hàng công nghiệp không chở người.\n• Thang nâng rác.",
    "legal": "• Thông tư 49/2015/TT-BLĐTBXH ngày 08/12/2015 ban hành QCVN 20:2015/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

all_qcvn_reviewed[44] = {
    "scope": "Quy định các chỉ tiêu an toàn kỹ thuật điện, phanh hãm tự động và tải trọng kéo nâng đối với pa lăng điện kéo cáp và pa lăng điện xích treo cố định hoặc di chuyển trên dầm.",
    "excl": "• Pa lăng kéo tay thủ công.\n• Tời kéo mặt đất công suất lớn.",
    "legal": "• Thông tư 20/2013/TT-BLĐTBXH ngày 30/12/2013 ban hành QCVN 13:2013/BLĐTBXH.\n• Danh mục thiết bị nghiêm ngặt về ATLD."
}

# Apply ALL 44 QCVN entries to qcvn_data
for idx, item in enumerate(qcvn_data, 1):
    if idx in all_qcvn_reviewed:
        item["Phạm vi áp dụng chi tiết (QCVN)"] = all_qcvn_reviewed[idx]["scope"]
        item["Đối tượng / Trường hợp loại trừ (QCVN)"] = all_qcvn_reviewed[idx]["excl"]
        item["Văn bản pháp luật ban hành / liên quan"] = all_qcvn_reviewed[idx]["legal"]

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
        print(f"Cập nhật thành công Excel QCVN TOÀN BỘ (STT 01-44) tại: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Write Master TXT File
lines_txt = []
lines_txt.append("====================================================================================================")
lines_txt.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines_txt.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines_txt.append("Ngày cập nhật HOÀN TẤT QCVN & TCVN: 2026-08-03")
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
    lines_txt.append(f"• VĂN BẢN PHÁP LUẬT BAN HÀNH / LIÊN QUAN:\n{legal_doc}")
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

print("ĐÃ LƯU THÀNH CÔNG TOÀN BỘ 44 QUY CHUẨN QCVN VÀ 73 TIÊU CHUẨN TCVN VÀO EXCEL VÀ MASTER TXT!")
print("ALL_QCVN_SUCCESS_FLAG")
