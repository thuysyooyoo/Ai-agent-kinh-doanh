import openpyxl
import re

excel_1 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
excel_2 = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'

wb1 = openpyxl.load_workbook(excel_1)
ws1 = wb1['QCVN & TCVN liên quan']

wb2 = openpyxl.load_workbook(excel_2)
ws2 = wb2['Chi tiết TCVN']

# Get existing TCVNs in sheet "Chi tiết TCVN"
existing_tcvns = set()
for r in range(2, ws2.max_row + 1):
    val = ws2.cell(row=r, column=2).value
    if val:
        # Clean string to get codes like TCVN xxxx
        # A single cell might contain multiple or complex strings, let's extract matches
        matches = re.findall(r"TCVN\s+\d+[\d\-:]*", str(val))
        for m in matches:
            # Normalize: strip spaces, remove version years if we want general match, e.g. TCVN 5699-1
            # Or just normalize spacing
            norm = re.sub(r'\s+', '', m)
            # Remove year parts like :2010 to match generally
            norm_no_year = norm.split(':')[0]
            existing_tcvns.add(norm_no_year)

print(f"Total existing normalized TCVN keys in sheet Chi tiết TCVN: {len(existing_tcvns)}")

# Extract all TCVNs from sheet "QCVN & TCVN liên quan"
all_referenced_tcvns = set()
tcvn_to_qcvn_map = {} # map TCVN code to QCVN code for reference

for r in range(2, ws1.max_row + 1):
    qcvn_val = ws1.cell(row=r, column=2).value
    tcvn_val = ws1.cell(row=r, column=7).value
    if tcvn_val:
        matches = re.findall(r"TCVN\s+\d+[\d\-:]*", str(tcvn_val))
        for m in matches:
            norm = re.sub(r'\s+', '', m)
            norm_no_year = norm.split(':')[0]
            all_referenced_tcvns.add(norm) # keep full code
            if norm_no_year not in tcvn_to_qcvn_map:
                tcvn_to_qcvn_map[norm_no_year] = qcvn_val

# Find missing TCVNs
missing_tcvns = []
for t in sorted(all_referenced_tcvns):
    norm_no_year = re.sub(r'\s+', '', t).split(':')[0]
    if norm_no_year not in existing_tcvns:
        missing_tcvns.append(t)

print(f"Total referenced TCVNs: {len(all_referenced_tcvns)}")
print(f"Missing TCVNs that need to be added to Chi tiết TCVN: {len(missing_tcvns)}")
print("First 15 missing TCVNs:")
for t in missing_tcvns[:15]:
    norm_no_year = re.sub(r'\s+', '', t).split(':')[0]
    print(f"  - {t} (from QCVN: {tcvn_to_qcvn_map.get(norm_no_year)})")
