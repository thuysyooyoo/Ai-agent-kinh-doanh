import pandas as pd
import re

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'

qcvn_bca = set()
qcvn_bgtvt = set()
qcvn_btttt_telecom = set()

# Read both sheets
for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        val = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', '')).strip()
        product = str(row.get('Tên sản phẩm, hàng hóa', '')).strip()
        ministry = str(row.get('Bộ ban ngành quản lý', '')).strip()

        if not val or val == 'nan':
            continue

        # Extract all QCVN codes
        matches = re.findall(r'QCVN\s*[\d\-]+(?:[A-Za-z])?(?:\:\d{4})?(?:/[A-ZĐa-zđ]+)?', val)
        for m in matches:
            clean_code = m.strip()
            # Remove trailing numbers like (1), (2)... if glued
            clean_code = re.sub(r'\s*\(\d+\)$', '', clean_code)
            
            if 'BCA' in clean_code or 'Bộ Công an' in ministry:
                qcvn_bca.add(clean_code)
            elif 'BGTVT' in clean_code or 'Bộ Giao thông' in ministry:
                qcvn_bgtvt.add(clean_code)
            elif 'BTTTT' in clean_code:
                keywords = ['trạm gốc', 'radar', 'hàng hải', 'tàu', 'cứu nạn', 'EPIRB', 'AIS', 
                           'DSC', 'VHF', 'MF', 'HF', 'UHF', 'phát hình', 'truyền thanh',
                           'lặp', 'khuếch đại', 'vi ba', 'nghiệp dư', 'Radiotelex',
                           'DVB', 'điều khiển từ xa', 'LPWAN', 'âm thanh không dây',
                           'DECT', 'đa công nghệ', 'băng tần 6', 'băng tần 60',
                           'trạm mặt đất', 'vệ tinh']
                if any(k in product.lower() for k in keywords):
                    qcvn_btttt_telecom.add(clean_code)

print("=== QCVN BỘ CÔNG AN (PCCC) ===")
for c in sorted(qcvn_bca):
    print(" ", c)

print("\n=== QCVN BỘ GIAO THÔNG VẬN TẢI (XE CƠ GIỚI) ===")
for c in sorted(qcvn_bgtvt):
    print(" ", c)

print("\n=== QCVN BỘ TTTT (VIỄN THÔNG CHUYÊN SÂU) ===")
for c in sorted(qcvn_btttt_telecom):
    print(" ", c)

total_unique = len(qcvn_bca | qcvn_bgtvt | qcvn_btttt_telecom)
print(f"\nTOTAL UNIQUE QCVNs TO PROCESS: {total_unique}")
