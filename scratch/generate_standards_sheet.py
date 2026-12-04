import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_sheet_name = "QCVN & TCVN liên quan"

# Prepare the data
data = [
    # 1. QCVN 16:2023/BXD
    {
        "Quy chuẩn (QCVN)": "QCVN 16:2023/BXD",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về sản phẩm, hàng hóa vật liệu xây dựng",
        "Bộ quản lý": "Bộ Xây dựng (BXD)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 2682:2020\nTCVN 6260:2020\nTCVN 6016:2011\nTCVN 1450:2009\nTCVN 1451:1998\nTCVN 1452:2023\nTCVN 1453:2023\nTCVN 3113:2022\nTCVN 3118:2022\nTCVN 7959:2017\nTCVN 8826:2011\nTCVN 2090:2015\nTCVN 2097:2015\nTCVN 4732:2016",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 2682: Xi măng poóc lăng\n• TCVN 6260: Xi măng poóc lăng hỗn hợp\n• TCVN 6016: Xác định cường độ xi măng\n• TCVN 1450 & 1451: Gạch đất sét nung (rỗng/đặc)\n• TCVN 1452 & 1453: Ngói đất sét nung / Ngói bê tông\n• TCVN 3113 & 3118: Xác định độ hút nước & cường độ nén bê tông\n• TCVN 7959: Bê tông khí chưng áp (AAC)\n• TCVN 8826: Phụ gia hóa học cho bê tông\n• TCVN 2090 & 2097: Lấy mẫu & thử cắt ô cho sơn, vecni\n• TCVN 4732: Đá ốp lát tự nhiên",
        "Lĩnh vực": "Vật liệu xây dựng",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 41/2026/TT-BXD\n(thay thế Thông tư 10/2024/TT-BXD, điều chỉnh QCVN 16:2023/BXD)"
    },
    # 2. QCVN 4:2009/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 4:2009/BKHCN\n(Sửa đổi 1:2016)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn đối với thiết bị điện và điện tử",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 5699-1:2010 (IEC 60335-1)\nTCVN 5699-2-21:2007\nTCVN 5699-2-2\nTCVN 5699-2-7\nTCVN 5699-2-40\nTCVN 5699-2-15\nTCVN 5699-2-3\nTCVN 5699-2-9\nTCVN 5699-2-25\nTCVN 5699-2-8\nTCVN 5699-2-23",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 5699-1: Yêu cầu chung về an toàn thiết bị điện gia dụng\n• TCVN 5699-2-21: Bình đun nước nóng có dự trữ\n• TCVN 5699-2-2: Máy hút bụi\n• TCVN 5699-2-7: Máy giặt\n• TCVN 5699-2-40: Điều hòa không khí và bơm nhiệt\n• TCVN 5699-2-15: Thiết bị đun chất lỏng (ấm siêu tốc)\n• TCVN 5699-2-3: Bàn là điện\n• TCVN 5699-2-9: Lò nướng bánh mì, lò nướng di động\n• TCVN 5699-2-25: Lò vi sóng\n• TCVN 5699-2-8: Máy cạo râu, tông đơ cắt tóc\n• TCVN 5699-2-23: Thiết bị chăm sóc da hoặc tóc (máy sấy tóc)",
        "Lĩnh vực": "Thiết bị điện - điện tử",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2009/TT-BKHCN\nThông tư 21/2016/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 3. QCVN 9:2012/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 9:2012/BKHCN\n(Sửa đổi 1:2018)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về tương thích điện từ (EMC) đối với thiết bị điện và điện tử gia dụng",
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7492-1 (CISPR 14-1)\nTCVN 7492-2 (CISPR 14-2)\nTCVN 7189 (CISPR 22)\nTCVN 7317 (CISPR 24)",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7492-1: Tương thích điện từ cho thiết bị gia dụng - Phát xạ\n• TCVN 7492-2: Tương thích điện từ cho thiết bị gia dụng - Miễn nhiễm\n• TCVN 7189: Thiết bị công nghệ thông tin - Đặc tính nhiễu vô tuyến\n• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm",
        "Lĩnh vực": "Thiết bị điện - điện tử (EMC)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 11/2012/TT-BKHCN\nThông tư 07/2018/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 4. QCVN 117:2023/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 117:2023/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về thiết bị đầu cuối thông tin di động mặt đất",
        "Bộ quản lý": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 8684\nTCVN 7189",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 8684: Tiêu chuẩn về tương thích điện từ của thiết bị vô tuyến điện cực ngắn\n• TCVN 7189: Đặc tính nhiễu vô tuyến của thiết bị CNTT",
        "Lĩnh vực": "Thông tin và Truyền thông",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 5. QCVN 132:2022/BTTTT
    {
        "Quy chuẩn (QCVN)": "QCVN 132:2022/BTTTT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn thiết bị đầu cuối viễn thông và công nghệ thông tin",
        "Bộ quản lý": "Bộ Thông tin và Truyền thông (BTTTT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 7317\nTCVN 11816",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 7317: Thiết bị công nghệ thông tin - Đặc tính miễn nhiễm\n• TCVN 11816: Đặc tính an toàn đối với thiết bị CNTT viễn thông",
        "Lĩnh vực": "Thông tin và Truyền thông (An toàn)",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 02/2024/TT-BTTTT"
    },
    # 6. QCVN 01:2017/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 01:2017/BCT\n(Sửa đổi 1:2026)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mức giới hạn hàm lượng formaldehyt và các amin thơm chuyển hóa từ thuốc nhuộm azo trong sản phẩm dệt may",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 11529:2016\nTCVN 10965:2015",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 11529: Phương pháp xác định hàm lượng formaldehyt trong xơ sợi và sản phẩm dệt\n• TCVN 10965: Phương pháp xác định amin thơm chuyển hóa từ thuốc nhuộm azo",
        "Lĩnh vực": "Sản phẩm dệt may",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 21/2017/TT-BCT\nThông tư 33/2026/TT-BCT"
    },
    # 7. QCVN 05A:2020/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 05A:2020/BCT\n(Sửa đổi 1:2024)",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn trong sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 4604:2012\nTCVN 3890:2023\nTCVN 5507:2002",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 4604: Thiết kế kiến trúc nhà công nghiệp\n• TCVN 3890: Phương tiện PCCC cho nhà và công trình\n• TCVN 5507: Quy phạm an toàn sản xuất, kinh doanh, sử dụng, bảo quản và vận chuyển hóa chất nguy hiểm",
        "Lĩnh vực": "Hóa chất nguy hiểm",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 09/2020/TT-BCT\nThông tư 19/2024/TT-BCT (sửa đổi)\nThông tư 01/2026/TT-BCT"
    },
    # 8. QCVN 12-23:2024/BCT -> QCVN 12-29:2024/BCT
    {
        "Quy chuẩn (QCVN)": "QCVN 12-23:2024/BCT\nđến\nQCVN 12-29:2024/BCT",
        "Tên Quy chuẩn (QCVN)": "Các Quy chuẩn kỹ thuật quốc gia về an toàn vật liệu nổ công nghiệp (Thuốc nổ amonit, mồi nổ, kíp nổ...)",
        "Bộ quản lý": "Bộ Công Thương (BCT)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6421\nTCVN 6422\nTCVN 7298",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6421: Thuốc nổ công nghiệp - Phương pháp thử\n• TCVN 6422: Kíp nổ công nghiệp - Phương pháp thử\n• TCVN 7298: Thuốc nổ amonit - Yêu cầu kỹ thuật",
        "Lĩnh vực": "Vật liệu nổ công nghiệp",
        "Văn bản pháp luật ban hành / liên quan": "Các Thông tư của Bộ Công Thương ban hành năm 2024 (ví dụ: Thông tư 41/2024/TT-BCT, v.v.)"
    },
    # 9. QCVN 13:2023/BGTVT
    {
        "Quy chuẩn (QCVN)": "QCVN 13:2023/BGTVT",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về an toàn kỹ thuật và bảo vệ môi trường đối với xe máy chuyên dùng",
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
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6705\nTCVN 5689\nTCVN 7716",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6705: Xăng không chì - Yêu cầu kỹ thuật\n• TCVN 5689: Nhiên liệu điêzen - Yêu cầu kỹ thuật\n• TCVN 7716: Nhiên liệu sinh học - Yêu cầu kỹ thuật",
        "Lĩnh vực": "Xăng dầu và nhiên liệu",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 16/2022/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    },
    # 11. QCVN 2:2008/BKHCN
    {
        "Quy chuẩn (QCVN)": "QCVN 2:2008/BKHCN",
        "Tên Quy chuẩn (QCVN)": "Quy chuẩn kỹ thuật quốc gia về mũ bảo hiểm cho người đi mô tô, xe máy",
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
        "Bộ quản lý": "Bộ Khoa học và Công nghệ (BKHCN)",
        "Tiêu chuẩn liên quan (TCVN)": "TCVN 6238-1:2011\nTCVN 6238-2:2011\nTCVN 6238-3:2011",
        "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn": "• TCVN 6238-1: Tính chất cơ lý của đồ chơi trẻ em\n• TCVN 6238-2: Tính chất chống cháy của đồ chơi trẻ em\n• TCVN 6238-3: Giới hạn sự thôi nhiễm của các nguyên tố độc hại trong đồ chơi",
        "Lĩnh vực": "Đồ chơi trẻ em",
        "Văn bản pháp luật ban hành / liên quan": "Thông tư 18/2009/TT-BKHCN\nThông tư 09/2019/TT-BKHCN\nQuyết định 2711/QĐ-BKHCN"
    }
]

df = pd.DataFrame(data)

# Try appending or creating new sheet in the Excel file
file_saved = False
error_msg = ""
try:
    if os.path.exists(excel_path):
        # Open existing file
        wb = openpyxl.load_workbook(excel_path)
        # If sheet exists, remove it first
        if new_sheet_name in wb.sheetnames:
            del wb[new_sheet_name]
        wb.save(excel_path)
        
        # Write to sheet using ExcelWriter
        with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            df.to_excel(writer, sheet_name=new_sheet_name, index=False)
        print(f"Đã thêm sheet '{new_sheet_name}' vào file Excel gốc.")
        file_saved = True
        save_path = excel_path
    else:
        print("Không tìm thấy file gốc, sẽ tạo file mới.")
except Exception as e:
    error_msg = str(e)
    print(f"Lỗi khi ghi đè file gốc (có thể file đang mở): {e}")

if not file_saved:
    # Save to a new file in downloads
    new_file_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
    try:
        df.to_excel(new_file_path, sheet_name=new_sheet_name, index=False)
        print(f"Đã lưu kết quả vào file mới: {new_file_path}")
        save_path = new_file_path
        file_saved = True
    except Exception as e2:
        print(f"Không thể ghi file mới: {e2}")

# Now format the sheet professionally if saved successfully
if file_saved:
    try:
        wb = openpyxl.load_workbook(save_path)
        ws = wb[new_sheet_name]
        
        # Gridlines visible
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
        
        # Format Header
        headers = ["STT", "Quy chuẩn (QCVN)", "Tên Quy chuẩn (QCVN)", "Bộ quản lý chuyên ngành", "Tiêu chuẩn quốc gia liên quan (TCVN)", "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", "Lĩnh vực quản lý", "Văn bản pháp luật ban hành / liên quan"]
        
        # We need to insert a column for STT first, or just format what's there
        # Let's insert a column at A for STT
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
            # Set STT
            ws.cell(row=row, column=1, value=row - 1)
            
            is_zebra = (row % 2 == 1)
            
            # Estimate row height based on content length in descriptions
            desc_val = str(ws.cell(row=row, column=6).value or '')
            lines = desc_val.count('\n') + 1
            ws.row_dimensions[row].height = max(24, lines * 18 + 10)
            
            for col in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                
                if is_zebra:
                    cell.fill = zebra_fill
                
                # Alignments
                if col in [1, 2, 4, 7]: # STT, QCVN, Bộ quản lý, Lĩnh vực
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: # Tên QCVN, TCVN, Mô tả TCVN, Văn bản liên quan
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                
                if col == 2:
                    cell.font = bold_body_font
                    
        # Column widths
        widths = {
            1: 8,   # STT
            2: 22,  # QCVN
            3: 30,  # Tên QCVN
            4: 20,  # Bộ quản lý
            5: 25,  # TCVN
            6: 55,  # Mô tả TCVN
            7: 20,  # Lĩnh vực
            8: 30   # Văn bản liên quan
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
