import pandas as pd
import re

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'
my_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

# Read my QCVN list
my_df = pd.read_excel(my_path, sheet_name='QCVN & TCVN liên quan')
my_qcvn_col = my_df['Quy chuẩn (QCVN)'].dropna().astype(str).tolist()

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

# Read reference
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

missing = set(ref_qcvn_all.keys()) - my_qcvn_set

# Group missing by ministry
missing_by_ministry = {}
for c in missing:
    info = ref_details[c]
    ministry = info['ministry']
    if ministry not in missing_by_ministry:
        missing_by_ministry[ministry] = []
    missing_by_ministry[ministry].append({
        'num': c,
        'full_code': ref_qcvn_all[c],
        'product': info['product'],
        'sheet': info['sheet']
    })

# Write report
report = []
report.append("=" * 90)
report.append("BÁO CÁO RÀ SOÁT QCVN: SO SÁNH DANH SÁCH HIỆN TẠI vs DANH MỤC HÀNG HÓA RỦI RO")
report.append("=" * 90)
report.append(f"\nTổng QCVN trong danh sách hiện tại: {len(my_qcvn_set)}")
report.append(f"Tổng QCVN duy nhất trong file tham chiếu (Rủi ro cao + Rủi ro trung bình): {len(ref_qcvn_all)}")
report.append(f"Tổng QCVN THIẾU: {len(missing)}")
report.append("")

for ministry in sorted(missing_by_ministry.keys()):
    items = missing_by_ministry[ministry]
    items.sort(key=lambda x: x['full_code'])
    report.append(f"\n{'='*80}")
    report.append(f"BỘ QUẢN LÝ: {ministry} ({len(items)} QCVN thiếu)")
    report.append(f"{'='*80}")
    for item in items:
        risk_label = "RỦI RO CAO" if item['sheet'] == 'Rủi ro cao' else "RỦI RO TB"
        report.append(f"  [{risk_label}] {item['full_code']}")
        report.append(f"            Sản phẩm: {item['product'][:100]}")

output_path = r'C:\Users\thuyn\Downloads\BAO_CAO_RA_SOAT_QCVN_THIEU.txt'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report))

print('\n'.join(report))
print(f"\n\nĐã lưu báo cáo tại: {output_path}")
