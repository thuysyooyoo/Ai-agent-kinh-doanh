import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
df2 = pd.read_excel(excel_path, sheet_name="Nguồn tài liệu tham khảo")

print("--- SHEET: Nguồn tài liệu tham khảo ---")
for idx, row in df2.iterrows():
    print(f"{row['Chỉ mục']}: {row['Tài liệu tham khảo']}")
