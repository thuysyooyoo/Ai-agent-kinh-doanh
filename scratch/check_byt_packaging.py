import pandas as pd

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        mask = df.astype(str).apply(lambda x: x.str.contains("12-1|12-2|12-3|QCVN 12", case=False, na=False)).any(axis=1)
        matching = df[mask]
        if len(matching) > 0:
            print(f"\n--- Matches in '{sheet_name}' ---")
            for idx, row in matching.iterrows():
                print(f"Row {idx+2}:")
                print(f"  Tên sản phẩm: {row.get('Tên sản phẩm, hàng hóa') or row.get('Tên hàng hóa')}")
                print(f"  Quy chuẩn: {row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn') or row.get('Quy chuẩn')}")
except Exception as e:
    print("Error:", e)
