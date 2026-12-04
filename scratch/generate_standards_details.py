import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_sheet_name = "Chi tiết TCVN"

# Prepare the detailed TCVN data
details_data = [
    # 1. TCVN 5699-1:2010
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-1:2010\n(IEC 60335-1:2010)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 1: Yêu cầu chung",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các thiết bị điện dùng trong gia đình và các mục đích tương tự (bao gồm cả thiết bị trong cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng) với điện áp danh định:\n• ≤ 250 V đối với thiết bị một pha.\n• ≤ 480 V đối với các thiết bị khác.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị được thiết kế dùng riêng cho mục đích công nghiệp.\n• Thiết bị sử dụng ở nơi có điều kiện môi trường đặc biệt (ăn mòn, cháy nổ).\n• Thiết bị nghe nhìn và điện tử tương tự (TCVN 6385).\n• Thiết bị y tế (TCVN 7303).\n• Dụng cụ điện cầm tay.",
        "Yêu cầu kỹ thuật tóm tắt": "• Bảo vệ chống chạm vào bộ phận mang điện.\n• Khử nguy cơ phát nóng, rò điện, đánh lửa.\n• Yêu cầu cấu tạo (khe hở không khí, chiều dài đường rò ≥ 8mm).\n• Khả năng chịu ẩm, bền cơ học và chịu cháy.\n• Nhãn mác rõ ràng về điện áp, công suất.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 4:2009/BKHCN\nQCVN 9:2012/BKHCN"
    },
    # 2. TCVN 5699-2-21:2007
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-21:2007\n(IEC 60335-2-21:2004)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 2-21: Yêu cầu cụ thể đối với bình đun nước nóng có dự trữ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho bình đun nước nóng có dự trữ bằng điện dùng trong gia đình và các mục đích tương tự, được thiết kế để đun nóng nước dưới nhiệt độ sôi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị đun nước nóng tức thời (sử dụng TCVN 5699-2-35).\n• Thiết bị đun chất lỏng thương mại.\n• Bình đun nước công nghiệp.",
        "Yêu cầu kỹ thuật tóm tắt": "• Yêu cầu bắt buộc lắp đặt thiết bị giới hạn nhiệt độ và thiết bị xả áp suất (an toàn chống nổ bình).\n• Chống thâm nhập nước (tối thiểu IPX1, nếu dùng trong nhà tắm phải là IPX4).\n• Độ bền cơ học của ruột bình dưới áp suất làm việc định mức (thường thử nghiệm ở áp suất gấp 2 lần áp suất làm việc).",
        "Quy chuẩn (QCVN) liên quan": "QCVN 4:2009/BKHCN"
    },
    # 3. TCVN 5699-2-23:2013
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5699-2-23:2013\n(IEC 60335-2-23:2012)",
        "Tên Tiêu chuẩn (TCVN)": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 2-23: Yêu cầu cụ thể đối với thiết bị chăm sóc da hoặc tóc",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho thiết bị điện dùng để chăm sóc da hoặc tóc của con người trong gia đình hoặc dịch vụ thương mại (máy sấy tóc, máy uốn tóc, máy xông hơi mặt...).",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị cạo râu và tông đơ cắt tóc (TCVN 5699-2-8).\n• Thiết bị bức xạ cực tím và hồng ngoại (TCVN 5699-2-27).\n• Thiết bị y tế chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Thiết bị sấy tóc cầm tay phải có cơ chế tự ngắt khi bị quá nhiệt (khi cửa hút/thổi gió bị che khuất).\n• Quai treo và dây nguồn chịu lực kéo uốn lớn.\n• Yêu cầu bảo vệ chống bỏng da do nhiệt độ bề mặt vỏ quá cao.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 4:2009/BKHCN"
    },
    # 4. TCVN 7492-1:2010
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 7492-1:2010\n(CISPR 14-1:2009)",
        "Tên Tiêu chuẩn (TCVN)": "Tương thích điện từ - Yêu cầu đối với thiết bị điện gia dụng, dụng cụ điện cầm tay và các thiết bị tương tự - Phần 1: Phát xạ",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc hạn chế phát xạ nhiễu tần số vô tuyến từ các thiết bị gia dụng có động cơ hoặc thanh đốt, dụng cụ điện cầm tay, thiết bị điện tử đồ chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Thiết bị điện tử viễn thông và CNTT (áp dụng TCVN 7189).\n• Thiết bị chiếu sáng (áp dụng TCVN 7186).\n• Thiết bị dùng trong công nghiệp nặng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Đo kiểm mức nhiễu liên tục và nhiễu ngắt quãng (nhiễu click).\n• Đo điện áp nhiễu tại các đầu nối nguồn điện trong dải tần 150 kHz đến 30 MHz.\n• Đo công suất nhiễu trong dải tần 30 MHz đến 300 MHz.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 9:2012/BKHCN"
    },
    # 5. TCVN 6238-1:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-1:2017\n(ISO 8124-1:2014)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 1: Các khía cạnh an toàn liên quan đến tính chất cơ lý",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho tất cả các loại đồ chơi được thiết kế hoặc công bố rõ ràng dành cho trẻ em dưới 14 tuổi sử dụng khi chơi.",
        "Trường hợp / Đối tượng loại trừ": "• Xe đạp có chiều cao yên lớn (>435mm).\n• Dụng cụ thể thao chuyên dụng, nhạc cụ.\n• Mô hình sưu tầm cho người trên 14 tuổi.\n• Thiết bị dùng ở sân chơi công cộng.\n• Đồ chơi điện công suất lớn.",
        "Yêu cầu kỹ thuật tóm tắt": "• Không được có cạnh sắc, đầu nhọn gây xước da.\n• Đồ chơi cho trẻ dưới 3 tuổi không được có các chi tiết nhỏ lọt vào ống thử (ngăn ngừa rủi ro ngạt thở).\n• Thử nghiệm rơi tự do, kéo, nén để đảm bảo không bị vỡ thành mảnh nhọn.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 3:2009/BKHCN"
    },
    # 6. TCVN 6238-3:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 6238-3:2011\n(ISO 8124-3:2010)",
        "Tên Tiêu chuẩn (TCVN)": "An toàn đồ chơi trẻ em - Phần 3: Giới hạn sự thôi nhiễm của một số nguyên tố độc hại",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho việc xác định mức độ thôi nhiễm (hòa tan) của các kim loại nặng có trong vật liệu làm đồ chơi trẻ em dưới 14 tuổi.",
        "Trường hợp / Đối tượng loại trừ": "• Các vật liệu không thể tiếp xúc trực tiếp bằng miệng, da hoặc không thể nuốt phải trong điều kiện chơi thông thường.",
        "Yêu cầu kỹ thuật tóm tắt": "Giới hạn hàm lượng tối đa thôi nhiễm (mg/kg vật liệu) của 08 kim loại nặng:\n• Antimon (Sb): 60 ppm\n• Asen (As): 25 ppm\n• Bari (Ba): 1000 ppm\n• Cadimi (Cd): 75 ppm\n• Crom (Cr): 60 ppm\n• Chì (Pb): 90 ppm\n• Thủy ngân (Hg): 60 ppm\n• Selen (Se): 500 ppm",
        "Quy chuẩn (QCVN) liên quan": "QCVN 3:2009/BKHCN"
    },
    # 7. TCVN 5756:2017
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5756:2017",
        "Tên Tiêu chuẩn (TCVN)": "Mũ bảo hiểm cho người đi mô tô và xe máy - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại mũ bảo hiểm dùng cho người đi xe mô tô, xe máy, xe đạp điện, xe máy điện tham gia giao thông đường bộ.",
        "Trường hợp / Đối tượng loại trừ": "• Mũ bảo hiểm chuyên dùng cho đua xe thể thao thành tích cao.\n• Mũ bảo hộ lao động công nghiệp.\n• Mũ bảo hiểm quân sự/công an chuyên dụng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Mũ phải gồm vỏ mũ, đệm hấp thụ xung động, quai đeo.\n• Thử độ hấp thụ xung động (gia tốc dội ngược cực đại không quá 300g).\n• Thử độ bền đâm xuyên (mũ không được chạm vào mô hình đầu).\n• Thử độ ổn định quai đeo (không bị tuột khóa hoặc đứt quai dưới lực kéo mạnh).",
        "Quy chuẩn (QCVN) liên quan": "QCVN 2:2008/BKHCN"
    },
    # 8. TCVN 3890:2023
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 3890:2023",
        "Tên Tiêu chuẩn (TCVN)": "Phòng cháy chữa cháy - Phương tiện phòng cháy và chữa cháy cho nhà và công trình - Trang bị, bố trí",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng đối với việc trang bị, bố trí phương tiện PCCC cho nhà, công trình khi xây dựng mới, cải tạo tăng quy mô, hoặc chuyển đổi công năng sử dụng tại Việt Nam.",
        "Trường hợp / Đối tượng loại trừ": "• Nhà và công trình hiện hữu đã nghiệm thu và sử dụng ổn định mà không có sự cải tạo, thay đổi công năng.\n• Các thiết bị đặc thù quân sự hoặc công trình ngầm sâu có tiêu chuẩn riêng biệt.",
        "Yêu cầu kỹ thuật tóm tắt": "• Quy định chi tiết định mức bố trí bình chữa cháy xách tay (khoảng cách di chuyển đến bình không quá 20m).\n• Yêu cầu bắt buộc lắp đặt hệ thống báo cháy tự động, chữa cháy tự động (sprinkler) dựa trên diện tích và hạng nguy hiểm cháy nổ của công trình.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 06:2022/BXD\nThông tư 19/2024/TT-BCT"
    },
    # 9. TCVN 5507:2002
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 5507:2002",
        "Tên Tiêu chuẩn (TCVN)": "Hóa chất nguy hiểm - Quy phạm an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho mọi hoạt động sản xuất, kinh doanh, vận chuyển, bảo quản và sử dụng các loại hóa chất có đặc tính nguy hiểm (độc hại, cháy nổ, ăn mòn).",
        "Trường hợp / Đối tượng loại trừ": "• Hóa chất phóng xạ.\n• Hóa chất chuyên dùng quốc phòng, an ninh được quản lý riêng.",
        "Yêu cầu kỹ thuật tóm tắt": "• Nhà xưởng, kho chứa hóa chất phải có hệ thống thông gió, tường chống cháy, đê ngăn tràn.\n• Bắt buộc có Bảng chỉ dẫn an toàn hóa chất (MSDS) bằng tiếng Việt.\n• Trang bị đầy đủ phương tiện bảo hộ cá nhân (mặt nạ phòng độc, găng tay chống axit) và phương tiện ứng phó sự cố tràn đổ.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 05A:2020/BCT\nThông tư 01/2026/TT-BCT"
    },
    # 10. TCVN 8826:2011
    {
        "Tiêu chuẩn quốc gia (TCVN)": "TCVN 8826:2011",
        "Tên Tiêu chuẩn (TCVN)": "Phụ gia hóa học cho bê tông - Yêu cầu kỹ thuật và phương pháp thử",
        "Phạm vi điều chỉnh chi tiết": "Áp dụng cho các loại phụ gia hóa học dạng lỏng hoặc bột được trộn vào bê tông thương phẩm hoặc vữa để làm thay đổi tính chất của hỗn hợp.",
        "Trường hợp / Đối tượng loại trừ": "• Phụ gia khoáng (tro bay, silica fume).\n• Phụ gia polyme hữu cơ dạng sữa hoặc chất hóa dẻo chuyên dụng cho vữa khô trộn sẵn.",
        "Yêu cầu kỹ thuật tóm tắt": "Quy định các chỉ tiêu của phụ gia và bê tông đối chứng:\n• Độ giảm nước tối thiểu (từ 5% đến 12% tùy loại).\n• Thời gian đông kết (kéo dài hoặc rút ngắn từ 1h đến 3h).\n• Cường độ nén của bê tông thử nghiệm sau 3, 7, 28 ngày phải đạt từ 110% đến 125% so với bê tông đối chứng.",
        "Quy chuẩn (QCVN) liên quan": "QCVN 16:2023/BXD"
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
        print(f"Đã thêm sheet '{new_sheet_name}' vào file Excel gốc.")
        file_saved = True
        save_path = excel_path
except Exception as e:
    print(f"Lỗi khi ghi đè file gốc: {e}")

if not file_saved:
    new_file_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
    try:
        # Load or create new file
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
