import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'
my_excel_1 = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
my_excel_2 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

# 1. Collect rows from reference Excel for requested categories
rows_to_add = []

for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        val = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', '')).strip()
        if val == 'nan' or not val:
            continue
        
        stt = str(row.get('STT', '')).strip()
        product_name = str(row.get('Tên sản phẩm, hàng hóa', '')).strip()
        hs_code = str(row.get('Mã số HS', '')).strip()
        description = str(row.get('Mô tả sản phẩm, hàng hóa', '')).strip()
        requirement = str(row.get('Yêu cầu quản lý chất lượng tương ứng', '')).strip()
        ministry = str(row.get('Bộ ban ngành quản lý', '')).strip()
        thongtu = str(row.get('Thông tư tương ứng', '')).strip()

        row_data = {
            'risk_level': sn,
            'stt': stt if stt != 'nan' else '',
            'product': product_name if product_name != 'nan' else '',
            'qcvn': val,
            'hs': hs_code if hs_code != 'nan' else '',
            'desc': description if description != 'nan' else '',
            'req': requirement if requirement != 'nan' else '',
            'ministry': ministry if ministry != 'nan' else '',
            'thongtu': thongtu if thongtu != 'nan' else ''
        }

        # Filter categories requested
        is_bca = 'BCA' in val or 'Bộ Công an' in ministry
        is_bgtvt = 'BGTVT' in val or 'Bộ Giao thông' in ministry
        
        keywords_telecom = ['trạm gốc', 'radar', 'hàng hải', 'tàu', 'cứu nạn', 'EPIRB', 'AIS', 
                           'DSC', 'VHF', 'MF', 'HF', 'UHF', 'phát hình', 'truyền thanh',
                           'lặp', 'khuếch đại', 'vi ba', 'nghiệp dư', 'Radiotelex',
                           'DVB', 'điều khiển từ xa', 'LPWAN', 'âm thanh không dây',
                           'DECT', 'đa công nghệ', 'băng tần 6', 'băng tần 60',
                           'trạm mặt đất', 'vệ tinh']
        is_telecom = ('BTTTT' in val) and any(k in product_name.lower() for k in keywords_telecom)

        if is_bca or is_bgtvt or is_telecom:
            rows_to_add.append(row_data)

print(f"Tổng số dòng cần bổ sung: {len(rows_to_add)}")

# Function to format excel sheet
def append_rows_to_excel(file_path):
    wb = openpyxl.load_workbook(file_path)
    ws = wb['QCVN & TCVN liên quan']
    
    # Border style
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    font_main = Font(name="Segoe UI", size=10, color="1F2937")

    start_row = ws.max_row + 1
    
    for i, r in enumerate(rows_to_add):
        current_row = start_row + i
        stt_val = current_row - 1 # Assuming row 1 is header
        
        row_values = [
            stt_val,
            r['ministry'],
            r['product'],
            r['qcvn'],
            "", # TCVN (nếu có bổ sung sau)
            r['hs'],
            r['risk_level'],
            r['thongtu'],
            r['req'],
            r['desc']
        ]
        
        ws.append(row_values)
        
        # Apply formatting
        fill = fill_zebra if i % 2 == 1 else fill_white
        for col_idx in range(1, 11):
            cell = ws.cell(row=current_row, column=col_idx)
            cell.font = font_main
            cell.fill = fill
            cell.border = thin_border
            if col_idx in [1, 2, 6, 7]:
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    wb.save(file_path)
    print(f"Đã cập nhật file Excel: {file_path}")

append_rows_to_excel(my_excel_1)
append_rows_to_excel(my_excel_2)

# Update TXT master RAG file
with open(txt_path, 'a', encoding='utf-8') as f:
    f.write("\n\n================================================================================\n")
    f.write("BỔ SUNG QCVN/TCVN: PCCC (BỘ CÔNG AN), XE CƠ GIỚI (BỘ GTVT), VIỄN THÔNG CHUYÊN SÂU (BỘ TTTT)\n")
    f.write("================================================================================\n\n")
    
    for idx, r in enumerate(rows_to_add, 1):
        f.write(f"[MỤC BỔ SUNG {idx}]\n")
        f.write(f"Bộ quản lý: {r['ministry']}\n")
        f.write(f"Mức độ rủi ro: {r['risk_level']}\n")
        f.write(f"Tên sản phẩm/hàng hóa: {r['product']}\n")
        f.write(f"Quy chuẩn kỹ thuật (QCVN): {r['qcvn']}\n")
        f.write(f"Mã HS: {r['hs']}\n")
        f.write(f"Văn bản/Thông tư quy định: {r['thongtu']}\n")
        f.write(f"Yêu cầu quản lý chất lượng: {r['req']}\n")
        f.write(f"Mô tả chi tiết: {r['desc']}\n")
        f.write("-" * 60 + "\n\n")

print(f"Đã cập nhật file RAG TXT: {txt_path}")
