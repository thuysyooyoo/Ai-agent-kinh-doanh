import openpyxl
import re

wb = openpyxl.load_workbook(r'C:\Users\thuyn\Downloads\Lọc xe nhanh.xlsx', data_only=True)
ws = wb.active

for r in range(9, ws.max_row + 1):
    c2 = str(ws.cell(r, 2).value or '').strip()
    c3 = str(ws.cell(r, 3).value or '').strip()
    c9 = str(ws.cell(r, 9).value or '').strip()
    c11 = str(ws.cell(r, 11).value or '').strip()
    if not c2 and not c11:
        continue
    print(f"[{r:3d}] HS:{c9:8s} | EN:{c2[:25]:25s} | Model:{c3[:15]:15s} | VN:{c11[:50]}")
