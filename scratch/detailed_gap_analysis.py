import pandas as pd
import re

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"

our_qcvns_norm = {
    "QCVN16:2023/BXD", "QCVN4:2009/BKHCN", "QCVN9:2012/BKHCN", "QCVN19:2019/BKHCN", "QCVN19:2025/BKHCN",
    "QCVN25:2025/BKHCN", "QCVN117:2023/BTTTT", "QCVN132:2022/BTTTT", "QCVN01:2017/BCT", "QCVN05A:2020/BCT",
    "QCVN12-23:2024/BCT", "QCVN12-24:2024/BCT", "QCVN12-25:2024/BCT", "QCVN12-26:2024/BCT", "QCVN12-27:2024/BCT",
    "QCVN12-28:2024/BCT", "QCVN12-29:2024/BCT", "QCVN13:2023/BGTVT", "QCVN1:2022/BKHCN", "QCVN2:2008/BKHCN",
    "QCVN3:2009/BKHCN", "QCVN12-1:2011/BYT", "QCVN12-2:2011/BYT", "QCVN12-3:2011/BYT"
}

# Normalize our list
our_qcvns_norm = {q.replace(" ", "").upper() for q in our_qcvns_norm}

gap_items = []

try:
    for sheet in ['Rủi ro cao', 'Rủi ro trung bình']:
        df = pd.read_excel(path, sheet_name=sheet)
        for idx, row in df.iterrows():
            # Extract QCVN from the row
            row_str = " ".join([str(val) for val in row.values if pd.notna(val)])
            matches = re.findall(r'QCVN\s*\d+(?:\-[^:\s/]+)?:\d+\/\w+', row_str, re.IGNORECASE)
            for m in matches:
                m_norm = m.replace(" ", "").upper()
                
                # Check if it matches any of ours (ignoring year or suffix version variations to find mismatch or new ones)
                # For example, if we have QCVN 2:2008 and rui ro has QCVN 2:2021, we flag it as version mismatch
                is_exact = m_norm in our_qcvns_norm
                
                # Check prefix match (e.g. QCVN 2, QCVN 3, QCVN 19, QCVN 13)
                # Find prefix like QCVN2, QCVN3, QCVN19, QCVN13
                prefix = re.match(r'QCVN\d+(?:\-\d+)?', m_norm)
                is_prefix_ours = False
                if prefix:
                    prefix_str = prefix.group(0)
                    for our_q in our_qcvns_norm:
                        if our_q.startswith(prefix_str):
                            is_prefix_ours = True
                            break
                
                if not is_exact:
                    gap_items.append({
                        'qcvn': m.strip(),
                        'qcvn_norm': m_norm,
                        'prefix': prefix.group(0) if prefix else '',
                        'is_prefix_ours': is_prefix_ours,
                        'sheet': sheet,
                        'row': idx + 2,
                        'name': row.get('Tên sản phẩm, hàng hóa') or row.get('Tên hàng hóa') or '',
                        'hs': row.get('Mã số HS') or row.get('Mã HS') or '',
                        'desc': row.get('Mô tả sản phẩm, hàng hóa') or row.get('Mô tả hàng hóa') or '',
                        'ministry': row.get('Bộ ban ngành quản lý') or row.get('Bộ quản lý') or '',
                        'circular': row.get('Thông tư tương ứng') or row.get('Thông tư') or ''
                    })
except Exception as e:
    print("Error:", e)

# De-duplicate gap items
df_gap = pd.DataFrame(gap_items)
if not df_gap.empty:
    # Sort and group
    df_gap_unique = df_gap.drop_duplicates(subset=['qcvn_norm', 'name'])
    print(f"Unique gap items count: {len(df_gap_unique)}")
    df_gap_unique.to_excel(r"d:\AI AGENT THUY\AI agent Kinh doanh\scratch\gap_analysis_details.xlsx", index=False)
    
    # Print summary
    print("\n=== VERSION MISMATCHES ===")
    mismatches = df_gap_unique[df_gap_unique['is_prefix_ours'] == True]
    for idx, row in mismatches.iterrows():
        print(f"- {row['qcvn']} ({row['ministry']}) -> Product: {row['name']} | HS: {row['hs']}")
        
    print("\n=== MISSING QCVNS IN OUR LIST ===")
    missing = df_gap_unique[df_gap_unique['is_prefix_ours'] == False]
    # Filter only relevant ministries
    relevant_ministries = ['Bộ Khoa học và Công nghệ', 'Bộ Thông tin và Truyền thông', 'Bộ Công Thương', 'Bộ Xây dựng', 'Bộ Giao thông vận tải', 'Bộ Y tế']
    missing_filtered = missing[missing['ministry'].isin(relevant_ministries) | missing['qcvn_norm'].str.contains('BKHCN|BTTTT|BCT|BXD|BGTVT|BYT')]
    for idx, row in missing_filtered.iterrows():
        print(f"- {row['qcvn']} ({row['ministry']}) -> Product: {row['name']} | HS: {row['hs']}")
else:
    print("No gaps found.")
