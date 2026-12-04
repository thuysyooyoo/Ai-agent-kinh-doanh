import openpyxl

original_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
try:
    wb = openpyxl.load_workbook(original_path, read_only=True)
    print("Sheets in original excel:", wb.sheetnames)
except Exception as e:
    print("Error:", e)
