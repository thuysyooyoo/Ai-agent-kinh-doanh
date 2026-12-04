import re
import glob
import os
import shutil
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

# ==============================================================================
# ĐƯỜNG DẪN CÁC FILE ĐẦU VÀO VÀ ĐẦU RA
# ==============================================================================
DIR_DOWNLOADS = r'C:\Users\thuyn\Downloads'

file_don_kien = os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang20261109090629.xlsx')
file_don_kien_backup = os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang20261109090629_ORIGINAL_BACKUP.xlsx')
file_don_kien_capnhat = os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang20261109090629_CapNhat.xlsx')
file_doanh_thu = os.path.join(DIR_DOWNLOADS, r'DThu- chi phí.xlsx')

# Tự động lấy file theo dõi hợp đồng mới nhất (ưu tiên bản 20261102095228)
hd_candidates = sorted(glob.glob(os.path.join(DIR_DOWNLOADS, r'DSTHEODOIHOPDONGKHACHHANG*.xlsx')), reverse=True)
file_hop_dong = hd_candidates[0] if hd_candidates else os.path.join(DIR_DOWNLOADS, r'DSTHEODOIHOPDONGKHACHHANG20261102095228.xlsx')
print(f"-> Sử dụng file hợp đồng mới nhất: {file_hop_dong}")

# Tạo backup file gốc ngay nếu chưa có
if not os.path.exists(file_don_kien_backup):
    shutil.copyfile(file_don_kien, file_don_kien_backup)
    print(f"-> Đã tạo bản backup an toàn: {file_don_kien_backup}")

# File đầu ra cho mốc 2026-11-07 và 2026-11-09
out_csv_07 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-07.csv')
out_csv_capnhat_07 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-07_CapNhat.csv')
out_xlsx_07 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-07_CapNhat.xlsx')
out_xlsx_root_07 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-07.xlsx')

out_csv_09 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-09.csv')
out_csv_capnhat_09 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-09_CapNhat.csv')
out_xlsx_09 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-09_CapNhat.xlsx')
out_xlsx_root_09 = os.path.join(DIR_DOWNLOADS, r'Bang_Xep_Hang_Eureka_2026-11-09.xlsx')

# ==============================================================================
# 1. HÀM CHE TÊN KHÁCH HÀNG CHUẨN: CHE TOÀN BỘ TÊN RIÊNG/THƯƠNG HIỆU (> 50%)
#    TUYỆT ĐỐI KHÔNG ĐỂ LỘ TÊN CUỐI / TÊN THƯƠNG HIỆU CỐT LÕI (VD: MINHGIA -> M***)
# ==============================================================================
def clean_and_mask(name):
    if not name or str(name).strip() == '':
        return ''
    s = re.sub(r'\s+', ' ', str(name).strip())
    up = s.upper()
    prefix = ''
    brand = ''
    
    # 1. CÔNG TY TNHH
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

    # 2. CÔNG TY CỔ PHẦN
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

    # 3. HỘ KINH DOANH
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

    # Bỏ các ký tự đặc biệt đứng riêng lẻ như '-', '&', '+', '–', '—' ở đầu/cuối brand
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

# 2. Đọc file hợp đồng để ánh xạ tên khách hàng đã che
print("[1/5] Đang xử lý danh sách hợp đồng & che tên bảo mật chuẩn...")
df_hd = pd.read_excel(file_hop_dong, header=3)
df_hd['Mã KH hệ thống'] = df_hd['Mã KH hệ thống'].astype(str).str.strip()
df_hd['dt_hl'] = pd.to_datetime(df_hd['Ngày hiệu lực'], errors='coerce')
df_hd_sorted = df_hd.sort_values(by=['dt_hl'], ascending=False).drop_duplicates(subset=['Mã KH hệ thống'])

masked_map = {}
for _, r in df_hd_sorted.iterrows():
    masked_map[r['Mã KH hệ thống']] = clean_and_mask(r['Tên khách hàng'])
print(f"-> Đã tải {len(masked_map)} khách hàng từ hệ thống hợp đồng với quy tắc che tên mới.")

# ==============================================================================
# 2. ĐỌC DỮ LIỆU ĐƠN - KIỆN - KHÁCH & DOANH THU
# ==============================================================================
print("[2/5] Đang đọc và hợp nhất dữ liệu Đơn - Kiện - Khách - Doanh thu...")
df_d = pd.read_excel(file_don_kien, sheet_name='ĐƠN HÀNG', header=3)
df_d['dt_dathang'] = pd.to_datetime(df_d['Ngày đặt hàng xong'], errors='coerce')
df_d['dt_hoanthanh'] = pd.to_datetime(df_d['Ngày hoàn thành'], errors='coerce')

# Kết hợp các file kiện để tránh thiếu sót dữ liệu kiện nhập kho sớm
package_files = sorted(list(set(glob.glob(os.path.join(DIR_DOWNLOADS, r'DSkhach_don_kienhang2026*.xlsx')))))
pkg_dfs = []
for f in package_files:
    try:
        df_tmp = pd.read_excel(f, sheet_name='KIỆN HÀNG', header=3)
        pkg_dfs.append(df_tmp)
    except Exception:
        pass
all_pkgs = pd.concat(pkg_dfs, ignore_index=True)
all_pkgs['Kiện hàng'] = all_pkgs['Kiện hàng'].astype(str).str.strip()
all_pkgs['Đơn hàng'] = all_pkgs['Đơn hàng'].astype(str).str.strip()
all_pkgs = all_pkgs.drop_duplicates(subset=['Kiện hàng'])
all_pkgs['Tổng cân(KG)'] = pd.to_numeric(all_pkgs['Tổng cân(KG)'], errors='coerce').fillna(0)
all_pkgs['Tổng khối(M3)'] = pd.to_numeric(all_pkgs['Tổng khối(M3)'], errors='coerce').fillna(0)

# Doanh thu tính VIP từ file "DThu- chi phí.xlsx"
df_rev = pd.read_excel(file_doanh_thu, sheet_name='Doanh thu ĐƠN (VIP)', header=3)
df_rev['Mã đơn'] = df_rev['Mã đơn'].astype(str).str.strip()
df_rev['Doanh thu (tính VIP)'] = pd.to_numeric(df_rev['Doanh thu (tính VIP)'], errors='coerce').fillna(0)

# Khách hàng VIP info
df_c1 = pd.read_excel(file_don_kien, sheet_name='KHÁCH HÀNG ĐANG SDDV', header=3)
df_c2 = pd.read_excel(file_don_kien, sheet_name='KHÁCH HÀNG MỚI SDDV', header=3)
df_c = pd.concat([df_c1, df_c2], ignore_index=True).drop_duplicates(subset=['Mã khách'])
df_c['Mã khách'] = df_c['Mã khách'].astype(str).str.strip()

def format_vip(v):
    if pd.isna(v) or str(v).strip() == '': return 'BASIC'
    v_str = str(v).strip().upper()
    if v_str in ['PRO', 'PREMIUM', 'ELITE']: return f'VIP {v_str}'
    return v_str
df_c['VIP_fmt'] = df_c['VIP'].apply(format_vip)
vip_map = dict(zip(df_c['Mã khách'], df_c['VIP_fmt']))

# ==============================================================================
# 3. LẬP BẢNG XẾP HẠNG CUSTOMER AWARDS (LOẠI TRỪ F771-2698, A481-1321, 38 ĐƠN I987, VÀ TOÀN BỘ ĐƠN J984, J852, J582)
#    Quy định chuẩn:
#    - Đơn mở (đặt hàng xong): từ 01/10/2026
#    - Đơn hoàn thành: đến 07/11/2026 (từ 01/10/2026 đến 07/11/2026 23:59:59)
#    - Trừ các đơn đã loại bỏ: F771-2698, A481-1321, 38 đơn của I987
#    - Trừ toàn bộ đơn của khách J984, J852, J582 theo chỉ đạo ngày 09/11/2026
# ==============================================================================
print("[3/5] Đang tính toán Bảng Xếp Hạng Customer Awards (Hoàn thành đến 07/11/2026)...")

raw_i987 = '170,169,154,167,166,168,171,185,186,187,184,178,181,183,180,155, 172,177,182,173,190,209,210,203,208,189,204,202,206,205,194,200,201,192,195,196,207,198'
exclude_i987 = [f'I987-{n.strip()}' for n in raw_i987.split(',') if n.strip()]

EXCLUDED_ORDERS = ['F771-2698', 'A481-1321'] + exclude_i987
EXCLUDED_CUST_PREFIXES = ('J984-', 'J852-', 'J582-')

mask_bxh = (
    (df_d['dt_dathang'] >= '2026-10-01') &
    (df_d['Trạng thái đơn'].astype(str).str.contains('Hoàn thành', case=False, na=False)) &
    (df_d['dt_hoanthanh'] >= '2026-10-01') & (df_d['dt_hoanthanh'] <= '2026-11-07 23:59:59') &
    (~df_d['Đơn hàng'].astype(str).str.strip().isin(EXCLUDED_ORDERS)) &
    (~df_d['Đơn hàng'].astype(str).str.strip().str.startswith(EXCLUDED_CUST_PREFIXES))
)
df_bxh_orders = df_d[mask_bxh].copy()
bxh_orders = df_bxh_orders['Đơn hàng'].astype(str).str.strip().tolist()
print(f"-> Số đơn hàng hợp lệ (mở từ 1/10 và hoàn thành đến 7/11): {len(bxh_orders)}")

# Gom kiện cho các đơn BXH
pkgs_bxh = all_pkgs[all_pkgs['Đơn hàng'].isin(bxh_orders)].copy()
pkg_bxh_agg = pkgs_bxh.groupby('Đơn hàng').agg(
    pkg_count=('Kiện hàng', 'count'),
    total_kg=('Tổng cân(KG)', 'sum'),
    total_m3=('Tổng khối(M3)', 'sum')
).reset_index()

# Gom doanh thu cho các đơn BXH
rev_bxh = df_rev[df_rev['Mã đơn'].isin(bxh_orders)].copy()
rev_bxh_agg = rev_bxh.groupby('Mã đơn')['Doanh thu (tính VIP)'].sum().reset_index()
rev_bxh_agg.rename(columns={'Mã đơn': 'Đơn hàng', 'Doanh thu (tính VIP)': 'Phi_DV'}, inplace=True)

# Gom theo khách hàng
df_all_bxh = pd.DataFrame({'Đơn hàng': bxh_orders})
df_all_bxh['Mã KH'] = df_all_bxh['Đơn hàng'].apply(lambda x: x.split('-')[0].strip())
df_all_bxh = df_all_bxh.merge(pkg_bxh_agg, on='Đơn hàng', how='left')
df_all_bxh = df_all_bxh.merge(rev_bxh_agg, on='Đơn hàng', how='left')

cust_bxh_rows = []
for cust, grp in df_all_bxh.groupby('Mã KH'):
    order_count = len(grp)
    vip_tier = vip_map.get(cust, 'BASIC')
    has_pkgs = grp['pkg_count'].sum() > 0
    cust_kg = grp['total_kg'].sum() if has_pkgs else None
    cust_m3 = grp['total_m3'].sum() if has_pkgs else None
    if cust_kg is not None and cust_kg <= 0: cust_kg = None
    if cust_m3 is not None and cust_m3 <= 0: cust_m3 = None
    
    fee = grp['Phi_DV'].sum()
    if fee == 0: fee = None
    
    cust_bxh_rows.append({
        'Mã Khách Hàng': cust,
        'Tên Khách Hàng': masked_map.get(cust, ''),
        'Hạng VIP': vip_tier,
        'Tổng Đơn': order_count,
        'Tải Trọng (Kg)': cust_kg,
        'Thể Tích (M³)': cust_m3,
        'Phí Dịch Vụ (VNĐ)': fee,
        'is_new': cust in df_c2['Mã khách'].values
    })

df_bxh = pd.DataFrame(cust_bxh_rows)
df_bxh['sort_fee'] = df_bxh['Phí Dịch Vụ (VNĐ)'].fillna(-1e15)
df_bxh['sort_kg'] = df_bxh['Tải Trọng (Kg)'].fillna(-1)
df_bxh['sort_m3'] = df_bxh['Thể Tích (M³)'].fillna(-1)
df_bxh = df_bxh.sort_values(by=['sort_fee', 'Tổng Đơn', 'sort_kg', 'sort_m3'], ascending=[False, False, False, False]).reset_index(drop=True)
df_bxh['Hạng'] = df_bxh.index + 1

# Thuật toán phân bổ giải thưởng "Mỗi người chỉ được 1 giải lớn nhất"
awards_dict = {}

# 1. Top 3 Toàn Diện
if len(df_bxh) >= 1: awards_dict[df_bxh.loc[0, 'Mã Khách Hàng']] = 'Laptop Surface 35Tr'
if len(df_bxh) >= 2: awards_dict[df_bxh.loc[1, 'Mã Khách Hàng']] = 'iPad Air M3 20Tr'
if len(df_bxh) >= 3: awards_dict[df_bxh.loc[2, 'Mã Khách Hàng']] = 'Máy Lọc Dyson 10Tr'

assigned_custs = set(awards_dict.keys())

# 2. Kỷ Lục Thể Tích (M3): Khách cao nhất ngoài Top 3
rem_m3 = df_bxh[~df_bxh['Mã Khách Hàng'].isin(assigned_custs)].sort_values(by=['sort_m3', 'sort_fee'], ascending=[False, False])
if not rem_m3.empty and rem_m3.iloc[0]['sort_m3'] > 0:
    c_m3 = rem_m3.iloc[0]['Mã Khách Hàng']
    awards_dict[c_m3] = 'Kỷ Lục Thể Tích (M³)'
    assigned_custs.add(c_m3)

# 3. Kỷ Lục Tải Trọng (Kg): Khách cao nhất ngoài Top 3 và khách đã nhận giải
rem_kg = df_bxh[~df_bxh['Mã Khách Hàng'].isin(assigned_custs)].sort_values(by=['sort_kg', 'sort_fee'], ascending=[False, False])
if not rem_kg.empty and rem_kg.iloc[0]['sort_kg'] > 0:
    c_kg = rem_kg.iloc[0]['Mã Khách Hàng']
    awards_dict[c_kg] = 'Kỷ Lục Tải Trọng (Kg)'
    assigned_custs.add(c_kg)

# 4. Khách Hàng Mới Tiêu Biểu: Ưu tiên khách trong sheet KHÁCH HÀNG MỚI SDDV có phí dịch vụ cao nhất ngoài các khách đã nhận giải
rem_new = df_bxh[(~df_bxh['Mã Khách Hàng'].isin(assigned_custs)) & (df_bxh['is_new'])].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if rem_new.empty:
    rem_new = df_bxh[(~df_bxh['Mã Khách Hàng'].isin(assigned_custs)) & (df_bxh['Mã Khách Hàng'].str.startswith('K'))].sort_values(by=['sort_fee', 'Tổng Đơn'], ascending=[False, False])
if not rem_new.empty and rem_new.iloc[0]['sort_fee'] > 0:
    c_new = rem_new.iloc[0]['Mã Khách Hàng']
    awards_dict[c_new] = 'Khách Hàng Mới Tiêu Biểu'
    assigned_custs.add(c_new)

# 5. Kỷ Lục Số Đơn: Số đơn hoàn thành nhiều nhất (> 1 đơn) ngoài các khách đã nhận giải
rem_ord = df_bxh[~df_bxh['Mã Khách Hàng'].isin(assigned_custs)].sort_values(by=['Tổng Đơn', 'sort_fee'], ascending=[False, False])
if not rem_ord.empty and rem_ord.iloc[0]['Tổng Đơn'] > 1:
    c_ord = rem_ord.iloc[0]['Mã Khách Hàng']
    awards_dict[c_ord] = 'Kỷ Lục Số Đơn'
    assigned_custs.add(c_ord)

# 6. Các danh hiệu thi đua còn lại (Chuẩn hóa: Chỉ ghi quà cho 7 khách hàng đạt giải, còn lại để trống)
bxh_awards = []
for _, r in df_bxh.iterrows():
    c = r['Mã Khách Hàng']
    if c in awards_dict:
        bxh_awards.append(awards_dict[c])
    else:
        bxh_awards.append('')

df_bxh['Quà Tạm Tính'] = bxh_awards

# Định dạng 9 cột chuẩn
bxh_cols = ['Hạng', 'Tên Khách Hàng', 'Mã Khách Hàng', 'Hạng VIP', 'Tổng Đơn', 'Tải Trọng (Kg)', 'Thể Tích (M³)', 'Phí Dịch Vụ (VNĐ)', 'Quà Tạm Tính']
df_bxh = df_bxh[bxh_cols]

# Chuẩn bị dữ liệu CSV
def fmt_kg_csv(val):
    if pd.isna(val) or val is None: return ""
    v = float(val)
    if round(v, 2) == round(v): return str(int(round(v)))
    return f"{v:.2f}".rstrip('0').rstrip('.')

def fmt_m3_csv(val):
    if pd.isna(val) or val is None: return ""
    return f"{float(val):.4f}".rstrip('0').rstrip('.')

def fmt_fee_csv(val):
    if pd.isna(val) or val is None: return ""
    return str(int(round(float(val))))

csv_lines = [','.join(bxh_cols)]
for _, row in df_bxh.iterrows():
    c_hang = str(row['Hạng'])
    c_ten = f'"{row["Tên Khách Hàng"]}"' if row["Tên Khách Hàng"] else '""'
    c_ma = str(row['Mã Khách Hàng'])
    c_vip = str(row['Hạng VIP'])
    c_don = str(row['Tổng Đơn'])
    c_kg = fmt_kg_csv(row['Tải Trọng (Kg)'])
    c_m3 = fmt_m3_csv(row['Thể Tích (M³)'])
    c_fee = fmt_fee_csv(row['Phí Dịch Vụ (VNĐ)'])
    c_qua = f'"{row["Quà Tạm Tính"]}"' if row["Quà Tạm Tính"] else ''
    csv_lines.append(f'{c_hang},{c_ten},{c_ma},{c_vip},{c_don},{c_kg},{c_m3},{c_fee},{c_qua}')

csv_content = ('\r\n'.join(csv_lines) + '\r\n').encode('utf-8-sig')

# Ghi file CSV duy nhất theo yêu cầu ("để csv là đc rồi")
for target_csv in [out_csv_07, out_csv_capnhat_07]:
    try:
        with open(target_csv, 'wb') as f:
            f.write(csv_content)
        print(f"-> Đã xuất file CSV Leaderboard: {os.path.basename(target_csv)} ({len(df_bxh)} khách hàng)")
    except Exception as e:
        print(f"-> Lưu ý không thể ghi {target_csv}: {e}")

# ==============================================================================
# 4. THÊM SHEET "TỔNG HỢP KH ĐẶT HÀNG" VÀO FILE GỐC (LOẠI TRỪ NGOẠI LỆ)
# ==============================================================================
print("[4/5] Đang xử lý Sheet TỔNG HỢP KH ĐẶT HÀNG vào file gốc...")

df_d_all_q4 = df_d[
    (df_d['dt_dathang'] >= '2026-10-01') & (df_d['dt_dathang'] <= '2026-12-31 23:59:59') &
    (~df_d['Đơn hàng'].astype(str).str.strip().isin(EXCLUDED_ORDERS)) &
    (~df_d['Đơn hàng'].astype(str).str.strip().str.startswith(EXCLUDED_CUST_PREFIXES))
].copy()
df_d_all_q4['Mã KH'] = df_d_all_q4['Đơn hàng'].astype(str).str.split('-').str[0].str.strip()
# Đơn hoàn thành tính đến 07/11/2026 để khớp chính xác với kỳ chốt
df_d_all_q4['Is_HoanThanh'] = (
    df_d_all_q4['Trạng thái đơn'].astype(str).str.contains('Hoàn thành', case=False, na=False) &
    (df_d_all_q4['dt_hoanthanh'] >= '2026-10-01') &
    (df_d_all_q4['dt_hoanthanh'] <= '2026-11-07 23:59:59')
)

order_all_agg = df_d_all_q4.groupby('Mã KH').agg(
    tong_don=('Đơn hàng', 'count'),
    don_hoan_thanh=('Is_HoanThanh', 'sum'),
    ngay_dat_dau=('dt_dathang', 'min'),
    ngay_dat_cuoi=('dt_dathang', 'max')
).reset_index()
order_all_agg['don_dang_xu_ly'] = order_all_agg['tong_don'] - order_all_agg['don_hoan_thanh']

df_k_all = all_pkgs[all_pkgs['Đơn hàng'].isin(df_d_all_q4['Đơn hàng'])].copy()
df_k_all['Mã KH'] = df_k_all['Đơn hàng'].apply(lambda x: x.split('-')[0].strip())

pkg_all_agg = df_k_all.groupby('Mã KH').agg(
    tong_kien=('Kiện hàng', 'count'),
    tong_can=('Tổng cân(KG)', 'sum'),
    tong_khoi=('Tổng khối(M3)', 'sum')
).reset_index()

summary_all = order_all_agg.merge(pkg_all_agg, on='Mã KH', how='left')
summary_all['tong_kien'] = summary_all['tong_kien'].fillna(0).astype(int)
summary_all['tong_can'] = summary_all['tong_can'].fillna(0)
summary_all['tong_khoi'] = summary_all['tong_khoi'].fillna(0)
summary_all = summary_all.merge(df_c, left_on='Mã KH', right_on='Mã khách', how='left')

summary_all['Tên khách hàng'] = summary_all['Mã KH'].apply(lambda x: masked_map.get(x, ''))
summary_all['Loại khách'] = summary_all['Mã KH'].apply(lambda x: 'Khách mới' if str(x) in df_c2['Mã khách'].values else 'Đang sử dụng DV')

summary_all = summary_all.sort_values(by=['tong_don', 'tong_can', 'tong_khoi'], ascending=[False, False, False]).reset_index(drop=True)
summary_all['#'] = summary_all.index + 1

wb_orig = openpyxl.load_workbook(file_don_kien_backup)
sheet_name = 'TỔNG HỢP KH ĐẶT HÀNG'
if sheet_name in wb_orig.sheetnames:
    del wb_orig[sheet_name]

ws_all = wb_orig.create_sheet(title=sheet_name, index=0)
ws_all.views.sheetView[0].showGridLines = True
ws_all.cell(row=1, column=1, value="DANH SÁCH TỔNG HỢP KHÁCH HÀNG CÓ ĐƠN ĐẶT HÀNG Q4/2026 (01/10/2026 - 31/12/2026)").font = Font(name="Calibri", size=14, bold=True, color="1F4E79")
ws_all.cell(row=2, column=1, value="CẬP NHẬT ĐỊNH KỲ ĐẾN 07/11/2026 (KỲ BÁO CÁO 09/11/2026)").font = Font(name="Calibri", size=10, italic=True, color="595959")

all_headers = [
    '#', 'Mã khách', 'Tên khách hàng', 'Hạng VIP', 'Loại khách', 'Đối tượng',
    'Sale hiện tại', 'Đơn vị', 'Tổng đơn đặt', 'Đơn hoàn thành',
    'Đơn đang xử lý', 'Tổng số kiện', 'Tổng cân(KG)', 'Tổng khối(M3)',
    'Ngày đặt đầu', 'Ngày đặt gần nhất', 'Trạng thái'
]

header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
thin_border = Border(left=Side(style='thin', color='D9D9D9'), right=Side(style='thin', color='D9D9D9'), top=Side(style='thin', color='D9D9D9'), bottom=Side(style='thin', color='D9D9D9'))

ws_all.row_dimensions[1].height = 28
ws_all.row_dimensions[2].height = 18
ws_all.row_dimensions[3].height = 10
ws_all.row_dimensions[4].height = 26

for c, h in enumerate(all_headers, 1):
    cell = ws_all.cell(row=4, column=c, value=h)
    cell.fill = header_fill; cell.font = header_font; cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for idx, r in summary_all.iterrows():
    rn = idx + 5
    ws_all.row_dimensions[rn].height = 20
    dt_dau = r['ngay_dat_dau'].strftime('%d/%m/%Y %H:%M') if pd.notna(r['ngay_dat_dau']) else ''
    dt_cuoi = r['ngay_dat_cuoi'].strftime('%d/%m/%Y %H:%M') if pd.notna(r['ngay_dat_cuoi']) else ''
    rdata = [
        int(r['#']), r['Mã KH'], r['Tên khách hàng'], r['VIP_fmt'], r['Loại khách'],
        r['Đối tượng'] if pd.notna(r['Đối tượng']) else '',
        r['Sale hiện tại'] if pd.notna(r['Sale hiện tại']) else '',
        r['Đơn vị'] if pd.notna(r['Đơn vị']) else '',
        int(r['tong_don']), int(r['don_hoan_thanh']), int(r['don_dang_xu_ly']), int(r['tong_kien']),
        round(r['tong_can'], 2), round(r['tong_khoi'], 4), dt_dau, dt_cuoi,
        r['Trạng thái'] if pd.notna(r['Trạng thái']) else ''
    ]
    alt_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid") if idx % 2 == 1 else None
    for c, v in enumerate(rdata, 1):
        cell = ws_all.cell(row=rn, column=c, value=v)
        cell.font = Font(name="Calibri", size=10)
        cell.border = thin_border
        if alt_fill: cell.fill = alt_fill
        if c in [1, 2, 4, 5, 15, 16]: cell.alignment = Alignment(horizontal="center", vertical="center")
        elif c in [9, 10, 11, 12]: cell.alignment = Alignment(horizontal="right", vertical="center"); cell.number_format = '#,##0'
        elif c == 13: cell.alignment = Alignment(horizontal="right", vertical="center"); cell.number_format = '#,##0.00'
        elif c == 14: cell.alignment = Alignment(horizontal="right", vertical="center"); cell.number_format = '#,##0.000'
        else: cell.alignment = Alignment(horizontal="left", vertical="center")

tot_rn = len(summary_all) + 5
ws_all.row_dimensions[tot_rn].height = 24
ws_all.cell(row=tot_rn, column=2, value="TỔNG CỘNG").font = Font(name="Calibri", size=11, bold=True, color="1F4E79")
ws_all.cell(row=tot_rn, column=2).alignment = Alignment(horizontal="center", vertical="center")
total_fill = PatternFill(start_color="E9EEF4", end_color="E9EEF4", fill_type="solid")
for c in range(1, len(all_headers) + 1):
    cell = ws_all.cell(row=tot_rn, column=c)
    cell.fill = total_fill; cell.font = Font(name="Calibri", size=11, bold=True, color="1F4E79")
    if c in [9, 10, 11, 12]:
        cl = get_column_letter(c)
        cell.value = f"=SUM({cl}5:{cl}{tot_rn-1})"; cell.number_format = '#,##0'; cell.alignment = Alignment(horizontal="right", vertical="center")
    elif c == 13:
        cl = get_column_letter(c)
        cell.value = f"=SUM({cl}5:{cl}{tot_rn-1})"; cell.number_format = '#,##0.00'; cell.alignment = Alignment(horizontal="right", vertical="center")
    elif c == 14:
        cl = get_column_letter(c)
        cell.value = f"=SUM({cl}5:{cl}{tot_rn-1})"; cell.number_format = '#,##0.000'; cell.alignment = Alignment(horizontal="right", vertical="center")

ws_all.column_dimensions['A'].width = 6   # #
ws_all.column_dimensions['B'].width = 12  # Mã khách
ws_all.column_dimensions['C'].width = 38  # Tên khách hàng
ws_all.column_dimensions['D'].width = 14  # VIP
ws_all.column_dimensions['E'].width = 16  # Loại khách
ws_all.column_dimensions['F'].width = 28  # Đối tượng
ws_all.column_dimensions['G'].width = 22  # Sale hiện tại
ws_all.column_dimensions['H'].width = 24  # Đơn vị
ws_all.column_dimensions['I'].width = 14  # Tổng đơn đặt
ws_all.column_dimensions['J'].width = 15  # Đơn hoàn thành
ws_all.column_dimensions['K'].width = 15  # Đơn đang xử lý
ws_all.column_dimensions['L'].width = 14  # Tổng số kiện
ws_all.column_dimensions['M'].width = 16  # Tổng cân
ws_all.column_dimensions['N'].width = 16  # Tổng khối
ws_all.column_dimensions['O'].width = 18  # Ngày đặt đầu
ws_all.column_dimensions['P'].width = 18  # Ngày đặt cuối
ws_all.column_dimensions['Q'].width = 20  # Trạng thái

try:
    wb_orig.save(file_don_kien)
    print(f"-> Đã ghi đè thành công sheet '{sheet_name}' vào file gốc: {file_don_kien}")
except Exception as e:
    print(f"-> Lưu ý: File gốc {file_don_kien} đang mở trong Excel ({e}).")

try:
    wb_orig.save(file_don_kien_capnhat)
    print(f"-> Đã ghi thành công sheet '{sheet_name}' vào: {file_don_kien_capnhat} ({len(summary_all)} khách hàng)")
except Exception as e:
    print(f"-> Lưu ý: File {file_don_kien_capnhat} đang mở trong Excel ({e}).")

print("\n[5/5] HOÀN TẤT TOÀN BỘ QUY TRÌNH TÍNH TOÁN VÀ XUẤT BÁO CÁO!")
