import pandas as pd

excel_1 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
df = pd.read_excel(excel_1, sheet_name='QCVN & TCVN liên quan')

print("=== CHECKING FOR MISSING OR EMPTY TCVN COLUMNS ===")
empty_tcvn_rows = []
for idx, row in df.iterrows():
    stt = row['STT']
    qcvn = row['Quy chuẩn (QCVN)']
    tcvn = row['Tiêu chuẩn liên quan (TCVN)']
    desc = row['Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn']
    
    # Check if null, empty, contains "đang cập nhật", "không có", or similar
    tcvn_str = str(tcvn).strip().lower()
    desc_str = str(desc).strip().lower()
    
    is_missing = False
    if pd.isna(tcvn) or tcvn_str == "" or "nan" == tcvn_str or "đang cập nhật" in tcvn_str or "không" in tcvn_str or "chưa có" in tcvn_str:
        is_missing = True
    if pd.isna(desc) or desc_str == "" or "nan" == desc_str or "đang cập nhật" in desc_str or "không" in desc_str or "chưa có" in desc_str:
        is_missing = True
        
    if is_missing:
        print(f"STT: {stt} | QCVN: {qcvn}")
        print(f"  TCVN: {tcvn}")
        print(f"  Desc: {desc}")
        print("-" * 50)
        empty_tcvn_rows.append(stt)

print(f"Total rows with potential missing/empty TCVN: {len(empty_tcvn_rows)}")
