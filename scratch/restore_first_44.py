import openpyxl
import re

txt_path = r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch\check_44_rows.txt'
excel_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

with open(txt_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Split by the separator line
blocks = content.split("================================================================================\n")

parsed_data = {}

for block in blocks:
    if not block.strip():
        continue
    # Find STT and QCVN
    header_match = re.search(r"STT:\s*(\d+)\s*\|\s*QCVN:\s*(.*)", block)
    if not header_match:
        continue
    stt = int(header_match.group(1))
    
    # Extract Pham vi and Loai tru
    # We look for Pham vi: and Loai tru:
    # Everything between Pham vi: and Loai tru: is pham_vi
    # Everything after Loai tru: (until the end of the block) is loai_tru
    
    # Find index of "Pham vi:" and "Loai tru:"
    idx_pham_vi = block.find("Pham vi:")
    idx_loai_tru = block.find("Loai tru:")
    
    if idx_pham_vi != -1 and idx_loai_tru != -1:
        pham_vi = block[idx_pham_vi + len("Pham vi:"):idx_loai_tru].strip()
        loai_tru = block[idx_loai_tru + len("Loai tru:"):].strip()
        
        parsed_data[stt] = {
            'pham_vi': pham_vi,
            'loai_tru': loai_tru
        }

print(f"Parsed {len(parsed_data)} items from txt file.")

# Update Excel
wb = openpyxl.load_workbook(excel_path)
ws = wb['QCVN & TCVN liên quan']

updated_count = 0
for r in range(2, ws.max_row + 1):
    stt_val = ws.cell(row=r, column=1).value
    try:
        stt_num = int(stt_val)
        if stt_num in parsed_data:
            ws.cell(row=r, column=4).value = parsed_data[stt_num]['pham_vi']
            ws.cell(row=r, column=5).value = parsed_data[stt_num]['loai_tru']
            updated_count += 1
    except:
        continue

wb.save(excel_path)
print(f"Successfully restored {updated_count} rows in Excel to original data!")
