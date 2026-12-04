import os
import glob
import re

txt_dir = r'C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT'
txt_files = glob.glob(os.path.join(txt_dir, "TCVN_*.txt"))

print(f"Found {len(txt_files)} text files in directory.")

def parse_tcvn_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    content = "".join(lines)
    
    # Extract STT
    stt_match = re.search(r"STT\s+SHEET\s+2:\s*(\d+)", content, re.IGNORECASE)
    stt = int(stt_match.group(1)) if stt_match else None
    
    # Extract TCVN code
    tcvn_match = re.search(r"TIÊU\s+CHUẨN\s+QUỐC\s+GIA\s+VIỆT\s+NAM:\s*(.*)", content, re.IGNORECASE)
    tcvn_code = tcvn_match.group(1).strip() if tcvn_match else ""
    
    # Extract TCVN name
    ten_match = re.search(r"TÊN\s+TIÊU\s+CHUẨN:\s*(.*)", content, re.IGNORECASE)
    ten_tcvn = ten_match.group(1).strip() if ten_match else ""
    
    # Extract sections by index of headers
    idx_pham_vi = content.find("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    idx_loai_tru = content.find("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    idx_yeu_cau = content.find("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    idx_vien_dan = content.find("4. VIỆN DẪN QUY CHUẨN QCVN:")
    
    pham_vi = ""
    loai_tru = ""
    yeu_cau = ""
    qcvn_ref = ""
    
    if idx_pham_vi != -1 and idx_loai_tru != -1:
        pham_vi = content[idx_pham_vi + len("1. PHẠM VI ÁP DỤNG CHI TIẾT:"):idx_loai_tru].strip()
    if idx_loai_tru != -1 and idx_yeu_cau != -1:
        loai_tru = content[idx_loai_tru + len("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:"):idx_yeu_cau].strip()
    if idx_yeu_cau != -1 and idx_vien_dan != -1:
        yeu_cau = content[idx_yeu_cau + len("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:"):idx_vien_dan].strip()
        
    # Extract Quy chuẩn dẫn chiếu
    qcvn_match = re.search(r"Quy\s+chuẩn\s+dẫn\s+chiếu:\s*(.*)", content, re.IGNORECASE)
    if qcvn_match:
        qcvn_ref = qcvn_match.group(1).strip()
        # Clean trailing separators if any
        qcvn_ref = qcvn_ref.replace("===", "").strip()
        
    return {
        'stt': stt,
        'tcvn_code': tcvn_code,
        'ten_tcvn': ten_tcvn,
        'pham_vi': pham_vi,
        'loai_tru': loai_tru,
        'yeu_cau': yeu_cau,
        'qcvn_ref': qcvn_ref
    }

# Test parse on first 3 files
for file_path in sorted(txt_files)[:3]:
    data = parse_tcvn_file(file_path)
    print(f"File: {os.path.basename(file_path)}")
    print(f"  STT: {data['stt']} | TCVN: {data['tcvn_code']}")
    print(f"  Name: {data['ten_tcvn']}")
    print(f"  Pham vi (first 100 chars): {data['pham_vi'][:100]}...")
    print(f"  Loai tru (first 100 chars): {data['loai_tru'][:100]}...")
    print(f"  Yeu cau (first 100 chars): {data['yeu_cau'][:100]}...")
    print(f"  QCVN Ref: {data['qcvn_ref']}")
    print("-" * 50)
