import pandas as pd
excel_path = r"D:\AI AGENT THUY\AI agent Kinh doanh\knowledge\customs_rules\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    xl = pd.ExcelFile(excel_path)
    print("Sheets in DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx:", xl.sheet_names)
    for sheet in xl.sheet_names:
        df = pd.read_excel(excel_path, sheet_name=sheet)
        print(f"\n--- SHEET: {sheet} ---")
        print("Columns:", df.columns.tolist())
        print(df.head(5))
except Exception as e:
    print("Error reading file:", e)
