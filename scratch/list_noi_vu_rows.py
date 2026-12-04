import pandas as pd

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet_name)
        mask = df.astype(str).apply(lambda x: x.str.contains("Nội vụ|BNV", case=False, na=False)).any(axis=1)
        matching = df[mask]
        print(f"\n=== MATCHING ROWS FOR BNV IN '{sheet_name}' (Count: {len(matching)}) ===")
        for idx, row in matching.iterrows():
            print(f"Row {idx+2}: STT={row.get('STT')}, Tên={row.get('Tên sản phẩm, hàng hóa') or row.get('Tên hàng hóa')}, QCVN={row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn') or row.get('Quy chuẩn')}, Thông tư={row.get('Thông tư tương ứng') or row.get('Thông tư')}")
except Exception as e:
    print("Error:", e)
