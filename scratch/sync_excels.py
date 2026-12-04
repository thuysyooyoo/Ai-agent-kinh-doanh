import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

file_src = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
file_dst = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'

# Load source workbook
wb_src = openpyxl.load_workbook(file_src)
ws_src = wb_src['QCVN & TCVN liên quan']

# Load destination workbook
wb_dst = openpyxl.load_workbook(file_dst)

# If sheet exists in destination, we will remove and recreate it to make sure it is completely clean
if 'QCVN & TCVN liên quan' in wb_dst.sheetnames:
    # We will keep the position of the sheet if possible, or just delete and recreate
    # Let's clean the existing sheet instead of deleting, to preserve sheet order
    ws_dst = wb_dst['QCVN & TCVN liên quan']
    ws_dst.delete_rows(1, ws_dst.max_row + 100) # delete all rows
else:
    ws_dst = wb_dst.create_sheet('QCVN & TCVN liên quan', 0)

# Define styles
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)
fill_header = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid") # Dark Gray Header
fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

font_header = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
font_main = Font(name="Segoe UI", size=10, color="1F2937")

# Copy header row
headers = [
    'STT', 
    'Quy chuẩn (QCVN)', 
    'Tên Quy chuẩn (QCVN)', 
    'Phạm vi áp dụng chi tiết (QCVN)', 
    'Đối tượng / Trường hợp loại trừ (QCVN)', 
    'Bộ quản lý chuyên ngành', 
    'Tiêu chuẩn liên quan (TCVN)', 
    'Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn', 
    'Lĩnh vực quản lý', 
    'Văn bản pháp luật ban hành / liên quan'
]

ws_dst.append(headers)
for col_idx in range(1, 11):
    cell = ws_dst.cell(row=1, column=col_idx)
    cell.font = font_header
    cell.fill = fill_header
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

# Copy data rows (from row 2 onwards in source sheet)
for r_idx in range(2, ws_src.max_row + 1):
    row_vals = [ws_src.cell(row=r_idx, column=c_idx).value for c_idx in range(1, 11)]
    ws_dst.append(row_vals)
    
    stt_val = ws_src.cell(row=r_idx, column=1).value
    # Apply styling
    try:
        stt_num = int(stt_val)
        fill = fill_zebra if stt_num % 2 == 1 else fill_white
    except:
        fill = fill_white
        
    for c_idx in range(1, 11):
        cell = ws_dst.cell(row=r_idx, column=c_idx)
        cell.font = font_main
        cell.fill = fill
        cell.border = thin_border
        
        # Alignment logic
        if c_idx in [1, 2, 6, 9]:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

# Set column widths
col_widths = {
    'A': 6,   # STT
    'B': 24,  # Quy chuẩn (QCVN)
    'C': 35,  # Tên Quy chuẩn (QCVN)
    'D': 65,  # Phạm vi áp dụng chi tiết
    'E': 55,  # Đối tượng / Trường hợp loại trừ
    'F': 25,  # Bộ quản lý
    'G': 25,  # Tiêu chuẩn liên quan (TCVN)
    'H': 45,  # Mô tả Tiêu chuẩn (TCVN)
    'I': 22,  # Lĩnh vực quản lý
    'J': 35   # Văn bản pháp luật
}

for col_let, width in col_widths.items():
    ws_dst.column_dimensions[col_let].width = width

# Set row heights
ws_dst.row_dimensions[1].height = 28
for r_idx in range(2, ws_dst.max_row + 1):
    ws_dst.row_dimensions[r_idx].height = 24

wb_dst.save(file_dst)
print(f"Successfully synchronized data to '{file_dst}'. Total rows in destination sheet: {ws_dst.max_row}")
