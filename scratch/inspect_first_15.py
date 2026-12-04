import pandas as pd
df = pd.read_excel(r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx', sheet_name='QCVN & TCVN liên quan')
for idx in range(15):
    stt = df.iloc[idx]['STT']
    qcvn = df.iloc[idx]['Quy chuẩn (QCVN)']
    pham_vi = df.iloc[idx]['Phạm vi áp dụng chi tiết (QCVN)']
    loai_tru = df.iloc[idx]['Đối tượng / Trường hợp loại trừ (QCVN)']
    print(f"STT: {stt} | QCVN: {qcvn}")
    print(f"  Pham vi: {pham_vi}")
    print(f"  Loai tru: {loai_tru}")
    print("-" * 50)
