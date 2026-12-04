import pandas as pd
import re

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

targets = ["QCVN 2:2021/BKHCN", "QCVN 3:2019/BKHCN", "QCVN 19:2025/BKHCN", "QCVN 20:2019/BKHCN", "QCVN 12-4", "QCVN 12-"]

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        # Add column for Row Number
        df['Row_Num'] = range(2, len(df) + 2)
        
        # Check matching rows
        for target in targets:
            # We want to search for target pattern in all stringified row values
            mask = df.astype(str).apply(lambda x: x.str.contains(target, case=False, na=False)).any(axis=1)
            matching_rows = df[mask]
            if len(matching_rows) > 0:
                print(f"\n=== MATCHES FOR '{target}' IN '{sheet_name}' ===")
                # Print relevant columns: Tên hàng, HS, QCVN, v.v.
                # Let's print the entire row data for the first 3 matches
                for idx, row in matching_rows.head(3).iterrows():
                    print(f"Row {row['Row_Num']}:")
                    for col, val in row.to_dict().items():
                        if pd.notna(val) and col != 'Row_Num':
                            print(f"  {col}: {str(val)[:200]}")
except Exception as e:
    print("Error:", e)
