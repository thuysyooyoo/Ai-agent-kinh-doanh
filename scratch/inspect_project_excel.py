import pandas as pd
excel_path = r"D:\AI AGENT THUY\AI agent Kinh doanh\reports\Danh_sach_Van_ban_Phap_luat_XNK.xlsx"

df = pd.read_excel(excel_path, sheet_name='Sheet1')
print("Columns:", df.columns.tolist())
pd.set_option('display.max_columns', None)
pd.set_option('display.max_colwidth', None)
print(df.head(10))
