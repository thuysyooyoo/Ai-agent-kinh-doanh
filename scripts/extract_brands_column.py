import os
import re
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

def extract_brand(desc):
    if not desc:
        return ""
    desc_clean = str(desc).strip()
    
    # Check if there is explicit mention of "no brand"
    no_brand_keywords = [
        'không hiệu', 'ko hiệu', 'k hiệu', 'không nhãn hiệu', 
        'ko nhãn hiệu', 'none', 'no brand', 'không có nhãn hiệu', 
        'không có thương hiệu', 'k nhãn hiệu', 'ko thương hiệu',
        'không thương hiệu'
    ]
    
    # Pattern to match brand indicators
    m = re.search(
        r'(?:nhãn hiệu|thương hiệu|hiệu|brand)\s*[:\s]+([a-zA-Z0-9\s\.\-_#]+?)(?=[,\.\;\n]|$|\s+kt|\s+mới|\s+nsx|\s+model|\s+mã|\s+size|\s+chất|\s+dùng|\s+để|\s+loại|\s+thành|\s+gồm)', 
        desc_clean, 
        re.IGNORECASE
    )
    
    if m:
        b = m.group(1).strip()
        # Clean brand if it matches negative keywords
        if b.lower() in ['không', 'ko', 'k', 'không có', 'none', 'no', 'chưa có']:
            return ""
        if any(kw in b.lower() for kw in no_brand_keywords):
            return ""
        return b
        
    return ""

def process_file(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return

    dir_name, base_name = os.path.split(file_path)
    name_part, ext_part = os.path.splitext(base_name)
    
    # Load workbook
    wb = openpyxl.load_workbook(file_path)
    sheet_name = '2. Commercial invoice'
    if sheet_name not in wb.sheetnames:
        sheet_name = wb.sheetnames[0]
    
    ws = wb[sheet_name]
    
    # Header row is row 8
    header_row = 8
    desc_col = 4
    brand_col = 5
    
    # Format and style for header
    ref_header_cell = ws.cell(row=header_row, column=desc_col)
    header_cell = ws.cell(row=header_row, column=brand_col, value="Thương hiệu")
    
    # Copy header styling
    if ref_header_cell.font:
        header_cell.font = Font(
            name=ref_header_cell.font.name,
            size=ref_header_cell.font.size,
            bold=ref_header_cell.font.bold,
            italic=ref_header_cell.font.italic,
            color=ref_header_cell.font.color
        )
    if ref_header_cell.fill:
        header_cell.fill = PatternFill(
            fill_type=ref_header_cell.fill.fill_type,
            start_color=ref_header_cell.fill.start_color,
            end_color=ref_header_cell.fill.end_color
        )
    if ref_header_cell.border:
        header_cell.border = Border(
            left=ref_header_cell.border.left,
            right=ref_header_cell.border.right,
            top=ref_header_cell.border.top,
            bottom=ref_header_cell.border.bottom
        )
    if ref_header_cell.alignment:
        header_cell.alignment = Alignment(
            horizontal=ref_header_cell.alignment.horizontal,
            vertical=ref_header_cell.alignment.vertical
        )

    # Process data rows from row 9 to max_row
    total_processed = 0
    brands_found = 0
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    for r in range(header_row + 1, ws.max_row + 1):
        desc_val = ws.cell(row=r, column=desc_col).value
        
        # Check if row is empty
        val_a = str(ws.cell(row=r, column=1).value or '').strip()
        val_b = str(ws.cell(row=r, column=2).value or '').strip()
        if not val_a and not val_b and not desc_val:
            continue
            
        total_processed += 1
        brand_val = extract_brand(desc_val)
        
        cell = ws.cell(row=r, column=brand_col)
        if brand_val:
            cell.value = brand_val
            brands_found += 1
        else:
            cell.value = "" # Leave empty
            
        # Style cell
        cell.font = Font(name='Calibri', size=11)
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border

    # Set column width
    ws.column_dimensions['E'].width = 25
    
    # Save file
    try:
        wb.save(file_path)
        final_path = file_path
        print(f"SUCCESS: Saved updated workbook directly to {final_path}")
    except PermissionError:
        final_path = os.path.join(dir_name, f"{name_part}_processed{ext_part}")
        wb.save(final_path)
        print(f"WARNING: File is open. Saved processed version to {final_path}")
        
    print(f"DONE: Processed {total_processed} rows. Extracted {brands_found} brand entries.")

if __name__ == "__main__":
    target_file = r"C:\Users\thuyn\Downloads\DANH SÁCH 240.xlsx"
    process_file(target_file)
