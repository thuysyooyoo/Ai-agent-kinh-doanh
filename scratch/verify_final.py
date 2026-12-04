import pandas as pd
excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

try:
    xl = pd.ExcelFile(excel_path)
    for sheet in xl.sheet_names:
        df = pd.read_excel(excel_path, sheet_name=sheet)
        print(f"Sheet '{sheet}': {len(df)} rows, columns: {df.columns.tolist()[:3]}")
except Exception as e:
    print("Error:", e)
