import pandas as pd

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        # Check rows around 1910 to 1940
        num_rows = len(df)
        print(f"\n--- Checking tail of '{sheet_name}' (rows {num_rows-20} to {num_rows}) ---")
        tail_df = df.iloc[max(0, num_rows-30):]
        for idx, row in tail_df.iterrows():
            print(f"Row {idx+2}:")
            for col, val in row.to_dict().items():
                if pd.notna(val):
                    print(f"  {col}: {str(val)[:200]}")
except Exception as e:
    print("Error:", e)
