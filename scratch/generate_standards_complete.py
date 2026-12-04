import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

# ----------------- SHEET 1: QCVN & TCVN liên quan -----------------
qcvn_data = [
    # 1. QCVN 16:2023/BXD
    {
        "Quy chuẩn (QCVN)": "QCVN 16:2023/BXD",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm, hàng hóa vật liệu xây dựng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng cho các sản phẩm, hàng hóa vật liệu xây dựng Nhóm 2 (xi măng, cát, cốt liệu, đá ốp lát, gạch, ngói, kính xây dựng, tấm thạch cao...) sản xuất trong nước, nhập khẩu, kinh doanh và sử dụng trong công trình tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hàng mẫu quảng cáo (không giá trị sử dụng) hoặc mẫu thử nghiệm nghiên cứu.\n• Hàng trưng bày triển lãm tạm nhập tái xuất.\n• Quà biếu tặng trong định mức miễn thuế.\n• Hàng quá cảnh, chuyển khẩu.\n• Hàng khẩn cấp phòng thiên tai.\n• Hàng quốc phòng an ninh.",
        "Bộ quản lý chuyên ngành": "Bộ Xây dựng (BXD)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 2682:2020, TCVN 6260:2020, TCVN 6016:2011, TCVN 1450:2009, TCVN 1451:1998, TCVN 1452:2023, TCVN 1453:2023, TCVN 3113:2022, TCVN 3118:2022, TCVN 7959:2017, TCVN 8826:2011, TCVN 2090:2015, TCVN 2097:2015, TCVN 4732:2016",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 2682 & 6260: Xi măng poóc lăng (thường/hỗn hợp)\n• TCVN 6016: Thử cường độ xi măng\n• TCVN 1450 & 1451: Gạch đất sét nung (rỗng/đặc)\n• TCVN 1452 & 1453: Ngói đất sét nung / Ngói bê tông\n• TCVN 3113 & 3118: Thử độ hút nước & chịu nén bê tông\n• TCVN 7959: Bê tông khí chưng áp (AAC)\n• TCVN 8826: Phụ gia bê tông\n• TCVN 2090 & 2097: Sơn và vecni (lấy mẫu/thử cắt ô)\n• TCVN 4732: Đá ốp lát tự nhiên",
        "Lĩnh vực quản lý": "Vật liệu xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 41/2026/TT-BXD\n(thay thế Thông tư 10/2024/TT-BXD, điều chỉnh QCVN 16:2023/BXD)"
    },
    # 2. QCVN 4:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 4:2009/BKHCN\n(Sửa đổi 1:2016)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đối với thiết bị điện và điện tử",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng cho các thiết bị điện và điện tử hạ áp (điện áp 50V-1000V xoay chiều; 75V-1500V một chiều) sử dụng trong gia đình hoặc dịch vụ thương mại tương tự.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không bao gồm thiết bị y tế.\n• Không bao gồm thiết bị viễn thông và công nghệ thông tin.\n• Dây và cáp điện đã lắp sẵn bên trong thiết bị hoàn chỉnh hoặc nhập khẩu để sản xuất hàng xuất khẩu.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5699-1:2010 (IEC 60335-1), TCVN 5699-2-21:2007, TCVN 5699-2-2, TCVN 5699-2-7, TCVN 5699-2-40, TCVN 5699-2-15, TCVN 5699-2-3, TCVN 5699-2-9, TCVN 5699-2-25, TCVN 5699-2-8, TCVN 5699-2-23",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5699-1: Yêu cầu chung về an toàn thiết bị gia dụng\n• TCVN 5699-2-21: Bình đun nước nóng có dự trữ\n• TCVN 5699-2-2: Máy hút bụi\n• TCVN 5699-2-7: Máy giặt\n• TCVN 5699-2-40: Điều hòa không khí và bơm nhiệt\n• TCVN 5699-2-15: Thiết bị đun chất lỏng (ấm siêu tốc)\n• TCVN 5699-2-3: Bàn là điện\n• TCVN 5699-2-9: Lò nướng bánh mì, lò nướng di động\n• TCVN 5699-2-25: Lò vi sóng\n• TCVN 5699-2-8: Máy cạo râu, tông đơ cắt tóc\n• TCVN 5699-2-23: Thiết bị chăm sóc da hoặc tóc (máy sấy tóc)",
        "Lĩnh vực quản lý": "Thiết bị điện - điện tử",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2009/TT-BKHCN\nThông tư 21/2016/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 3. QCVN 9:2012/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 9:2012/BKHCN\n(Sửa đổi 1:2018)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị điện và điện tử gia dụng và các mục đích tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng đối với giới hạn phát xạ nhiễu điện từ (phát xạ nhiễu vô tuyến) từ các thiết bị điện - điện tử gia dụng và các mục đích tương tự.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không quy định về khả năng miễn nhiễm của thiết bị.\n• Thiết bị sử dụng nguồn điện 3 pha.\n• Các thiết bị chuyên dụng công nghiệp nặng.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7492-1 (CISPR 14-1), TCVN 7492-2 (CISPR 14-2), TCVN 7189 (CISPR 22), TCVN 7317 (CISPR 24)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm",
        "Lĩnh vực quản lý": "Thiết bị điện - điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2012/TT-BKHCN\nThông tư 07/2018/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 4. QCVN 19:2019/BKHCN & QCVN 19:2025/BKHCN (MỚI - ĐÈN LED)
    {
        "Quy chuẩn (QCVN)": "QCVN 19:2019/BKHCN\n(QCVN 19:2025/BKHCN)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm chiếu sáng bằng công nghệ LED",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn điện và tương thích điện từ (EMC) đối với các sản phẩm chiếu sáng bằng công nghệ LED (bóng đèn LED, đèn LED cố định, đèn LED di động, LED dây...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Đèn LED dùng riêng cho y tế hoặc nghiên cứu đặc thù.\n• Màn hình LED quảng cáo/tivi màn hình hiển thị.\n• Đèn tín hiệu giao thông.\n• Đèn dùng trên các phương tiện vận tải đường bộ/sắt/thủy/hàng không.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 10885-1:2015, TCVN 10885-2-1:2015, TCVN 11844:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 10885-1 & 10885-2-1: Thử nghiệm tính năng và độ bền của đèn điện công nghệ LED.\n• TCVN 11844: Thử nghiệm hiệu suất năng lượng tối thiểu cho bóng đèn LED.",
        "Lĩnh vực quản lý": "Thiết bị chiếu sáng (LED)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 08/2019/TT-BKHCN\nThông tư 56/2025/TT-BKHCN (QCVN 19:2025)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 5. QCVN 25:2025/BKHCN (MỚI - CÔNG TẮC, Ổ CẮM)
    {
        "Quy chuẩn (QCVN)": "QCVN 25:2025/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị điện dùng cho lắp đặt điện trong gia đình và hệ thống lắp đặt tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn đối với các phụ kiện lắp đặt điện cố định như ổ cắm điện, phích cắm điện, công tắc điện (bộ đóng cắt) dùng cho hệ thống điện hạ áp đến 440V AC trong gia đình và công trình dân dụng.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Ổ cắm/phích cắm có dòng điện danh định > 32 A.\n• Công tắc điện có dòng điện danh định > 20 A.\n• Công tắc thiết kế để lắp đặt tích hợp trong thiết bị điện gia dụng.\n• Áptômát có dòng điện danh định > 63 A.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6188-1:2007 (IEC 60884-1), TCVN 6480-1:2008 (IEC 60669-1)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6188-1: Quy định an toàn và kết cấu cho phích cắm và ổ cắm điện dùng trong gia đình.\n• TCVN 6480-1: Yêu cầu an toàn và độ bền cho công tắc đóng cắt lắp đặt cố định.",
        "Lĩnh vực quản lý": "Thiết bị lắp đặt điện dân dụng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 01/2025/TT-BKHCN (hiệu lực từ 01/04/2025, lộ trình bắt buộc từ 01/04/2027)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 6. QCVN 117:2023/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 117:2023/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối thông tin di động mặt đất",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật đối với thiết bị đầu cuối thông tin di động mặt đất (điện thoại di động, máy tính bảng có SIM di động) kết nối mạng 4G, 5G sử dụng tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chuyên dụng quân đội, công an.\n• Thiết bị không có chức năng lắp đặt hoặc kết nối thẻ SIM di động.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684, TCVN 7189",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tiêu chuẩn về tương thích điện từ của thiết bị vô tuyến điện cực ngắn\n• TCVN 7189: Đặc tính nhiễu vô tuyến của thiết bị CNTT",
        "Lĩnh vực quản lý": "Thông tin và Truyền thông",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 7. QCVN 132:2022/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 132:2022/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn thiết bị đầu cuối viễn thông và công nghệ thông tin",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn về điện, nhiệt, cháy, bức xạ đối với thiết bị đầu cuối viễn thông và CNTT (modem, router, máy tính, điện thoại bàn...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị công nghiệp nặng.\n• Thiết bị không kết nối trực tiếp với mạng viễn thông công cộng.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7317, TCVN 11816",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm\n• TCVN 11816: Đặc tính an toàn đối với thiết bị CNTT viễn thông",
        "Lĩnh vực quản lý": "Thông tin và Truyền thông (An toàn)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 8. QCVN 01:2017/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 01:2017/BCT\n(Sửa đổi 1:2026)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mức giới hạn hàm lượng formaldehyt và các amin thơm chuyển hóa từ thuốc nhuộm azo trong sản phẩm dệt may",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng đối với sản phẩm dệt may (quần áo, vải, thảm, phụ kiện, ga gối đệm...) trước khi đưa ra thị trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hành lý người nhập cảnh, tài sản di chuyển định mức miễn thuế.\n• Hàng ngoại giao, quà tặng miễn thuế.\n• Hàng mẫu quảng cáo (không sử dụng), mẫu nghiên cứu phục vụ sản xuất.\n• Hàng tạm nhập tái xuất, quá cảnh, trung chuyển.\n• Hàng đưa vào kho ngoại quan (không tiêu thụ trong nước).",
        "Bộ quản lý chuyên ngành": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 11529:2016, TCVN 10965:2015",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 11529: Phương pháp xác định hàm lượng formaldehyt trong xơ sợi và sản phẩm dệt\n• TCVN 10965: Phương pháp xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Lĩnh vực quản lý": "Sản phẩm dệt may",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2017/TT-BCT\nThông tư 33/2026/TT-BCT"
    },
    # 9. QCVN 05A:2020/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 05A:2020/BCT\n(Sửa đổi 1:2024)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định về an toàn kỹ thuật trong sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn) tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hóa chất phóng xạ.\n• Hóa chất phục vụ chuyên biệt mục đích quốc phòng, an ninh.",
        "Bộ quản lý chuyên ngành": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4604:2012, TCVN 3890:2023, TCVN 5507:2002",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4604: Thiết kế kiến trúc nhà công nghiệp\n• TCVN 3890: Phương tiện PCCC cho nhà và công trình\n• TCVN 5507: Quy phạm an toàn sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Lĩnh vực quản lý": "Hóa chất nguy hiểm",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2020/TT-BCT\nThông tư 19/2024/TT-BCT (sửa đổi)\nThông tư 01/2026/TT-BCT"
    },
    # 10. QCVN 12-23:2024/BCT -> QCVN 12-29:2024/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-23:2024/BCT\nđến\nQCVN 12-29:2024/BCT",
        "Tên Quy chuẩn (QCVN)": "Các Quy chuẩn kỹ thuật quốc gia về an toàn vật liệu nổ công nghiệp (Thuốc nổ amonit, mồi nổ, kíp nổ...)",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật đối với vật liệu nổ công nghiệp (thuốc nổ, kíp nổ, mồi nổ...) sản xuất, nhập khẩu và sử dụng trong khai thác mỏ và công trình tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Vũ khí, thuốc nổ quân dụng dùng riêng cho quốc phòng, an ninh quốc gia.",
        "Bộ quản lý chuyên ngành": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6421, TCVN 6422, TCVN 7298",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6421: Thuốc nổ công nghiệp - Phương pháp thử\n• TCVN 6422: Kíp nổ công nghiệp - Phương pháp thử\n• TCVN 7298: Thuốc nổ amonit - Yêu cầu kỹ thuật",
        "Lĩnh vực quản lý": "Vật liệu nổ công nghiệp",
        "Văn bản pháp luật ban hành / liên quan": "Các Thông tư của Bộ Công Thương ban hành năm 2024 (ví dụ: Thông tư 41/2024/TT-BCT, v.v.)"
    },
    # 11. QCVN 13:2023/BGTVT
    {
        "Quy chuẩn (QCVN)": "QCVN 13:2023/BGTVT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn kỹ thuật và bảo vệ môi trường đối với xe máy chuyên dùng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật và khí thải đối với xe máy chuyên dùng (nâng, cẩu, máy đào, máy lu, máy ủi...) tham gia giao thông hoặc hoạt động tại công trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe ô tô tải, ô tô chở người thông thường.\n• Xe máy chuyên dùng dùng riêng trong nội bộ sân bay hoặc cảng quân sự đặc thù.",
        "Bộ quản lý chuyên ngành": "Bộ Giao thông vận tải (BGTVT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7772",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7772: Xe máy chuyên dùng - Phân loại, thông số kỹ thuật và các quy định an toàn chung",
        "Lĩnh vực quản lý": "Xe máy chuyên dùng (xe nâng, xúc...)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 45/2023/TT-BGTVT\nThông tư 12/2022/TT-BGTVT\nThông tư 62/2024/TT-BGTVT"
    },
    # 12. QCVN 1:2022/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 1:2022/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về xăng, nhiên liệu điêzen và nhiên liệu sinh học",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định mức giới hạn đặc tính cơ học, hóa học và quản lý đối với xăng không chì, nhiên liệu điêzen (DO) và nhiên liệu sinh học lưu thông trên thị trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Nhiên liệu chuyên dụng dùng cho máy bay hàng không dân dụng hoặc quân sự.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6705, TCVN 5689, TCVN 7716",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6705: Xăng không chì - Yêu cầu kỹ thuật\n• TCVN 5689: Nhiên liệu điêzen - Yêu cầu kỹ thuật\n• TCVN 7716: Nhiên liệu sinh học - Yêu cầu kỹ thuật",
        "Lĩnh vực quản lý": "Xăng dầu và nhiên liệu",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 16/2022/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 13. QCVN 2:2008/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 2:2008/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mũ bảo hiểm cho người đi mô tô, xe máy",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra chất lượng an toàn đối với mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện khi tham gia giao thông đường bộ.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mũ bảo hiểm dùng cho đua xe thể thao chuyên nghiệp.\n• Mũ bảo hộ lao động dùng trong nhà xưởng.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5756:2001",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5756: Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Lĩnh vực quản lý": "Đồ dùng bảo hộ cá nhân",
        "Văn bản pháp luật ban hành / liên quan": "Quyết định 2711/QĐ-BKHCN"
    },
    # 14. QCVN 3:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 3:2009/BKHCN\n(Sửa đổi 1:2019)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đồ chơi trẻ em",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn cơ lý, tính cháy, hóa học đối với đồ chơi thiết kế dành cho trẻ em dưới 16 tuổi sử dụng khi chơi.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe đạp có chiều cao yên tối đa $> 435$ mm.\n• Súng hơi, súng bắn đá cao su.\n• Mũi tên thể thao có đầu nhọn kim loại.\n• Thiết bị dùng trong sân chơi công cộng.\n• Mô hình lắp ráp cho người trên 16 tuổi.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6238-1:2011, TCVN 6238-2:2011, TCVN 6238-3:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6238-1: Tính chất cơ lý của đồ chơi trẻ em\n• TCVN 6238-2: Tính chất chống cháy của đồ chơi trẻ em\n• TCVN 6238-3: Giới hạn sự thôi nhiễm của các nguyên tố độc hại trong đồ chơi",
        "Lĩnh vực quản lý": "Đồ chơi trẻ em",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 18/2009/TT-BKHCN\nThông tư 09/2019/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 15. QCVN 12-1:2011/BYT (MỚI - BAO BÌ NHỰA)
    {
        "Quy chuẩn (QCVN)": "QCVN 12-1:2011/BYT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn vệ sinh đối với bao bì, dụng cụ bằng nhựa tổng hợp tiếp xúc trực tiếp với thực phẩm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn vệ sinh, giới hạn thôi nhiễm kim loại nặng đối với bao bì, hộp, chai lọ, dụng cụ chứa đựng bằng nhựa tổng hợp tiếp xúc trực tiếp với thực phẩm.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hộp nhựa đựng hóa chất công nghiệp, dầu nhớt.\n• Đồ chơi trẻ em bằng nhựa (quản lý theo QCVN 3).\n• Thiết bị nhựa dùng trong y tế.",
        "Bộ quản lý chuyên ngành": "Bộ Y tế (BYT)",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn kiểm nghiệm thôi nhiễm, TCVN 12-1",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các tiêu chuẩn kiểm nghiệm giới hạn thôi nhiễm cặn khô, kim loại nặng chì, cadmi trong nhựa.",
        "Lĩnh vực quản lý": "Bao bì thực phẩm (Nhựa)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2024/TT-BYT\nThông tư 15/2024/TT-BYT"
    },
    # 16. QCVN 12-3:2011/BYT (MỚI - BAO BÌ KIM LOẠI)
    {
        "Quy chuẩn (QCVN)": "QCVN 12-3:2011/BYT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn vệ sinh đối với bao bì, dụng cụ bằng kim loại tiếp xúc trực tiếp với thực phẩm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn vệ sinh đối với lon sữa, hộp thiếc, dụng cụ ăn uống inox, nhôm tiếp xúc trực tiếp với thực phẩm.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Lon thiếc đựng hóa chất, sơn công nghiệp.\n• Linh kiện, thiết bị kim loại lắp ráp máy móc thực phẩm.",
        "Bộ quản lý chuyên ngành": "Bộ Y tế (BYT)",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn kiểm nghiệm kim loại tiếp xúc thực phẩm",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các tiêu chuẩn thử nghiệm giới hạn thôi nhiễm Arsen, Cadimi, Chì, Phenol và Formaldehyd.",
        "Lĩnh vực quản lý": "Bao bì thực phẩm (Kim loại)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2024/TT-BYT"
    }
]

# ----------------- SHEET 2: Chi tiết TCVN -----------------
details_data = [
    # 1. TCVN 5699-1:2010
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-1:2010\n(IEC 60335-1:2010)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các thiết bị điện dùng trong gia đình và các mục đích tương tự (bao gồm cả thiết bị trong cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng) với điện áp danh định:\n• ≤ 250 V đối với thiết bị một pha.\n• ≤ 480 V đối với các thiết bị khác.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị được thiết kế dùng riêng cho mục đích công nghiệp.\n• Thiết bị sử dụng ở nơi có điều kiện môi trường đặc biệt (ăn mòn, cháy nổ).\n• Thiết bị nghe nhìn và điện tử tương tự (TCVN 6385).\n• Thiết bị y tế (TCVN 7303).\n• Dụng cụ điện cầm tay.",
        "Yêu cầu kỹ thuật tóm tắt": "• Bảo vệ chống chạm vào bộ phận mang điện.\n• Khử nguy cơ phát nóng, rò điện, đánh lửa.\n• Yêu cầu cấu tạo (khe hở không khí, chiều dài đường rò ≥ 8mm).\n• Khả năng chịu ẩm, bền cơ học và chịu cháy.\n• Nhãn mác rõ ràng về điện áp, công suất.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN\nQCVN 9:2012/BKHCN"
    },
    # 2. TCVN 5699-2-21:2007
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-21:2007\n(IEC 60335-2-21:2004)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 2-21: Yêu cầu cụ thể đối với bình đun nước nóng có dự trữ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho bình đun nước nóng có dự trữ bằng điện dùng trong gia đình và các mục đích tương tự, được thiết kế để đun nóng nước dưới nhiệt độ sôi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị đun nước nóng tức thời (sử dụng TCVN 5699-2-35).\n• Thiết bị đun chất lỏng thương mại.\n• Bình đun nước công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu bắt buộc lắp đặt thiết bị giới hạn nhiệt độ và thiết bị xả áp suất (an toàn chống nổ bình).\n• Chống thâm nhập nước (tối thiểu IPX1, nếu dùng trong nhà tắm phải là IPX4).\n• Độ bền cơ học của ruột bình dưới áp suất làm việc định mức (thường thử nghiệm ở áp suất gấp 2 lần áp suất làm việc).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    # 3. TCVN 5699-2-23:2013
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-23:2013\n(IEC 60335-2-23:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 2-23: Yêu cầu cụ thể đối với thiết bị chăm sóc da hoặc tóc",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho thiết bị điện dùng để chăm sóc da hoặc tóc của con người trong gia đình hoặc dịch vụ thương mại (máy sấy tóc, máy uốn tóc, máy xông hơi mặt...).",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị cạo râu và tông đơ cắt tóc (TCVN 5699-2-8).\n• Thiết bị bức xạ cực tím và hồng ngoại (TCVN 5699-2-27).\n• Thiết bị y tế chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thiết bị sấy tóc cầm tay phải có cơ chế tự ngắt khi bị quá nhiệt (khi cửa gió bị tắc).\n• Dây nguồn chịu lực kéo uốn lớn.\n• Yêu cầu bảo vệ chống bỏng da do nhiệt độ bề mặt vỏ quá cao.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    # 4. TCVN 7492-1:2010
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7492-1:2010\n(CISPR 14-1:2009)",
        "Tên Tiêu chuẩn (TCVN)": "Tương thích điện từ - Yêu cầu đối với thiết bị điện gia dụng, dụng cụ điện cầm tay và các thiết bị tương tự - Phần 1: Phát xạ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc hạn chế phát xạ nhiễu tần số vô tuyến từ các thiết bị gia dụng có động cơ hoặc thanh đốt, dụng cụ điện cầm tay, thiết bị điện tử đồ chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị điện tử viễn thông và CNTT (áp dụng TCVN 7189).\n• Thiết bị chiếu sáng (áp dụng TCVN 7186).\n• Thiết bị dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Đo kiểm mức nhiễu liên tục và nhiễu ngắt quãng (nhiễu click).\n• Đo điện áp nhiễu tại các đầu nối nguồn điện trong dải tần 150 kHz đến 30 MHz.\n• Đo công suất nhiễu trong dải tần 30 MHz đến 300 MHz.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 9:2012/BKHCN"
    },
    # 5. TCVN 10885-1:2015 (MỚI - TÍNH NĂNG LED)
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10885-1:2015\n(IEC 62722-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "Tính năng của đèn điện - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng thử nghiệm tính năng cho các sản phẩm đèn điện nói chung và đèn điện sử dụng công nghệ LED chiếu sáng thông dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Đèn điện dùng trong trang trí đặc thù, đèn hiệu ứng sân khấu.\n• Đèn chỉ dẫn thoát hiểm chuyên dụng có quy chuẩn riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu về quang thông, công suất tiêu thụ thực tế không được sai lệch quá 10% so với công bố.\n• Chỉ số truyền màu Ra (CRI) và nhiệt độ màu CCT.\n• Tuổi thọ màng LED và hệ số duy trì quang thông.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 19:2019/BKHCN"
    },
    # 6. TCVN 6188-1:2007 (MỚI - Ổ CẮM)
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6188-1:2007\n(IEC 60884-1:2002)",
        "Tên Tiêu chuẩn (TCVN)": "Phích cắm và ổ cắm dùng trong gia đình và các mục đích tương tự - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho phích cắm và ổ cắm cố định hoặc di động chỉ dùng với điện xoay chiều AC, điện áp danh định từ 50V đến 440V, dòng điện danh định không vượt quá 32A.",
        "Trường hợp / Đối tượng loại trừ": "• Phích cắm và ổ cắm dùng trong công nghiệp nặng.\n• Bộ nối thiết bị điện tử.\n• Phích cắm và ổ cắm di động dùng cho mạch điện áp cực thấp (ELV).",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng bảo vệ chống điện giật (không thể chạm tay vào bộ phận mang điện khi phích cắm đã cắm một phần).\n• Khả năng chống ẩm và độ bền cách điện chịu được điện áp thử 2000V.\n• Độ bền cơ học (thử va đập và rơi tự do).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 25:2025/BKHCN"
    },
    # 7. TCVN 6480-1:2008 (MỚI - CÔNG TẮC)
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6480-1:2008\n(IEC 60669-1:2007)",
        "Tên Tiêu chuẩn (TCVN)": "Bộ đóng cắt dùng cho hệ thống lắp đặt điện cố định trong gia đình và các hệ thống tương tự - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các công tắc đóng cắt thao tác bằng tay dùng cho mạch điện AC hạ áp không vượt quá 440V, dòng điện danh định không vượt quá 63A.",
        "Trường hợp / Đối tượng loại trừ": "• Công tắc lắp đặt tích hợp bên trong thiết bị điện gia dụng.\n• Bộ đóng cắt tự động dòng lớn công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng đóng cắt và vận hành bình thường (thử nghiệm chịu tải 40.000 lần đóng cắt liên tục không hỏng).\n• Giới hạn độ tăng nhiệt độ đầu nối dây không được vượt quá 45K.\n• Chịu nhiệt độ cao và khả năng chống cháy nổ vỏ nhựa.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 25:2025/BKHCN"
    },
    # 8. TCVN 6238-1:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-1:2017\n(ISO 8124-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 1: Các khía cạnh an toàn liên quan đến tính chất cơ lý",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả các loại đồ chơi được thiết kế hoặc công bố rõ ràng dành cho trẻ em dưới 14 tuổi sử dụng khi chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Xe đạp có chiều cao yên lớn (>435mm).\n• Dụng cụ thể thao chuyên dụng, nhạc cụ.\n• Mô hình sưu tầm cho người trên 14 tuổi.\n• Thiết bị dùng ở sân chơi công cộng.\n• Đồ chơi điện công suất lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Không được có cạnh sắc, đầu nhọn gây xước da.\n• Đồ chơi cho trẻ dưới 3 tuổi không được có các chi tiết nhỏ lọt vào ống thử (ngăn ngừa rủi ro ngạt thở).\n• Thử nghiệm rơi tự do, kéo, nén để đảm bảo không bị vỡ thành mảnh nhọn.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2009/BKHCN"
    },
    # 9. TCVN 6238-3:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-3:2011\n(ISO 8124-3:2010)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 3: Giới hạn sự thôi nhiễm của một số nguyên tố độc hại",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc xác định mức độ thôi nhiễm (hòa tan) của các kim loại nặng có trong vật liệu làm đồ chơi trẻ em dưới 14 tuổi.",
        "Trường hợp / Đối tượng loại trừ": "• Các vật liệu không thể tiếp xúc trực tiếp bằng miệng, da hoặc không thể nuốt phải trong điều kiện chơi thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "Giới hạn hàm lượng tối đa thôi nhiễm (mg/kg vật liệu) của 08 kim loại nặng:\n• Chì (Pb) $\le$ 90 ppm, Bari (Ba) $\le$ 1000 ppm, Cadimi (Cd) $\le$ 75 ppm, Crom (Cr) $\le$ 60 ppm, Thủy ngân (Hg) $\le$ 60 ppm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2009/BKHCN"
    },
    # 10. TCVN 5756:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5756:2017",
        "Tên Tiêu chuẩn (TCVN)": "Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại mũ bảo hiểm dùng cho người đi xe mô tô, xe máy, xe đạp điện, xe máy điện tham gia giao thông đường bộ.",
        "Trường hợp / Đối tượng loại trừ": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao thành tích cao.\n• Mũ bảo hộ lao động công nghiệp.\n• Mũ bảo hiểm quân sự/công an chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Mũ phải gồm vỏ mũ, đệm hấp thụ xung động, quai đeo.\n• Thử độ hấp thụ xung động (gia tốc dội ngược cực đại không quá 300g).\n• Thử độ bền đâm xuyên (mũ không được chạm vào mô hình đầu).\n• Thử độ bền quai đeo (không bị tuột khóa hoặc đứt quai).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 2:2008/BKHCN"
    },
    # 11. TCVN 3890:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3890:2023",
        "Tên Tiêu chuẩn (TCVN)": "Phòng cháy chữa cháy - Phương tiện phòng cháy và chữa cháy cho nhà và công trình - Trang bị, bố trí",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với việc trang bị, bố trí phương tiện PCCC cho nhà, công trình khi xây dựng mới, cải tạo tăng quy mô, hoặc chuyển đổi công năng sử dụng tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Nhà và công trình hiện hữu đã nghiệm thu và sử dụng ổn định mà không có sự cải tạo, thay đổi công năng.\n• Các thiết bị đặc thù quân sự hoặc công trình ngầm sâu có tiêu chuẩn riêng biệt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định chi tiết định mức bố trí bình chữa cháy xách tay (khoảng cách di chuyển đến bình không quá 20m).\n• Yêu cầu bắt buộc lắp đặt hệ thống báo cháy tự động, chữa cháy tự động (sprinkler) dựa trên diện tích và hạng nguy hiểm cháy nổ của công trình.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 06:2022/BXD\nThông tư 19/2024/TT-BCT"
    },
    # 12. TCVN 5507:2002
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5507:2002",
        "Tên Tiêu chuẩn (TCVN)": "Hóa chất nguy hiểm - Quy phạm an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi hoạt động sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn).",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất phóng xạ.\n• Hóa chất chuyên dùng quốc phòng, an ninh được quản lý riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Nhà xưởng, kho chứa hóa chất phải có hệ thống thông gió, tường chống cháy, đê ngăn tràn.\n• Bắt buộc có Bảng chỉ dẫn an toàn hóa chất (MSDS) bằng tiếng Việt.\n• Trang bị đầy đủ phương tiện bảo hộ cá nhân (mặt nạ phòng độc, găng tay chống axit) và phương tiện ứng phó sự cố.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT\nThông tư 01/2026/TT-BCT"
    },
    # 13. TCVN 7830:2021 (MỚI - ĐIỀU HÒA)
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7830:2021",
        "Tên Tiêu chuẩn (TCVN)": "Máy điều hòa không khí không ống gió - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để đo kiểm hiệu suất năng lượng tối thiểu (MEPS) và dán nhãn năng lượng cho điều hòa không khí không ống gió một cụm hoặc hai cụm (phù hợp lắp đặt gia đình).",
        "Trường hợp / Đối tượng loại trừ": "• Điều hòa trung tâm dạng âm trần nối ống gió.\n• Hệ thống điều hòa giải nhiệt bằng nước hoặc dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định cấp hiệu suất năng lượng (1 đến 5 sao) dựa trên chỉ số CSPF (Hệ số hiệu suất lạnh toàn mùa).\n• CSPF tối thiểu phải đạt mức MEPS quy định cho từng dải công suất lạnh.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Thông tư 52/2025/TT-BCT"
    }
]

# Convert to dataframes
df_qcvn = pd.DataFrame(qcvn_data)
df_tcvn = pd.DataFrame(details_data)

# Let's write to both paths (original if closed, otherwise new file)
for path in [original_excel_path, new_excel_path]:
    file_saved = False
    try:
        if os.path.exists(path) or path == new_excel_path:
            wb = openpyxl.Workbook()
            wb.save(path) # reset workbook structure
            
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                df_qcvn.to_excel(writer, sheet_name="QCVN & TCVN liên quan", index=False)
                df_tcvn.to_excel(writer, sheet_name="Chi tiết TCVN", index=False)
                
            # Now apply professional styles to both sheets
            wb = openpyxl.load_workbook(path)
            
            font_name = "Segoe UI"
            header_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
            body_font = Font(name=font_name, size=10)
            bold_body_font = Font(name=font_name, size=10, bold=True)
            
            header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid") # Dark navy
            zebra_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")  # light gray-blue
            
            thin_border = Border(
                left=Side(style='thin', color='D9D9D9'),
                right=Side(style='thin', color='D9D9D9'),
                top=Side(style='thin', color='D9D9D9'),
                bottom=Side(style='thin', color='D9D9D9')
            )
            
            # Stylize Sheet 1
            ws1 = wb["QCVN & TCVN liên quan"]
            ws1.views.sheetView[0].showGridLines = True
            ws1.insert_cols(1)
            ws1.cell(row=1, column=1, value="STT")
            
            headers1 = [
                "STT", "Quy chuẩn (QCVN)", "Tên Quy chuẩn (QCVN)", 
                "Phạm vi áp dụng chi tiết (QCVN)", "Đối tượng / Trường hợp loại trừ (QCVN)", 
                "Bộ quản lý chuyên ngành", "Tiêu chuẩn liên quan (TCVN)", 
                "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", "Lĩnh vực quản lý", 
                "Văn bản pháp luật ban hành / liên quan"
            ]
            
            for col_idx, col_name in enumerate(headers1, 1):
                cell = ws1.cell(row=1, column=col_idx)
                cell.value = col_name
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = thin_border
            ws1.row_dimensions[1].height = 32
            
            for row in range(2, ws1.max_row + 1):
                ws1.cell(row=row, column=1, value=row - 1)
                is_zebra = (row % 2 == 1)
                
                desc_val = str(ws1.cell(row=row, column=4).value or '')
                lines = desc_val.count('\n') + 1
                ws1.row_dimensions[row].height = max(28, lines * 18 + 15)
                
                for col in range(1, len(headers1) + 1):
                    cell = ws1.cell(row=row, column=col)
                    cell.font = body_font
                    cell.border = thin_border
                    if is_zebra:
                        cell.fill = zebra_fill
                    
                    if col in [1, 2, 6, 9]:
                        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                    else:
                        cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                    
                    if col == 2:
                        cell.font = bold_body_font
            
            widths1 = {1: 8, 2: 24, 3: 30, 4: 45, 5: 40, 6: 22, 7: 25, 8: 50, 9: 20, 10: 30}
            for col_idx, w in widths1.items():
                ws1.column_dimensions[get_column_letter(col_idx)].width = w
                
            # Stylize Sheet 2
            ws2 = wb["Chi tiết TCVN"]
            ws2.views.sheetView[0].showGridLines = True
            ws2.insert_cols(1)
            ws2.cell(row=1, column=1, value="STT")
            
            headers2 = ["STT", "Tiêu chuẩn quốc gia (TCVN)", "Tên Tiêu chuẩn (TCVN)", "Phạm vi điều chỉnh chi tiết", "Trường hợp / Đối tượng loại trừ", "Yêu cầu kỹ thuật tóm tắt", "Quy chuẩn (QCVN) liên quan dẫn chiếu"]
            
            for col_idx, col_name in enumerate(headers2, 1):
                cell = ws2.cell(row=1, column=col_idx)
                cell.value = col_name
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = thin_border
            ws2.row_dimensions[1].height = 28
            
            for row in range(2, ws2.max_row + 1):
                ws2.cell(row=row, column=1, value=row - 1)
                is_zebra = (row % 2 == 1)
                
                desc_val = str(ws2.cell(row=row, column=4).value or '')
                lines = desc_val.count('\n') + 1
                ws2.row_dimensions[row].height = max(24, lines * 18 + 15)
                
                for col in range(1, len(headers2) + 1):
                    cell = ws2.cell(row=row, column=col)
                    cell.font = body_font
                    cell.border = thin_border
                    if is_zebra:
                        cell.fill = zebra_fill
                    
                    if col in [1, 2, 7]:
                        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                    else:
                        cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                    
                    if col == 2:
                        cell.font = bold_body_font
            
            widths2 = {1: 8, 2: 24, 3: 35, 4: 45, 5: 40, 6: 45, 7: 22}
            for col_idx, w in widths2.items():
                ws2.column_dimensions[get_column_letter(col_idx)].width = w
                
            wb.save(path)
            print(f"Ghi và định dạng thành công tại: {path}")
            file_saved = True
    except Exception as ex:
        print(f"Không thể ghi tại {path}: {ex}")

print("SUCCESS_FLAG")
