import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_sheet_name = "Chi tiết TCVN"

# Prepare the detailed TCVN data (All 29 items)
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
    # 5. TCVN 6238-1:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-1:2017\n(ISO 8124-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 1: Các khía cạnh an toàn liên quan đến tính chất cơ lý",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả các loại đồ chơi được thiết kế hoặc công bố rõ ràng dành cho trẻ em dưới 14 tuổi sử dụng khi chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Xe đạp có chiều cao yên lớn (>435mm).\n• Dụng cụ thể thao chuyên dụng, nhạc cụ.\n• Mô hình sưu tầm cho người trên 14 tuổi.\n• Thiết bị dùng ở sân chơi công cộng.\n• Đồ chơi điện công suất lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Không được có cạnh sắc, đầu nhọn gây xước da.\n• Đồ chơi cho trẻ dưới 3 tuổi không được có các chi tiết nhỏ lọt vào ống thử (ngăn ngừa rủi ro ngạt thở).\n• Thử nghiệm rơi tự do, kéo, nén để đảm bảo không bị vỡ thành mảnh nhọn.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2009/BKHCN"
    },
    # 6. TCVN 6238-3:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-3:2011\n(ISO 8124-3:2010)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 3: Giới hạn sự thôi nhiễm của một số nguyên tố độc hại",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc xác định mức độ thôi nhiễm (hòa tan) của các kim loại nặng có trong vật liệu làm đồ chơi trẻ em dưới 14 tuổi.",
        "Trường hợp / Đối tượng loại trừ": "• Các vật liệu không thể tiếp xúc trực tiếp bằng miệng, da hoặc không thể nuốt phải trong điều kiện chơi thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "Giới hạn hàm lượng tối đa thôi nhiễm (mg/kg vật liệu) của 08 kim loại nặng:\n• Antimon (Sb): 60 ppm, Asen (As): 25 ppm, Bari (Ba): 1000 ppm, Cadimi (Cd): 75 ppm, Crom (Cr): 60 ppm, Chì (Pb): 90 ppm, Thủy ngân (Hg): 60 ppm, Selen (Se): 500 ppm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 3:2009/BKHCN"
    },
    # 7. TCVN 5756:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5756:2017",
        "Tên Tiêu chuẩn (TCVN)": "Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại mũ bảo hiểm dùng cho người đi xe mô tô, xe máy, xe đạp điện, xe máy điện tham gia giao thông đường bộ.",
        "Trường hợp / Đối tượng loại trừ": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao thành tích cao.\n• Mũ bảo hộ lao động công nghiệp.\n• Mũ bảo hiểm quân sự/công an chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Mũ phải gồm vỏ mũ, đệm hấp thụ xung động, quai đeo.\n• Thử độ hấp thụ xung động (gia tốc dội ngược cực đại không quá 300g).\n• Thử độ bền đâm xuyên (mũ không được chạm vào mô hình đầu).\n• Thử độ bền quai đeo (không bị tuột khóa hoặc đứt quai).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 2:2008/BKHCN"
    },
    # 8. TCVN 3890:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3890:2023",
        "Tên Tiêu chuẩn (TCVN)": "Phòng cháy chữa cháy - Phương tiện phòng cháy và chữa cháy cho nhà và công trình - Trang bị, bố trí",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với việc trang bị, bố trí phương tiện PCCC cho nhà, công trình khi xây dựng mới, cải tạo tăng quy mô, hoặc chuyển đổi công năng sử dụng tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Nhà và công trình hiện hữu đã nghiệm thu và sử dụng ổn định mà không có sự cải tạo, thay đổi công năng.\n• Các thiết bị đặc thù quân sự hoặc công trình ngầm sâu có tiêu chuẩn riêng biệt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định chi tiết định mức bố trí bình chữa cháy xách tay (khoảng cách di chuyển đến bình không quá 20m).\n• Yêu cầu bắt buộc lắp đặt hệ thống báo cháy tự động, chữa cháy tự động (sprinkler) dựa trên diện tích và hạng nguy hiểm cháy nổ của công trình.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 06:2022/BXD\nThông tư 19/2024/TT-BCT"
    },
    # 9. TCVN 5507:2002
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5507:2002",
        "Tên Tiêu chuẩn (TCVN)": "Hóa chất nguy hiểm - Quy phạm an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi hoạt động sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn).",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất phóng xạ.\n• Hóa chất chuyên dùng quốc phòng, an ninh được quản lý riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Nhà xưởng, kho chứa hóa chất phải có hệ thống thông gió, tường chống cháy, đê ngăn tràn.\n• Bắt buộc có Bảng chỉ dẫn an toàn hóa chất (MSDS) bằng tiếng Việt.\n• Trang bị đầy đủ phương tiện bảo hộ cá nhân (mặt nạ phòng độc, găng tay chống axit) và phương tiện ứng phó sự cố.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT\nThông tư 01/2026/TT-BCT"
    },
    # 10. TCVN 8826:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 8826:2011",
        "Tên Tiêu chuẩn (TCVN)": "Phụ gia hóa học cho bê tông - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các phụ gia hóa học dạng lỏng hoặc bột được trộn vào bê tông thương phẩm hoặc vữa để làm thay đổi tính chất của hỗn hợp.",
        "Trường hợp / Đối tượng loại trừ": "• Phụ gia khoáng (tro bay, silica fume).\n• Phụ gia polyme hữu cơ dạng sữa hoặc chất hóa dẻo chuyên dụng cho vữa khô trộn sẵn.",
        "Yêu cầu kỹ thuật tóm tắt": "Quy định các chỉ tiêu của phụ gia và bê tông đối chứng:\n• Độ giảm nước tối thiểu (từ 5% đến 12% tùy loại).\n• Thời gian đông kết (kéo dài hoặc rút ngắn từ 1h đến 3h).\n• Cường độ nén của bê tông thử nghiệm sau 3, 7, 28 ngày phải đạt từ 110% đến 125% so với bê tông đối chứng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 11. TCVN 11529:2016
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 11529:2016",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định hàm lượng formaldehyt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi xơ sợi, vải và sản phẩm dệt may nhằm xác định lượng formaldehyt tự do và thủy phân.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất dệt nhuộm thô.\n• Các vật liệu không phải là dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Chiết mẫu dệt may bằng nước cất ở 40°C trong 60 phút.\n• Dùng thuốc thử axetylaxeton tạo màu, phân tích trắc quang ở bước sóng 412 nm để định lượng formaldehyt theo đơn vị ppm (mg/kg).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    # 12. TCVN 10965:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 10965:2015",
        "Tên Tiêu chuẩn (TCVN)": "Sản phẩm dệt may - Xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xơ sợi dệt nhuộm, vải và các sản phẩm dệt may để phát hiện các amin thơm bị cấm giải phóng từ thuốc nhuộm azo.",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất thô trước khi đưa vào sản xuất dệt nhuộm.\n• Kim loại hoặc phụ kiện không dệt đính trên sản phẩm dệt may.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thực hiện phản ứng khử phân cắt liên kết azo bằng natri đithionit ở pH 6 trong môi trường nhiệt độ được kiểm soát.\n• Chiết các amin tự do bằng ete và phân tích định lượng bằng sắc ký khí ghép khối phổ (GC-MS) hoặc HPLC.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 01:2017/BCT"
    },
    # 13. TCVN 2682:2020
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2682:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại xi măng poóc lăng thương phẩm thông thường (mác PC30, PC40, PC50).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng hỗn hợp (PCB).\n• Các loại xi măng đặc dụng như xi măng bền sun phát, xi măng trắng, xi măng giếng khoan.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PC30 $\ge$ 30 MPa, PC40 $\ge$ 40 MPa, PC50 $\ge$ 50 MPa.\n• Thời gian đông kết bắt đầu không sớm hơn 45 phút, kết thúc không muộn hơn 375 phút.\n• Hàm lượng thạch cao (tính bằng SO3) $\le$ 3.5%, độ bền nước $\le$ 10mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 14. TCVN 6260:2020
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6260:2020",
        "Tên Tiêu chuẩn (TCVN)": "Xi măng poóc lăng hỗn hợp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xi măng poóc lăng hỗn hợp (PCB30, PCB40, PCB50) có pha thêm phụ gia khoáng (tro bay, xỉ lò...).",
        "Trường hợp / Đối tượng loại trừ": "• Xi măng poóc lăng thông thường (PC).\n• Xi măng alumin, xi măng poóc lăng bền sun phát.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu cường độ nén sau 28 ngày: PCB30 $\ge$ 30 MPa, PCB40 $\ge$ 40 MPa, PCB50 $\ge$ 50 MPa.\n• Thời gian đông kết bắt đầu $\ge$ 45 phút, kết thúc $\le$ 420 phút.\n• Hàm lượng SO3 $\le$ 3.5%, lượng mất khi nung (LOI) $\le$ 7.0%.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 15. TCVN 1450:2009
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1450:2009",
        "Tên Tiêu chuẩn (TCVN)": "Gạch rỗng đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại gạch xây dựng có độ rỗng (lỗ) làm bằng đất sét nung (thường dùng xây tường ngăn, tường bao).",
        "Trường hợp / Đối tượng loại trừ": "• Gạch đặc đất sét nung (TCVN 1451).\n• Gạch bê tông, gạch không nung.\n• Gạch trang trí nghệ thuật.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo mác cường độ nén: M50, M75, M100, M150.\n• Độ hút nước $\le$ 16%.\n• Sai lệch kích thước cho phép: chiều dài $\pm$ 6mm, chiều rộng $\pm$ 4mm, chiều dày $\pm$ 3mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 16. TCVN 1451:1998
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1451:1998",
        "Tên Tiêu chuẩn (TCVN)": "Gạch đặc đất sét nung - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho gạch đất sét nung đặc hoàn toàn hoặc có lỗ rỗng nhưng tổng diện tích lỗ $\le$ 10% tiết diện ngang.",
        "Trường hợp / Đối tượng loại trừ": "• Gạch rỗng đất sét nung (TCVN 1450).\n• Gạch không nung, gạch bê tông cốt liệu.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại mác cường độ nén: M75, M100, M125, M150, M200.\n• Độ hút nước trong khoảng 8% đến 18%.\n• Độ cong vênh bề mặt gạch $\le$ 4mm.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 17. TCVN 1452:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1452:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói đất sét nung và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp và ngói phụ kiện (ngói nóc, ngói rìa...) làm từ đất sét nung.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói bê tông (TCVN 1453).\n• Ngói lợp bằng chất liệu composite, nhựa, tôn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 8.0% đối với ngói tráng men, và $\le$ 12.0% đối với ngói không tráng men.\n• Lực uốn gãy (khả năng chịu tải trọng uốn) phải đạt tối thiểu từ 1000 N đến 1200 N tùy theo chủng loại.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 18. TCVN 1453:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 1453:2023",
        "Tên Tiêu chuẩn (TCVN)": "Ngói bê tông và phụ kiện - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ngói lợp xi măng cát (ngói bê tông màu) và các phụ kiện đi kèm.",
        "Trường hợp / Đối tượng loại trừ": "• Ngói đất sét nung (TCVN 1452).\n• Các tấm lợp xi măng sợi amiăng lớn (tấm pro-xi măng).",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 10.0%.\n• Tải trọng uốn gãy danh định $\ge$ 1500 N đối với ngói sóng lớn và $\ge$ 1000 N đối với ngói sóng nhỏ/ngói phẳng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 19. TCVN 7959:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7959:2017",
        "Tên Tiêu chuẩn (TCVN)": "Bê tông nhẹ - Sản phẩm bê tông khí chưng áp - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho khối xây (gạch AAC) và tấm panen làm bằng bê tông nhẹ bọt khí được chưng áp bằng lò hấp nhiệt độ và áp suất cao.",
        "Trường hợp / Đối tượng loại trừ": "• Bê tông bọt không chưng áp (hóa cứng tự nhiên).\n• Khối xây bê tông cốt liệu thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Phân loại theo khối lượng thể tích khô danh định: D400, D500, D600 đến D1000.\n• Cường độ chịu nén tối thiểu đạt từ 2.0 MPa đến 7.5 MPa.\n• Độ co ngót khô $\le$ 0.5 mm/m.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 20. TCVN 2090:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2090:2015\n(ISO 15528:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn, vecni và nguyên liệu cho sơn, vecni - Lấy mẫu",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc lấy mẫu đại diện cho các sản phẩm sơn, vecni dạng lỏng, bột hoặc dạng nhão (paste).",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho màng sơn đã khô trên bề mặt vật thể.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hướng dẫn sử dụng các dụng cụ lấy mẫu đặc thù cho từng dạng chai, phuy hoặc bồn chứa hóa chất.\n• Yêu cầu niêm phong, ghi nhãn chai mẫu và cách bảo quản tránh bay hơi hoặc thay đổi đặc tính hóa học.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 21. TCVN 2097:2015
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 2097:2015\n(ISO 2409:2013)",
        "Tên Tiêu chuẩn (TCVN)": "Sơn và vecni - Phép thử cắt ô",
        "Phạm vi điều chỉnh chi tiết": "Phương pháp đánh giá độ bám dính của màng sơn bằng cách cắt một mạng lưới các ô vuông trên bề mặt lớp phủ.",
        "Trường hợp / Đối tượng loại trừ": "• Lớp phủ sơn có chiều dày màng khô $> 250$ $\mu$m.\n• Bề mặt sơn quá thô ráp hoặc không bằng phẳng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Dùng dao cắt chuyên dụng khía 6 hoặc 11 đường song song tạo mạng lưới ô vuông 1mm hoặc 2mm.\n• Dán băng keo tiêu chuẩn và giật nhanh.\n• Đánh giá mức độ bong tróc sơn ở các giao điểm góc theo thang điểm từ ISO 0 (không tróc) đến ISO 5 (tróc $> 65\%$ diện tích).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 22. TCVN 4732:2016
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4732:2016",
        "Tên Tiêu chuẩn (TCVN)": "Đá ốp lát tự nhiên - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các sản phẩm đá tự nhiên gia công (cắt, mài) dạng tấm dùng để ốp lát nội thất, ngoại thất (như đá Granite, Marble, Limestone...).",
        "Trường hợp / Đối tượng loại trừ": "• Các khối đá tự nhiên thô chưa qua gia công cắt gọt.\n• Đá nhân tạo làm bằng nhựa/xi măng polymer.",
        "Yêu cầu kỹ thuật tóm tắt": "• Độ hút nước $\le$ 0.4% đến 3.0% tùy theo loại đá nhóm Granite/Marble.\n• Độ bền uốn tối thiểu: Granite $\ge$ 6.0 MPa, Marble $\ge$ 4.0 MPa.\n• Độ bền nén tối thiểu: Granite $\ge$ 60.0 MPa.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 16:2023/BXD"
    },
    # 23. TCVN 7571-15:2006
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-15:2006",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 15: Thép chữ I - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng sản phẩm thép cán nóng định hình dạng chữ I dùng trong kết cấu xây dựng và chế tạo máy cơ khí.",
        "Trường hợp / Đối tượng loại trừ": "• Các thanh thép chữ I hàn ghép tấm.\n• Thép tạo hình nguội hoặc thép tấm cán nóng thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định các kích thước danh nghĩa (chiều cao h, chiều rộng cánh b, chiều dày bụng s, bán kính lượn r).\n• Dung sai cho phép về kích thước (chiều cao $\pm 1.5$ đến $\pm 3.0$ mm tùy kích thước).\n• Diện tích mặt cắt ngang, khối lượng 1 mét dài và momen quán tính mặt cắt.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP\n(Đăng ký kiểm tra chất lượng thép)"
    },
    # 24. TCVN 7571-16:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7571-16:2017",
        "Tên Tiêu chuẩn (TCVN)": "Thép hình cán nóng - Phần 16: Thép chữ H - Kích thước và đặc tính mặt cắt",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho dòng thép hình chữ H cán nóng sử dụng làm cột, dầm chịu lực lớn trong xây dựng kết cấu thép.",
        "Trường hợp / Đối tượng loại trừ": "• Dầm chữ H chế tạo bằng phương pháp hàn ghép.\n• Thanh thép tạo hình nguội.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước danh định và sai lệch cho phép (dung sai chiều cao, chiều rộng cánh).\n• Khối lượng tính toán trên 1 mét chiều dài.\n• Các thông số cơ học của mặt cắt (momen quán tính, bán kính quán tính).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "Nghị định 37/2026/NĐ-CP"
    },
    # 25. TCVN 4604:2012
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 4604:2012",
        "Tên Tiêu chuẩn (TCVN)": "Nhà công nghiệp - Tiêu chuẩn thiết kế",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng để thiết kế kiến trúc các nhà sản xuất, kho chứa thuộc các công trình công nghiệp tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Không áp dụng cho các nhà dân dụng, văn phòng công cộng.\n• Không áp dụng cho các công trình phụ trợ bên ngoài.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định kích thước thông thủy tối thiểu cho nhà xưởng.\n• Quy định về thông gió tự nhiên, chiếu sáng, lối thoát hiểm an toàn khi xảy ra cháy.\n• Phân loại mức độ chịu lửa của các cấu kiện xây dựng.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 05A:2020/BCT\nQCVN 06:2022/BXD"
    },
    # 26. TCVN 6705:2013
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6705:2013",
        "Tên Tiêu chuẩn (TCVN)": "Xăng không chì - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho xăng không chì dùng làm nhiên liệu cho động cơ đốt trong thiết kế dùng xăng.",
        "Trường hợp / Đối tượng loại trừ": "• Xăng dùng cho động cơ máy bay.\n• Các dung môi công nghiệp dạng naptha.",
        "Yêu cầu kỹ thuật tóm tắt": "• Trị số octan nghiên cứu (RON) tối thiểu: 92 đối với xăng RON 92, và 95 đối với xăng RON 95.\n• Hàm lượng chì tối đa $\le 0.013$ g/l.\n• Hàm lượng lưu huỳnh $\le 150$ mg/kg (Euro 3) hoặc $\le 50$ mg/kg (Euro 4).",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 27. TCVN 5689:2018
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5689:2018",
        "Tên Tiêu chuẩn (TCVN)": "Nhiên liệu điêzen (DO) - Yêu cầu kỹ thuật",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho nhiên liệu điêzen dùng cho động cơ điêzen phương tiện giao thông đường bộ và các động cơ nổ khác.",
        "Trường hợp / Đối tượng loại trừ": "• Dầu nhiên liệu nặng (FO).\n• Nhiên liệu điêzen sinh học nguyên chất (B100).",
        "Yêu cầu kỹ thuật tóm tắt": "• Chỉ số xêtan tối thiểu $\ge 45-46$ tùy loại.\n• Hàm lượng lưu huỳnh cực đại $\le 350$ mg/kg (Euro 3), $\le 50$ mg/kg (Euro 4) hoặc $\le 10$ mg/kg (Euro 5).\n• Nhiệt độ bắt cháy chớp cháy cốc kín không thấp hơn 55°C.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 28. TCVN 7716:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7716:2011",
        "Tên Tiêu chuẩn (TCVN)": "Nhiên liệu sinh học - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho ethanol nhiên liệu không ngậm nước dùng để pha chế với xăng không chì thương phẩm.",
        "Trường hợp / Đối tượng loại trừ": "• Cồn ethanol dùng trong y tế hoặc thực phẩm uống.",
        "Yêu cầu kỹ thuật tóm tắt": "• Hàm lượng ethanol tối thiểu đạt 99.5% thể tích.\n• Hàm lượng nước tối đa $\le 1.0\%$ thể tích.\n• Hàm lượng cồn mạch ngắn khác (metanol) $\le 0.5\%$ thể tích.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 1:2022/BKHCN"
    },
    # 29. TCVN 7772:2007
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7772:2007",
        "Tên Tiêu chuẩn (TCVN)": "Xe máy chuyên dùng - Phân loại, thông số kỹ thuật và các quy định an toàn chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại máy thi công đất, khai thác mỏ và công trình như máy xúc, máy ủi, máy san, xe nâng.",
        "Trường hợp / Đối tượng loại trừ": "• Xe ô tô tải chuyên dùng thông thường.\n• Xe kéo nông nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định hệ thống phanh phải có phanh đỗ độc lập với phanh chân.\n• Cabin người điều khiển phải có cấu trúc bảo vệ chống lật ROPS và chống vật rơi FOPS đối với dòng máy nặng.\n• Khí thải động cơ đi kèm phải đo kiểm đạt yêu cầu bảo vệ môi trường.",
        "Quy chuẩn (QCVN) liên quan dẫn chiếu": "QCVN 13:2023/BGTVT"
    }
]

df_details = pd.DataFrame(details_data)

# Open existing file and append or replace the sheet
file_saved = False
try:
    if os.path.exists(excel_path):
        wb = openpyxl.load_workbook(excel_path)
        if new_sheet_name in wb.sheetnames:
            del wb[new_sheet_name]
        wb.save(excel_path)
        
        with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            df_details.to_excel(writer, sheet_name=new_sheet_name, index=False)
        print(f"Đã thêm/cập nhật sheet '{new_sheet_name}' vào file Excel gốc.")
        file_saved = True
        save_path = excel_path
except Exception as e:
    print(f"Lỗi khi ghi đè file gốc: {e}")

if not file_saved:
    new_file_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
    try:
        if os.path.exists(new_file_path):
            wb = openpyxl.load_workbook(new_file_path)
            if new_sheet_name in wb.sheetnames:
                del wb[new_sheet_name]
            wb.save(new_file_path)
            with pd.ExcelWriter(new_file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_details.to_excel(writer, sheet_name=new_sheet_name, index=False)
        else:
            df_details.to_excel(new_file_path, sheet_name=new_sheet_name, index=False)
        print(f"Đã lưu kết quả vào file mới: {new_file_path}")
        save_path = new_file_path
        file_saved = True
    except Exception as e2:
        print(f"Không thể ghi file mới: {e2}")

# Format the sheet professionally if saved successfully
if file_saved:
    try:
        wb = openpyxl.load_workbook(save_path)
        ws = wb[new_sheet_name]
        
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
        
        headers = ["STT", "Tiêu chuẩn quốc gia (TCVN)", "Tên Tiêu chuẩn (TCVN)", "Phạm vi điều chỉnh chi tiết", "Trường hợp / Đối tượng loại trừ", "Yêu cầu kỹ thuật tóm tắt", "Quy chuẩn (QCVN) liên quan dẫn chiếu"]
        
        ws.insert_cols(1)
        ws.cell(row=1, column=1, value="STT")
        
        for col_idx, col_name in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.value = col_name
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        ws.row_dimensions[1].height = 28
        
        # Format Body
        max_row = ws.max_row
        for row in range(2, max_row + 1):
            ws.cell(row=row, column=1, value=row - 1)
            
            is_zebra = (row % 2 == 1)
            
            # Estimate row height based on content length in descriptions
            desc_val = str(ws.cell(row=row, column=4).value or '')
            lines = desc_val.count('\n') + 1
            ws.row_dimensions[row].height = max(24, lines * 18 + 15)
            
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                
                if is_zebra:
                    cell.fill = zebra_fill
                
                # Alignments
                if col in [1, 2, 7]: # STT, TCVN, QCVN liên quan
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: # Tên TCVN, Phạm vi, Loại trừ, Yêu cầu kỹ thuật
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                
                if col == 2:
                    cell.font = bold_body_font
                    
        # Column widths
        widths = {
            1: 8,   # STT
            2: 24,  # TCVN
            3: 35,  # Tên TCVN
            4: 45,  # Phạm vi
            5: 40,  # Loại trừ
            6: 45,  # Yêu cầu kỹ thuật
            7: 22   # QCVN liên quan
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
