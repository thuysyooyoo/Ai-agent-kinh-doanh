import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from test_calc import df_res

print("All 197 customers masked names check (non-empty):")
non_empty = df_res[df_res['Tên Khách Hàng'] != '']
print(f"Total with name: {len(non_empty)} / {len(df_res)}")
empty = df_res[df_res['Tên Khách Hàng'] == '']
print(f"Total empty name: {len(empty)}")
print("Empty customer codes:", empty['Mã Khách Hàng'].tolist())

print("\nCheck sample masked names:")
for idx, r in non_empty.head(30).iterrows():
    print(f"{r['Mã Khách Hàng']:6s}: {r['Tên Khách Hàng']}")
