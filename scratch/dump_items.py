import openpyxl

wb = openpyxl.load_workbook(r'C:\Users\thuyn\Downloads\Lọc xe nhanh.xlsx', data_only=True)
ws = wb.active
items = []
for r in range(9, ws.max_row + 1):
    c2 = str(ws.cell(r, 2).value or '').strip()
    c3 = str(ws.cell(r, 3).value or '').strip()
    c9 = str(ws.cell(r, 9).value or '').strip()
    c11 = str(ws.cell(r, 11).value or '').strip()
    if c2 or c11:
        items.append({'row': r, 'name': c2, 'desc': c3, 'hs': c9, 'vn': c11})

print(f'Total valid items: {len(items)}')
with open('scratch/items_dump.txt', 'w', encoding='utf-8') as f:
    for it in items:
        f.write(f"Row {it['row']}: HS='{it['hs']}' | EN='{it['name']}' | Model='{it['desc']}' | VN='{it['vn']}'\n")
print('Dumped successfully.')
