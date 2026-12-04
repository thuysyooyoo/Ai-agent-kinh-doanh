import openpyxl
import re

path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

wb = openpyxl.load_workbook(path, data_only=True)
ws1 = wb["QCVN & TCVN liên quan"]
ws2 = wb["Chi tiết TCVN"]

# Extract all TCVNs from column 8 (Tiêu chuẩn liên quan (TCVN)) in Sheet 1
# Note: column 8 is actually column H (which is column 8 after STT column is inserted. Wait, in Sheet 1:
# Let's inspect column headers of ws1 to make sure we get the correct column index!)
headers1 = [cell.value for cell in ws1[1]]
print("Sheet 1 headers:", headers1)
tcvn_col_idx = headers1.index("Tiêu chuẩn liên quan (TCVN)") + 1
print("TCVN column index in Sheet 1:", tcvn_col_idx)

tcvns_in_sheet1 = set()
for r in range(2, ws1.max_row + 1):
    val = ws1.cell(row=r, column=tcvn_col_idx).value
    if val:
        # Find all TCVN numbers like TCVN xxxx-xx:xxxx or TCVN xxxx
        matches = re.findall(r'TCVN\s*[\d\-\:]+', str(val), re.IGNORECASE)
        for m in matches:
            tcvns_in_sheet1.add(m.replace(" ", "").upper())

# Extract all TCVNs from column 2 (Tiêu chuẩn quốc gia (TCVN)) in Sheet 2
headers2 = [cell.value for cell in ws2[1]]
print("Sheet 2 headers:", headers2)
tcvn_col_idx2 = headers2.index("Tiêu chuẩn quốc gia (TCVN)") + 1
print("TCVN column index in Sheet 2:", tcvn_col_idx2)

tcvns_in_sheet2 = set()
for r in range(2, ws2.max_row + 1):
    val = ws2.cell(row=r, column=tcvn_col_idx2).value
    if val:
        # Find all TCVN numbers
        matches = re.findall(r'TCVN\s*[\d\-\:]+', str(val), re.IGNORECASE)
        for m in matches:
            tcvns_in_sheet2.add(m.replace(" ", "").upper())

# Compare and check missing
print(f"Total unique TCVNs mentioned in Sheet 1: {len(tcvns_in_sheet1)}")
print(f"Total unique TCVNs detailed in Sheet 2: {len(tcvns_in_sheet2)}")

# Normalize comparison (e.g. ignoring version year suffix like :2015 or -1:2015 vs just -1 or similar if needed,
# but let's check exact match first)
missing_tcvns = []
for t1 in sorted(tcvns_in_sheet1):
    # Check if this TCVN is in sheet 2 (prefix match or exact match)
    found = False
    for t2 in tcvns_in_sheet2:
        if t1 in t2 or t2 in t1:
            found = True
            break
    if not found:
        missing_tcvns.append(t1)

print("\n=== Missing TCVNs in Sheet 2 ===")
for m in missing_tcvns:
    print("-", m)
