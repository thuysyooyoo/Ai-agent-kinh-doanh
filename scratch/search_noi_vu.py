import pandas as pd

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        # Scan all columns for "Nội vụ" or "BNV"
        mask = df.astype(str).apply(lambda x: x.str.contains("Nội vụ|BNV", case=False, na=False)).any(axis=1)
        matching = df[mask]
        if len(matching) > 0:
            print(f"\n--- Matches in '{sheet_name}' (count: {len(matching)}) ---")
            for idx, row in matching.iterrows():
                print(f"Row {idx+2}:")
                for col, val in row.to_dict().items():
                    if pd.notna(val):
                        print(f"  {col}: {val}")
        else:
            print(f"\nNo matches in '{sheet_name}' for Ministry of Home Affairs.")
except Exception as e:
    print("Error:", e)
