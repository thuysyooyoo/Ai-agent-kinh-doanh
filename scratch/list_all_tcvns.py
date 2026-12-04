import openpyxl
import re

path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
wb = openpyxl.load_workbook(path, data_only=True)
ws1 = wb["QCVN & TCVN liên quan"]

headers1 = [cell.value for cell in ws1[1]]
tcvn_col_idx = headers1.index("Tiêu chuẩn liên quan (TCVN)") + 1
qcvn_col_idx = headers1.index("Quy chuẩn (QCVN)") + 1

tcvns_to_qcvn = {}
for r in range(2, ws1.max_row + 1):
    qcvn_val = ws1.cell(row=r, column=qcvn_col_idx).value
    tcvn_val = ws1.cell(row=r, column=tcvn_col_idx).value
    if tcvn_val:
        # Split by comma or whitespace or semicolon
        items = [i.strip() for i in re.split(r'[,;\n]', str(tcvn_val)) if i.strip()]
        for item in items:
            t_match = re.match(r'TCVN\s*[\d\-\:]+', item, re.IGNORECASE)
            if t_match:
                t_code = t_match.group(0).replace(" ", "").upper()
                if t_code not in tcvns_to_qcvn:
                    tcvns_to_qcvn[t_code] = []
                tcvns_to_qcvn[t_code].append(qcvn_val)

print(f"Found {len(tcvns_to_qcvn)} unique TCVN codes in Sheet 1:")
for t_code in sorted(tcvns_to_qcvn.keys()):
    print(f"- {t_code} (referenced in: {tcvns_to_qcvn[t_code]})")
