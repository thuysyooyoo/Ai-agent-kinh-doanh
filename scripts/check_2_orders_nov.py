import pandas as pd
import os
import re

DIR_DOWNLOADS = r'C:\Users\thuyn\Downloads'
file_don_kien = os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang20261109090629.xlsx')
file_hop_dong = os.path.join(DIR_DOWNLOADS, r'DSTHEODOIHOPDONGKHACHHANG20261102095228.xlsx')

# Load name map
df_hd = pd.read_excel(file_hop_dong, header=3)
df_hd['Mã KH hệ thống'] = df_hd['Mã KH hệ thống'].astype(str).str.strip()
df_hd['dt_hl'] = pd.to_datetime(df_hd['Ngày hiệu lực'], errors='coerce')
df_hd_sorted = df_hd.sort_values(by=['dt_hl'], ascending=False).drop_duplicates(subset=['Mã KH hệ thống'])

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
    elif up.startswith('HỘ KINH DOANH') or up.startswith('HKD') or up.startswith('HỘ KD'):
        prefix = 'Hộ KD'
        brand = re.sub(r'^(HỘ KINH DOANH|HKD|HỘ KD)\s*', '', s, flags=re.I).strip()
    else:
        prefix = ''
        brand = s

    words = brand.split()
    masked_words = []
    for w in words:
        if re.match(r'^\d+$', w):
            masked_words.append(w)
        elif len(w) <= 2:
            masked_words.append(w[0] + '***')
        else:
            masked_words.append(w[0] + '***')
    masked_b = ' '.join(masked_words)
    if prefix:
        return f'{prefix} {masked_b}'
    return masked_b

name_map = {}
for _, r in df_hd_sorted.iterrows():
    name_map[r['Mã KH hệ thống']] = clean_and_mask(r['Tên khách hàng'])

# Customer info
df_c1 = pd.read_excel(file_don_kien, sheet_name='KHÁCH HÀNG ĐANG SDDV', header=3)
df_c2 = pd.read_excel(file_don_kien, sheet_name='KHÁCH HÀNG MỚI SDDV', header=3)
df_c = pd.concat([df_c1, df_c2], ignore_index=True).drop_duplicates(subset=['Mã khách'])
df_c['Mã khách'] = df_c['Mã khách'].astype(str).str.strip()
vip_map = dict(zip(df_c['Mã khách'], df_c['VIP']))
sale_map = dict(zip(df_c['Mã khách'], df_c['Sale hiện tại']))

# Đơn hàng
df_d = pd.read_excel(file_don_kien, sheet_name='ĐƠN HÀNG', header=3)
df_d['dt_dathang'] = pd.to_datetime(df_d['Ngày đặt hàng xong'], errors='coerce')
df_d['customer_code'] = df_d['Đơn hàng'].astype(str).str.split('-').str[0].str.strip()
df_d['order_id'] = df_d['Đơn hàng'].astype(str).str.strip()

# Exclusions
excluded_orders = {'F771-2698', 'A481-1321'}
i987_nums = {'170','169','154','167','166','168','171','185','186','187','184','178','181','183','180','155', '172','177','182','173','190','209','210','203','208','189','204','202','206','205','194','200','201','192','195','196','207','198'}
for n in i987_nums:
    excluded_orders.add(f'I987-{n}')

df_d = df_d[~df_d['order_id'].isin(excluded_orders)]
df_d = df_d[~df_d['customer_code'].isin(['J984', 'J852', 'J582'])]

# Filter 1/11 to 20/11
mask_nov = (df_d['dt_dathang'] >= '2026-11-01') & (df_d['dt_dathang'] <= '2026-11-20 23:59:59')
df_nov = df_d[mask_nov].copy()

# Group by customer
grp = df_nov.groupby('customer_code')
summary = []
for cid, g in grp:
    orders = g['order_id'].tolist()
    statuses = g['Trạng thái đơn'].tolist()
    dates = g['dt_dathang'].dt.strftime('%d/%m/%Y').tolist()
    orders_detail = [f'{o} ({s})' for o, s in zip(orders, statuses)]
    summary.append({
        'Mã KH': cid,
        'Tên KH': name_map.get(cid, ''),
        'Hạng VIP': vip_map.get(cid, 'VIP STANDARD'),
        'Sale hiện tại': sale_map.get(cid, g['Sale hiện tại'].iloc[0] if 'Sale hiện tại' in g.columns else ''),
        'Số đơn': len(orders),
        'Mã các đơn': ', '.join(orders),
        'Chi tiết đơn': '; '.join(orders_detail),
        'Ngày đặt': ', '.join(dates)
    })

df_sum = pd.DataFrame(summary)

exact_2 = df_sum[df_sum['Số đơn'] == 2].copy().reset_index(drop=True)

print(f"TOTAL EXACT 2: {len(exact_2)}")
for i, r in exact_2.iterrows():
    name = r['Tên KH'] if r['Tên KH'] else '(Chưa có tên trong HĐ)'
    print(f"{i+1:2d}. [{r['Mã KH']}] {name} | VIP: {r['Hạng VIP']} | Sale: {r['Sale hiện tại']} | Đơn: {r['Mã các đơn']}")

print("\n" + "="*80 + "\n")
gt_2 = df_sum[df_sum['Số đơn'] > 2].sort_values(by='Số đơn', ascending=False).reset_index(drop=True)
print(f"TOTAL MORE THAN 2 (>= 3): {len(gt_2)}")
for i, r in gt_2.iterrows():
    name = r['Tên KH'] if r['Tên KH'] else '(Chưa có tên trong HĐ)'
    print(f"{i+1:2d}. [{r['Mã KH']}] {name} ({r['Số đơn']} đơn) | VIP: {r['Hạng VIP']} | Sale: {r['Sale hiện tại']} | Đơn: {r['Mã các đơn']}")
