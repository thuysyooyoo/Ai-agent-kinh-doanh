import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
df = pd.read_excel(excel_path, sheet_name="QCVN & TCVN liên quan")

print(f"TỔNG SỐ QCVN TRONG SHEET 1: {len(df)}")
for idx, row in df.iterrows():
    stt = row.get("STT", idx + 1)
    code = row.get("Quy chuẩn (QCVN)")
    name = row.get("Tên Quy chuẩn (QCVN)")
    ministry = row.get("Bộ quản lý chuyên ngành")
    domain = row.get("Lĩnh vực quản lý")
    print(f"STT {stt:02d}: {code} | {name} | Bộ: {ministry} | Lĩnh vực: {domain}")
