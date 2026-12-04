import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

# ----------------- SHEET 1: QCVN & TCVN liên quan (All 17 QCVNs) -----------------
qcvn_data = [
    # 1. QCVN 16:2023/BXD
    {
        "Quy chuẩn (QCVN)": "QCVN 16:2023/BXD",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm, hàng hóa vật liệu xây dựng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định mức giới hạn của đặc tính kỹ thuật và yêu cầu quản lý đối với sản phẩm, hàng hóa vật liệu xây dựng thuộc Nhóm 2 (xi măng, cốt liệu, đá ốp lát, gạch, ngói, kính xây dựng, tấm thạch cao...) sản xuất trong nước, nhập khẩu, kinh doanh, lưu thông và sử dụng trong công trình xây dựng tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hàng nhập khẩu dưới dạng mẫu hàng để quảng cáo (không giá trị sử dụng).\n• Hàng mẫu để nghiên cứu hoặc thử nghiệm.\n• Hàng hóa tạm nhập khẩu để trưng bày, giới thiệu tại hội chợ triển lãm.\n• Hàng hóa tạm nhập - tái xuất (không tiêu thụ tại Việt Nam).\n• Hàng hóa trao đổi cư dân biên giới, quà biếu, tặng định mức miễn thuế.\n• Hàng hóa quá cảnh, chuyển khẩu, trung chuyển.\n• Hàng phục vụ khẩn cấp Chính phủ.\n• Hàng chuyên dụng phục vụ quốc phòng, an ninh.",
        "Bộ quản lý chuyên ngành": "Bộ Xây dựng (BXD)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 2682:2020, TCVN 6260:2020, TCVN 6016:2011, TCVN 1450:2009, TCVN 1451:1998, TCVN 1452:2023, TCVN 1453:2023, TCVN 3113:2022, TCVN 3118:2022, TCVN 7959:2017, TCVN 8826:2011, TCVN 2090:2015, TCVN 2097:2015, TCVN 4732:2016",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 2682 & 6260: Xi măng poóc lăng (thường/hỗn hợp).\n• TCVN 6016: Thử cường độ xi măng.\n• TCVN 1450 & 1451: Gạch đất sét nung (rỗng/đặc).\n• TCVN 1452 & 1453: Ngói đất sét nung / Ngói bê tông.\n• TCVN 3113 & 3118: Thử độ hút nước & chịu nén bê tông.\n• TCVN 7959: Bê tông khí chưng áp (AAC).\n• TCVN 8826: Phụ gia bê tông.\n• TCVN 2090 & 2097: Sơn và vecni (lấy mẫu/thử cắt ô).\n• TCVN 4732: Đá ốp lát tự nhiên.",
        "Lĩnh vực quản lý": "Vật liệu xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 04/2023/TT-BXD (ban hành quy chuẩn QCVN 16:2023/BXD)\nThông tư 41/2026/TT-BXD (bãi bỏ Phần 3, 4, 5 và thay thế danh mục HS của quy chuẩn từ ngày 01/07/2026)"
    },
    # 2. QCVN 4:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 4:2009/BKHCN\n(Sửa đổi 1:2016)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đối với thiết bị điện và điện tử",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn và quản lý đối với thiết bị điện, điện tử hạ áp (nối trực tiếp hoặc qua ổ cắm đến nguồn 50V - 1000V xoay chiều và 75V - 1500V một chiều) dùng trong gia đình, thương mại và mục đích tương tự thuộc Danh mục phụ lục quy chuẩn (như ấm siêu tốc, máy sấy tóc, bình nóng lạnh, quạt, nồi cơm điện...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không bao gồm thiết bị y tế.\n• Không bao gồm thiết bị viễn thông và công nghệ thông tin.\n• Dây và cáp điện đã lắp sẵn bên trong thiết bị điện, điện tử hoặc là một bộ phận của thiết bị điện, điện tử hoàn chỉnh.\n• Dây và cáp điện nhập khẩu để lắp ráp xuất khẩu.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5699-1:2010 (IEC 60335-1), TCVN 5699-2-21:2007, TCVN 5699-2-2, TCVN 5699-2-7, TCVN 5699-2-40, TCVN 5699-2-15, TCVN 5699-2-3, TCVN 5699-2-9, TCVN 5699-2-25, TCVN 5699-2-8, TCVN 5699-2-23",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5699-1: Yêu cầu chung về an toàn thiết bị gia dụng.\n• TCVN 5699-2-21: Bình đun nước nóng có dự trữ.\n• TCVN 5699-2-2: Máy hút bụi.\n• TCVN 5699-2-7: Máy giặt.\n• TCVN 5699-2-40: Điều hòa không khí và bơm nhiệt.\n• TCVN 5699-2-15: Ấm đun nước siêu tốc.\n• TCVN 5699-2-3: Bàn là điện.\n• TCVN 5699-2-9: Lò nướng di động.\n• TCVN 5699-2-25: Lò vi sóng.\n• TCVN 5699-2-8: Máy cạo râu, tông đơ cắt tóc.\n• TCVN 5699-2-23: Máy sấy tóc và thiết bị chăm sóc da/tóc.",
        "Lĩnh vực quản lý": "Thiết bị điện - điện tử",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2009/TT-BKHCN (ban hành quy chuẩn)\nThông tư 21/2016/TT-BKHCN (ban hành Sửa đổi 1:2016)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 3. QCVN 9:2012/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 9:2012/BKHCN\n(Sửa đổi 1:2018)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị điện và điện tử gia dụng và các mục đích tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu kỹ thuật và yêu cầu quản lý đối với giới hạn phát xạ nhiễu điện từ (nhiễu vô tuyến) từ các thiết bị điện và điện tử gia dụng và các mục đích tương tự thuộc Danh mục phụ lục quy chuẩn (như máy hút bụi, máy giặt, điều hòa, tủ lạnh...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Không quy định về khả năng miễn nhiễm của thiết bị.\n• Thiết bị điện và điện tử sử dụng nguồn điện ba pha.\n• Thiết bị chuyên dụng khác không thuộc danh mục gia dụng/mục đích tương tự (như máy công nghiệp nặng).",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7492-1 (CISPR 14-1), TCVN 7492-2 (CISPR 14-2), TCVN 7189 (CISPR 22), TCVN 7317 (CISPR 24)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ.\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm.\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến.\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm.",
        "Lĩnh vực quản lý": "Thiết bị điện - điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2012/TT-BKHCN (ban hành quy chuẩn)\nThông tư 07/2018/TT-BKHCN (ban hành Sửa đổi 1:2018)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 4. QCVN 19:2019/BKHCN & QCVN 19:2025/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 19:2019/BKHCN\n(QCVN 19:2025/BKHCN)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm chiếu sáng bằng công nghệ LED",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn điện, tương thích điện từ (EMC) và yêu cầu quản lý đối với các sản phẩm chiếu sáng thông dụng sử dụng công nghệ đi-ốt phát sáng (LED) gồm bóng đèn LED và đèn điện LED (cố định, di động, LED dây...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chiếu sáng bằng công nghệ LED trên các phương tiện giao thông vận tải (theo QCVN 35/BGTVT).\n• Thiết bị chiếu sáng trong công trình chiếu sáng công cộng (theo QCVN 07-7/BXD).\n• Thiết bị chiếu sáng trong phương tiện quảng cáo ngoài trời (theo QCVN 17/BXD).",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 10885-1:2015, TCVN 10885-2-1:2015, TCVN 11844:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 10885-1: Tính năng đèn điện LED - phần chung.\n• TCVN 10885-2-1: Tính năng đèn điện LED - yêu cầu cụ thể.\n• TCVN 11844: Hiệu suất năng lượng tối thiểu cho đèn LED.",
        "Lĩnh vực quản lý": "Thiết bị chiếu sáng (LED)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 08/2019/TT-BKHCN (ban hành QCVN 19:2019/BKHCN)\nThông tư 56/2025/TT-BKHCN (ban hành QCVN 19:2025/BKHCN thay thế từ ngày 01/06/2026)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 5. QCVN 25:2025/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 25:2025/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị điện dùng cho lắp đặt điện trong gia đình và hệ thống lắp đặt tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn và quản lý đối với thiết bị điện dùng cho lắp đặt trong gia đình và hệ thống điện tương tự (điện áp danh định đến 440V xoay chiều của các công trình dân dụng) gồm phích cắm, ổ cắm, công tắc, áptômát.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Ổ cắm điện, phích cắm điện, bộ dây nguồn nối dài có dòng điện danh định > 32 A.\n• Công tắc điện có dòng điện danh định > 20 A.\n• Các loại công tắc điện được thiết kế để lắp đặt trong thiết bị điện gia dụng.\n• Áptômát có dòng điện danh định > 63 A.\n• Các thiết bị điện phòng nổ (thuộc Bộ Công Thương).",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6188-1:2007 (IEC 60884-1), TCVN 6480-1:2008 (IEC 60669-1)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6188-1: Phích cắm và ổ cắm dùng trong gia đình.\n• TCVN 6480-1: Thiết bị đóng cắt (công tắc điện) hệ thống điện cố định.",
        "Lĩnh vực quản lý": "Thiết bị lắp đặt điện dân dụng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 01/2025/TT-BKHCN (hiệu lực áp dụng bắt buộc từ ngày 01/04/2027)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 6. QCVN 117:2023/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 117:2023/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối thông tin di động mặt đất",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật đối với thiết bị đầu cuối thông tin di động mặt đất (điện thoại di động, máy tính bảng có SIM di động) kết nối mạng 4G, 5G sử dụng tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chuyên dụng quân đội, công an.\n• Thiết bị không có chức năng lắp đặt hoặc kết nối thẻ SIM di động.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684, TCVN 7189",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tiêu chuẩn về tương thích điện từ của thiết bị vô tuyến điện cực ngắn.\n• TCVN 7189: Đặc tính nhiễu vô tuyến của thiết bị CNTT.",
        "Lĩnh vực quản lý": "Thông tin và Truyền thông",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 20/2023/TT-BTTTT (ban hành quy chuẩn QCVN 117)\nThông tư 02/2024/TT-BTTTT (quy định Danh mục sản phẩm Nhóm 2 của BTTTT)"
    },
    # 7. QCVN 132:2022/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 132:2022/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn thiết bị đầu cuối viễn thông và công nghệ thông tin",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn về điện, nhiệt, cháy, bức xạ đối với thiết bị đầu cuối viễn thông và CNTT (modem, router, máy tính, điện thoại bàn...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị công nghiệp nặng.\n• Thiết bị không kết nối trực tiếp với mạng viễn thông công cộng.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7317, TCVN 11816",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm.\n• TCVN 11816: Đặc tính an toàn đối với thiết bị CNTT viễn thông.",
        "Lĩnh vực quản lý": "Thông tin và Truyền thông (An toàn)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 24/2022/TT-BTTTT (ban hành quy chuẩn QCVN 132)\nThông tư 02/2024/TT-BTTTT (quy định Danh mục sản phẩm Nhóm 2 của BTTTT)"
    },
    # 8. QCVN 01:2017/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 01:2017/BCT\n(Sửa đổi 1:2026)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mức giới hạn hàm lượng formaldehyt và các amin thơm chuyển hóa từ thuốc nhuộm azo trong sản phẩm dệt may",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng đối với sản phẩm dệt may (quần áo, vải, thảm, phụ kiện, ga gối đệm...) trước khi đưa ra thị trường Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hành lý người nhập cảnh, tài sản di chuyển định mức miễn thuế.\n• Hàng ngoại giao, quà tặng miễn thuế.\n• Hàng mẫu quảng cáo (không sử dụng), mẫu nghiên cứu phục vụ sản xuất.\n• Hàng tạm nhập tái xuất, quá cảnh, trung chuyển.\n• Hàng đưa vào kho ngoại quan (không tiêu thụ trong nước).",
        "Bộ quản lý chuyên ngành": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 11529:2016, TCVN 10965:2015",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 11529: Phương pháp xác định hàm lượng formaldehyt trong xơ sợi và sản phẩm dệt.\n• TCVN 10965: Phương pháp xác định amin thơm chuyển hóa từ thuốc nhuộm azo.",
        "Lĩnh vực quản lý": "Sản phẩm dệt may",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2017/TT-BCT (ban hành quy chuẩn)\nThông tư 37/2026/TT-BCT (ban hành Sửa đổi 01:2026 QCVN 01:2017/BCT và bãi bỏ danh mục cũ từ ngày 01/07/2026)"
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
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2020/TT-BCT (ban hành quy chuẩn)\nThông tư 19/2024/TT-BCT (ban hành Sửa đổi 1:2024)\nThông tư 01/2026/TT-BCT"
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
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao chuyên nghiệp.\n• Mũ bảo hộ lao động dùng trong nhà xưởng.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5756:2001",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5756: Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Lĩnh vực quản lý": "Đồ dùng bảo hộ cá nhân",
        "Văn bản pháp luật ban hành / liên quan": "Quyết định 04/2008/QĐ-BKHCN\nQuyết định 2711/QĐ-BKHCN"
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
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 18/2009/TT-BKHCN (ban hành quy chuẩn)\nThông tư 09/2019/TT-BKHCN (ban hành Sửa đổi 1:2019)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 15. QCVN 12-1:2011/BYT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-1:2011/BYT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn vệ sinh đối với bao bì, dụng cụ bằng nhựa tổng hợp tiếp xúc trực tiếp với thực phẩm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn vệ sinh, giới hạn thôi nhiễm cặn khô và kim loại nặng đối với bao bì, hộp, chai lọ, dụng cụ chứa đựng bằng nhựa tổng hợp tiếp xúc trực tiếp với thực phẩm.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Hộp nhựa đựng hóa chất công nghiệp, dầu nhớt.\n• Đồ chơi trẻ em bằng nhựa (quản lý theo QCVN 3).\n• Thiết bị nhựa dùng trong y tế.",
        "Bộ quản lý chuyên ngành": "Bộ Y tế (BYT)",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn kiểm nghiệm thôi nhiễm, QCVN 12-1",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các tiêu chuẩn kiểm nghiệm giới hạn thôi nhiễm cặn khô, kim loại nặng chì, cadmi trong nhựa.",
        "Lĩnh vực quản lý": "Bao bì thực phẩm (Nhựa)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 34/2011/TT-BYT (ban hành quy chuẩn)\nThông tư 09/2024/TT-BYT\nThông tư 15/2024/TT-BYT"
    },
    # 16. QCVN 12-2:2011/BYT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-2:2011/BYT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về vệ sinh an toàn đối với bao bì, dụng cụ bằng cao su tiếp xúc trực tiếp với thực phẩm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định giới hạn các chỉ tiêu an toàn vệ sinh đối với bao bì, dụng cụ bằng cao su (thiên nhiên hoặc tổng hợp) tiếp xúc trực tiếp với thực phẩm (như núm vú bình sữa trẻ em, gioăng/vòng cao su đệm nồi cơm điện, găng tay cao su chế biến thực phẩm, ống cao su dẫn sữa/nước uống...).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Bao bì, dụng cụ bằng cao su sử dụng trong công nghiệp (gioăng máy móc công nghiệp không tiếp xúc thực phẩm, lốp xe...).\n• Đồ chơi trẻ em bằng cao su (áp dụng QCVN 3:2009/BKHCN).\n• Thiết bị cao su dùng trong y tế chuyên dụng.",
        "Bộ quản lý chuyên ngành": "Bộ Y tế (BYT)",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn kiểm nghiệm thôi nhiễm, QCVN 12-2",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các phương pháp thử giới hạn thôi nhiễm cặn khô, kim loại nặng chì, cadmi, phenol, formaldehyd và kẽm trong cao su.",
        "Lĩnh vực quản lý": "Bao bì thực phẩm (Cao su)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 34/2011/TT-BYT (ban hành quy chuẩn)\nThông tư 09/2024/TT-BYT\nThông tư 15/2024/TT-BYT"
    },
    # 17. QCVN 12-3:2011/BYT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-3:2011/BYT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn vệ sinh đối với bao bì, dụng cụ bằng kim loại tiếp xúc trực tiếp với thực phẩm",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn vệ sinh đối với lon sữa, hộp thiếc, dụng cụ ăn uống inox, nhôm tiếp xúc trực tiếp với thực phẩm.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Lon thiếc đựng hóa chất, sơn công nghiệp.\n• Linh kiện, thiết bị kim loại lắp ráp máy móc thực phẩm.",
        "Bộ quản lý chuyên ngành": "Bộ Y tế (BYT)",
        "Tiêu chuẩn liên quan (TCVN)": "Tiêu chuẩn kiểm nghiệm kim loại tiếp xúc thực phẩm",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• Các tiêu chuẩn thử nghiệm giới hạn thôi nhiễm Arsen, Cadimi, Chì, Phenol và Formaldehyd.",
        "Lĩnh vực quản lý": "Bao bì thực phẩm (Kim loại)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 34/2011/TT-BYT (ban hành quy chuẩn)\nThông tư 09/2024/TT-BYT"
    }
]

# ----------------- SHEET 2: Chi tiết TCVN (All 35 TCVNs - Complete & Unified) -----------------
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
    # 5. TCVN 10885-1:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10885-1:2015\n(IEC 62722-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "Tính năng của đèn điện - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng thử nghiệm tính năng cho các sản phẩm đèn điện nói chung và đèn điện sử dụng công nghệ LED chiếu sáng thông dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Đèn điện dùng trong trang trí đặc thù, đèn hiệu ứng sân khấu.\n• Đèn chỉ dẫn thoát hiểm chuyên dụng có quy chuẩn riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu về quang thông, công suất tiêu thụ thực tế không được sai lệch quá 10% so với công bố.\n• Chỉ số truyền màu Ra (CRI) và nhiệt độ màu CCT.\n• Tuổi thọ màng LED và hệ số duy trì quang thông.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 19:2019/BKHCN"
    },
    # 6. TCVN 6188-1:2007
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6188-1:2007\n(IEC 60884-1:2002)",
        "Tên Tiêu chuẩn (TCVN)": "Phích cắm và ổ cắm dùng trong gia đình và các mục đích tương tự - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho phích cắm và ổ cắm cố định hoặc di động chỉ dùng với điện xoay chiều AC, điện áp danh định từ 50V đến 440V, dòng điện danh định không vượt quá 32A.",
        "Trường hợp / Đối tượng loại trừ": "• Phích cắm và ổ cắm dùng trong công nghiệp nặng.\n• Bộ nối thiết bị điện tử.\n• Phích cắm và ổ cắm di động dùng cho mạch điện áp cực thấp (ELV).",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng bảo vệ chống điện giật (không thể chạm tay vào bộ phận mang điện khi phích cắm đã cắm một phần).\n• Khả năng chống ẩm và độ bền cách điện chịu được điện áp thử 2000V.\n• Độ bền cơ học (thử va đập và rơi tự do).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 25:2025/BKHCN"
    },
    # 7. TCVN 6480-1:2008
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
    # 13. TCVN 7830:2021
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7830:2021",
        "Tên Tiêu chuẩn (TCVN)": "Máy điều hòa không khí không ống gió - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để đo kiểm hiệu suất năng lượng tối thiểu (MEPS) và dán nhãn năng lượng cho điều hòa không khí không ống gió một cụm hoặc hai cụm (phù hợp lắp đặt gia đình).",
        "Trường hợp / Đối tượng loại trừ": "• Điều hòa trung tâm dạng âm trần nối ống gió.\n• Hệ thống điều hòa giải nhiệt bằng nước hoặc dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định cấp hiệu suất năng lượng (1 đến 5 sao) dựa trên chỉ số CSPF (Hệ số hiệu suất lạnh toàn mùa).\n• CSPF tối thiểu phải đạt mức MEPS quy định cho từng dải công suất lạnh.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Thông tư 52/2025/TT-BCT"
    },
    # 14. TCVN 11529:2016
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11529:2016",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định hàm lượng formaldehyt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi xơ sợi, vải và sản phẩm dệt may nhằm xác định lượng formaldehyt tự do và thủy phân.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất dệt nhuộm thô.\n• Các vật liệu không phải là dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Chiết mẫu dệt may bằng nước cất ở 40°C trong 60 phút.\n• Dùng thuốc thử axetylaxeton tạo màu, phân tích trắc quang ở bước sóng 412 nm để định lượng formaldehyt theo đơn vị ppm (mg/kg).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    # 15. TCVN 10965:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10965:2015",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xơ sợi dệt nhuộm, vải và các sản phẩm dệt may để phát hiện các amin thơm bị cấm giải phóng từ thuốc nhuộm azo.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất thô trước khi đưa vào sản xuất dệt nhuộm.\n• Kim loại hoặc phụ kiện không dệt đính trên sản phẩm dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thực hiện phản ứng khử phân cắt liên kết azo bằng natri đithionit ở pH 6 trong môi trường nhiệt độ được kiểm soát.\n• Chiết các amin tự do bằng ete và phân tích định lượng bằng sắc ký khí ghép khối phổ (GC-MS) hoặc HPLC.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    # 16. TCVN 2682:2020
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2682:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại xi măng poóc lăng thương phẩm thông thường (mác PC30, PC40, PC50).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng hỗn hợp (PCB).\n• Các loại xi măng đặc dụng như xi măng bền sun phát, xi măng trắng, xi măng giếng khoan.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PC30 $\ge$ 30 MPa, PC40 $\ge$ 40 MPa, PC50 $\ge$ 50 MPa.\n• Thời gian đông kết bắt đầu không sớm hơn 45 phút, kết thúc không muộn hơn 375 phút.\n• Hàm lượng thạch cao (tính bằng SO3) $\le$ 3.5%, độ bền nước $\le$ 10mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 17. TCVN 6260:2020
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6260:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng hỗn hợp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xi măng poóc lăng hỗn hợp (PCB30, PCB40, PCB50) có pha thêm phụ gia khoáng (tro bay, xỉ lò...).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng thông thường (PC).\n• Xi măng alumin, xi măng poóc lăng bền sun phát.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PCB30 $\ge$ 30 MPa, PCB40 $\ge$ 40 MPa, PCB50 $\ge$ 50 MPa.\n• Thời gian đông kết bắt đầu $\ge$ 45 phút, kết thúc $\le$ 420 phút.\n• Hàm lượng SO3 $\le$ 3.5%, lượng mất khi nung (LOI) $\le$ 7.0%.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 18. TCVN 1450:2009
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1450:2009",
        "Tên Tiêu chuẩn (TCVN)": "Gạch rỗng đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại gạch xây dựng có độ rỗng (lỗ) làm bằng đất sét nung (thường dùng xây tường ngăn, tường bao).",
        "Trường hợp / Đối tượng loại trừ": "• Gạch đặc đất sét nung (TCVN 1451).\n• Gạch bê tông, gạch không nung.\n• Gạch trang trí nghệ thuật.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo mác cường độ nén: M50, M75, M100, M150.\n• Độ hút nước $\le$ 16%.\n• Sai lệch kích thước cho phép: chiều dài $\pm$ 6mm, chiều rộng $\pm$ 4mm, chiều dày $\pm$ 3mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 19. TCVN 1451:1998
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1451:1998",
        "Tên Tiêu chuẩn (TCVN)": "Gạch đặc đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho gạch đất sét nung đặc hoàn toàn hoặc có lỗ rỗng nhưng tổng diện tích lỗ $\le$ 10% tiết diện ngang.",
        "Trường hợp / Đối tượng loại trừ": "• Gạch rỗng đất sét nung (TCVN 1450).\n• Gạch không nung, gạch bê tông cốt liệu.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại mác cường độ nén: M75, M100, M125, M150, M200.\n• Độ hút nước trong khoảng 8% đến 18%.\n• Độ cong vênh bề mặt gạch $\le$ 4mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 20. TCVN 1452:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1452:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói đất sét nung và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp và ngói phụ kiện (ngói nóc, ngói rìa...) làm từ đất sét nung.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói bê tông (TCVN 1453).\n• Ngói lợp bằng chất liệu composite, nhựa, tôn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 8.0% đối với ngói tráng men, và $\le$ 12.0% đối với ngói không tráng men.\n• Lực uốn gãy (khả năng chịu tải trọng uốn) phải đạt tối thiểu từ 1000 N đến 1200 N tùy theo chủng loại.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 21. TCVN 1453:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1453:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói bê tông và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp xi măng cát (ngói bê tông màu) và các phụ kiện đi kèm.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói đất sét nung (TCVN 1452).\n• Các tấm lợp xi măng sợi amiăng lớn (tấm pro-xi măng).",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 10.0%.\n• Tải trọng uốn gãy danh định $\ge$ 1500 N đối với ngói sóng lớn và $\ge$ 1000 N đối với ngói sóng nhỏ/ngói phẳng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 22. TCVN 7959:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7959:2017",
        "Tên Tiêu chuẩn (TCVN)": "Bê tông nhẹ - Sản phẩm bê tông khí chưng áp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho khối xây (gạch AAC) và tấm panen làm bằng bê tông nhẹ bọt khí được chưng áp bằng lò hấp nhiệt độ và áp suất cao.",
        "Trường hợp / Đối tượng loại trừ": "• Bê tông bọt không chưng áp (hóa cứng tự nhiên).\n• Khối xây bê tông cốt liệu thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo khối lượng thể tích khô danh định: D400, D500, D600 đến D1000.\n• Cường độ chịu nén tối thiểu đạt từ 2.0 MPa đến 7.5 MPa.\n• Độ co ngót khô $\le$ 0.5 mm/m.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 23. TCVN 2090:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2090:2015\n(ISO 15528:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn, vecni và nguyên liệu cho sơn, vecni - Lấy mẫu",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc lấy mẫu đại diện cho các sản phẩm sơn, vecni dạng lỏng, bột hoặc dạng nhão (paste).",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho màng sơn đã khô trên bề mặt vật thể.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hướng dẫn sử dụng các dụng cụ lấy mẫu đặc thù cho từng dạng chai, phuy hoặc bồn chứa hóa chất.\n• Yêu cầu niêm phong, ghi nhãn chai mẫu và cách bảo quản tránh bay hơi hoặc thay đổi đặc tính hóa học.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 24. TCVN 2097:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2097:2015\n(ISO 2409:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn và vecni - Phép thử cắt ô",
        "Phạm vi điều chỉnh chi tiết": "Phương pháp đánh giá độ bám dính của màng sơn bằng cách cắt một mạng lưới các ô vuông trên bề mặt lớp phủ.",
        "Trường hợp / Đối tượng loại trừ": "• Lớp phủ sơn có chiều dày màng khô $> 250$ $\mu$m.\n• Bề mặt sơn quá thô ráp hoặc không bằng phẳng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Dùng dao cắt chuyên dụng khía 6 hoặc 11 đường song song tạo mạng lưới ô vuông 1mm hoặc 2mm.\n• Dán băng keo tiêu chuẩn và giật nhanh.\n• Đánh giá mức độ bong tróc sơn ở các giao điểm góc theo thang điểm từ ISO 0 (không tróc) đến ISO 5 (tróc $> 65\%$ diện tích).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 25. TCVN 4732:2016
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4732:2016",
        "Tên Tiêu chuẩn (TCVN)": "Đá ốp lát tự nhiên - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các sản phẩm đá tự nhiên gia công (cắt, mài) dạng tấm dùng để ốp lát nội thất, ngoại thất (như đá Granite, Marble, Limestone...).",
        "Trường hợp / Đối tượng loại trừ": "• Các khối đá tự nhiên thô chưa qua gia công cắt gọt.\n• Đá nhân tạo làm bằng nhựa/xi măng polymer.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 0.4% đến 3.0% tùy theo loại đá nhóm Granite/Marble.\n• Độ bền uốn tối thiểu: Granite $\ge$ 6.0 MPa, Marble $\ge$ 4.0 MPa.\n• Độ bền nén tối thiểu: Granite $\ge$ 60.0 MPa.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 26. TCVN 7571-15:2006
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-15:2006",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 15: Thép chữ I - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng sản phẩm thép cán nóng định hình dạng chữ I dùng trong kết cấu xây dựng và chế tạo máy cơ khí.",
        "Trường hợp / Đối tượng loại trừ": "• Các thanh thép chữ I hàn ghép tấm.\n• Thép tạo hình nguội hoặc thép tấm cán nóng thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định các kích thước danh nghĩa (chiều cao h, chiều rộng cánh b, chiều dày bụng s, bán kính lượn r).\n• Dung sai cho phép về kích thước (chiều cao $\pm 1.5$ đến $\pm 3.0$ mm tùy kích thước).\n• Diện tích mặt cắt ngang, khối lượng 1 mét dài và momen quán tính mặt cắt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    # 27. TCVN 7571-16:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-16:2017",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 16: Thép chữ H - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng thép hình chữ H cán nóng sử dụng làm cột, dầm chịu lực lớn trong xây dựng kết cấu thép.",
        "Trường hợp / Đối tượng loại trừ": "• Dầm chữ H chế tạo bằng phương pháp hàn ghép.\n• Thanh thép tạo hình nguội.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước danh định và sai lệch cho phép (dung sai chiều cao, chiều rộng cánh).\n• Khối lượng tính toán trên 1 mét chiều dài.\n• Các thông số cơ học của mặt cắt (momen quán tính, bán kính quán tính).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    # 28. TCVN 4604:2012
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4604:2012",
        "Tên Tiêu chuẩn (TCVN)": "Nhà công nghiệp - Tiêu chuẩn thiết kế",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để thiết kế kiến trúc các nhà sản xuất, kho chứa thuộc các công trình công nghiệp tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho các nhà dân dụng, văn phòng công cộng.\n• Không áp dụng cho các công trình phụ trợ bên ngoài.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước thông thủy tối thiểu cho nhà xưởng.\n• Quy định về thông gió tự nhiên, chiếu sáng, lối thoát hiểm an toàn khi xảy ra cháy.\n• Phân loại mức độ chịu lửa của các cấu kiện xây dựng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT\nQCVN 06:2022/BXD"
    },
    # 29. TCVN 6705:2013
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6705:2013",
        "Tên Tiêu chuẩn (TCVN)": "Xăng không chì - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xăng không chì dùng làm nhiên liệu cho động cơ đốt trong thiết kế dùng xăng.",
        "Trường hợp / Đối tượng loại trừ": "• Xăng dùng cho động cơ máy bay.\n• Các dung môi công nghiệp dạng naptha.",
        "Yêu cầu kỹ thuật tóm tắt": "• Trị số octan nghiên cứu (RON) tối thiểu: 92 đối với xăng RON 92, và 95 đối với xăng RON 95.\n• Hàm lượng chì tối đa $\le 0.013$ g/l.\n• Hàm lượng lưu huỳnh $\le 150$ mg/kg (Euro 3) hoặc $\le 50$ mg/kg (Euro 4).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 30. TCVN 5689:2018
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5689:2018",
        "Tên Tiêu chuẩn (TCVN)": "Nhiên liệu điêzen (DO) - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho nhiên liệu điêzen dùng cho động cơ điêzen phương tiện giao thông đường bộ và các động cơ nổ khác.",
        "Trường hợp / Đối tượng loại trừ": "• Dầu nhiên liệu nặng (FO).\n• Nhiên liệu điêzen sinh học nguyên chất (B100).",
        "Yêu cầu kỹ thuật tóm tắt": "• Chỉ số xêtan tối thiểu $\ge 45-46$ tùy loại.\n• Hàm lượng lưu huỳnh cực đại $\le 350$ mg/kg (Euro 3), $\le 50$ mg/kg (Euro 4) hoặc $\le 10$ mg/kg (Euro 5).\n• Nhiệt độ bắt cháy chớp cháy cốc kín không thấp hơn 55°C.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 31. TCVN 7716:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7716:2011",
        "Tên Tiêu chuẩn (TCVN)": "Nhiên liệu sinh học - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ethanol nhiên liệu không ngậm nước dùng để pha chế với xăng không chì thương phẩm.",
        "Trường hợp / Đối tượng loại trừ": "• Cồn ethanol dùng trong y tế hoặc thực phẩm uống.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hàm lượng ethanol tối thiểu đạt 99.5% thể tích.\n• Hàm lượng nước tối đa $\le 1.0\%$ thể tích.\n• Hàm lượng cồn metanol $\le 0.5\%$ thể tích.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 32. TCVN 7772:2007
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7772:2007",
        "Tên Tiêu chuẩn (TCVN)": "Xe máy chuyên dùng - Phân loại, thông số kỹ thuật và các quy định an toàn chung",
        "Phạm vi áp dụng chi tiết": "Áp dụng cho các loại máy thi công đất, khai thác mỏ và công trình như máy xúc, máy ủi, máy san, xe nâng.",
        "Trường hợp / Đối tượng loại trừ": "• Xe ô tô tải chuyên dùng thông thường.\n• Xe kéo nông nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định hệ thống phanh phải có phanh đỗ độc lập với phanh chân.\n• Cabin người điều khiển phải có cấu trúc bảo vệ chống lật ROPS và chống vật rơi FOPS đối với dòng máy nặng.\n• Khí thải động cơ đi kèm phải đo kiểm đạt yêu cầu bảo vệ môi trường.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 13:2023/BGTVT"
    },
    # 33. TCVN 9508:2012
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 9508:2012",
        "Tên Tiêu chuẩn (TCVN)": "Màn hình máy tính - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại màn hình hiển thị máy tính dùng trong gia đình hoặc văn phòng thương mại.",
        "Trường hợp / Đối tượng loại trừ": "• Màn hình chuyên dụng y tế, màn hình hiển thị ngoài trời cỡ lớn.\n• Màn hình tích hợp sẵn trong máy tính xách tay.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định giới hạn công suất tiêu thụ tối đa ở các chế độ: Hoạt động (On), Chờ (Sleep), Tắt (Off).\n• Đạt hiệu suất năng lượng tối thiểu (MEPS) để dán nhãn năng lượng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Thông tư 52/2025/TT-BCT"
    },
    # 34. TCVN 11844:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11844:2017",
        "Tên Tiêu chuẩn (TCVN)": "Đèn LED - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho bóng đèn LED có balát lắp liền (đầu E27, B22) và bóng đèn LED hai đầu dùng thay thế bóng huỳnh quang ống công suất đến 60W, điện áp không quá 250V.",
        "Trường hợp / Đối tượng loại trừ": "• Các module LED đơn lẻ.\n• Đèn LED chiếu sáng công nghiệp nặng, đèn trang trí dây.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định hiệu suất phát quang tối thiểu (lm/W).\n• Phương pháp đo công suất điện tiêu thụ thực tế và so sánh hiệu năng sử dụng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Thông tư 52/2025/TT-BCT"
    },
    # 35. TCVN 6238-2:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-2:2011\n(ISO 8124-2:2007)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 2: Tính chống cháy",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả đồ chơi trẻ em dưới 14 tuổi, đặc biệt là đồ chơi đội đầu (mũ, râu giả, mặt nạ...), trang phục hóa trang và đồ chơi dạng khoang chứa (lều đồ chơi).",
        "Trường hợp / Đối tượng loại trừ": "• Các thiết bị dệt may trang phục thông thường của trẻ em không được thiết kế cho mục đích hóa trang/đồ chơi.",
        "Yêu cầu kỹ thuật tóm tắt": "• Xác định tốc độ lan truyền lửa của vật liệu dệt khi tiếp xúc với nguồn lửa thử nghiệm.\n• Giới hạn tốc độ cháy không quá 30 mm/giây đối với đồ chơi dệt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2009/BKHCN"
    }
]

# Convert to dataframes
df_qcvn = pd.DataFrame(qcvn_data)
df_tcvn = pd.DataFrame(details_data)

# Write to both paths (original if closed, otherwise new file)
for path in [original_excel_path, new_excel_path]:
    file_saved = False
    try:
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
