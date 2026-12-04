import pandas as pd

my_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
df = pd.read_excel(my_path, sheet_name='QCVN & TCVN liên quan')
print("COLUMNS:")
for i, col in enumerate(df.columns):
    print(f"Col {i+1}: {repr(col)}")

print("\n=== ROWS 44 to 55 ===")
print(df.iloc[43:55].to_string())
