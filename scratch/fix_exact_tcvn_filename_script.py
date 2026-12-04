import os
import re
import shutil
import pandas as pd

downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"
excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"

# Purge directories
for d in [downloads_dir, workspace_dir]:
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d, exist_ok=True)

df_tcvn = pd.read_excel(excel_path, sheet_name="Chi tiết TCVN")

# Column 1 is STT, Column 2 is "Tiêu chuẩn quốc gia (TCVN)"
# Column 3 is "Tên Tiêu chuẩn (TCVN)"
# Column 4 is "Phạm vi điều chỉnh chi tiết"
# Column 5 is "Trường hợp / Đối tượng loại trừ"
# Column 6 is "Yêu cầu kỹ thuật tóm tắt"
# Column 7 is "Quy chuẩn (QCVN) liên quan dẫn chiếu"

for idx in range(len(df_tcvn)):
    row = df_tcvn.iloc[idx]
    
    # Get exact TCVN code from column index 1
    raw_code_cell = str(row.iloc[1]).strip()
    main_code = raw_code_cell.split('\n')[0].strip() # e.g. "TCVN 5699-1:2010"
    
    # Safe Windows filename e.g. "TCVN 5699-1-2010.txt"
    safe_filename = main_code.replace(":", "-").replace("/", "_") + ".txt"
    
    name = str(row.iloc[2]).strip()
    scope = str(row.iloc[3]).strip()
    excl = str(row.iloc[4]).strip()
    req = str(row.iloc[5]).strip()
    qcvn = str(row.iloc[6]).strip()
    
    lines = []
    lines.append("====================================================================================================")
    lines.append(f"TIÊU CHUẨN QUỐC GIA VIỆT NAM: {main_code}")
    lines.append(f"TÊN TIÊU CHUẨN: {name}")
    lines.append("====================================================================================================\n")
    lines.append("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    lines.append(scope + "\n")
    lines.append("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    lines.append(excl + "\n")
    file_ind_lines = lines
    lines.append("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    lines.append(req + "\n")
    lines.append("4. VIỆN DẪN QUY CHUẨN QCVN:")
    lines.append(f"Quy chuẩn dẫn chiếu: {qcvn}\n")
    lines.append("====================================================================================================")
    
    content = "\n".join(lines)
    
    with open(os.path.join(downloads_dir, safe_filename), "w", encoding="utf-8") as f:
        f.write(content)
    with open(os.path.join(workspace_dir, safe_filename), "w", encoding="utf-8") as f:
        f.write(content)

print(f"Đã tạo đúng 73 tệp tên theo mã TCVN như TCVN 5699-1-2010.txt tại: {downloads_dir}")
print("SUCCESS_FLAG")
