import pandas as pd
import re

rui_ro_path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

# The 17 QCVNs currently in our list
our_qcvns = {
    "QCVN 16:2023/BXD",
    "QCVN 4:2009/BKHCN",
    "QCVN 9:2012/BKHCN",
    "QCVN 19:2019/BKHCN",
    "QCVN 19:2025/BKHCN",
    "QCVN 25:2025/BKHCN",
    "QCVN 117:2023/BTTTT",
    "QCVN 132:2022/BTTTT",
    "QCVN 01:2017/BCT",
    "QCVN 05A:2020/BCT",
    "QCVN 12-23:2024/BCT",
    "QCVN 12-24:2024/BCT",
    "QCVN 12-25:2024/BCT",
    "QCVN 12-26:2024/BCT",
    "QCVN 12-27:2024/BCT",
    "QCVN 12-28:2024/BCT",
    "QCVN 12-29:2024/BCT",
    "QCVN 13:2023/BGTVT",
    "QCVN 1:2022/BKHCN",
    "QCVN 2:2008/BKHCN",
    "QCVN 3:2009/BKHCN",
    "QCVN 12-1:2011/BYT",
    "QCVN 12-2:2011/BYT",
    "QCVN 12-3:2011/BYT"
}

# Normalize our list for matching (remove spaces, uppercase)
our_qcvns_norm = {re.sub(r'\s+', '', q).upper(): q for q in our_qcvns}

# Let's extract QCVNs with details from the rui ro file
extracted_qcvns = []

try:
    for sheet_name in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(rui_ro_path, sheet_name=sheet_name)
        for r_idx, row in df.iterrows():
            row_str = " ".join([str(val) for val in row.values if pd.notna(val)])
            matches = re.findall(r'QCVN\s*\d+(?:\-[^:\s/]+)?:\d+\/\w+', row_str, re.IGNORECASE)
            for m in matches:
                m_norm = re.sub(r'\s+', '', m).upper()
                # Find matching row content for context
                extracted_qcvns.append({
                    'qcvn_raw': m,
                    'qcvn_norm': m_norm,
                    'sheet': sheet_name,
                    'row': r_idx + 2,
                    'row_data': row.to_dict()
                })
except Exception as e:
    print("Error:", e)

# Filter unique QCVNs in rui ro file
unique_rui_ro_qcvns = {}
for item in extracted_qcvns:
    q_norm = item['qcvn_norm']
    if q_norm not in unique_rui_ro_qcvns:
        unique_rui_ro_qcvns[q_norm] = []
    unique_rui_ro_qcvns[q_norm].append(item)

print(f"Total unique QCVNs in rui ro file: {len(unique_rui_ro_qcvns)}")

# Let's see which of our QCVNs are NOT in the rui ro file
print("\n=== OUR QCVNS NOT IN RUI RO FILE ===")
missing_in_rui_ro = []
for q_norm, q_orig in our_qcvns_norm.items():
    if q_norm not in unique_rui_ro_qcvns:
        # Check partial match (e.g. QCVN 19 without version)
        partial = False
        for r_q in unique_rui_ro_qcvns:
            if q_norm[:10] in r_q:
                partial = True
                print(f"Our: {q_orig} -> Rui ro has variant: {r_q}")
        if not partial:
            print(f"- {q_orig} (No match at all)")
            missing_in_rui_ro.append(q_orig)

# Let's check which QCVNs in rui ro file are related to our sectors but not in our list
# Sector keywords:
# - BKHCN: electrical, EMC, helmet, toys
# - BTTTT: telecom, IT
# - BYT: food packaging (QCVN 12)
# - BCT: textile, chemical, explosive
# - BXD: construction (QCVN 16, etc.)
# - BGTVT: vehicles
print("\n=== RELATED QCVNS IN RUI RO FILE BUT NOT IN OUR LIST ===")
print("Let's identify potential omissions:")

related_categories = {
    'BKHCN': ['THIẾT BỊ ĐIỆN', 'MŨ BẢO HIỂM', 'ĐỒ CHƠI', 'XĂNG', 'DẦU', 'LED'],
    'BTTTT': ['VIỄN THÔNG', 'RADA', 'THU PHÁT', 'VÔ TUYẾN', 'ADSL', 'GPON', 'INTERNET', 'MẠNG', 'TERMINAL', 'SÓNG'],
    'BYT': ['BAO BÌ', 'THỰC PHẨM', 'DỤNG CỤ', 'CAO SU', 'NHỰA', 'KIM LOẠI', 'THỦY TINH'],
    'BCT': ['DỆT', 'MAY', 'HÓA CHẤT', 'VẬT LIỆU NỔ', 'THUỐC NỔ', 'KÍP NỔ'],
    'BXD': ['XÂY DỰNG', 'VẬT LIỆU', 'XI MĂNG', 'CÁT', 'ĐÁ', 'SƠN', 'KÍNH'],
    'BGTVT': ['XE', 'ĐỘNG CƠ', 'PHƯƠNG TIỆN', 'LỐP', 'GƯƠNG', 'KÍNH XE']
}

for q_norm, items in unique_rui_ro_qcvns.items():
    # If this QCVN is already in our list, skip
    # Check exact or prefix match
    is_ours = False
    for our_q_norm in our_qcvns_norm:
        if q_norm[:10] in our_q_norm or our_q_norm[:10] in q_norm:
            is_ours = True
            break
    if is_ours:
        continue
        
    # Analyze row data to see if it belongs to our categories
    # Combine all text of rows
    combined_text = ""
    for item in items:
        combined_text += " " + " ".join([str(v) for v in item['row_data'].values() if pd.notna(v)])
    
    # Check if text matches category keywords
    matched_cats = []
    for cat, keywords in related_categories.items():
        # Check if the QCVN suffix matches the ministry (e.g. /BKHCN or /BTTTT or /BYT)
        if f"/{cat}" in q_norm:
            matched_cats.append(cat)
            
    if matched_cats:
        # Print representative product name
        # Try to find common product names in rows
        prod_names = []
        for item in items:
            # Look for common column names representing product names
            for col in ['Tên hàng hóa', 'Tên sản phẩm', 'Mô tả hàng hóa', 'TÊN HÀNG HÓA', 'MÔ TẢ SẢN PHẨM']:
                if col in item['row_data'] and pd.notna(item['row_data'][col]):
                    prod_names.append(str(item['row_data'][col]))
        prod_desc = "; ".join(list(set(prod_names))[:2])
        print(f"- {q_norm} (Ministry: {matched_cats}) -> Products: {prod_desc[:120]}")
