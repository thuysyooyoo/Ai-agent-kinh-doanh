import openpyxl

excel_dst = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
wb = openpyxl.load_workbook(excel_dst)
ws = wb['Chi tiết TCVN']

print("=== SEARCHING FOR TCVN 7535 OR FORMALDEHYT IN SHEET ===")
for r in range(2, ws.max_row + 1):
    stt = ws.cell(row=r, column=1).value
    tcvn_code = ws.cell(row=r, column=2).value
    tcvn_name = ws.cell(row=r, column=3).value
    
    if tcvn_code and ("7535" in str(tcvn_code) or "formaldehyt" in str(tcvn_name).lower()):
        print(f"Row {r} | STT: {stt} | Code: {tcvn_code} | Name: {tcvn_name}")
