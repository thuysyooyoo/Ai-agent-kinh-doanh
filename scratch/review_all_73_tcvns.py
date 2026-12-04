import os
import glob
import re

txt_dir = r'C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT'
txt_files = sorted(glob.glob(os.path.join(txt_dir, "TCVN_*.txt")))

print(f"=== REVIEW: KIỂM TRA TIÊU ĐỀ VS NỘI DUNG CỦA {len(txt_files)} FILE TXT ===\n")

issues = []

for file_path in txt_files:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    basename = os.path.basename(file_path)
    
    # Extract fields
    stt_match = re.search(r"STT\s+SHEET\s+2:\s*(\d+)", content)
    stt = int(stt_match.group(1)) if stt_match else None
    
    tcvn_match = re.search(r"TIÊU\s+CHUẨN\s+QUỐC\s+GIA\s+VIỆT\s+NAM:\s*(.*)", content)
    tcvn_code = tcvn_match.group(1).strip() if tcvn_match else ""
    
    ten_match = re.search(r"TÊN\s+TIÊU\s+CHUẨN:\s*(.*)", content)
    ten_tcvn = ten_match.group(1).strip() if ten_match else ""
    
    idx_pham_vi = content.find("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    idx_loai_tru = content.find("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    idx_yeu_cau = content.find("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    idx_vien_dan = content.find("4. VIỆN DẪN QUY CHUẨN QCVN:")
    
    pham_vi = ""
    loai_tru = ""
    yeu_cau = ""
    
    if idx_pham_vi != -1 and idx_loai_tru != -1:
        pham_vi = content[idx_pham_vi + len("1. PHẠM VI ÁP DỤNG CHI TIẾT:"):idx_loai_tru].strip()
    if idx_loai_tru != -1 and idx_yeu_cau != -1:
        loai_tru = content[idx_loai_tru + len("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:"):idx_yeu_cau].strip()
    if idx_yeu_cau != -1 and idx_vien_dan != -1:
        yeu_cau = content[idx_yeu_cau + len("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:"):idx_vien_dan].strip()
    
    body_text = (pham_vi + " " + loai_tru + " " + yeu_cau).lower()
    ten_lower = ten_tcvn.lower()
    
    # --- Heuristic checks ---
    flag_reasons = []
    
    # Check 1: Title mentions keyword A but body discusses keyword B (domain mismatch)
    title_keywords = {
        'điện': ['điện', 'điện áp', 'dòng rò', 'cách điện', 'mạch', 'watt', 'volt', 'ampe'],
        'dệt': ['dệt', 'vải', 'sợi', 'nhuộm', 'formaldehyt', 'amin', 'azo', 'chiết'],
        'xi măng': ['xi măng', 'clanhke', 'cường độ nén', 'đông kết'],
        'thép': ['thép', 'cán nóng', 'giới hạn chảy', 'kéo đứt', 'thép hình'],
        'xăng': ['xăng', 'nhiên liệu', 'octan', 'ron', 'benzen', 'lưu huỳnh'],
        'bê tông': ['bê tông', 'cốt liệu', 'phụ gia', 'xi măng', 'đầm nén'],
        'giày': ['giày', 'ủng', 'mũi thép', 'đâm xuyên', 'chân', 'đế giày'],
        'mũ': ['mũ', 'bảo hộ', 'nón'],
        'cần trục': ['cần trục', 'nâng', 'cẩu', 'tải trọng'],
        'formaldehyt': ['formaldehyt', 'chiết nước', 'quang phổ'],
        'chữa cháy': ['chữa cháy', 'sprinkler', 'pccc', 'phun nước'],
        'khí': ['khí', 'gas', 'lpg', 'cng'],
        'gương': ['gương', 'chiếu hậu', 'phản xạ'],
        'kính': ['kính', 'chắn gió', 'truyền sáng'],
        'rơi ngã': ['rơi ngã', 'dây đai', 'đỡ cả người', 'leo cao', 'treo người'],
        'nhựa đường': ['nhựa đường', 'bê tông nhựa', 'chiết tách', 'dung môi'],
        'sơn': ['sơn', 'lớp phủ', 'chống ăn mòn'],
    }
    
    # Check if title suggests one domain but body suggests another
    title_domain = None
    for domain, keywords in title_keywords.items():
        for kw in keywords:
            if kw in ten_lower:
                title_domain = domain
                break
        if title_domain:
            break
    
    body_domain = None
    # Count keyword hits per domain for body
    domain_scores = {}
    for domain, keywords in title_keywords.items():
        score = 0
        for kw in keywords:
            if kw in body_text:
                score += body_text.count(kw)
        if score > 0:
            domain_scores[domain] = score
    
    if domain_scores:
        body_domain = max(domain_scores, key=domain_scores.get)
    
    if title_domain and body_domain and title_domain != body_domain:
        # Check if the title domain keywords appear at all in body
        title_domain_in_body = 0
        for kw in title_keywords[title_domain]:
            title_domain_in_body += body_text.count(kw)
        
        body_domain_score = domain_scores.get(body_domain, 0)
        title_domain_score = domain_scores.get(title_domain, 0)
        
        if title_domain_score == 0 or (body_domain_score > title_domain_score * 3):
            flag_reasons.append(
                f"DOMAIN MISMATCH: Tiêu đề thuộc lĩnh vực [{title_domain}] nhưng nội dung thuộc lĩnh vực [{body_domain}] "
                f"(điểm tiêu đề={title_domain_score}, điểm nội dung={body_domain_score})"
            )
    
    # Check 2: Filename TCVN code vs header TCVN code mismatch
    file_tcvn_match = re.search(r"TCVN[\s_]+([\d\-]+)", basename)
    if file_tcvn_match:
        file_tcvn_num = file_tcvn_match.group(1).replace('-', '-')
        header_tcvn_num = re.sub(r'[^\d\-]', '', tcvn_code.split(':')[0].replace('TCVN', '').strip())
        if file_tcvn_num != header_tcvn_num:
            flag_reasons.append(
                f"FILE/HEADER CODE MISMATCH: Tên file chứa [{file_tcvn_num}] nhưng header ghi [{header_tcvn_num}]"
            )
    
    if flag_reasons:
        issues.append({
            'stt': stt,
            'file': basename,
            'tcvn_code': tcvn_code,
            'ten_tcvn': ten_tcvn,
            'pham_vi_snippet': pham_vi[:150],
            'reasons': flag_reasons
        })

print(f"=== KẾT QUẢ: TÌM THẤY {len(issues)} FILE CÓ VẤN ĐỀ ===\n")
for issue in issues:
    print(f"--- STT {issue['stt']} | File: {issue['file']} ---")
    print(f"    Mã TCVN: {issue['tcvn_code']}")
    print(f"    Tên: {issue['ten_tcvn']}")
    print(f"    Phạm vi (trích): {issue['pham_vi_snippet']}...")
    for reason in issue['reasons']:
        print(f"    ⚠️  {reason}")
    print()
