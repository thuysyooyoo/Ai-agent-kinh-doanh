import openpyxl
import pandas as pd

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        print(f"--- Sheet: {sheet_name} ---")
        df = pd.read_excel(path, sheet_name=sheet_name)
        print("Columns:", df.columns.tolist())
        print(df.head(5))
        # Search for any cells containing "QCVN" or "TCVN" or "quy chuẩn" or "tiêu chuẩn"
        # We can scan the dataframe and print non-null values that mention QCVN or TCVN
        qcvn_found = set()
        for col in df.columns:
            matches = df[df[col].astype(str).str.contains("QCVN|TCVN", case=False, na=False)][col].unique()
            if len(matches) > 0:
                print(f"Matches in column '{col}':", matches[:10])
except Exception as e:
    print("Error:", e)
