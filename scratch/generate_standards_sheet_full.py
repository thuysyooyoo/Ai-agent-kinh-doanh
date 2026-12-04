import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
sheet_name = "QCVN & TCVN liên quan"

# Detailed QCVN list with 14 rows, including detailed scopes and exclusions
qcvn_data = [
    # 1. QCVN 16:2023/BXD
    {
        "Quy chuẩn (QCVN)": "QCVN 16:2023/BXD",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm, hàng hóa vật liệu xây dựng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng cho các sản phẩm, hàng hóa vật liệu xây dựng Nhóm 2 (xi măng, cát, cốt liệu, đá ốp lát, gạch, ngói, kính xây dựng, tấm thạch cao...) sản xuất trong nước, nhập khẩu, kinh doanh và sử dụng trong công trình tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hàng mẫu quảng cáo (không giá trị sử dụng) hoặc mẫu thử nghiệm nghiên cứu.\n• Hàng trưng bày triển lãm tạm nhập tái xuất.\n• Quà biếu tặng trong định mức miễn thuế.\n• Hàng quá cảnh, chuyển khẩu.\n• Hàng khẩn cấp phòng thiên tai.\n• Hàng quốc phòng an ninh.",
        "Bộ quản lý": "Bộ Xây dựng (BXD)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 2682:2020, TCVN 6260:2020, TCVN 6016:2011, TCVN 1450:2009, TCVN 1451:1998, TCVN 1452:2023, TCVN 1453:2023, TCVN 3113:2022, TCVN 3118:2022, TCVN 7959:2017, TCVN 8826:2011, TCVN 2090:2015, TCVN 2097:2015, TCVN 4732:2016",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 2682 & 6260: Xi măng poóc lăng (thường/hỗn hợp)\n• TCVN 6016: Thử cường độ xi măng\n• TCVN 1450 & 1451: Gạch đất sét nung (rỗng/đặc)\n• TCVN 1452 & 1453: Ngói đất sét nung / Ngói bê tông\n• TCVN 3113 & 3118: Thử độ hút nước & chịu nén bê tông\n• TCVN 7959: Bê tông khí chưng áp (AAC)\n• TCVN 8826: Phụ gia bê tông\n• TCVN 2090 & 2097: Sơn và vecni (lấy mẫu/thử cắt ô)\n• TCVN 4732: Đá ốp lát tự nhiên",
        "Lĩnh vực": "Vật liệu xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 41/2026/TT-BXD\n(thay thế Thông tư 10/2024/TT-BXD, điều chỉnh QCVN 16:2023/BXD)"
    },
    # 2. QCVN 4:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 4:2009/BKHCN\n(Sửa đổi 1:2016)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đối với thiết bị điện và điện tử",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng cho các thiết bị điện và điện tử hạ áp (điện áp 50V-1000V xoay chiều; 75V-1500V một chiều) sử dụng trong gia đình hoặc dịch vụ thương mại tương tự.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không bao gồm thiết bị y tế.\n• Không bao gồm thiết bị viễn thông và công nghệ thông tin.\n• Dây và cáp điện đã lắp sẵn bên trong thiết bị hoàn chỉnh hoặc nhập khẩu để sản xuất hàng xuất khẩu.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5699-1:2010 (IEC 60335-1), TCVN 5699-2-21:2007, TCVN 5699-2-2, TCVN 5699-2-7, TCVN 5699-2-40, TCVN 5699-2-15, TCVN 5699-2-3, TCVN 5699-2-9, TCVN 5699-2-25, TCVN 5699-2-8, TCVN 5699-2-23",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5699-1: Yêu cầu chung về an toàn thiết bị gia dụng\n• TCVN 5699-2-21: Bình đun nước nóng có dự trữ\n• TCVN 5699-2-2: Máy hút bụi\n• TCVN 5699-2-7: Máy giặt\n• TCVN 5699-2-40: Điều hòa không khí và bơm nhiệt\n• TCVN 5699-2-15: Thiết bị đun chất lỏng (ấm siêu tốc)\n• TCVN 5699-2-3: Bàn là điện\n• TCVN 5699-2-9: Lò nướng bánh mì, lò nướng di động\n• TCVN 5699-2-25: Lò vi sóng\n• TCVN 5699-2-8: Máy cạo râu, tông đơ cắt tóc\n• TCVN 5699-2-23: Thiết bị chăm sóc da hoặc tóc (máy sấy tóc)",
        "Lĩnh vực": "Thiết bị điện - điện tử",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2009/TT-BKHCN\nThông tư 21/2016/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 3. QCVN 9:2012/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 9:2012/BKHCN\n(Sửa đổi 1:2018)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị điện và điện tử gia dụng và các mục đích tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng đối với giới hạn phát xạ nhiễu điện từ (phát xạ nhiễu vô tuyến) từ các thiết bị điện - điện tử gia dụng và các mục đích tương tự.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không quy định về khả năng miễn nhiễm của thiết bị.\n• Thiết bị sử dụng nguồn điện 3 pha.\n• Các thiết bị chuyên dụng công nghiệp nặng.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7492-1 (CISPR 14-1), TCVN 7492-2 (CISPR 14-2), TCVN 7189 (CISPR 22), TCVN 7317 (CISPR 24)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm",
        "Lĩnh vực": "Thiết bị điện - điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2012/TT-BKHCN\nThông tư 07/2018/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 4. QCVN 117:2023/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 117:2023/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối thông tin di động mặt đất",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật đối với thiết bị đầu cuối thông tin di động mặt đất (điện thoại di động, máy tính bảng có SIM di động) kết nối mạng 4G, 5G sử dụng tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chuyên dụng quân đội, công an.\n• Thiết bị không có chức năng lắp đặt hoặc kết nối thẻ SIM di động.",
        "Bộ quản lý": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684, TCVN 7189",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tiêu chuẩn về tương thích điện từ của thiết bị vô tuyến điện cực ngắn\n• TCVN 7189: Đặc tính nhiễu vô tuyến của thiết bị CNTT",
        "Lĩnh vực": "Thông tin và Truyền thông",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 5. QCVN 132:2022/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 132:2022/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn thiết bị đầu cuối viễn thông và công nghệ thông tin",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn về điện, nhiệt, cháy, bức xạ đối với thiết bị đầu cuối viễn thông và CNTT (modem, router, máy tính, điện thoại bàn...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị công nghiệp nặng.\n• Thiết bị không kết nối trực tiếp với mạng viễn thông công cộng.",
        "Bộ quản lý": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7317, TCVN 11816",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm\n• TCVN 11816: Đặc tính an toàn đối với thiết bị CNTT viễn thông",
        "Lĩnh vực": "Thông tin và Truyền thông (An toàn)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 6. QCVN 01:2017/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 01:2017/BCT\n(Sửa đổi 1:2026)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mức giới hạn hàm lượng formaldehyt và các amin thơm chuyển hóa từ thuốc nhuộm azo trong sản phẩm dệt may",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng đối với sản phẩm dệt may (quần áo, vải, thảm, phụ kiện, ga gối đệm...) trước khi đưa ra thị trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hành lý người nhập cảnh, tài sản di chuyển định mức miễn thuế.\n• Hàng ngoại giao, quà tặng miễn thuế.\n• Hàng mẫu quảng cáo (không sử dụng), mẫu nghiên cứu phục vụ sản xuất.\n• Hàng tạm nhập tái xuất, quá cảnh, trung chuyển.\n• Hàng đưa vào kho ngoại quan (không tiêu thụ trong nước).",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 11529:2016, TCVN 10965:2015",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 11529: Phương pháp xác định hàm lượng formaldehyt trong xơ sợi và sản phẩm dệt\n• TCVN 10965: Phương pháp xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Lĩnh vực": "Sản phẩm dệt may",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2017/TT-BCT\nThông tư 33/2026/TT-BCT"
    },
    # 7. QCVN 05A:2020/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 05A:2020/BCT\n(Sửa đổi 1:2024)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định về an toàn kỹ thuật trong sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn) tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hóa chất phóng xạ.\n• Hóa chất phục vụ chuyên biệt mục đích quốc phòng, an ninh.",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4604:2012, TCVN 3890:2023, TCVN 5507:2002",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4604: Thiết kế kiến trúc nhà công nghiệp\n• TCVN 3890: Phương tiện PCCC cho nhà và công trình\n• TCVN 5507: Quy phạm an toàn sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Lĩnh vực": "Hóa chất nguy hiểm",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2020/TT-BCT\nThông tư 19/2024/TT-BCT (sửa đổi)\nThông tư 01/2026/TT-BCT"
    },
    # 8. QCVN 12-23:2024/BCT -> QCVN 12-29:2024/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-23:2024/BCT\nđến\nQCVN 12-29:2024/BCT",
        "Tên Quy chuẩn (QCVN)": "Các Quy chuẩn kỹ thuật quốc gia về an toàn vật liệu nổ công nghiệp (Thuốc nổ amonit, mồi nổ, kíp nổ...)",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật đối với vật liệu nổ công nghiệp (thuốc nổ, kíp nổ, mồi nổ...) sản xuất, nhập khẩu và sử dụng trong khai thác mỏ và công trình tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Vũ khí, thuốc nổ quân dụng dùng riêng cho quốc phòng, an ninh quốc gia.",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6421, TCVN 6422, TCVN 7298",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6421: Thuốc nổ công nghiệp - Phương pháp thử\n• TCVN 6422: Kíp nổ công nghiệp - Phương pháp thử\n• TCVN 7298: Thuốc nổ amonit - Yêu cầu kỹ thuật",
        "Lĩnh vực": "Vật liệu nổ công nghiệp",
        "Văn bản pháp luật ban hành / liên quan": "Các Thông tư của Bộ Công Thương ban hành năm 2024 (ví dụ: Thông tư 41/2024/TT-BCT, v.v.)"
    },
    # 9. QCVN 13:2023/BGTVT
    {
        "Quy chuẩn (QCVN)": "QCVN 13:2023/BGTVT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn kỹ thuật và bảo vệ môi trường đối với xe máy chuyên dùng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật và khí thải đối với xe máy chuyên dùng (nâng, cẩu, máy đào, máy lu, máy ủi...) tham gia giao thông hoặc hoạt động tại công trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe ô tô tải, ô tô chở người thông thường.\n• Xe máy chuyên dùng dùng riêng trong nội bộ sân bay hoặc cảng quân sự đặc thù.",
        "Bộ quản lý": "Bộ Giao thông vận tải (BGTVT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7772",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7772: Xe máy chuyên dùng - Phân loại, thông số kỹ thuật và các quy định an toàn chung",
        "Lĩnh vực": "Xe máy chuyên dùng (xe nâng, xúc...)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 45/2023/TT-BGTVT\nThông tư 12/2022/TT-BGTVT\nThông tư 62/2024/TT-BGTVT"
    },
    # 10. QCVN 1:2022/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 1:2022/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về xăng, nhiên liệu điêzen và nhiên liệu sinh học",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định mức giới hạn đặc tính cơ học, hóa học và quản lý đối với xăng không chì, nhiên liệu điêzen (DO) và nhiên liệu sinh học lưu thông trên thị trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Nhiên liệu chuyên dụng dùng cho máy bay hàng không dân dụng hoặc quân sự.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6705, TCVN 5689, TCVN 7716",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6705: Xăng không chì - Yêu cầu kỹ thuật\n• TCVN 5689: Nhiên liệu điêzen - Yêu cầu kỹ thuật\n• TCVN 7716: Nhiên liệu sinh học - Yêu cầu kỹ thuật",
        "Lĩnh vực": "Xăng dầu và nhiên liệu",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 16/2022/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 11. QCVN 2:2008/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 2:2008/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mũ bảo hiểm cho người đi mô tô, xe máy",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra chất lượng an toàn đối với mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện khi tham gia giao thông.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mũ bảo hiểm dùng cho đua xe thể thao chuyên nghiệp.\n• Mũ bảo hộ lao động dùng trong nhà xưởng.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5756:2001",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5756: Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Lĩnh vực": "Đồ dùng bảo hộ cá nhân",
        "Văn bản pháp luật ban hành / liên quan": "Quyết định 2711/QĐ-BKHCN"
    },
    # 12. QCVN 3:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 3:2009/BKHCN\n(Sửa đổi 1:2019)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đồ chơi trẻ em",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn cơ lý, tính cháy, hóa học đối với đồ chơi thiết kế dành cho trẻ em dưới 16 tuổi sử dụng khi chơi.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe đạp có chiều cao yên tối đa $> 435$ mm.\n• Súng hơi, súng bắn đá cao su.\n• Mũi tên thể thao có đầu nhọn kim loại.\n• Thiết bị dùng trong sân chơi công cộng.\n• Mô hình lắp ráp cho người trên 16 tuổi.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6238-1:2011, TCVN 6238-2:2011, TCVN 6238-3:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6238-1: Tính chất cơ lý của đồ chơi trẻ em\n• TCVN 6238-2: Tính chất chống cháy của đồ chơi trẻ em\n• TCVN 6238-3: Giới hạn sự thôi nhiễm của các nguyên tố độc hại trong đồ chơi",
        "Lĩnh vực": "Đồ chơi trẻ em",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 18/2009/TT-BKHCN\nThông tư 09/2019/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 13. QCVN 55:2025/BNNMT
    {
        "Quy chuẩn (QCVN)": "QCVN 55:2025/BNNMT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về Khử khuẩn nhiệt chất thải y tế lây nhiễm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật và quản lý về quy trình khử khuẩn bằng nhiệt (hấp, vi sóng...) đối với chất thải y tế lây nhiễm tại các cơ sở y tế trước khi đưa đi chôn lấp hoặc tái chế.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Chất thải y tế hóa học nguy hại (chứa kim loại nặng, thủy ngân).\n• Chất thải phóng xạ phát sinh từ hoạt động chẩn đoán y học hạt nhân.",
        "Bộ quản lý": "Bộ Nông nghiệp và Phát triển nông thôn / Bộ Tài nguyên Môi trường",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn đo lường và khử khuẩn chung",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các hướng dẫn và tiêu chuẩn đo nhiệt độ và kiểm tra sinh học hiệu quả khử khuẩn",
        "Lĩnh vực": "Y tế và môi trường",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 01/2024/TT-BNNPTNT"
    },
    # 14. QCVN 7:2011/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 7:2011/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thép làm cốt bê tông",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định mức giới hạn đặc tính cơ lý (độ bền kéo, giới hạn chảy, độ uốn) đối với các sản phẩm thép làm cốt bê tông sản xuất trong nước hoặc nhập khẩu.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Các loại thép chế tạo cơ khí, thép hình không phục vụ làm cốt cho bê tông xây dựng.",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7571-15:2006, TCVN 7571-16:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7571: Thép cán nóng định hình hình chữ I/H dùng trong kết cấu công trình",
        "Lĩnh vực": "Thép kết cấu xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Nghị định 37/2026/NĐ-CP"
    }
]

df_qcvn = pd.DataFrame(qcvn_data)

# Open Excel and replace the sheet
file_saved = False
try:
    if os.path.exists(excel_path):
        wb = openpyxl.load_workbook(excel_path)
        if sheet_name in wb.sheetnames:
            del wb[sheet_name]
        wb.save(excel_path)
        
        with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            df_qcvn.to_excel(writer, sheet_name=sheet_name, index=False)
        print(f"Đã cập nhật sheet '{sheet_name}' trong file gốc.")
        file_saved = True
        save_path = excel_path
except Exception as e:
    print(f"Lỗi khi ghi đè file gốc: {e}")

if not file_saved:
    new_file_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
    try:
        if os.path.exists(new_file_path):
            wb = openpyxl.load_workbook(new_file_path)
            if sheet_name in wb.sheetnames:
                del wb[sheet_name]
            wb.save(new_file_path)
            with pd.ExcelWriter(new_file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_qcvn.to_excel(writer, sheet_name=sheet_name, index=False)
        else:
            df_qcvn.to_excel(new_file_path, sheet_name=sheet_name, index=False)
        print(f"Đã lưu kết quả vào file mới: {new_file_path}")
        save_path = new_file_path
        file_saved = True
    except Exception as e2:
        print(f"Không thể ghi file mới: {e2}")

# Format the sheet professionally
if file_saved:
    try:
        wb = openpyxl.load_workbook(save_path)
        ws = wb[sheet_name]
        
        ws.views.sheetView[0].showGridLines = True
        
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
        
        headers = [
            "STT", 
            "Quy chuẩn (QCVN)", 
            "Tên Quy chuẩn (QCVN)", 
            "Phạm vi áp dụng chi tiết (QCVN)", 
            "Đối tượng / Trường hợp loại trừ (QCVN)", 
            "Bộ quản lý chuyên ngành", 
            "Tiêu chuẩn liên quan (TCVN)", 
            "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", 
            "Lĩnh vực quản lý", 
            "Văn bản pháp luật ban hành / liên quan"
        ]
        
        ws.insert_cols(1)
        ws.cell(row=1, column=1, value="STT")
        
        for col_idx, col_name in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.value = col_name
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        ws.row_dimensions[1].height = 32
        
        # Format Body
        max_row = ws.max_row
        for row in range(2, max_row + 1):
            ws.cell(row=row, column=1, value=row - 1)
            
            is_zebra = (row % 2 == 1)
            
            # Estimate row height based on content length
            desc_val = str(ws.cell(row=row, column=4).value or '')
            lines = desc_val.count('\n') + 1
            ws.row_dimensions[row].height = max(28, lines * 18 + 15)
            
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                
                if is_zebra:
                    cell.fill = zebra_fill
                
                # Alignments
                if col in [1, 2, 6, 9]: # STT, QCVN, Bộ quản lý, Lĩnh vực
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: # Tên QCVN, Phạm vi QCVN, Loại trừ QCVN, TCVN, Mô tả TCVN, Văn bản liên quan
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                
                if col == 2:
                    cell.font = bold_body_font
                    
        # Column widths
        widths = {
            1: 8,   # STT
            2: 24,  # QCVN
            3: 30,  # Tên QCVN
            4: 45,  # Phạm vi áp dụng QCVN
            5: 40,  # Đối tượng loại trừ QCVN
            6: 22,  # Bộ quản lý
            7: 25,  # TCVN
            8: 50,  # Mô tả TCVN
            9: 20,  # Lĩnh vực
            10: 30  # Văn bản liên quan
        }
        for col_idx, w in widths.items():
            col_letter = get_column_letter(col_idx)
            ws.column_dimensions[col_letter].width = w
            
        wb.save(save_path)
        print(f"Đã định dạng Excel chuyên nghiệp tại: {save_path}")
        print("SUCCESS_FLAG")
    except Exception as e3:
        print(f"Lỗi khi định dạng Excel: {e3}")
else:
    print("Không thể lưu file Excel ở bất cứ đường dẫn nào.")
