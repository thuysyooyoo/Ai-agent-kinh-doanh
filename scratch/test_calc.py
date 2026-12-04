import glob, re, os
import pandas as pd
import numpy as np

DIR_DOWNLOADS = r'C:\Users\thuyn\Downloads'
f_don = os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang20261109090629.xlsx')
f_rev = os.path.join(DIR_DOWNLOADS, r'DThu- chi phí.xlsx')
f_hd = os.path.join(DIR_DOWNLOADS, r'DSTHEODOIHOPDONGKHACHHANG20261102095228.xlsx')

# 1. Orders
df_d = pd.read_excel(f_don, sheet_name='ĐƠN HÀNG', header=3)
df_d['dt_dathang'] = pd.to_datetime(df_d['Ngày đặt hàng xong'], errors='coerce')
df_d['dt_hoanthanh'] = pd.to_datetime(df_d['Ngày hoàn thành'], errors='coerce')

EXCLUDED_ORDERS = ['F771-2698', 'A481-1321']

mask_bxh = (
    (df_d['dt_dathang'] >= '2026-10-01') & 
    (df_d['Trạng thái đơn'].astype(str).str.contains('Hoàn thành', case=False, na=False)) &
    (df_d['dt_hoanthanh'] >= '2026-10-01') & (df_d['dt_hoanthanh'] <= '2026-11-07 23:59:59') &
    (~df_d['Đơn hàng'].astype(str).str.strip().isin(EXCLUDED_ORDERS))
)
df_bxh_orders = df_d[mask_bxh].copy()
bxh_orders = set(df_bxh_orders['Đơn hàng'].astype(str).str.strip())
print(f'Total completed orders for BXH: {len(bxh_orders)}')

# 2. Packages
package_files = sorted(list(set(glob.glob(os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang2026*.xlsx')))))
pkg_dfs = []
for f in package_files:
    try:
        df_tmp = pd.read_excel(f, sheet_name='KIỆN HÀNG', header=3)
        pkg_dfs.append(df_tmp)
    except Exception as e:
        pass
all_pkgs = pd.concat(pkg_dfs, ignore_index=True)
all_pkgs['Kiện hàng'] = all_pkgs['Kiện hàng'].astype(str).str.strip()
all_pkgs['Đơn hàng'] = all_pkgs['Đơn hàng'].astype(str).str.strip()
all_pkgs = all_pkgs.drop_duplicates(subset=['Kiện hàng'])
all_pkgs['Tổng cân(KG)'] = pd.to_numeric(all_pkgs['Tổng cân(KG)'], errors='coerce').fillna(0)
all_pkgs['Tổng khối(M3)'] = pd.to_numeric(all_pkgs['Tổng khối(M3)'], errors='coerce').fillna(0)

pkgs_bxh = all_pkgs[all_pkgs['Đơn hàng'].isin(bxh_orders)].copy()
pkg_agg = pkgs_bxh.groupby('Đơn hàng').agg(
    pkg_count=('Kiện hàng', 'count'),
    total_kg=('Tổng cân(KG)', 'sum'),
    total_m3=('Tổng khối(M3)', 'sum')
).reset_index()

# 3. Revenue
df_rev = pd.read_excel(f_rev, sheet_name='Doanh thu ĐƠN (VIP)', header=3)
df_rev['Mã đơn'] = df_rev['Mã đơn'].astype(str).str.strip()
rev_bxh = df_rev[df_rev['Mã đơn'].isin(bxh_orders)].copy()
rev_bxh['Doanh thu (tính VIP)'] = pd.to_numeric(rev_bxh['Doanh thu (tính VIP)'], errors='coerce').fillna(0)
rev_agg = rev_bxh.groupby('Mã đơn')['Doanh thu (tính VIP)'].sum().reset_index()
rev_agg.rename(columns={'Mã đơn': 'Đơn hàng', 'Doanh thu (tính VIP)': 'Phi_DV'}, inplace=True)

# 4. VIP info
df_c1 = pd.read_excel(f_don, sheet_name='KHÁCH HÀNG ĐANG SDDV', header=3)
df_c2 = pd.read_excel(f_don, sheet_name='KHÁCH HÀNG MỚI SDDV', header=3)
df_c = pd.concat([df_c1, df_c2], ignore_index=True).drop_duplicates(subset=['Mã khách'])
df_c['Mã khách'] = df_c['Mã khách'].astype(str).str.strip()

def format_vip(v):
    if pd.isna(v) or str(v).strip() == '': return 'BASIC'
    v_str = str(v).strip().upper()
    if v_str in ['PRO', 'PREMIUM', 'ELITE']: return f'VIP {v_str}'
    return v_str
df_c['VIP_fmt'] = df_c['VIP'].apply(format_vip)
vip_map = dict(zip(df_c['Mã khách'], df_c['VIP_fmt']))

# 5. Masked Name
def clean_and_mask(name):
    if not name or str(name).strip() == '':
        return ''
    s = re.sub(r'\s+', ' ', str(name).strip())
    up = s.upper()
    prefix = ''
    brand = ''
    
    if up.startswith('CÔNG TY TNHH') or up.startswith('CTY TNHH') or up.startswith('TNHH'):
        prefix = 'Công ty TNHH'
        brand_raw = re.sub(r'^(CÔNG TY TNHH|CTY TNHH|TNHH)\s*(MTV|MỘT THÀNH VIÊN|1TV)?\s*', '', s, flags=re.I).strip()
        patterns = [
            (r'^(PHÁT TRIỂN\s+)?(THƯƠNG MẠI|TM)\s*(VÀ|&|\+|-)?\s*(SẢN XUẤT|SX)\s*', 'Công ty TNHH TM & SX'),
            (r'^(SẢN XUẤT|SX)\s*(VÀ|&|\+|-)?\s*(THƯƠNG MẠI|TM|DỊCH VỤ THƯƠNG MẠI|DV TM)\s*', 'Công ty TNHH SX & TM'),
            (r'^(THƯƠNG MẠI|TM)\s*(VÀ|&|\+|-)?\s*(DỊCH VỤ|DV)\s*', 'Công ty TNHH TM & DV'),
            (r'^(XUẤT NHẬP KHẨU|XNK)\s*(VÀ|&|\+|-)?\s*(KỸ THUẬT|KT)\s*', 'Công ty TNHH XNK & KT'),
            (r'^(XUẤT NHẬP KHẨU|XNK)\s*(VÀ|&|\+|-)?\s*(THƯƠNG MẠI|TM)\s*', 'Công ty TNHH XNK & TM'),
            (r'^(XUẤT NHẬP KHẨU|XNK)\s*', 'Công ty TNHH XNK'),
            (r'^(ĐẦU TƯ|ĐT)\s*(VÀ|&|\+|-)?\s*(XÂY DỰNG|XD)\s*', 'Công ty TNHH ĐT & XD'),
            (r'^(ĐẦU TƯ|ĐT)\s*(VÀ|&|\+|-)?\s*(THƯƠNG MẠI|TM)\s*', 'Công ty TNHH ĐT & TM'),
            (r'^(ĐẦU TƯ|ĐT)\s*(VÀ|&|\+|-)?\s*(PHÁT TRIỂN|PT)\s*', 'Công ty TNHH ĐT & PT'),
            (r'^XÂY LẮP ĐIỆN\s*', 'Công ty TNHH Xây Lắp Điện'),
            (r'^CÔNG NGHỆ\s*', 'Công ty TNHH Công Nghệ'),
            (r'^MÁY MÓC\s*', 'Công ty TNHH Máy Móc'),
            (r'^(THƯƠNG MẠI|TM)\s*', 'Công ty TNHH TM'),
            (r'^(SẢN XUẤT|SX)\s*', 'Công ty TNHH SX'),
        ]
        for pat, p_name in patterns:
            if re.search(pat, brand_raw, flags=re.I):
                prefix = p_name
                brand_raw = re.sub(pat, '', brand_raw, flags=re.I).strip()
                break
        brand = brand_raw
    elif up.startswith('CÔNG TY CỔ PHẦN') or up.startswith('CÔNG TY CP') or up.startswith('CTY CP') or up.startswith('CP'):
        prefix = 'Công ty CP'
        brand_raw = re.sub(r'^(CÔNG TY CỔ PHẦN|CÔNG TY CP|CTY CP|CP)\s*', '', s, flags=re.I).strip()
        patterns = [
            (r'^TẬP ĐOÀN\s*(ĐẦU TƯ|ĐT)?\s*(VÀ|&|\+|-)?\s*(XÂY DỰNG|XD)\s*', 'Công ty CP Tập Đoàn ĐT & XD'),
            (r'^TẬP ĐOÀN\s*', 'Công ty CP Tập Đoàn'),
            (r'^(SẢN XUẤT|SX)\s*(VÀ|&|\+|-)?\s*(THƯƠNG MẠI|TM)\s*', 'Công ty CP SX & TM'),
            (r'^(THƯƠNG MẠI|TM)\s*(VÀ|&|\+|-)?\s*(DỊCH VỤ|DV)\s*', 'Công ty CP TM & DV'),
            (r'^(THƯƠNG MẠI|TM)\s*(VÀ|&|\+|-)?\s*(SẢN XUẤT|SX)\s*', 'Công ty CP TM & SX'),
            (r'^(ĐẦU TƯ|ĐT)\s*(VÀ|&|\+|-)?\s*(XÂY DỰNG|XD)\s*', 'Công ty CP ĐT & XD'),
            (r'^(ĐẦU TƯ|ĐT)\s*(VÀ|&|\+|-)?\s*(THƯƠNG MẠI|TM)\s*', 'Công ty CP ĐT & TM'),
            (r'^(CÔNG NGHỆ)\s*', 'Công ty CP Công Nghệ'),
            (r'^(THƯƠNG MẠI|TM)\s*', 'Công ty CP TM'),
            (r'^(SẢN XUẤT|SX)\s*', 'Công ty CP SX'),
        ]
        for pat, p_name in patterns:
            if re.search(pat, brand_raw, flags=re.I):
                prefix = p_name
                brand_raw = re.sub(pat, '', brand_raw, flags=re.I).strip()
                break
        brand = brand_raw
    elif up.startswith('HỘ KINH DOANH') or up.startswith('HỘ KD') or up.startswith('HKD'):
        prefix = 'Hộ KD'
        brand_raw = re.sub(r'^(HỘ KINH DOANH|HỘ KD|HKD)\s*', '', s, flags=re.I).strip()
        if re.search(r'^(CƠ SỞ|CS)\s*', brand_raw, flags=re.I):
            prefix = 'Hộ KD Cơ Sở'
            brand_raw = re.sub(r'^(CƠ SỞ|CS)\s*', '', brand_raw, flags=re.I).strip()
        elif re.search(r'^(CỬA HÀNG|CH)\s*', brand_raw, flags=re.I):
            prefix = 'Hộ KD Cửa Hàng'
            brand_raw = re.sub(r'^(CỬA HÀNG|CH)\s*', '', brand_raw, flags=re.I).strip()
        brand = brand_raw
    else:
        prefix = ''
        brand = s

    brand = re.sub(r'^[\s\-&+/–—]+|[\s\-&+/–—]+$', '', brand).strip()
    b_words = brand.split()
    if not b_words:
        return prefix
        
    masked_parts = []
    for w in b_words:
        if w.isdigit():
            masked_parts.append(w)
        elif re.match(r'^[\W_]+$', w):
            continue
        else:
            m = re.search(r'[A-Za-zÀ-ỹĐđ]', w)
            if m:
                first_char = m.group(0).upper()
                masked_parts.append(f'{first_char}***')
            elif len(w) > 0:
                masked_parts.append(f'{w[0]}***')
                
    masked_b = ' '.join(masked_parts)
    if prefix:
        return f'{prefix} {masked_b}'
    return masked_b

df_hd = pd.read_excel(f_hd, header=3)
df_hd['Mã KH hệ thống'] = df_hd['Mã KH hệ thống'].astype(str).str.strip()
df_hd_sorted = df_hd.drop_duplicates(subset=['Mã KH hệ thống'])
masked_map = {}
for _, r in df_hd_sorted.iterrows():
    masked_map[r['Mã KH hệ thống']] = clean_and_mask(r['Tên khách hàng'])

# 6. Merge per customer
df_all = pd.DataFrame({'Đơn hàng': list(bxh_orders)})
df_all['Mã KH'] = df_all['Đơn hàng'].apply(lambda x: x.split('-')[0].strip())
df_all = df_all.merge(pkg_agg, on='Đơn hàng', how='left')
df_all = df_all.merge(rev_agg, on='Đơn hàng', how='left')

cust_rows = []
for cust, grp in df_all.groupby('Mã KH'):
    order_count = len(grp)
    vip_tier = vip_map.get(cust, 'BASIC')
    has_pkgs = grp['pkg_count'].sum() > 0
    cust_kg = grp['total_kg'].sum() if has_pkgs else None
    cust_m3 = grp['total_m3'].sum() if has_pkgs else None
    if cust_kg is not None and cust_kg <= 0: cust_kg = None
    if cust_m3 is not None and cust_m3 <= 0: cust_m3 = None
    fee = grp['Phi_DV'].sum()
    if fee == 0: fee = None
    cust_rows.append({
        'Mã Khách Hàng': cust,
        'Tên Khách Hàng': masked_map.get(cust, ''),
        'Hạng VIP': vip_tier,
        'Tổng Đơn': order_count,
        'Tải Trọng (Kg)': cust_kg,
        'Thể Tích (M³)': cust_m3,
        'Phí Dịch Vụ (VNĐ)': fee,
        'is_new': cust in df_c2['Mã khách'].values
    })

df_res = pd.DataFrame(cust_rows)
df_res['sort_fee'] = df_res['Phí Dịch Vụ (VNĐ)'].fillna(-1e15)
df_res['sort_kg'] = df_res['Tải Trọng (Kg)'].fillna(-1)
df_res['sort_m3'] = df_res['Thể Tích (M³)'].fillna(-1)
df_res = df_res.sort_values(by=['sort_fee', 'Tổng Đơn', 'sort_kg', 'sort_m3'], ascending=[False, False, False, False]).reset_index(drop=True)
df_res['Hạng'] = df_res.index + 1
print(f'Total customers on BXH: {len(df_res)}')

awards = {}
if len(df_res) >= 1: awards[df_res.loc[0, 'Mã Khách Hàng']] = 'Laptop Surface 35Tr'
if len(df_res) >= 2: awards[df_res.loc[1, 'Mã Khách Hàng']] = 'iPad Air M3 20Tr'
if len(df_res) >= 3: awards[df_res.loc[2, 'Mã Khách Hàng']] = 'Máy Lọc Dyson 10Tr'

assigned = set(awards.keys())

# 1. Kỷ Lục Thể Tích (M3)
rem_m3 = df_res[~df_res['Mã Khách Hàng'].isin(assigned)].sort_values(by=['sort_m3', 'sort_fee'], ascending=[False, False])
if not rem_m3.empty and rem_m3.iloc[0]['sort_m3'] > 0:
    c_m3 = rem_m3.iloc[0]['Mã Khách Hàng']
    awards[c_m3] = 'Kỷ Lục Thể Tích (M³)'
    assigned.add(c_m3)
    print(f'-> Kỷ Lục Thể Tích: {c_m3} (m3 = {rem_m3.iloc[0]["Thể Tích (M³)"]})')

# 2. Kỷ Lục Tải Trọng (Kg)
rem_kg = df_res[~df_res['Mã Khách Hàng'].isin(assigned)].sort_values(by=['sort_kg', 'sort_fee'], ascending=[False, False])
if not rem_kg.empty and rem_kg.iloc[0]['sort_kg'] > 0:
    c_kg = rem_kg.iloc[0]['Mã Khách Hàng']
    awards[c_kg] = 'Kỷ Lục Tải Trọng (Kg)'
    assigned.add(c_kg)
    print(f'-> Kỷ Lục Tải Trọng: {c_kg} (kg = {rem_kg.iloc[0]["Tải Trọng (Kg)"]})')

# 3. Khách Hàng Mới Tiêu Biểu
rem_new = df_res[(~df_res['Mã Khách Hàng'].isin(assigned)) & (df_res['is_new'])].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if rem_new.empty:
    rem_new = df_res[(~df_res['Mã Khách Hàng'].isin(assigned)) & (df_res['Mã Khách Hàng'].str.startswith('K'))].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if not rem_new.empty and rem_new.iloc[0]['sort_fee'] > 0:
    c_new = rem_new.iloc[0]['Mã Khách Hàng']
    awards[c_new] = 'Khách Hàng Mới Tiêu Biểu'
    assigned.add(c_new)
    print(f'-> Khách Hàng Mới Tiêu Biểu: {c_new} (fee = {rem_new.iloc[0]["Phí Dịch Vụ (VNĐ)"]})')

# 4. Kỷ Lục Số Đơn
rem_ord = df_res[~df_res['Mã Khách Hàng'].isin(assigned)].sort_values(by=['Tổng Đơn', 'sort_fee'], ascending=[False, False])
if not rem_ord.empty and rem_ord.iloc[0]['Tổng Đơn'] > 1:
    c_ord = rem_ord.iloc[0]['Mã Khách Hàng']
    awards[c_ord] = 'Kỷ Lục Số Đơn'
    assigned.add(c_ord)
    print(f'-> Kỷ Lục Số Đơn: {c_ord} (don = {rem_ord.iloc[0]["Tổng Đơn"]})')

print('\nTop 20 KH dẫn đầu:')
for i in range(min(20, len(df_res))):
    r = df_res.iloc[i]
    c = r['Mã Khách Hàng']
    aw = awards.get(c, 'Bám đuổi Top 3' if r['Hạng'] <= 10 or (r['Phí Dịch Vụ (VNĐ)'] or 0) >= 1e7 else ('Cột mốc VIP+1' if (r['Phí Dịch Vụ (VNĐ)'] or 0) >= 3.8e6 else ('Bám đuổi Top 10' if (r['Phí Dịch Vụ (VNĐ)'] or 0) >= 2e6 else 'Đua mốc VIP PRO')))
    fee_str = f"{r['Phí Dịch Vụ (VNĐ)']:,.0f}" if pd.notna(r['Phí Dịch Vụ (VNĐ)']) else "0"
    kg_str = f"{r['Tải Trọng (Kg)']:.1f}" if pd.notna(r['Tải Trọng (Kg)']) else "-"
    m3_str = f"{r['Thể Tích (M³)']:.3f}" if pd.notna(r['Thể Tích (M³)']) else "-"
    print(f"#{r['Hạng']:2d} | {c:6s} | {r['Tên Khách Hàng']:30s} | {r['Hạng VIP']:11s} | {r['Tổng Đơn']:2d} don | {kg_str:>8s} kg | {m3_str:>7s} m3 | {fee_str:>12s} d | {aw}")
