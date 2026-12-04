import pandas as pd

excel_path = r"D:\AI AGENT THUY\AI agent Kinh doanh\knowledge\customs_rules\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

for sheet in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(excel_path, sheet_name=sheet)
    print(f"\n=== UNIQUE STANDARDS IN SHEET '{sheet}' ===")
    unique_std = df['Quy chuẩn kỹ thuật/Tiêu chuẩn'].dropna().unique()
    for s in sorted(list(unique_std)):
        print("-", s)
