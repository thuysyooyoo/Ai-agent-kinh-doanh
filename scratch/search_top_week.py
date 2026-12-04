import pandas as pd
import glob, os

f_don = r'C:\Users\thuyn\Downloads\DSkhach_don_kienhang20261109090629.xlsx'
f_rev = r'C:\Users\thuyn\Downloads\DThu- chi phí.xlsx'
f_hd = r'C:\Users\thuyn\Downloads\DSTHEODOIHOPDONGKHACHHANG20261102095228.xlsx'

df_d = pd.read_excel(f_don, sheet_name='ĐƠN HÀNG', header=3)
df_d['dt_hoanthanh'] = pd.to_datetime(df_d['Ngày hoàn thành'], errors='coerce')
df_d['dt_dathang'] = pd.to_datetime(df_d['Ngày đặt hàng xong'], errors='coerce')

mask = (
    (df_d['dt_hoanthanh'] >= '2026-11-01 00:00:00') &
    (df_d['dt_hoanthanh'] <= '2026-11-07 23:59:59') &
    (df_d['Trạng thái đơn'].astype(str).str.contains('Hoàn thành', case=False, na=False)) &
    (~df_d['Đơn hàng'].isin(['F771-2698', 'A481-1321']))
)
df_week = df_d[mask].copy()

df_rev = pd.read_excel(f_rev, sheet_name='Doanh thu ĐƠN (VIP)', header=3)
df_rev['Mã đơn'] = df_rev['Mã đơn'].astype(str).str.strip()
df_rev['Doanh thu (tính VIP)'] = pd.to_numeric(df_rev['Doanh thu (tính VIP)'], errors='coerce').fillna(0)

df_week['Đơn hàng'] = df_week['Đơn hàng'].astype(str).str.strip()
df_week = df_week.merge(df_rev[['Mã đơn', 'Doanh thu (tính VIP)']], left_on='Đơn hàng', right_on='Mã đơn', how='left')
df_week['Mã KH'] = df_week['Đơn hàng'].apply(lambda x: x.split('-')[0].strip())

# Packages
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

pkgs_week = all_pkgs[all_pkgs['Đơn hàng'].isin(df_week['Đơn hàng'])].copy()
pkg_agg = pkgs_week.groupby('Đơn hàng').agg(
    total_kg=('Tổng cân(KG)', 'sum'),
    total_m3=('Tổng khối(M3)', 'sum')
).reset_index()

df_week = df_week.merge(pkg_agg, on='Đơn hàng', how='left')

# Group by customer
cust_week = df_week.groupby('Mã KH').agg(
    so_don=('Đơn hàng', 'count'),
    tong_phi_dv=('Doanh thu (tính VIP)', 'sum'),
    tong_kg=('total_kg', 'sum'),
    tong_m3=('total_m3', 'sum'),
    ds_don=('Đơn hàng', lambda x: ', '.join(x))
).reset_index()

# Get customer names and VIP
df_c1 = pd.read_excel(f_don, sheet_name='KHÁCH HÀNG ĐANG SDDV', header=3)
df_c2 = pd.read_excel(f_don, sheet_name='KHÁCH HÀNG MỚI SDDV', header=3)
df_c = pd.concat([df_c1, df_c2], ignore_index=True).drop_duplicates(subset=['Mã khách'])
df_c['Mã khách'] = df_c['Mã khách'].astype(str).str.strip()

vip_map = dict(zip(df_c['Mã khách'], df_c['VIP'].fillna('BASIC')))
sale_map = dict(zip(df_c['Mã khách'], df_c['Sale hiện tại'].fillna('')))

cust_week['Hạng VIP'] = cust_week['Mã KH'].map(vip_map).fillna('BASIC')
cust_week['Sale'] = cust_week['Mã KH'].map(sale_map).fillna('')

# Get customer name from CSV already generated
df_bxh = pd.read_csv(r'C:\Users\thuyn\Downloads\Bang_Xep_Hang_Eureka_2026-11-07.csv', encoding='utf-8-sig')
name_map = dict(zip(df_bxh['Mã Khách Hàng'], df_bxh['Tên Khách Hàng'].fillna('')))
cust_week['Tên Khách Hàng'] = cust_week['Mã KH'].map(name_map).fillna('')

cust_week = cust_week.sort_values(by='tong_phi_dv', ascending=False).reset_index(drop=True)
cust_week['STT'] = cust_week.index + 1

print('=== TOP 1: KHÁCH HÀNG CAO NHẤT TUẦN 01/11 - 07/11/2026 ===')
top1 = cust_week.iloc[0]
print(f"Mã KH: {top1['Mã KH']}")
print(f"Tên KH: {top1['Tên Khách Hàng']}")
print(f"Hạng VIP: {top1['Hạng VIP']}")
print(f"Sale phụ trách: {top1['Sale']}")
print(f"Số đơn hoàn thành: {top1['so_don']}")
print(f"Tổng phí dịch vụ (VIP): {top1['tong_phi_dv']:,.0f} VNĐ")
print(f"Tổng cân: {top1['tong_kg']:,.2f} kg")
print(f"Tổng khối: {top1['tong_m3']:.4f} m3")
print(f"Mã đơn hàng: {top1['ds_don']}")

# Chi tiết đơn J978
print('\nChi tiết đơn hàng của J978:')
for idx, r in df_week[df_week['Mã KH'] == 'J978'].iterrows():
    print(f"  + Đơn: {r['Đơn hàng']} | Ngày đặt: {r['Ngày đặt hàng xong']} | Ngày hoàn thành: {r['Ngày hoàn thành']} | Phí DV: {r['Doanh thu (tính VIP)']:,.0f} đ | Cân: {r['total_kg']} kg | Khối: {r['total_m3']} m3")

print('\n=== BẢNG TOP 10 KHÁCH HÀNG HOÀN THÀNH CAO NHẤT TUẦN (01/11 - 07/11) ===')
for idx, r in cust_week.head(10).iterrows():
    print(f"#{r['STT']:2d} | {r['Mã KH']:6s} | {r['Tên Khách Hàng']:35s} | {r['Hạng VIP']:10s} | {r['so_don']:2d} đơn | {r['tong_kg']:>10,.1f} kg | {r['tong_m3']:>8.3f} m3 | {r['tong_phi_dv']:>14,.0f} đ")
