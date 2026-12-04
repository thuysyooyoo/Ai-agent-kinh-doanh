import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

# ----------------- SHEET 1: QCVN & TCVN liên quan (All 44 QCVNs) -----------------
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
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5699-1:2010 (IEC 60335-1), TCVN 5699-2-21:2013, TCVN 5699-2-2, TCVN 5699-2-7, TCVN 5699-2-40, TCVN 5699-2-15, TCVN 5699-2-3, TCVN 5699-2-9, TCVN 5699-2-25, TCVN 5699-2-8, TCVN 5699-2-23",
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
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7492-1, TCVN 7492-2, TCVN 7189, TCVN 7317",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ.\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm.\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến.\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm.",
        "Lĩnh vực quản lý": "Thiết bị điện - điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2012/TT-BKHCN (ban hành quy chuẩn)\nThông tư 07/2018/TT-BKHCN (ban hành Sửa đổi 1:2018)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 4. QCVN 19:2025/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 19:2025/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm chiếu sáng bằng công nghệ LED",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn điện, tương thích điện từ (EMC), hiệu suất năng lượng và yêu cầu quản lý đối với các sản phẩm chiếu sáng thông dụng sử dụng công nghệ đi-ốt phát sáng (LED) gồm bóng đèn LED và đèn điện LED (cố định, di động, LED dây...). Phiên bản mới 2025 cập nhật các chỉ tiêu kỹ thuật khắt khe hơn.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chiếu sáng bằng công nghệ LED trên các phương tiện giao thông vận tải (theo QCVN 35/BGTVT).\n• Thiết bị chiếu sáng trong công trình chiếu sáng công cộng (theo QCVN 07-7/BXD).\n• Thiết bị chiếu sáng trong phương tiện quảng cáo ngoài trời (theo QCVN 17/BXD).",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 10885-1:2015, TCVN 10885-2-1:2015, TCVN 11844:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 10885-1: Tính năng đèn điện LED - phần chung.\n• TCVN 10885-2-1: Tính năng đèn điện LED - yêu cầu cụ thể.\n• TCVN 11844: Hiệu suất năng lượng tối thiểu cho đèn LED.",
        "Lĩnh vực quản lý": "Thiết bị chiếu sáng (LED)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 36/2026/TT-BKHCN (ban hành QCVN 19:2025/BKHCN thay thế QCVN 19:2019/BKHCN kể từ ngày 01/06/2026)\nQuyết định 2711/QĐ-BKHCN"
    },
    # 5. QCVN 25:2025/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 25:2025/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị điện dùng cho lắp đặt điện trong gia đình và hệ thống lắp đặt tương tự",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu về an toàn và quản lý đối với thiết bị điện dùng cho lắp đặt trong gia đình và hệ thống điện tương tự (điện áp danh định đến 440V xoay chiều của các công trình dân dụng) gồm phích cắm, ổ cắm, công tắc, áptômát.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Ổ cắm điện, phích cắm điện, bộ dây nguồn nối dài có dòng điện danh định > 32 A.\n• Công tắc điện có dòng điện danh định > 20 A.\n• Các loại công tắc điện được thiết kế để lắp đặt trong thiết bị điện gia dụng.\n• Áptômát có dòng điện danh định > 63 A.\n• Các thiết bị điện phòng nổ (thuộc Bộ Công Thương).",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6188-1:2007, TCVN 6480-1:2008",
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
    # 10. QCVN 12-1:2021/BCT -> 12-31:2024/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-1:2021/BCT\nđến\nQCVN 12-31:2024/BCT",
        "Tên Quy chuẩn (QCVN)": "Các Quy chuẩn kỹ thuật quốc gia về an toàn vật liệu nổ công nghiệp (Thuốc nổ, kíp nổ, mồi nổ, dây nổ...)",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật đối với vật liệu nổ công nghiệp (thuốc nổ nhũ tương, Amonit, kíp nổ, mồi nổ...) sản xuất, nhập khẩu và sử dụng trong khai thác mỏ và công trình tại Việt Nam. Quản lý trọn bộ từ Quy chuẩn 12-1 đến 12-31.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Vũ khí, thuốc nổ quân dụng dùng riêng cho quốc phòng, an ninh quốc gia.",
        "Bộ quản lý chuyên ngành": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6421, TCVN 6422, TCVN 7298",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6421: Thuốc nổ công nghiệp - Phương pháp thử\n• TCVN 6422: Kíp nổ công nghiệp - Phương pháp thử\n• TCVN 7298: Thuốc nổ amonit - Yêu cầu kỹ thuật",
        "Lĩnh vực quản lý": "Vật liệu nổ công nghiệp",
        "Văn bản pháp luật ban hành / liên quan": "Các Thông tư của Bộ Công Thương ban hành năm 2021-2024 (ví dụ: Thông tư 41/2024/TT-BCT, Thông tư 33/2026/TT-BCT, v.v.)"
    },
    # 11. QCVN 13:2024/BGTVT
    {
        "Quy chuẩn (QCVN)": "QCVN 13:2024/BGTVT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn kỹ thuật và bảo vệ môi trường đối với xe máy chuyên dùng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật và khí thải đối với xe máy chuyên dùng (xe nâng hạ xếp dỡ, xe lu, máy đào, máy ủi...) sản xuất, lắp ráp, nhập khẩu tham gia giao thông hoặc hoạt động tại công trường Việt Nam. Thay thế bản 2023.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe ô tô tải, ô tô chở người thông thường.\n• Xe máy chuyên dùng dùng riêng trong cảng quân sự đặc thù hoặc nội bộ sân bay.",
        "Bộ quản lý chuyên ngành": "Bộ Giao thông vận tải (BGTVT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7772:2007",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7772: Xe, máy và thiết bị thi công di động - Phân loại và các yêu cầu kỹ thuật.",
        "Lĩnh vực quản lý": "Xe máy chuyên dùng (xe nâng, xúc...)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư tương ứng của Bộ GTVT năm 2024\nThông tư 62/2024/TT-BGTVT"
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
    # 13. QCVN 2:2021/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 2:2021/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mũ bảo hiểm cho người đi mô tô, xe máy",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra chất lượng an toàn đối với mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện khi tham gia giao thông đường bộ. Thay thế cho QCVN 2:2008.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao chuyên nghiệp.\n• Mũ bảo hộ lao động dùng trong nhà xưởng.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5756:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5756: Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Lĩnh vực quản lý": "Đồ dùng bảo hộ cá nhân",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 04/2021/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 14. QCVN 3:2019/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 3:2019/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đồ chơi trẻ em",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn cơ lý, tính cháy, hóa học đối với đồ chơi thiết kế dành cho trẻ em dưới 16 tuổi sử dụng khi chơi. Thay thế cho QCVN 3:2009.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe đạp có chiều cao yên tối đa > 435 mm.\n• Súng hơi, súng bắn đá cao su.\n• Mũi tên thể thao có đầu nhọn kim loại.\n• Thiết bị dùng trong sân chơi công cộng.\n• Mô hình lắp ráp cho người trên 16 tuổi.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6238-1:2017, TCVN 6238-2:2017, TCVN 6238-3:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6238-1: Tính chất cơ lý của đồ chơi trẻ em\n• TCVN 6238-2: Tính chất chống cháy của đồ chơi trẻ em\n• TCVN 6238-3: Giới hạn sự thôi nhiễm của các nguyên tố độc hại trong đồ chơi",
        "Lĩnh vực quản lý": "Đồ chơi trẻ em",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2019/TT-BKHCN (thay thế Thông tư 18/2009/TT-BKHCN)\nQuyết định 2711/QĐ-BKHCN"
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
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Bao bì, dụng cụ bằng cao su sử dụng trong công nghiệp (gioăng máy móc công nghiệp không tiếp xúc thực phẩm, lốp xe...).\n• Đồ chơi trẻ em bằng cao su (áp dụng QCVN 3:2019/BKHCN).\n• Thiết bị cao su dùng trong y tế chuyên dụng.",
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
    },
    # 18. QCVN 101:2020/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 101:2020/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về pin Lithium cho các thiết bị cầm tay",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu kỹ thuật về an toàn đối với pin Lithium sử dụng cho các thiết bị cầm tay (như điện thoại di động, máy tính bảng, máy tính xách tay) dạng rời hoặc tích hợp.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Pin Lithium dùng cho các thiết bị y tế chuyên dụng.\n• Pin dùng cho xe đạp điện, xe máy điện hoặc xe ô tô điện.\n• Pin Lithium sử dụng riêng cho các ứng dụng công nghiệp nặng hoặc thiết bị chuyên dụng an ninh quốc phòng.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 11919-2:2017",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 11919-2: Quy định các yêu cầu an toàn và phương pháp thử đối với pin Lithium kín di động (cell pin và pack pin) trong điều kiện vận hành bình thường hoặc quá tải.",
        "Lĩnh vực quản lý": "Linh kiện điện tử / Viễn thông",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 15/2020/TT-BTTTT (ban hành quy chuẩn)\nThông tư 02/2024/TT-BTTTT (quy định Danh mục sản phẩm Nhóm 2)"
    },
    # 19. QCVN 20:2019/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 20:2019/BKHCN\n(Sửa đổi 1:2021)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thép không gỉ",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định mức giới hạn hàm lượng thành phần hóa học và các yêu cầu quản lý chất lượng đối với thép không gỉ cán phẳng (cuộn/tấm) có chiều rộng từ 600 mm trở lên sản xuất trong nước và nhập khẩu.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thép không gỉ nhập khẩu phục vụ mục đích nghiên cứu khoa học, hàng mẫu triển lãm quảng cáo.\n• Thép không gỉ dùng chuyên dụng trong quốc phòng, an ninh.",
        "Bộ quản lý chuyên ngành": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 10355:2014, TCVN 10356:2014",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 10355: Thép không gỉ cán phẳng dạng cuộn hoặc tấm.\n• TCVN 10356: Thép không gỉ cán nóng - kích thước và dung sai.",
        "Lĩnh vực quản lý": "Kim loại / Thép",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 15/2019/TT-BKHCN (ban hành quy chuẩn)\nThông tư 09/2021/TT-BKHCN (ban hành Sửa đổi 1:2021)\nThông tư 36/2026/TT-BKHCN"
    },
    # 20. QCVN 54:2020/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 54:2020/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị phát đường rộng dải tần 2,4 GHz",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu kỹ thuật đối với thiết bị truyền dữ liệu băng rộng hoạt động trong băng tần 2,4 GHz (Wi-Fi, Bluetooth, Zigbee...) sử dụng tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Các thiết bị chuyên dụng của quân đội, công an.\n• Thiết bị có công suất phát cực nhỏ dưới mức quy định bắt buộc phải hợp chuẩn.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tương thích điện từ của thiết bị vô tuyến điện cực ngắn.",
        "Lĩnh vực quản lý": "Thiết bị vô tuyến / Wi-Fi",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2020/TT-BTTTT (ban hành quy chuẩn)\nThông tư 02/2024/TT-BTTTT"
    },
    # 21. QCVN 65:2021/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 65:2021/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị truy nhập vô tuyến băng tần 5 GHz",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật đối với thiết bị Wi-Fi và các thiết bị truy nhập vô tuyến băng rộng hoạt động trong băng tần 5 GHz.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chuyên dụng phục vụ an ninh quốc phòng.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tương thích điện từ của thiết bị vô tuyến điện cực ngắn.",
        "Lĩnh vực quản lý": "Thiết bị vô tuyến / Wi-Fi",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 08/2021/TT-BTTTT (ban hành quy chuẩn)\nThông tư 02/2024/TT-BTTTT"
    },
    # 22. QCVN 55:2023/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 55:2023/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị vô tuyến cự ly ngắn dải tần 9 kHz - 25 MHz",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu kỹ thuật đối với các thiết bị phát cự ly ngắn (thiết bị RFID, thẻ không tiếp xúc NFC, thiết bị sạc không dây...) hoạt động trong dải tần số 9 kHz đến 25 MHz.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị chuyên dụng quốc phòng, an ninh.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tương thích điện từ của thiết bị vô tuyến điện cực ngắn.",
        "Lĩnh vực quản lý": "Linh kiện điện tử / RFID",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 18/2023/TT-BTTTT (ban hành quy chuẩn)\nThông tư 02/2024/TT-BTTTT"
    },
    # 23. QCVN 118:2018/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 118:2018/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về tương thích điện từ của thiết bị đa phương tiện",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định về giới hạn phát xạ nhiễu tương thích điện từ (EMC) đối với thiết bị đa phương tiện (thiết bị nghe nhìn, thiết bị CNTT như máy tính, màn hình, máy in...) điện áp danh định không quá 600V.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị đa phương tiện được thiết kế chuyên dụng cho công nghiệp hoặc y tế.",
        "Bộ quản lý chuyên ngành": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7189:2009, TCVN 7317:2003",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến.\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm.",
        "Lĩnh vực quản lý": "Thiết bị điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2018/TT-BTTTT ban hành quy chuẩn QCVN 118"
    },
    # 24. QCVN 06:2012/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 06:2012/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với mũ an toàn công nghiệp",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu kỹ thuật và quản lý chất lượng đối với mũ bảo hộ an toàn công nghiệp dùng bảo vệ đầu cho người lao động sản xuất, nhập khẩu và phân phối tại Việt Nam.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mũ bảo hiểm cho người đi mô tô, xe gắn máy (áp dụng QCVN 2).\n• Mũ bảo hiểm chuyên dụng cho thể thao.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6407:1998",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6407: Mũ an toàn công nghiệp - Yêu cầu kỹ thuật và phương pháp thử.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 04/2012/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV (quy định danh mục rủi ro cao của Bộ Nội vụ)"
    },
    # 25. QCVN 08:2012/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 08:2012/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị bảo vệ đường hô hấp - Bộ lọc bụi",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật bộ lọc hạt bụi lắp vào mặt nạ bảo hộ cơ quan hô hấp cho người lao động (trừ khẩu trang y tế).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Khẩu trang y tế thông thường.\n• Thiết bị trợ thở dùng trong cứu hộ khẩn cấp y tế chuyên sâu.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 3741:1982",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 3741: Thiết bị bảo vệ cơ quan hô hấp - Phương pháp thử.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 07/2012/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 26. QCVN 10:2012/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 10:2012/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị bảo vệ đường hô hấp - Bộ lọc dùng trong mặt nạ phòng độc",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định chỉ tiêu an toàn kỹ thuật đối với bộ lọc hơi, khí độc lắp vào mặt nạ và bán mặt nạ phòng độc dùng trong môi trường lao động chứa khí nguy hại.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Mặt nạ phòng độc quân sự phục vụ chiến đấu đặc thù.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 3741:1982",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 3741: Thiết bị bảo vệ cơ quan hô hấp - Phương pháp thử.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 25/2012/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 27. QCVN 24:2014/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 24:2014/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với găng tay cách điện",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật về độ bền điện môi, cơ lý đối với găng tay cách điện dùng bảo vệ tay cho người lao động làm việc với dòng điện hạ áp và cao áp (trừ găng tay y tế).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Găng tay y tế, găng tay khám bệnh (thuộc Bộ Y tế).\n• Găng tay chống hóa chất thông thường.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5586:1991",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5586: Găng tay cách điện - Quy định kỹ thuật.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 37/2014/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 28. QCVN 15:2013/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 15:2013/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với giày hoặc ủng cách điện",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật đối với giày hoặc ủng cách điện sử dụng trong môi trường lao động cơ điện dân dụng hoặc công nghiệp.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Giày dép dân dụng thông thường.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5588:1991",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5588: Giày, ủng cách điện - Yêu cầu kỹ thuật.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 39/2013/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 29. QCVN 36:2019/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 36:2019/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với giày, ủng an toàn",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật (chống đâm xuyên, chống va đập mũi chân) đối với giày và ủng bảo hộ an toàn cho người lao động.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Giày thể thao thông thường, giày dép thời trang.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7652:2007",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7652: Phương tiện bảo vệ chân - Giày ủng an toàn.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 14/2019/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 30. QCVN 23:2014/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 23:2014/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với hệ thống chống rơi ngã cá nhân",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra chất lượng dây đai an toàn, dây treo và bộ hấp thụ năng lượng (hệ thống chống rơi ngã) dùng bảo hộ cho người lao động làm việc trên cao.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Dây cứu sinh và thiết bị thoát hiểm phục vụ công tác PCCC chuyên biệt.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7802-1:2007",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7802-1: Hệ thống chống rơi ngã cá nhân - Phần 1: Dây đỡ cả người.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 36/2014/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 31. QCVN 37:2019/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 37:2019/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về quần áo chống nhiệt và lửa cho người lao động",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu kỹ thuật đối với quần áo bảo hộ lao động thiết kế để chống lại sự truyền nhiệt và ngọn lửa tiếp xúc trực tiếp.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Quần áo chống cháy chuyên dụng của lực lượng cảnh sát PCCC chuyên nghiệp.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6692:2000",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6692: Quần áo bảo vệ chống nhiệt và lửa - Yêu cầu kỹ thuật.",
        "Lĩnh vực quản lý": "Trang thiết bị bảo hộ lao động",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 13/2019/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 32. QCVN 02:2019/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 02:2019/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với thang máy",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu an toàn kỹ thuật đối với thang máy chở người, thang chở người kèm hàng lắp đặt cố định.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Các thiết bị nâng dạng khác (như gàu nâng, vận thăng công trình).",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6395:2008",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6395: Thang máy điện - Yêu cầu an toàn về cấu tạo và lắp đặt.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ / An toàn",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 42/2019/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 33. QCVN 32:2018/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 32:2018/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với thang máy gia đình",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định các yêu cầu kỹ thuật an toàn cấu tạo, lắp đặt và kiểm định đối với thang máy lắp đặt trong các nhà biệt thự hoặc căn hộ gia đình riêng lẻ.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thang máy lắp đặt tại các chung cư cao tầng công cộng.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7383:2004",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7383: An toàn máy - Khái niệm cơ bản.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ dân dụng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 15/2018/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 34. QCVN 11:2012/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 11:2012/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với thang cuốn và băng tải chở người",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật đối với thang cuốn và băng tải chở người lắp đặt tại siêu thị, trung tâm thương mại, nhà ga sân bay.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Băng tải hàng hóa thông thường.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6397:2010",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6397: Thang cuốn và băng tải chở người - Yêu cầu an toàn cấu tạo và lắp đặt.",
        "Lĩnh vực quản lý": "Phương tiện chở người cố định",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 32/2012/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 35. QCVN 01-2008/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 01-2008/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động nồi hơi và bình chịu áp lực",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu an toàn đối với nồi hơi có áp suất thiết kế danh định > 0.7 bar và các bình chịu áp lực (bồn chứa khí nén, xi téc, chai chứa khí).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Chai chứa khí dùng một lần.\n• Chai, bình chứa khí tạm nhập tái xuất phục vụ chứa hàng xuất nhập khẩu.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8366:2010",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8366: Bình áp lực - Yêu cầu kỹ thuật an toàn về thiết kế và chế tạo.",
        "Lĩnh vực quản lý": "Thiết bị áp lực",
        "Văn bản pháp luật ban hành / liên quan": "Quyết định 64/2008/QĐ-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 36. QCVN 21:2015/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 21:2015/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với hệ thống lạnh",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng cho hệ thống lạnh công nghiệp sử dụng các môi chất lạnh thuộc nhóm nguy hại (lượng nạp từ 5kg trở lên) sản xuất, lắp ráp, nhập khẩu.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Tủ lạnh gia đình, điều hòa nhiệt độ không khí công suất nhỏ thông thường.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6104-1:2015, TCVN 6739:2015",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6104: Hệ thống lạnh và bơm nhiệt - Yêu cầu an toàn.\n• TCVN 6739: Môi chất lạnh - Ký hiệu và phân loại an toàn.",
        "Lĩnh vực quản lý": "Thiết bị áp lực / Hệ thống lạnh",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 50/2015/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 37. QCVN 7:2012/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 7:2012/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với thiết bị nâng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định an toàn chế tạo, nhập khẩu và vận hành đối với thiết bị nâng (cần trục, cầu trục, tời nâng cơ khí).",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thiết bị nâng thô sơ dùng sức người trực tiếp.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 05/2012/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 38. QCVN 29:2016/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 29:2016/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với cần trục",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định chi tiết về các thông số an toàn kỹ thuật cơ khí, thủy lực và giới hạn tải trọng đối với cần trục tự hành, cần trục tháp, cần trục bánh xích.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Cần trục lắp đặt trên tàu thủy (do đăng kiểm hàng hải quản lý).",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ / Cần trục",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 51/2016/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 39. QCVN 30:2016/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 30:2016/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với cầu trục và cổng trục",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật đối với cầu trục, cổng trục lắp đặt cố định phục vụ nâng hạ hàng hóa trong nhà xưởng, kho bãi.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Các cơ cấu nâng tạm thời đơn giản.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ / Cầu trục",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 52/2016/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 40. QCVN 16:2013/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 16:2013/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với vận thăng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật đối với vận thăng chở hàng, vận thăng lồng chở người lắp đặt tại công trình xây dựng nhà cao tầng.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Thang máy cố định chở người trong tòa nhà (áp dụng QCVN 02).",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị nâng xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 40/2013/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 41. QCVN 25:2015/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 25:2015/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với xe nâng",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật đối với xe nâng dùng động cơ có tải trọng nâng từ 1.000kg trở lên sử dụng trong nhà kho, bến bãi sản xuất.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Xe nâng tay thô sơ dưới 1.000kg dòng cơ động thủ công.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7772:2007",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7772: Xe, máy và thiết bị thi công di động - Phân loại.",
        "Lĩnh vực quản lý": "Phương tiện nâng xếp dỡ",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 51/2015/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 42. QCVN 12:2013/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 12:2013/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với sàn nâng người",
        "Phạm vi áp dụng chi tiết (QCVN)": "Quy định yêu cầu an toàn chế tạo, vận hành sàn nâng người (sàn nâng treo, sàn nâng lắp ráp cơ khí) làm việc trên cao.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Giàn giáo thi công thông thường.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị làm việc trên cao",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 36/2013/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 43. QCVN 20:2015/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 20:2015/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với bàn nâng người",
        "Phạm vi áp dụng chi tiết (QCVN)": "Yêu cầu an toàn kỹ thuật đối với bàn nâng người (dạng cắt kéo, dạng trục nâng thủy lực) di động hoặc cố định phục vụ làm việc trên cao.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Bàn nâng hàng hóa không chở người.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị làm việc trên cao",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 48/2015/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    },
    # 44. QCVN 13:2013/BLĐTBXH
    {
        "Quy chuẩn (QCVN)": "QCVN 13:2013/BLĐTBXH",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn lao động đối với pa lăng điện",
        "Phạm vi áp dụng chi tiết (QCVN)": "Áp dụng kiểm tra an toàn kỹ thuật chế tạo, nhập khẩu đối với pa lăng điện xích, pa lăng điện cáp và các bộ tời nâng chạy điện.",
        "Đối tượng / Trường hợp loại trừ (QCVN)": "• Pa lăng kéo tay thô sơ.",
        "Bộ quản lý chuyên ngành": "Bộ Nội vụ (BNV)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4244:2005",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4244: Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn.",
        "Lĩnh vực quản lý": "Thiết bị nâng hạ / Tời nâng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 37/2013/TT-BLĐTBXH\nThông tư 16/2026/TT-BNV"
    }
]

# ----------------- SHEET 2: Chi tiết TCVN (All 73 TCVNs - Complete & 100% Matching) -----------------
details_data = [
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-1:2010\n(IEC 60335-1:2010)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các thiết bị điện dùng trong gia đình và các mục đích tương tự (bao gồm cả thiết bị trong cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng) với điện áp danh định:\n• ≤ 250 V đối với thiết bị một pha.\n• ≤ 480 V đối với các thiết bị khác.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị được thiết kế dùng riêng cho mục đích công nghiệp.\n• Thiết bị sử dụng ở nơi có điều kiện môi trường đặc biệt (ăn mòn, cháy nổ).\n• Thiết bị nghe nhìn và điện tử tương tự (TCVN 6385).\n• Thiết bị y tế (TCVN 7303).\n• Dụng cụ điện cầm tay.",
        "Yêu cầu kỹ thuật tóm tắt": "• Bảo vệ chống chạm vào bộ phận mang điện.\n• Khử nguy cơ phát nóng, rò điện, đánh lửa.\n• Yêu cầu cấu tạo (khe hở không khí, chiều dài đường rò ≥ 8mm).\n• Khả năng chịu ẩm, bền cơ học và chịu cháy.\n• Nhãn mác rõ ràng về điện áp, công suất.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN, QCVN 9:2012/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-21:2013\n(IEC 60335-2-21:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và các thiết bị điện tương tự - An toàn - Phần 2-21: Yêu cầu cụ thể đối với bình đun nước nóng có dự trữ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho bình đun nước nóng có dự trữ bằng điện dùng trong gia đình và các mục đích tương tự, được thiết kế để đun nóng nước dưới nhiệt độ sôi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị đun nước nóng tức thời (sử dụng TCVN 5699-2-35).\n• Thiết bị đun chất lỏng thương mại.\n• Bình đun nước công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu bắt buộc lắp đặt thiết bị giới hạn nhiệt độ và thiết bị xả áp suất (an toàn chống nổ bình).\n• Chống thâm nhập nước (tối thiểu IPX1, nếu dùng trong nhà tắm phải là IPX4).\n• Độ bền cơ học của ruột bình dưới áp suất làm việc định mức (thường thử nghiệm ở áp suất gấp 2 lần áp suất làm việc).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-23:2013\n(IEC 60335-2-23:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và các thiết bị điện tương tự - An toàn - Phần 2-23: Yêu cầu cụ thể đối với thiết bị dùng để chăm sóc da hoặc tóc",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho thiết bị điện dùng để chăm sóc da hoặc tóc của con người trong gia đình hoặc dịch vụ thương mại (máy sấy tóc, máy uốn tóc, máy xông hơi mặt...).",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị cạo râu và tông đơ cắt tóc (TCVN 5699-2-8).\n• Thiết bị bức xạ cực tím và hồng ngoại (TCVN 5699-2-27).\n• Thiết bị y tế chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thiết bị sấy tóc cầm tay phải có cơ chế tự ngắt khi bị quá nhiệt (khi cửa gió bị tắc).\n• Dây nguồn chịu lực kéo uốn lớn.\n• Yêu cầu bảo vệ chống bỏng da do nhiệt độ bề mặt vỏ quá cao.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7492-1:2010\n(CISPR 14-1:2009)",
        "Tên Tiêu chuẩn (TCVN)": "Tương thích điện từ - Yêu cầu đối với thiết bị điện gia dụng, dụng cụ điện cầm tay và các thiết bị tương tự - Phần 1: Phát xạ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc hạn chế phát xạ nhiễu tần số vô tuyến từ các thiết bị gia dụng có động cơ hoặc thanh đốt, dụng cụ điện cầm tay, thiết bị điện tử đồ chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị điện tử viễn thông và CNTT (áp dụng TCVN 7189).\n• Thiết bị chiếu sáng (áp dụng TCVN 7186).\n• Thiết bị dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Đo kiểm mức nhiễu liên tục và nhiễu ngắt quãng (nhiễu click).\n• Đo điện áp nhiễu tại các đầu nối nguồn điện trong dải tần 150 kHz đến 30 MHz.\n• Đo công suất nhiễu trong dải tần 30 MHz đến 300 MHz.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 9:2012/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10885-1:2015\n(IEC 62722-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "Tính năng của đèn điện - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng thử nghiệm tính năng cho các sản phẩm đèn điện nói chung và đèn điện sử dụng công nghệ LED chiếu sáng thông dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Đèn điện dùng trong trang trí đặc thù, đèn hiệu ứng sân khấu.\n• Đèn chỉ dẫn thoát hiểm chuyên dụng có quy chuẩn riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu về quang thông, công suất tiêu thụ thực tế không được sai lệch quá 10% so với công bố.\n• Chỉ số truyền màu Ra (CRI) và nhiệt độ màu CCT.\n• Tuổi thọ màng LED và hệ số duy trì quang thông.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 19:2025/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6188-1:2007\n(IEC 60884-1:2002)",
        "Tên Tiêu chuẩn (TCVN)": "Phích cắm và ổ cắm dùng trong gia đình và các mục đích tương tự - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho phích cắm và ổ cắm cố định hoặc di động chỉ dùng với điện xoay chiều AC, điện áp danh định từ 50V đến 440V, dòng điện danh định không vượt quá 32A.",
        "Trường hợp / Đối tượng loại trừ": "• Phích cắm và ổ cắm dùng trong công nghiệp nặng.\n• Bộ nối thiết bị điện tử.\n• Phích cắm và ổ cắm di động dùng cho mạch điện áp cực thấp (ELV).",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng bảo vệ chống điện giật (không thể chạm tay vào bộ phận mang điện khi phích cắm đã cắm một phần).\n• Khả năng chống ẩm và độ bền cách điện chịu được điện áp thử 2000V.\n• Độ bền cơ học (thử va đập và rơi tự do).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 25:2025/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6480-1:2008\n(IEC 60669-1:2007)",
        "Tên Tiêu chuẩn (TCVN)": "Bộ đóng cắt dùng cho hệ thống lắp đặt điện cố định trong gia đình và các hệ thống tương tự - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các công tắc đóng cắt thao tác bằng tay dùng cho mạch điện AC hạ áp không vượt quá 440V, dòng điện danh định không vượt quá 63A.",
        "Trường hợp / Đối tượng loại trừ": "• Công tắc lắp đặt tích hợp bên trong thiết bị điện gia dụng.\n• Bộ đóng cắt tự động dòng lớn công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng đóng cắt và vận hành bình thường (thử nghiệm chịu tải 40.000 lần đóng cắt liên tục không hỏng).\n• Giới hạn độ tăng nhiệt độ đầu nối dây không được vượt quá 45K.\n• Chịu nhiệt độ cao và khả năng chống cháy nổ vỏ nhựa.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 25:2025/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-1:2017\n(ISO 8124-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 1: Các khía cạnh an toàn liên quan đến tính chất cơ lý",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả các loại đồ chơi được thiết kế hoặc công bố rõ ràng dành cho trẻ em dưới 14 tuổi sử dụng khi chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Xe đạp có chiều cao yên lớn (>435mm).\n• Dụng cụ thể thao chuyên dụng, nhạc cụ.\n• Mô hình sưu tầm cho người trên 14 tuổi.\n• Thiết bị dùng ở sân chơi công cộng.\n• Đồ chơi điện công suất lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Không được có cạnh sắc, đầu nhọn gây xước da.\n• Đồ chơi cho trẻ dưới 3 tuổi không được có các chi tiết nhỏ lọt vào ống thử (ngăn ngừa rủi ro ngạt thở).\n• Thử nghiệm rơi tự do, kéo, nén để đảm bảo không bị vỡ thành mảnh nhọn.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2019/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-3:2011\n(ISO 8124-3:2010)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 3: Giới hạn sự thôi nhiễm của một số nguyên tố độc hại",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc xác định mức độ thôi nhiễm (hòa tan) của các kim loại nặng có trong vật liệu làm đồ chơi trẻ em dưới 14 tuổi.",
        "Trường hợp / Đối tượng loại trừ": "• Các vật liệu không thể tiếp xúc trực tiếp bằng miệng, da hoặc không thể nuốt phải trong điều kiện chơi thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "Giới hạn hàm lượng tối đa thôi nhiễm (mg/kg vật liệu) của 08 kim loại nặng:\n• Chì (Pb) ≤ 90 ppm, Bari (Ba) ≤ 1000 ppm, Cadimi (Cd) ≤ 75 ppm, Crom (Cr) ≤ 60 ppm, Thủy ngân (Hg) ≤ 60 ppm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2019/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5756:2017",
        "Tên Tiêu chuẩn (TCVN)": "Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại mũ bảo hiểm dùng cho người đi xe mô tô, xe máy, xe đạp điện, xe máy điện tham gia giao thông đường bộ.",
        "Trường hợp / Đối tượng loại trừ": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao thành tích cao.\n• Mũ bảo hộ lao động công nghiệp.\n• Mũ bảo hiểm quân sự/công an chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Mũ phải gồm vỏ mũ, đệm hấp thụ xung động, quai đeo.\n• Thử độ hấp thụ xung động (gia tốc dội ngược cực đại không quá 300g).\n• Thử độ bền châm xuyên (mũ không được chạm vào mô hình đầu).\n• Thử độ bền quai đeo (không bị tuột khóa hoặc đứt quai).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 2:2021/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3890:2023",
        "Tên Tiêu chuẩn (TCVN)": "Phòng cháy chữa cháy - Phương tiện phòng cháy và chữa cháy cho nhà và công trình - Trang bị, bố trí",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với việc trang bị, bố trí phương tiện PCCC cho nhà, công trình khi xây dựng mới, cải tạo tăng quy mô, hoặc chuyển đổi công năng sử dụng tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Nhà và công trình hiện hữu đã nghiệm thu và sử dụng ổn định mà không có sự cải tạo, thay đổi công năng.\n• Các thiết bị đặc thù quân sự hoặc công trình ngầm sâu có tiêu chuẩn riêng biệt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định chi tiết định mức bố trí bình chữa cháy xách tay (khoảng cách di chuyển đến bình không quá 20m).\n• Yêu cầu bắt buộc lắp đặt hệ thống báo cháy tự động, chữa cháy tự động (sprinkler) dựa trên diện tích và hạng nguy hiểm cháy nổ của công trình.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5507:2002",
        "Tên Tiêu chuẩn (TCVN)": "Hóa chất nguy hiểm - Quy phạm an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi hoạt động sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn).",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất phóng xạ.\n• Hóa chất chuyên dùng quốc phòng, an ninh được quản lý riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Nhà xưởng, kho chứa hóa chất phải có hệ thống thông gió, tường chống cháy, đê ngăn tràn.\n• Bắt buộc có Bảng chỉ dẫn an toàn hóa chất (MSDS) bằng tiếng Việt.\n• Trang bị đầy đủ phương tiện bảo hộ cá nhân (mặt nạ phòng độc, găng tay chống axit) và phương tiện ứng phó sự cố.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7830:2021",
        "Tên Tiêu chuẩn (TCVN)": "Máy điều hòa không khí không ống gió - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để đo kiểm hiệu suất năng lượng tối thiểu (MEPS) và dán nhãn năng lượng cho điều hòa không khí không ống gió một cụm hoặc hai cụm (phù hợp lắp đặt gia đình).",
        "Trường hợp / Đối tượng loại trừ": "• Điều hòa trung tâm dạng âm trần nối ống gió.\n• Hệ thống điều hòa giải nhiệt bằng nước hoặc dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định cấp hiệu suất năng lượng (1 đến 5 sao) dựa trên chỉ số CSPF (Hệ số hiệu suất lạnh toàn mùa).\n• CSPF tối thiểu phải đạt mức MEPS quy định cho từng dải công suất lạnh.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11529:2016",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định hàm lượng formaldehyt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi xơ sợi, vải và sản phẩm dệt may nhằm xác định lượng formaldehyt tự do và thủy phân.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất dệt nhuộm thô.\n• Các vật liệu không phải là dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Chiết mẫu dệt may bằng nước cất ở 40°C trong 60 phút.\n• Dùng thuốc thử axetylaxeton tạo màu, phân tích trắc quang ở bước sóng 412 nm để định lượng formaldehyt theo đơn vị ppm (mg/kg).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10965:2015",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xơ sợi dệt nhuộm, vải và các sản phẩm dệt may để phát hiện các amin thơm bị cấm giải phóng từ thuốc nhuộm azo.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất thô trước khi đưa vào sản xuất dệt nhuộm.\n• Kim loại hoặc phụ kiện không dệt đính trên sản phẩm dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thực hiện phản ứng khử phân cắt liên kết azo bằng natri đithionit ở pH 6 trong môi trường nhiệt độ được kiểm soát.\n• Chiết các amin tự do bằng ete và phân tích định lượng bằng sắc ký khí ghép khối phổ (GC-MS) hoặc HPLC.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2682:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại xi măng poóc lăng thương phẩm thông thường (mác PC30, PC40, PC50).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng hỗn hợp (PCB).\n• Các loại xi măng đặc dụng như xi măng bền sun phát, xi măng trắng, xi măng giếng khoan.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PC30 ≥ 30 MPa, PC40 ≥ 40 MPa, PC50 ≥ 50 MPa.\n• Thời gian đông kết bắt đầu không sớm hơn 45 phút, kết thúc không muộn hơn 375 phút.\n• Hàm lượng thạch cao (tính bằng SO3) ≤ 3.5%, độ bền nước ≤ 10mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6260:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng hỗn hợp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xi măng poóc lăng hỗn hợp (PCB30, PCB40, PCB50) có pha thêm phụ gia khoáng (tro bay, xỉ lò...).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng thông thường (PC).\n• Xi măng alumin, xi măng poóc lăng bền sun phát.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PCB30 ≥ 30 MPa, PCB40 ≥ 40 MPa, PCB50 ≥ 50 MPa.\n• Thời gian đông kết bắt đầu ≥ 45 phút, kết thúc ≤ 420 phút.\n• Hàm lượng SO3 ≤ 3.5%, lượng mất khi nung (LOI) ≤ 7.0%.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1450:2009",
        "Tên Tiêu chuẩn (TCVN)": "Gạch rỗng đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại gạch xây dựng có độ rỗng (lỗ) làm bằng đất sét nung (thường dùng xây tường ngăn, tường bao).",
        "Trường hợp / Đối tượng loại trừ": "• Gạch đặc đất sét nung (TCVN 1451).\n• Gạch bê tông, gạch không nung.\n• Gạch trang trí nghệ thuật.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo mác cường độ nén: M50, M75, M100, M150.\n• Độ hút nước ≤ 16%.\n• Sai lệch kích thước cho phép: chiều dài ± 6mm, chiều rộng ± 4mm, chiều dày ± 3mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1451:1998",
        "Tên Tiêu chuẩn (TCVN)": "Gạch đặc đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho gạch đất sét nung đặc hoàn toàn hoặc có lỗ rỗng nhưng tổng diện tích lỗ ≤ 10% tiết diện ngang.",
        "Trường hợp / Đối tượng loại trừ": "• Gạch rỗng đất sét nung (TCVN 1450).\n• Gạch không nung, gạch bê tông cốt liệu.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại mác cường độ nén: M75, M100, M125, M150, M200.\n• Độ hút nước trong khoảng 8% đến 18%.\n• Độ cong vênh bề mặt gạch ≤ 4mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1452:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói đất sét nung và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp và ngói phụ kiện (ngói nóc, ngói rìa...) làm từ đất sét nung.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói bê tông (TCVN 1453).\n• Ngói lợp bằng chất liệu composite, nhựa, tôn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước ≤ 8.0% đối với ngói tráng men, và ≤ 12.0% đối với ngói không tráng men.\n• Lực uốn gãy (khả năng chịu tải trọng uốn) phải đạt tối thiểu từ 1000 N đến 1200 N tùy theo chủng loại.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1453:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói bê tông và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp xi măng cát (ngói bê tông màu) và các phụ kiện đi kèm.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói đất sét nung (TCVN 1452).\n• Các tấm lợp xi măng sợi amiăng lớn (tấm pro-xi măng).",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước ≤ 10.0%.\n• Tải trọng uốn gãy danh định ≥ 1500 N đối với ngói sóng lớn và ≥ 1000 N đối với ngói sóng nhỏ/ngói phẳng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7959:2017",
        "Tên Tiêu chuẩn (TCVN)": "Bê tông nhẹ - Sản phẩm bê tông khí chưng áp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho khối xây (gạch AAC) và tấm panen làm bằng bê tông nhẹ bọt khí được chưng áp bằng lò hấp nhiệt độ và áp suất cao.",
        "Trường hợp / Đối tượng loại trừ": "• Bê tông bọt không chưng áp (hóa cứng tự nhiên).\n• Khối xây bê tông cốt liệu thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo khối lượng thể tích khô danh định: D400, D500, D600 đến D1000.\n• Cường độ chịu nén tối thiểu đạt từ 2.0 MPa đến 7.5 MPa.\n• Độ co ngót khô ≤ 0.5 mm/m.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2090:2015\n(ISO 15528:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn, vecni và nguyên liệu cho sơn, vecni - Lấy mẫu",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc lấy mẫu đại diện cho các sản phẩm sơn, vecni dạng lỏng, bột hoặc dạng nhão (paste).",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho màng sơn đã khô trên bề mặt vật thể.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hướng dẫn sử dụng các dụng cụ lấy mẫu đặc thù cho từng dạng chai, phuy hoặc bồn chứa hóa chất.\n• Yêu cầu niêm phong, ghi nhãn chai mẫu và cách bảo quản tránh bay hơi hoặc thay đổi đặc tính hóa học.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2097:2015\n(ISO 2409:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn và vecni - Phép thử cắt ô",
        "Phạm vi điều chỉnh chi tiết": "Phương pháp đánh giá độ bám dính của màng sơn bằng cách cắt một mạng lưới các ô vuông trên bề mặt lớp phủ.",
        "Trường hợp / Đối tượng loại trừ": "• Lớp phủ sơn có chiều dày màng khô > 250 μm.\n• Bề mặt sơn quá thô ráp hoặc không bằng phẳng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Dùng dao cắt chuyên dụng khía 6 hoặc 11 đường song song tạo mạng lưới ô vuông 1mm hoặc 2mm.\n• Dán băng keo tiêu chuẩn và giật nhanh.\n• Đánh giá mức độ bong tróc sơn ở các giao điểm góc theo thang điểm từ ISO 0 (không tróc) đến ISO 5 (tróc > 65% diện tích).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4732:2016",
        "Tên Tiêu chuẩn (TCVN)": "Đá ốp lát tự nhiên - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các sản phẩm đá tự nhiên gia công (cắt, mài) dạng tấm dùng để ốp lát nội thất, ngoại thất (như đá Granite, Marble, Limestone...).",
        "Trường hợp / Đối tượng loại trừ": "• Các khối đá tự nhiên thô chưa qua gia công cắt gọt.\n• Đá nhân tạo làm bằng nhựa/xi măng polymer.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước ≤ 0.4% đến 3.0% tùy theo loại đá nhóm Granite/Marble.\n• Độ bền uốn tối thiểu: Granite ≥ 6.0 MPa, Marble ≥ 4.0 MPa.\n• Độ bền nén tối thiểu: Granite ≥ 60.0 MPa.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-15:2019",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 15: Thép chữ I - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng sản phẩm thép cán nóng định hình dạng chữ I dùng trong kết cấu xây dựng và chế tạo máy cơ khí.",
        "Trường hợp / Đối tượng loại trừ": "• Các thanh thép chữ I hàn ghép tấm.\n• Thép tạo hình nguội hoặc thép tấm cán nóng thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định các kích thước danh nghĩa (chiều cao h, chiều rộng cánh b, chiều dày bụng s, bán kính lượn r).\n• Dung sai cho phép về kích thước (chiều cao ± 1.5 đến ± 3.0 mm tùy kích thước).\n• Diện tích mặt cắt ngang, khối lượng 1 mét dài và momen quán tính mặt cắt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-16:2017",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 16: Thép chữ H - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng thép hình chữ H cán nóng sử dụng làm cột, dầm chịu lực lớn trong xây dựng kết cấu thép.",
        "Trường hợp / Đối tượng loại trừ": "• Dầm chữ H chế tạo bằng phương pháp hàn ghép.\n• Thanh thép tạo hình nguội.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước danh định và sai lệch cho phép (dung sai chiều cao, chiều rộng cánh).\n• Khối lượng tính toán trên 1 mét chiều dài.\n• Các thông số cơ học của mặt cắt (momen quán tính, bán kính quán tính).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4604:2012",
        "Tên Tiêu chuẩn (TCVN)": "Nhà công nghiệp - Tiêu chuẩn thiết kế",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để thiết kế kiến trúc các nhà sản xuất, kho chứa thuộc các công trình công nghiệp tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho các nhà dân dụng, văn phòng công cộng.\n• Không áp dụng cho các công trình phụ trợ bên ngoài.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước thông thủy tối thiểu cho nhà xưởng.\n• Quy định về thông gió tự nhiên, chiếu sáng, lối thoát hiểm an toàn khi xảy ra cháy.\n• Phân loại mức độ chịu lửa của các cấu kiện xây dựng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6705:2013",
        "Tên Tiêu chuẩn (TCVN)": "TCVN 6705:2013\n(Xăng không chì)",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xăng không chì dùng làm nhiên liệu cho động cơ đốt trong thiết kế dùng xăng.",
        "Trường hợp / Đối tượng loại trừ": "• Xăng dùng cho động cơ máy bay.\n• Các dung môi công nghiệp dạng naptha.",
        "Yêu cầu kỹ thuật tóm tắt": "• Trị số octan nghiên cứu (RON) tối thiểu: 92 đối với xăng RON 92, và 95 đối với xăng RON 95.\n• Hàm lượng chì tối đa ≤ 0.013 g/l.\n• Hàm lượng lưu huỳnh ≤ 150 mg/kg (Euro 3) hoặc ≤ 50 mg/kg (Euro 4).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5689:2018",
        "Tên Tiêu chuẩn (TCVN)": "TCVN 5689:2018\n(Nhiên liệu điêzen)",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho nhiên liệu điêzen dùng cho động cơ điêzen phương tiện giao thông đường bộ và các động cơ nổ khác.",
        "Trường hợp / Đối tượng loại trừ": "• Dầu nhiên liệu nặng (FO).\n• Nhiên liệu điêzen sinh học nguyên chất (B100).",
        "Yêu cầu kỹ thuật tóm tắt": "• Chỉ số xêtan tối thiểu ≥ 45-46 tùy loại.\n• Hàm lượng lưu huỳnh cực đại ≤ 350 mg/kg (Euro 3), ≤ 50 mg/kg (Euro 4) hoặc ≤ 10 mg/kg (Euro 5).\n• Nhiệt độ bắt cháy chớp cháy cốc kín không thấp hơn 55°C.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7716:2011",
        "Tên Tiêu chuẩn (TCVN)": "TCVN 7716:2011\n(Nhiên liệu sinh học)",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ethanol nhiên liệu không ngậm nước dùng để pha chế với xăng không chì thương phẩm.",
        "Trường hợp / Đối tượng loại trừ": "• Cồn ethanol dùng trong y tế hoặc thực phẩm uống.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hàm lượng ethanol tối thiểu đạt 99.5% thể tích.\n• Hàm lượng nước tối đa ≤ 1.0% thể tích.\n• Hàm lượng cồn metanol ≤ 0.5% thể tích.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7772:2007",
        "Tên Tiêu chuẩn (TCVN)": "Xe, máy và thiết bị thi công di động - Phân loại",
        "Phạm vi áp dụng chi tiết": "Áp dụng cho các loại máy thi công đất, khai thác mỏ và công trình như máy xúc, máy ủi, máy san, xe nâng.",
        "Trường hợp / Đối tượng loại trừ": "• Xe ô tô tải chuyên dùng thông thường.\n• Xe kéo nông nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định hệ thống phanh phải có phanh đỗ độc lập với phanh chân.\n• Cabin người điều khiển phải có cấu trúc bảo vệ chống lật ROPS và chống vật rơi FOPS đối với dòng máy nặng.\n• Khí thải động cơ đi kèm phải đo kiểm đạt yêu cầu bảo vệ môi trường.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 13:2024/BGTVT, QCVN 25:2015/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 9508:2012",
        "Tên Tiêu chuẩn (TCVN)": "Màn hình máy tính - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại màn hình hiển thị máy tính dùng trong gia đình hoặc văn phòng thương mại.",
        "Trường hợp / Đối tượng loại trừ": "• Màn hình chuyên dụng y tế, màn hình hiển thị ngoài trời cỡ lớn.\n• Màn hình tích hợp sẵn trong máy tính xách tay.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định giới hạn công suất tiêu thụ tối đa ở các chế độ: Hoạt động (On), Chờ (Sleep), Tắt (Off).\n• Đạt hiệu suất năng lượng tối thiểu (MEPS) để dán nhãn năng lượng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11844:2017",
        "Tên Tiêu chuẩn (TCVN)": "Đèn LED - Hiệu suất năng lượng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho bóng đèn LED có balát lắp liền (đầu E27, B22) và bóng đèn LED hai đầu dùng thay thế bóng huỳnh quang ống công suất đến 60W, điện áp không quá 250V.",
        "Trường hợp / Đối tượng loại trừ": "• Các module LED đơn lẻ.\n• Đèn LED chiếu sáng công nghiệp nặng, đèn trang trí dây.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định hiệu suất phát quang tối thiểu (lm/W).\n• Phương pháp đo công suất điện tiêu thụ thực tế và so sánh hiệu năng sử dụng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 19:2025/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-2:2017\n(ISO 8124-2:2007)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 2: Tính chống cháy",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả đồ chơi trẻ em dưới 14 tuổi, đặc biệt là đồ chơi đội đầu (mũ, râu giả, mặt nạ...), trang phục hóa trang và đồ chơi dạng khoang chứa (lều đồ chơi).",
        "Trường hợp / Đối tượng loại trừ": "• Các thiết bị dệt may trang phục thông thường của trẻ em không được thiết kế cho mục đích hóa trang/đồ chơi.",
        "Yêu cầu kỹ thuật tóm tắt": "• Xác định tốc độ lan truyền lửa của vật liệu dệt khi tiếp xúc với nguồn lửa thử nghiệm.\n• Giới hạn tốc độ cháy không quá 30 mm/giây đối với đồ chơi dệt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2019/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11919-2:2017\n(IEC 62133-2:2017)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị chứa chất điện phân kiềm hoặc chất điện phân không axit khác - An toàn đối với pin lithium kín di động - Phần 2: Hệ thống lithium",
        "Phạm vi điều chỉnh chi tiết": "Quy định các yêu cầu an toàn và phương pháp thử đối với các cell pin Lithium kín di động và tổ hợp pin (pack pin) làm từ chúng sử dụng cho các thiết bị điện tử cầm tay (điện thoại di động, máy tính xách tay, máy tính bảng...).",
        "Trường hợp / Đối tượng loại trừ": "• Pin Lithium công nghiệp cỡ lớn.\n• Pin dùng cho hệ thống viễn thông cố định trạm BTS.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thử nghiệm chống đoản mạch bên ngoài (không nổ, không cháy ở nhiệt độ cao).\n• Thử nghiệm rơi tự do và rung xóc cơ học.\n• Thử nghiệm sạc quá mức bảo vệ mạch sạc.\n• Thử nghiệm ép dẹt và va đập vật lý.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 101:2020/BTTTT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10355:2014",
        "Tên Tiêu chuẩn (TCVN)": "Thép không gỉ cán phẳng - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với sản phẩm thép không gỉ cán phẳng ở dạng cuộn hoặc tấm, có chiều rộng từ 600 mm trở lên dùng trong dân dụng hoặc công nghiệp.",
        "Trường hợp / Đối tượng loại trừ": "• Thép không gỉ dùng trong chế tạo hạt nhân.\n• Thép không gỉ phục vụ riêng cho các kết cấu hàng không.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thành phần hóa học (độ tinh khiết, tỷ lệ phần trăm tối thiểu của Crom ≥ 10.5%, Niken và các nguyên tố hợp kim khác).\n• Dung sai chiều dày và độ phẳng mặt cắt.\n• Độ bền kéo kéo và độ giãn dài tương đối.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 20:2019/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10356:2014",
        "Tên Tiêu chuẩn (TCVN)": "Thép không gỉ cán nóng - Kích thước và dung sai",
        "Phạm vi điều chỉnh chi tiết": "Quy định các sai lệch kích thước hình học cho thép không gỉ được sản xuất bằng phương pháp cán nóng thông dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Thép tạo hình nguội.\n• Thép hợp kim dụng cụ đặc biệt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Dung sai chiều rộng và chiều dài tấm thép cán nóng.\n• Giới hạn độ cong lưỡi liềm và độ không vuông góc của cạnh cắt.\n• Kiểm tra chất lượng bề mặt khuyết tật.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 20:2019/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 8366:2010",
        "Tên Tiêu chuẩn (TCVN)": "Bình áp lực - Yêu cầu kỹ thuật an toàn về thiết kế, chế tạo",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các bình chịu áp lực làm việc có áp suất danh định > 0.7 bar (không kể áp suất thủy tĩnh) dùng trong công nghiệp hoặc dân dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Chai chứa khí hóa lỏng dung tích nhỏ dưới quy định kiểm định bắt buộc.\n• Bình chứa của các thiết bị phanh khí nén giao thông.",
        "Yêu cầu kỹ thuật tóm tắt": "• Chiều dày tối thiểu vỏ bình chịu áp lực.\n• Kiểm tra siêu âm mối hàn chất lượng thân bình.\n• Bắt buộc trang bị van an toàn xả áp suất dư và áp kế đo áp suất làm việc.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01-2008/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6104-1:2015",
        "Tên Tiêu chuẩn (TCVN)": "Hệ thống lạnh và bơm nhiệt - Yêu cầu về an toàn và môi trường - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Quy định các yêu cầu an toàn chung đối với thiết kế, lắp đặt, vận hành và thu hồi môi chất lạnh của các hệ thống lạnh cố định hoặc di động.",
        "Trường hợp / Đối tượng loại trừ": "• Các hệ thống điều hòa trên ô tô (theo quy chuẩn BGTVT).",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân nhóm an toàn của môi chất lạnh theo độc tính và tính bắt cháy.\n• Giới hạn lượng môi chất nạp vào hệ thống đối với phòng kín diện tích hẹp.\n• Yêu cầu kiểm tra rò rỉ khí gas lạnh định kỳ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 21:2015/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6739:2015",
        "Tên Tiêu chuẩn (TCVN)": "Môi chất lạnh - Ký hiệu và phân loại an toàn",
        "Phạm vi điều chỉnh chi tiết": "Quy định hệ thống ký hiệu số và phân loại mức độ an toàn (độc hại, cháy nổ) cho các môi chất lạnh thương mại sử dụng trong công nghiệp và dân dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Các chất khí hóa lỏng không dùng làm môi chất truyền nhiệt lạnh.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại môi chất thành nhóm A1, A2, A3, B1, B2, B3.\n• Bảng chỉ số ký hiệu hóa học tiêu chuẩn cho Freon (R134a, R22, R32, R410A...).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 21:2015/BLĐTBXH"
    },
    # --- NEWLY ADDED DETAILED TCVNS (TO MATCH SHEET 1 REFERENCE 1-TO-1) ---
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10885-2-1:2015\n(IEC 62722-2-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "Tính năng của đèn điện - Phần 2-1: Yêu cầu cụ thể đối với đèn điện LED",
        "Phạm vi điều chỉnh chi tiết": "Quy định các yêu cầu tính năng cho các sản phẩm đèn điện sử dụng công nghệ LED phục vụ chiếu sáng thông dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Đèn LED màu, đèn hiệu ứng, hoặc đèn LED trang trí dây ngoài trời.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hiệu suất phát quang tối thiểu (lm/W).\n• Độ ổn định màu sắc ban đầu và duy trì độ màu qua thời gian.\n• Hệ số duy trì quang thông tối thiểu sau 6.000 giờ hoạt động liên tục.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 19:2025/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11816:2017\n(IEC 62040-1:2008)",
        "Tên Tiêu chuẩn (TCVN)": "Hệ thống lưu điện (UPS) - Yêu cầu an toàn",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với hệ thống lưu điện di động hoặc cố định kết nối với mạng phân phối điện hạ áp.",
        "Trường hợp / Đối tượng loại trừ": "• UPS công nghiệp công suất cực lớn hoặc dùng trong môi trường dễ cháy nổ.",
        "Yêu cầu kỹ thuật tóm tắt": "• Bảo vệ chống điện giật cho người sử dụng ở điều kiện hoạt động bình thường.\n• Kiểm soát dòng điện rò danh định và bảo vệ chống ngắn mạch.\n• Độ bền cơ học vỏ ngoài và khả năng chống cháy lan của vật liệu cách điện.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 132:2022/BTTTT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3113:2022",
        "Tên Tiêu chuẩn (TCVN)": "Bê tông nặng - Phương pháp xác định độ hút nước",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp xác định tỷ lệ hút nước của các mẫu bê tông nặng đúc sẵn hoặc khoan từ kết cấu công trình.",
        "Trường hợp / Đối tượng loại trừ": "• Bê tông nhẹ, bê tông khí chưng áp (AAC) có tiêu chuẩn thử riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phương pháp sấy khô mẫu thử ở nhiệt độ (105 ± 5)°C đến khối lượng không đổi.\n• Ngâm mẫu thử trong nước ở nhiệt độ quy định và tính toán tỷ lệ % khối lượng nước hút vào.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3118:2022",
        "Tên Tiêu chuẩn (TCVN)": "Bê tông nặng - Phương pháp xác định cường độ nén",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp thử nghiệm xác định giới hạn bền nén của các mẫu bê tông nặng tiêu chuẩn dạng lập phương hoặc hình trụ.",
        "Trường hợp / Đối tượng loại trừ": "• Bê tông bọt nhẹ, bê tông nhựa đường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Sử dụng máy nén bê tông tiêu chuẩn có vận tốc gia tải từ 0.6 MPa/s.\n• Nén mẫu thử đến khi phá hủy hoàn toàn và tính cường độ nén dựa trên lực nén cực đại.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3741:1982",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị bảo vệ cơ quan hô hấp - Phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp thử nghiệm các chỉ tiêu cơ lý, độ cản gió, hiệu quả lọc bụi của mặt nạ bảo hộ.",
        "Trường hợp / Đối tượng loại trừ": "• Khẩu trang y tế thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phương pháp đo trở lực hít vào và thở ra trên thiết bị mô phỏng hô hấp.\n• Kiểm tra hiệu suất lọc của vật liệu lọc bụi và độ kín khít vỏ mặt nạ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 08:2012/BLĐTBXH, QCVN 10:2012/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4244:2005",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng tính toán thiết kế bền kết cấu, chế tạo, kiểm tra kỹ thuật an toàn đối với cần trục, cầu trục, cổng trục, pa lăng điện và vận thăng.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị nâng thô sơ sử dụng sức người trực tiếp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hệ số an toàn cáp thép chịu tải và xích nâng.\n• Yêu cầu kiểm tra rạn nứt mối hàn dầm chịu lực bằng siêu âm.\n• Yêu cầu trang bị phanh hãm tự động và công tắc hành trình giới hạn chiều cao nâng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 7:2012/BLĐTBXH, QCVN 29:2016/BLĐTBXH, QCVN 30:2016/BLĐTBXH, QCVN 16:2013/BLĐTBXH, QCVN 12:2013/BLĐTBXH, QCVN 20:2015/BLĐTBXH, QCVN 13:2013/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5586:1991",
        "Tên Tiêu chuẩn (TCVN)": "Găng tay cách điện - Quy định kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho găng tay làm bằng cao su tự nhiên hoặc tổng hợp cách điện dùng bảo vệ tay người lao động.",
        "Trường hợp / Đối tượng loại trừ": "• Găng tay y tế, găng tay cơ khí thông thường chống đâm cắt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng chịu điện áp thử xoay chiều (thử nghiệm ngâm nước không bị đánh thủng điện môi).\n• Độ bền cơ học kéo đứt và độ giãn dài tối thiểu.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 24:2014/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5588:1991",
        "Tên Tiêu chuẩn (TCVN)": "Giày, ủng cách điện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại giày và ủng cao su cách điện dùng trong môi trường lao động có nguy cơ phóng điện.",
        "Trường hợp / Đối tượng loại trừ": "• Giày ủng bảo hộ lao động thông thường không yêu cầu cách điện.",
        "Yêu cầu kỹ thuật tóm tắt": "• Dòng điện rò cực đại qua mẫu thử dưới điện áp thử nghiệm định mức không vượt quá giới hạn an toàn mililiampe (mA).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 15:2013/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-15:2013\n(IEC 60335-2-15:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-15: Yêu cầu cụ thể đối với thiết bị đun chất lỏng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với ấm đun nước siêu tốc điện gia dụng và các thiết bị đun chất lỏng tương tự.",
        "Trường hợp / Đối tượng loại trừ": "• Bình nước nóng có dự trữ cố định (áp dụng TCVN 5699-2-21).",
        "Yêu cầu kỹ thuật tóm tắt": "• Cơ chế rơ le tự ngắt nhiệt khi nước sôi hoặc khi ấm đun bị cạn nước.\n• Cách điện bảo vệ chống điện giật tại phần đế cắm tiếp điểm điện di động.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-2:2010\n(IEC 60335-2-2:2009)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-2: Yêu cầu cụ thể đối với máy hút bụi",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với máy hút bụi gia đình và thiết bị hút nước di động sử dụng điện hạ áp.",
        "Trường hợp / Đối tượng loại trừ": "• Máy hút bụi công nghiệp nhà xưởng cỡ lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Bảo vệ động cơ chống bị quá tải nhiệt khi ống hút bị tắc nghẽn.\n• Độ bền cách điện của thiết bị chống ẩm dưới tác động của bụi mịn và hơi ẩm hút vào.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-25:2013\n(IEC 60335-2-25:2010)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-25: Yêu cầu cụ thể đối với lò vi sóng",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với lò vi sóng dùng trong gia đình (bao gồm cả lò vi sóng kết hợp nướng).",
        "Trường hợp / Đối tượng loại trừ": "• Lò vi sóng thương mại công suất cực lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Giới hạn rò rỉ bức xạ vi sóng ra ngoài vỏ lò không vượt quá 50 W/m².\n• Cơ chế khóa cửa tầng an toàn kép tự động cắt điện phát sóng ngay khi cửa lò được mở.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-3:2010\n(IEC 60335-2-3:2008)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-3: Yêu cầu cụ thể đối với bàn là điện",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với bàn là khô và bàn là hơi nước sử dụng trong gia đình.",
        "Trường hợp / Đối tượng loại trừ": "• Bàn là con lăn công nghiệp ngành may mặc.",
        "Yêu cầu kỹ thuật tóm tắt": "• Cơ chế rơ le điều chỉnh nhiệt độ bề mặt đế bàn là.\n• An toàn chống rò rỉ nước từ bình chứa hơi nước vào các bộ phận mang điện.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-40:2013\n(IEC 60335-2-40:2005)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-40: Yêu cầu cụ thể đối với điều hòa không khí và bơm nhiệt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho điều hòa không khí không ống gió, bơm nhiệt và máy hút ẩm dùng trong gia đình.",
        "Trường hợp / Đối tượng loại trừ": "• Máy lạnh chiller trung tâm kết nối ống gió tòa nhà.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ bền cơ học của bình chứa ga lạnh dưới áp suất làm việc tối đa.\n• Bảo vệ rò rỉ dòng điện tại khối nén block ngoài trời.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-7:2013\n(IEC 60335-2-7:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-7: Yêu cầu cụ thể đối với máy giặt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho máy giặt gia đình lồng đứng và lồng ngang dùng điện hạ áp.",
        "Trường hợp / Đối tượng loại trừ": "• Máy giặt khô công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Cơ chế khóa an toàn cửa lồng giặt (không thể mở cửa khi lồng giặt đang quay tốc độ cao).\n• Cách điện động cơ truyền động và van điện từ cấp nước.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-8:2013\n(IEC 60335-2-8:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-8: Yêu cầu cụ thể đối với máy cạo râu, tông đơ cắt tóc",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho máy cạo râu, tông đơ cắt tóc dùng pin hoặc cắm điện trực tiếp.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị y tế cắt tóc phẫu thuật.",
        "Yêu cầu kỹ thuật tóm tắt": "• Cách điện an toàn phần đầu cắt tiếp xúc trực tiếp với da.\n• Độ bền cơ học và bảo vệ mạch sạc pin tích hợp chống cháy nổ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-9:2010\n(IEC 60335-2-9:2008)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng - An toàn - Phần 2-9: Yêu cầu cụ thể đối với lò nướng và lò nấu di động",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với lò nướng di động, vỉ nướng điện và lò nấu bánh mì gia dụng.",
        "Trường hợp / Đối tượng loại trừ": "• Lò nướng bánh mì cố định lắp đặt trong dây chuyền công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Giới hạn độ tăng nhiệt độ của các núm điều khiển xoay và tay cầm khóa cửa lò.\n• Khả năng chịu nhiệt độ cao và cách điện của thanh đốt dây lò so phát nhiệt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 4:2009/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6016:2011\n(ISO 679:2009)",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng - Phương pháp thử - Xác định cường độ nén",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp xác định cường độ chịu nén và chịu uốn của các loại xi măng poóc lăng.",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng trực tiếp cho hỗn hợp bê tông thương phẩm.",
        "Yêu cầu kỹ thuật tóm tắt": "• Đúc mẫu lăng trụ kích thước 40mm x 40mm x 160mm bằng hỗn hợp vữa tiêu chuẩn.\n• Phương pháp bảo dưỡng ẩm mẫu ở 20°C và nén mẫu thử ở tuổi 28 ngày.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6395:2008",
        "Tên Tiêu chuẩn (TCVN)": "Thang máy điện - Yêu cầu an toàn về cấu tạo và lắp đặt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho thang máy dẫn động điện chở người, chở người kèm hàng lắp đặt cố định.",
        "Trường hợp / Đối tượng loại trừ": "• Thang máy thủy lực, thang máy gia đình tốc độ chậm.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu về độ bền của cửa tầng và cabin thang máy.\n• Cơ cấu khóa liên động cơ khí cửa tầng và cơ cấu hãm bảo hiểm tốc độ khi đứt cáp treo.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 02:2019/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6397:2010\n(EN 115-1:2008)",
        "Tên Tiêu chuẩn (TCVN)": "Thang cuốn và băng tải chở người - Yêu cầu an toàn",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với thang cuốn và băng tải chở người lắp đặt tại siêu thị, ga sân bay.",
        "Trường hợp / Đối tượng loại trừ": "• Băng tải hàng hóa công nghiệp không chở người.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thiết bị cảm biến dừng khẩn cấp tự động và cơ cấu chổi chống kẹt chân ở rìa bậc thang.\n• Giới hạn góc nghiêng thang cuốn tối đa ≤ 30 độ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 11:2012/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6407:1998",
        "Tên Tiêu chuẩn (TCVN)": "Mũ an toàn công nghiệp - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu kỹ thuật an toàn cơ lý đối với mũ bảo hộ đầu trong công nghiệp.",
        "Trường hợp / Đối tượng loại trừ": "• Mũ bảo hiểm mô tô xe máy (TCVN 5756).",
        "Yêu cầu kỹ thuật tóm tắt": "• Phương pháp thử va đập rơi từ trên cao (lực truyền tối đa không quá 5 kN).\n• Phương pháp thử độ bền đâm xuyên và thử khả năng cách điện vỏ mũ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 06:2012/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6421:1998",
        "Tên Tiêu chuẩn (TCVN)": "Thuốc nổ công nghiệp - Phương pháp xác định khả năng sinh công bằng bom chì",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp đo khả năng sinh công (độ mạnh nổ) của thuốc nổ công nghiệp.",
        "Trường hợp / Đối tượng loại trừ": "• Thuốc nổ quân dụng dùng riêng trong quốc phòng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phương pháp đo thể tích giãn nở của ống bom chì tiêu chuẩn sau khi kích nổ lượng thuốc nổ quy định (tính bằng ml).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 12-1:2021/BCT đến QCVN 12-31:2024/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6422:1998",
        "Tên Tiêu chuẩn (TCVN)": "Kíp nổ công nghiệp - Phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Quy định phương pháp thử nghiệm các chỉ tiêu an toàn và tính năng của kíp nổ công nghiệp.",
        "Trường hợp / Đối tượng loại trừ": "• Kíp nổ quân sự.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phương pháp thử độ nhạy nổ, thử khả năng chịu nước và độ bền cơ học va đập của vỏ kíp.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 12-1:2021/BCT đến QCVN 12-31:2024/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6692:2000\n(ISO 11612:1998)",
        "Tên Tiêu chuẩn (TCVN)": "Quần áo bảo vệ chống nhiệt và lửa - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho trang phục thiết kế bảo vệ cơ thể người lao động chống lại sự truyền nhiệt và lửa.",
        "Trường hợp / Đối tượng loại trừ": "• Trang phục chống cháy chuyên dụng của lực lượng PCCC chuyên nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Giới hạn tốc độ lan truyền ngọn lửa trên vật liệu vải dệt.\n• Độ bền cơ học chịu kéo đứt và sự thay đổi kích thước sau khi giặt sấy.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 37:2019/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7189:2009\n(CISPR 22:2006)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến - Giới hạn và phương pháp đo",
        "Phạm vi điều chỉnh chi tiết": "Quy định giới hạn phát xạ nhiễu điện từ (nhiễu vô tuyến) của thiết bị CNTT hạ áp.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị công nghiệp nặng sử dụng điện áp lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Giới hạn điện áp nhiễu tại cổng nguồn AC trong dải tần 0.15 MHz đến 30 MHz.\n• Giới hạn cường độ trường nhiễu bức xạ trong dải tần 30 MHz đến 1000 MHz.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 9:2012/BKHCN, QCVN 117:2023/BTTTT, QCVN 118:2018/BTTTT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7298:2003",
        "Tên Tiêu chuẩn (TCVN)": "Thuốc nổ amonit - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu kỹ thuật đối với thuốc nổ amonit bột sử dụng trong khai thác mỏ.",
        "Trường hợp / Đối tượng loại trừ": "• Thuốc nổ quân dụng kết cấu đặc thù.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hàm lượng ẩm ≤ 0.5%.\n• Tốc độ nổ định danh ≥ 3500 m/s.\n• Khoảng cách truyền nổ tối thiểu giữa hai thỏi thuốc nổ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 12-1:2021/BCT đến QCVN 12-31:2024/BCT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7317:2003\n(CISPR 24:1997)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm - Giới hạn và phương pháp đo",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu về khả năng miễn nhiễm (chống chịu nhiễu) điện từ của thiết bị CNTT.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị y tế chẩn đoán chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng chịu phóng tĩnh điện (ESD) khi chạm tay trực tiếp.\n• Khả năng chịu sụt áp nhanh và chịu từ trường tần số nguồn điện.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 9:2012/BKHCN, QCVN 132:2022/BTTTT, QCVN 118:2018/BTTTT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7383:2004\n(ISO 12100-1:2003)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn máy - Khái niệm cơ bản, nguyên tắc chung cho thiết kế",
        "Phạm vi điều chỉnh chi tiết": "Quy định các khái niệm cơ bản và nguyên lý thiết kế máy móc đảm bảo an toàn vận hành.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị cầm tay không có nguồn dẫn động động cơ cơ khí.",
        "Yêu cầu kỹ thuật tóm tắt": "• Nhận diện mối nguy hiểm về cơ khí, điện, nhiệt.\n• Quy định về các bộ phận bao che bảo vệ cơ học quanh trục quay chuyển động.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 32:2018/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7492-2:2010\n(CISPR 14-2:2008)",
        "Tên Tiêu chuẩn (TCVN)": "Tương thích điện từ - Yêu cầu đối với thiết bị điện gia dụng - Phần 2: Miễn nhiễm",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu miễn nhiễm nhiễu điện từ đối với các thiết bị điện gia dụng có động cơ.",
        "Trường hợp / Đối tượng loại trừ": "• Các thiết bị mạng viễn thông công cộng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Đảm bảo thiết bị hoạt động ổn định không bị lỗi xung đột hoặc tự ngắt khi có xung điện đột ngột.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 9:2012/BKHCN"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7652:2007\n(ISO 20345:2004)",
        "Tên Tiêu chuẩn (TCVN)": "Phương tiện bảo vệ chân - Giày ủng an toàn",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với giày và ủng bảo hộ an toàn chống các mối nguy hiểm cơ lý lao động.",
        "Trường hợp / Đối tượng loại trừ": "• Giày ủng cách điện (áp dụng TCVN 5588).",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng chịu lực nén của mũi thép bảo vệ chân ≥ 15 kN.\n• Khả năng chống đâm xuyên của đế giày chống đinh nhọn.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 36:2019/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7802-1:2007\n(ISO 10333-1:2000)",
        "Tên Tiêu chuẩn (TCVN)": "Hệ thống chống rơi ngã cá nhân - Phần 1: Dây đỡ cả người",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho đai dệt toàn thân chịu tải và cơ cấu khóa trong hệ thống chống rơi ngã làm việc trên cao.",
        "Trường hợp / Đối tượng loại trừ": "• Đai lưng định vị đơn giản không chống rơi tự do.",
        "Yêu cầu kỹ thuật tóm tắt": "• Lực kéo đứt tối thiểu của dây đai dệt và các móc khóa liên kết ≥ 15 kN.\n• Đảm bảo phân bổ lực đều lên vai, đùi và hông khi xảy ra sự cố rơi ngã.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 23:2014/BLĐTBXH"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 8684:2011",
        "Tên Tiêu chuẩn (TCVN)": "Tương thích điện từ của thiết bị vô tuyến điện cực ngắn - Yêu cầu kỹ thuật và phương pháp đo",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu tương thích điện từ EMC và phương pháp đo cho các thiết bị thu phát vô tuyến cực ngắn.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị thông tin vô tuyến quân sự bảo mật quốc phòng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Giới hạn bức xạ phát xạ ngoài băng và yêu cầu mức miễn nhiễm điện từ trường bức xạ.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 117:2023/BTTTT, QCVN 54:2020/BTTTT, QCVN 65:2021/BTTTT, QCVN 55:2023/BTTTT"
    },
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 8826:2011",
        "Tên Tiêu chuẩn (TCVN)": "Phụ gia hóa học cho bê tông",
        "Phạm vi điều chỉnh chi tiết": "Quy định yêu cầu kỹ thuật đối với phụ gia hóa học lỏng hoặc bột trộn vào bê tông nặng.",
        "Trường hợp / Đối tượng loại trừ": "• Các chất phụ gia khoáng hoạt tính tự nhiên.",
        "Yêu cầu kỹ thuật tóm tắt": "• Khả năng giảm nước trộn bê tông ≥ 8%.\n• Độ sụt của hỗn hợp bê tông sau 1 giờ và độ tăng cường độ nén tuổi 28 ngày.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    }
]

# Convert to dataframes
df_qcvn = pd.DataFrame(qcvn_data)
df_tcvn = pd.DataFrame(details_data)

# Write to both paths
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
