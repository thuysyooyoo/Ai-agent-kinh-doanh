import os
import openpyxl
import pandas as pd

REF_DIR = r"D:\ERK\Quy định ở TQ"
FILE_LOSS = os.path.join(REF_DIR, "Danh mục mất thuế khi XK.xlsx")
FILE_DUAL = os.path.join(REF_DIR, "Danh_muc_hang_hoa_luong_dung_2026.xlsx")
FILE_LIC  = os.path.join(REF_DIR, "Danh mục hàng hóa quản lý theo giấy phép xuất khẩu (năm 2026).xlsx")
FILE_REBATE = os.path.join(REF_DIR, "Danh mục tỉ lệ hoàn thuế XK ở trung quốc - hiệu lực.xlsx")

def clean_code(val):
    if pd.isna(val) or val is None:
        return ''
    s = str(val).strip().replace('.', '')
    if s.endswith('.0'):
        s = s[:-2]
    return s

wb_items = openpyxl.load_workbook(r'C:\Users\thuyn\Downloads\Lọc xe nhanh.xlsx', data_only=True)
ws_items = wb_items.active

df1 = pd.read_excel(FILE_LOSS)
print(f"Loaded Loss Tax records: {len(df1)}")
tax_dict_8 = {clean_code(r['HS code 8 số']): (r['Thuế suất GTGT/VAT'], r['Thuế suất hoàn thuế xuất khẩu'], str(r['Tên hàng hóa tiếng Trung'] or '')) for _, r in df1.iterrows() if clean_code(r['HS code 8 số'])}
tax_dict_10 = {clean_code(r['Mã hàng hóa / HS code']): (r['Thuế suất GTGT/VAT'], r['Thuế suất hoàn thuế xuất khẩu'], str(r['Tên hàng hóa tiếng Trung'] or '')) for _, r in df1.iterrows() if clean_code(r['Mã hàng hóa / HS code'])}

df2 = pd.read_excel(FILE_DUAL, header=3)
print(f"Loaded Dual Use records: {len(df2)}")
dual_dict_hs = {}
for _, r in df2.iterrows():
    code = clean_code(r['Mã HS (Customs Code)'])
    if code:
        c_code = str(r['Mã kiểm soát (Control Code)']).strip() if pd.notna(r['Mã kiểm soát (Control Code)']) else ''
        note = str(r['Ghi chú / Dịch nghĩa mô tả']).strip() if pd.notna(r['Ghi chú / Dịch nghĩa mô tả']) else ''
        ref_name = str(r['Tên hàng tham khảo (参考商品名称)']).strip() if pd.notna(r['Tên hàng tham khảo (参考商品名称)']) else ''
        dual_dict_hs[code] = (c_code, note, ref_name)

df3 = pd.read_excel(FILE_LIC, header=1)
print(f"Loaded License records: {len(df3)}")
lic_dict_hs = {}
for _, r in df3.iterrows():
    code = clean_code(r['Mã HS (海关商品编号)'])
    if code:
        item_type = str(r['Loại hàng hóa (Dịch tiếng Việt)']).strip() if pd.notna(r['Loại hàng hóa (Dịch tiếng Việt)']) else ''
        item_name = str(r['Tên hàng hóa (Dịch tiếng Việt)']).strip() if pd.notna(r['Tên hàng hóa (Dịch tiếng Việt)']) else ''
        lic_dict_hs[code] = (item_type, item_name)

print("\n--- MATCHING ITEMS IN EXCEL ---")
for r in range(9, ws_items.max_row + 1):
    c2 = str(ws_items.cell(r, 2).value or '').strip()
    c9 = clean_code(ws_items.cell(r, 9).value)
    c11 = str(ws_items.cell(r, 11).value or '').strip()
    if not c2 and not c11:
        continue
    
    # Check matching
    loss_hits = []
    if c9 in tax_dict_10:
        loss_hits.append(f"10-digit exact: VAT {tax_dict_10[c9][0]}% - Rebate {tax_dict_10[c9][1]}% ({tax_dict_10[c9][2]})")
    elif c9 in tax_dict_8:
        loss_hits.append(f"8-digit exact: VAT {tax_dict_8[c9][0]}% - Rebate {tax_dict_8[c9][1]}% ({tax_dict_8[c9][2]})")
    elif len(c9) >= 6:
        for k_hs, val in tax_dict_8.items():
            if len(k_hs) >= 6 and c9[:6] == k_hs[:6]:
                loss_hits.append(f"6-digit prefix {k_hs}: VAT {val[0]}% - Rebate {val[1]}% ({val[2]})")
                break
                
    dual_hits = []
    for k_hs, val in dual_dict_hs.items():
        if c9 and (c9 == k_hs or (len(c9) >= 6 and len(k_hs) >= 6 and c9[:6] == k_hs[:6])):
            dual_hits.append(f"Dual {k_hs} [{val[0]}]: {val[1][:40]}")
            break
            
    lic_hits = []
    for k_hs, val in lic_dict_hs.items():
        if c9 and (c9 == k_hs or (len(c9) >= 6 and len(k_hs) >= 6 and c9[:6] == k_hs[:6])):
            lic_hits.append(f"License {k_hs} [{val[0]}]: {val[1]}")
            break
            
    if loss_hits or dual_hits or lic_hits:
        print(f"Row {r:3d} (HS {c9:10s} | {c2[:25]}):")
        if loss_hits: print("   LOSS TAX:", loss_hits)
        if dual_hits: print("   DUAL USE:", dual_hits)
        if lic_hits:  print("   LICENSE :", lic_hits)
