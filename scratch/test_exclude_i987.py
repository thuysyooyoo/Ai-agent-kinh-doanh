import glob, re, os
import pandas as pd
import numpy as np

raw = '170,169,154,167,166,168,171,185,186,187,184,178,181,183,180,155, 172,177,182,173,190,209,210,203,208,189,204,202,206,205,194,200,201,192,195,196,207,198'
exclude_i987 = [f'I987-{n.strip()}' for n in raw.split(',') if n.strip()]
EXCLUDED_ORDERS = ['F771-2698', 'A481-1321'] + exclude_i987

f_don = r'C:\Users\thuyn\Downloads\DSkhach_don_kienhang20261109090629.xlsx'
f_rev = r'C:\Users\thuyn\Downloads\DThu- chi phí.xlsx'
f_hd = r'C:\Users\thuyn\Downloads\DSTHEODOIHOPDONGKHACHHANG20261102095228.xlsx'

# 1. Orders
df_d = pd.read_excel(f_don, sheet_name='ĐƠN HÀNG', header=3)
df_d['dt_dathang'] = pd.to_datetime(df_d['Ngày đặt hàng xong'], errors='coerce')
df_d['dt_hoanthanh'] = pd.to_datetime(df_d['Ngày hoàn thành'], errors='coerce')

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
package_files = sorted(list(set(glob.glob(r'C:\Users\thuyn\Downloads\DSkhach_don_kienhang2026*.xlsx'))))
pkg_dfs = []
for f in package_files:
    try:
        df_tmp = pd.read_excel(f, sheet_name='KIỆN HÀNG', header=3)
        pkg_dfs.append(df_tmp)
    except:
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

# 5. Names
df_bxh_old = pd.read_csv(r'C:\Users\thuyn\Downloads\Bang_Xep_Hang_Eureka_2026-11-07.csv', encoding='utf-8-sig')
name_map = dict(zip(df_bxh_old['Mã Khách Hàng'], df_bxh_old['Tên Khách Hàng'].fillna('')))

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
        'Tên Khách Hàng': name_map.get(cust, ''),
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
    print(f'-> Kỷ Lục Thể Tích: {c_m3}')

# 2. Kỷ Lục Tải Trọng (Kg)
rem_kg = df_res[~df_res['Mã Khách Hàng'].isin(assigned)].sort_values(by=['sort_kg', 'sort_fee'], ascending=[False, False])
if not rem_kg.empty and rem_kg.iloc[0]['sort_kg'] > 0:
    c_kg = rem_kg.iloc[0]['Mã Khách Hàng']
    awards[c_kg] = 'Kỷ Lục Tải Trọng (Kg)'
    assigned.add(c_kg)
    print(f'-> Kỷ Lục Tải Trọng: {c_kg}')

# 3. Khách Hàng Mới Tiêu Biểu
rem_new = df_res[(~df_res['Mã Khách Hàng'].isin(assigned)) & (df_res['is_new'])].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if rem_new.empty:
    rem_new = df_res[(~df_res['Mã Khách Hàng'].isin(assigned)) & (df_res['Mã Khách Hàng'].str.startswith('K'))].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if not rem_new.empty and rem_new.iloc[0]['sort_fee'] > 0:
    c_new = rem_new.iloc[0]['Mã Khách Hàng']
    awards[c_new] = 'Khách Hàng Mới Tiêu Biểu'
    assigned.add(c_new)
    print(f'-> Khách Hàng Mới Tiêu Biểu: {c_new}')

# 4. Kỷ Lục Số Đơn
rem_ord = df_res[~df_res['Mã Khách Hàng'].isin(assigned)].sort_values(by=['Tổng Đơn', 'sort_fee'], ascending=[False, False])
if not rem_ord.empty and rem_ord.iloc[0]['Tổng Đơn'] > 1:
    c_ord = rem_ord.iloc[0]['Mã Khách Hàng']
    awards[c_ord] = 'Kỷ Lục Số Đơn'
    assigned.add(c_ord)
    print(f'-> Kỷ Lục Số Đơn: {c_ord} (don = {rem_ord.iloc[0]["Tổng Đơn"]})')

# Thi đua còn lại
bxh_awards = []
for _, r in df_res.iterrows():
    c = r['Mã Khách Hàng']
    if c in awards:
        bxh_awards.append(awards[c])
    else:
        rank = r['Hạng']
        fee = r['Phí Dịch Vụ (VNĐ)']
        if rank <= 10 or (fee is not None and fee >= 10000000):
            bxh_awards.append('Bám đuổi Top 3')
        elif fee is not None and fee >= 3800000:
            bxh_awards.append('Cột mốc VIP+1')
        elif fee is not None and fee >= 2000000:
            bxh_awards.append('Bám đuổi Top 10')
        elif pd.isna(fee) or fee < 100000:
            bxh_awards.append('Khởi động 2026')
        else:
            bxh_awards.append('Đua mốc VIP PRO')

df_res['Quà Tạm Tính'] = bxh_awards

print('\nKiểm tra khách I987:')
print(df_res[df_res['Mã Khách Hàng'] == 'I987'][['Hạng', 'Mã Khách Hàng', 'Tên Khách Hàng', 'Tổng Đơn', 'Tải Trọng (Kg)', 'Thể Tích (M³)', 'Phí Dịch Vụ (VNĐ)', 'Quà Tạm Tính']])

print('\nKiểm tra khách nhận Kỷ Lục Số Đơn:')
special_prizes = ['Laptop Surface 35Tr', 'iPad Air M3 20Tr', 'Máy Lọc Dyson 10Tr', 'Kỷ Lục Thể Tích (M³)', 'Kỷ Lục Tải Trọng (Kg)', 'Khách Hàng Mới Tiêu Biểu', 'Kỷ Lục Số Đơn']
print(df_res[df_res['Quà Tạm Tính'].isin(special_prizes)][['Hạng', 'Mã Khách Hàng', 'Tên Khách Hàng', 'Hạng VIP', 'Tổng Đơn', 'Tải Trọng (Kg)', 'Thể Tích (M³)', 'Phí Dịch Vụ (VNĐ)', 'Quà Tạm Tính']])
