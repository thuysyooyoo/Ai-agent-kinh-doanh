import pandas as pd
df = pd.read_excel(r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx', sheet_name='QCVN & TCVN liên quan')
with open(r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch\check_44_rows.txt', 'w', encoding='utf-8') as f:
    for idx in range(44):
        stt = df.iloc[idx]['STT']
        qcvn = df.iloc[idx]['Quy chuẩn (QCVN)']
        pham_vi = df.iloc[idx]['Phạm vi áp dụng chi tiết (QCVN)']
        loai_tru = df.iloc[idx]['Đối tượng / Trường hợp loại trừ (QCVN)']
        f.write(f"STT: {stt} | QCVN: {qcvn}\n")
        f.write(f"Pham vi: {pham_vi}\n")
        f.write(f"Loai tru: {loai_tru}\n")
        f.write("=" * 80 + "\n")
print("Done writing inspection data for 44 rows.")
