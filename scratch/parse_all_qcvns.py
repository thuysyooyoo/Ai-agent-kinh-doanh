import openpyxl
import pandas as pd
import re

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

# Regex for QCVN (e.g. QCVN 16:2023/BXD or QCVN 01:2017/BCT)
# Let's match patterns like QCVN \d+[\w-]*:\d+/\w+ or QCVN \d+-\d+:\d+/\w+ or just QCVN \d+
qcvn_pattern = re.compile(r'QCVN\s*\d+[\d\-\:]*\/\w+', re.IGNORECASE)
qcvn_generic_pattern = re.compile(r'QCVN\s*\d+(?:\-\d+)?:\d+\/\w+', re.IGNORECASE)

# Let's read all text in both sheets and find all instances of QCVN
all_qcvns = {}

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        print(f"\n--- Reading sheet '{sheet_name}' (rows: {len(df)}) ---")
        for r_idx, row in df.iterrows():
            row_str = " ".join([str(val) for val in row.values if pd.notna(val)])
            # Search for QCVN
            matches = re.findall(r'QCVN\s*\d+(?:\-[^:\s/]+)?:\d+\/\w+', row_str, re.IGNORECASE)
            # Normalize matches (upper case, spaces)
            for m in matches:
                m_norm = re.sub(r'\s+', '', m).upper()
                if m_norm not in all_qcvns:
                    all_qcvns[m_norm] = []
                all_qcvns[m_norm].append((sheet_name, r_idx + 2)) # Excel row is 1-indexed, header is row 1
except Exception as e:
    print("Error:", e)

print(f"\nTotal unique QCVNs found in DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx: {len(all_qcvns)}")
for q, locations in sorted(all_qcvns.items()):
    print(f"- {q} (Found in {len(locations)} rows, e.g. {locations[0]})")
