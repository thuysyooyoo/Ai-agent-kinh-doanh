import pandas as pd
import openpyxl

f2 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

wb = openpyxl.load_workbook(f2)
ws = wb['QCVN & TCVN liên quan']
max_r = ws.max_row
if max_r > 45:
    ws.delete_rows(46, max_r - 45)
wb.save(f2)
print(f"Cleaned {f2}. Now has {ws.max_row} rows.")
