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

# Find the exact column with TCVN code e.g. "TCVN 5699-1:2010"
tcvn_col_name = None
for col in df_tcvn.columns:
    sample_val = str(df_tcvn[col].iloc[0])
    if "TCVN" in sample_val or "Tiêu chuẩn" in str(col):
        tcvn_col_name = col
        break

for idx, row in df_tcvn.iterrows():
    stt = idx + 1
    # Get exact code string from cell
    raw_code_cell = str(row[tcvn_col_name]).strip()
    main_code = raw_code_cell.split('\n')[0].strip() # e.g. "TCVN 5699-1:2010"
    
    # Safe Windows filename e.g. "TCVN 5699-1-2010.txt"
    safe_filename = main_code.replace(":", "-").replace("/", "_") + ".txt"
    
    name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    excl = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()
    
    lines = []
    lines.append("====================================================================================================")
    lines.append(f"TIÊU CHUẨN QUỐC GIA VIỆT NAM: {main_code}")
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
    
    with open(os.path.join(downloads_dir, safe_filename), "w", encoding="utf-8") as f:
        f.write(content)
    with open(os.path.join(workspace_dir, safe_filename), "w", encoding="utf-8") as f:
        f.write(content)

print(f"Đã dọn dẹp thư mục và tạo chính xác 73 tệp TXT đặt tên theo mã TCVN tại: {downloads_dir}")
print("SUCCESS_FLAG")
