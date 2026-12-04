import pandas as pd
import re

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'

# Read reference - both sheets, extract all rows for target ministries/categories
target_categories = {
    'BGTVT': [],      # Bộ Giao thông vận tải - Xe cơ giới
    'BCA': [],        # Bộ Công an - PCCC  
    'BTTTT_TELECOM': [] # Bộ TTTT - Viễn thông chuyên sâu (trạm gốc, radar, hàng hải)
}

for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        val = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', ''))
        if val == 'nan' or not val.strip():
            continue
        product_name = str(row.get('Tên sản phẩm, hàng hóa', '')).strip()
        ministry = str(row.get('Bộ ban ngành quản lý', '')).strip()
        hs_code = str(row.get('Mã số HS', '')).strip()
        description = str(row.get('Mô tả sản phẩm, hàng hóa', '')).strip()
        requirement = str(row.get('Yêu cầu quản lý chất lượng tương ứng', '')).strip()
        thongtu = str(row.get('Thông tư tương ứng', '')).strip()
        stt = str(row.get('STT', '')).strip()
        
        # Extract QCVN codes
        qcvn_matches = re.findall(r'QCVN\s*[\d\-]+(?:[A-Za-z])?(?:\:\s*\d{4})?(?:/[A-ZĐa-zđ]+)?', val)
        
        if not qcvn_matches:
            continue
            
        full_code = val.strip()
        
        entry = {
            'stt': stt,
            'sheet': sn,
            'product': product_name,
            'qcvn_code': full_code,
            'hs_code': hs_code,
            'description': description,
            'requirement': requirement,
            'ministry': ministry,
            'thongtu': thongtu
        }
        
        # Categorize
        if 'BGTVT' in full_code:
            target_categories['BGTVT'].append(entry)
        elif 'BCA' in full_code:
            target_categories['BCA'].append(entry)
        elif 'BTTTT' in full_code:
            # Filter for telecom-specialized (trạm gốc, radar, hàng hải, etc.)
            keywords = ['trạm gốc', 'radar', 'hàng hải', 'tàu', 'cứu nạn', 'EPIRB', 'AIS', 
                       'DSC', 'VHF', 'MF', 'HF', 'UHF', 'phát hình', 'truyền thanh',
                       'lặp', 'khuếch đại', 'vi ba', 'nghiệp dư', 'Radiotelex',
                       'DVB', 'điều khiển từ xa', 'LPWAN', 'âm thanh không dây',
                       'DECT', 'đa công nghệ', 'băng tần 6', 'băng tần 60',
                       'trạm mặt đất', 'vệ tinh']
            product_lower = product_name.lower()
            is_specialized = any(k.lower() in product_lower for k in keywords)
            # Also check QCVN numbers not already in our list
            if is_specialized:
                target_categories['BTTTT_TELECOM'].append(entry)

# Print results
for cat_key, cat_name in [('BGTVT', 'XE CƠ GIỚI - BỘ GTVT'), 
                            ('BCA', 'PCCC - BỘ CÔNG AN'),
                            ('BTTTT_TELECOM', 'VIỄN THÔNG CHUYÊN SÂU - BỘ TTTT')]:
    items = target_categories[cat_key]
    print(f"\n{'='*90}")
    print(f"  {cat_name} ({len(items)} dòng sản phẩm)")
    print(f"{'='*90}")
    
    # Deduplicate by QCVN code
    seen = set()
    for item in items:
        code = item['qcvn_code']
        if code in seen:
            continue
        seen.add(code)
        risk = "CAO" if item['sheet'] == 'Rủi ro cao' else "TB"
        print(f"  [{risk}] {code}")
        print(f"       SP: {item['product'][:90]}")
        print(f"       HS: {item['hs_code'][:30] if item['hs_code'] != 'nan' else 'N/A'}")
        print(f"       TT: {item['thongtu']}")
        print()
    
    print(f"  => Tổng QCVN duy nhất: {len(seen)}")
