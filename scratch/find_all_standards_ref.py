import re
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
df = pd.read_excel(excel_path, sheet_name='Nguồn tài liệu tham khảo')

all_text = ""
for col in df.columns:
    all_text += " " + df[col].astype(str).str.cat(sep=" ")

# Search for any patterns matching QCVN or TCVN
qcvn_matches = re.findall(r'(?i)qcvn\s*[\d\-\:]*(?:\/\w+)?', all_text)
tcvn_matches = re.findall(r'(?i)tcvn\s*[\d\-\:]*(?:\/\w+)?', all_text)

unique_qcvns = sorted(list(set([q.upper().strip() for q in qcvn_matches if len(q.strip()) > 4])))
unique_tcvns = sorted(list(set([t.upper().strip() for t in tcvn_matches if len(t.strip()) > 4])))

print("--- ALL UNIQUE QCVN IN NGUON THAM KHAO ---")
for q in unique_qcvns:
    print(q)
    
print("\n--- ALL UNIQUE TCVN IN NGUON THAM KHAO ---")
for t in unique_tcvns:
    print(t)
