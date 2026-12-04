import openpyxl
import pandas as pd
import json

excel_path = r"C:\Users\thuyn\Downloads\Danh mục hàng hóa bị kiểm soát EPR và mức đóng góp tài chính.xlsx"
wb = openpyxl.load_workbook(excel_path, data_only=True)
sheet = wb['Table 1']

headers = [sheet.cell(1, c).value for c in range(1, sheet.max_column + 1) if sheet.cell(1, c).value is not None]
items = []

for r in range(2, sheet.max_row + 1):
    vals = [sheet.cell(r, c).value for c in range(1, len(headers) + 1)]
    if any(vals):
        row_dict = dict(zip(headers, vals))
        items.append(row_dict)

print(f"Loaded {len(items)} items from Excel.")
for i, it in enumerate(items, 1):
    pl = it.get('Phụ lục danh mục', '')
    grp = it.get('Nhóm sản phẩm, bao bì', '')
    desc = it.get('Mô tả hàng hóa', '')
    dvt = it.get('Đơn vị V', '')
    r_val = it.get('Tỉ lệ tái chế bắt buộc R (%)', '')
    fs = it.get('Mức đóng góp \nFs (VND đóng góp)', '')
    ct = it.get('Công thức', '')
    date = it.get('Thời điểm áp dụng', '')
    print(f"{i:02d}. [{pl}] [{grp}] {desc} | ĐVT: {dvt} | R: {r_val}% | Fs: {fs} | CT: {ct} | Hiệu lực: {date}")
