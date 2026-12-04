import os
import sys
import re
import shutil

sys.path.append(r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch')
from generate_standards_perfect_final_v9 import details_data

downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"

# Remove all old files
for d in [downloads_dir, workspace_dir]:
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d, exist_ok=True)

# Generate 73 files with exact filenames e.g. TCVN 5699-1-2010.txt
for idx, item in enumerate(details_data, 1):
    raw_code = str(item["Tiêu chuẩn quốc gia (TCVN)"]).split('\n')[0].strip() # e.g. "TCVN 5699-1:2010"
    name = str(item.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(item.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    excl = str(item.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    req = str(item.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn = str(item.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()
    
    # Filename e.g. "TCVN 5699-1-2010.txt"
    clean_filename = raw_code.replace(":", "-").replace("/", "_") + ".txt"
    
    lines = []
    lines.append("====================================================================================================")
    lines.append(f"TIÊU CHUẨN QUỐC GIA VIỆT NAM: {raw_code}")
    lines.append(f"TÊN TIÊU CHUẨN: {name}")
    lines.append("====================================================================================================\n")
    lines.append("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    lines.append(scope + "\n")
    lines.append("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    lines.append(excl + "\n")
    lines.append("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    lines.append(req + "\n")
    lines.append("4. VIỆN DẪN QUY CHUẨN QCVN:")
    lines.append(f"Quy chuẩn dẫn chiếu: {qcvn}\n")
    lines.append("====================================================================================================")
    
    content = "\n".join(lines)
    
    with open(os.path.join(downloads_dir, clean_filename), "w", encoding="utf-8") as f:
        f.write(content)
    with open(os.path.join(workspace_dir, clean_filename), "w", encoding="utf-8") as f:
        f.write(content)

print("ĐÃ TẠO CHÍNH XÁC 73 TỆP TXT TÊN THEO MÃ TCVN CHUẨN NHƯ TCVN 5699-1-2010.txt!")
print("SUCCESS_FLAG")
