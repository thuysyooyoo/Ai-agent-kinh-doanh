import pandas as pd
import openpyxl

f1 = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
f2 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

def clean_file(file_path):
    wb = openpyxl.load_workbook(file_path)
    ws = wb['QCVN & TCVN liên quan']
    
    # Keep row 1 (header) + 44 rows of QCVNs (rows 2 to 45)
    max_r = ws.max_row
    if max_r > 45:
        ws.delete_rows(46, max_r - 45)
    wb.save(file_path)
    print(f"Cleaned {file_path}. Now has {ws.max_row} rows (1 header + 44 QCVNs).")

clean_file(f1)
clean_file(f2)
