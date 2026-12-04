import pandas as pd

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'

matches = []
for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        product = str(row.get('Tên sản phẩm, hàng hóa', ''))
        qcvn = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', ''))
        desc = str(row.get('Mô tả sản phẩm, hàng hóa', ''))
        ministry = str(row.get('Bộ ban ngành quản lý', ''))
        hs = str(row.get('Mã số HS', ''))
        
        all_text = f"{product} {qcvn} {desc}".lower()
        if 'ghế' in all_text or 'ghe' in all_text:
            matches.append({
                'sheet': sn,
                'product': product,
                'qcvn': qcvn,
                'hs': hs,
                'ministry': ministry,
                'desc': desc
            })

print(f"Total rows matching 'ghế': {len(matches)}")
for m in matches:
    print(f"\nSheet: {m['sheet']}")
    print(f"Sản phẩm: {m['product']}")
    print(f"QCVN/TCVN: {m['qcvn']}")
    print(f"Mã HS: {m['hs']}")
    print(f"Bộ quản lý: {m['ministry']}")
