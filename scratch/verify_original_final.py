import openpyxl

path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
try:
    wb = openpyxl.load_workbook(path, read_only=True)
    for name in wb.sheetnames:
        ws = wb[name]
        print(f"Sheet '{name}': {ws.max_row} rows (including header)")
except Exception as e:
    print("Error:", e)
