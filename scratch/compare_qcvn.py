import pandas as pd
import re

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'
my_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

# Read my QCVN list
my_df = pd.read_excel(my_path, sheet_name='QCVN & TCVN liên quan')
my_qcvn_col = my_df['Quy chuẩn (QCVN)'].dropna().astype(str).tolist()

# Extract QCVN codes from my list
my_qcvn_set = set()
my_qcvn_full = {}
for code in my_qcvn_col:
    matches = re.findall(r'QCVN\s*[\d\-]+(?:[A-Za-z])?(?:\:\s*\d{4})?(?:/[A-ZĐa-zđ]+)?', code)
    for m in matches:
        num_match = re.search(r'QCVN\s*([\d\-]+[A-Za-z]?)', m)
        if num_match:
            num = num_match.group(1).strip()
            my_qcvn_set.add(num)
            my_qcvn_full[num] = m.strip()

print("=== MY QCVN CODES (normalized numbers) ===")
for c in sorted(my_qcvn_set, key=lambda x: (len(x), x)):
    print(f"  {c} -> {my_qcvn_full.get(c, '')}")
print(f"\nTotal my QCVNs: {len(my_qcvn_set)}")

# Read reference - both sheets
ref_qcvn_all = {}
ref_details = {}
for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        val = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', ''))
        if val == 'nan' or not val.strip():
            continue
        product_name = str(row.get('Tên sản phẩm, hàng hóa', ''))
        ministry = str(row.get('Bộ ban ngành quản lý', ''))
        
        matches = re.findall(r'QCVN\s*[\d\-]+(?:[A-Za-z])?(?:\:\s*\d{4})?(?:/[A-ZĐa-zđ]+)?', val)
        for m in matches:
            num_match = re.search(r'QCVN\s*([\d\-]+[A-Za-z]?)', m)
            if num_match:
                num = num_match.group(1).strip()
                if num not in ref_qcvn_all:
                    ref_qcvn_all[num] = m.strip()
                    ref_details[num] = {
                        'sheet': sn,
                        'product': product_name,
                        'ministry': ministry
                    }

print("\n=== UNIQUE QCVN CODES IN REFERENCE FILE ===")
for c in sorted(ref_qcvn_all.keys(), key=lambda x: (len(x), x)):
    info = ref_details[c]
    print(f"  {c} -> {ref_qcvn_all[c]} [{info['sheet']}] - {info['product'][:60]}")
print(f"\nTotal unique ref QCVNs: {len(ref_qcvn_all)}")

# Find missing
missing = set(ref_qcvn_all.keys()) - my_qcvn_set
print("\n" + "="*80)
print("=== MISSING QCVN (in reference but NOT in my list) ===")
print("="*80)
if missing:
    for c in sorted(missing, key=lambda x: (len(x), x)):
        info = ref_details[c]
        print(f"  THIEU: {ref_qcvn_all[c]}")
        print(f"         San pham: {info['product'][:80]}")
        print(f"         Sheet: {info['sheet']}")
        print(f"         Bo quan ly: {info['ministry']}")
        print()
else:
    print("  KHONG THIEU QCVN NAO!")

print(f"\nTotal MISSING: {len(missing)}")

# Also find what's in my list but not in reference
extra = my_qcvn_set - set(ref_qcvn_all.keys())
print(f"\n=== EXTRA QCVN (in my list but NOT in reference) ===")
for c in sorted(extra, key=lambda x: (len(x), x)):
    print(f"  EXTRA: {my_qcvn_full.get(c, c)}")
print(f"\nTotal EXTRA: {len(extra)}")
