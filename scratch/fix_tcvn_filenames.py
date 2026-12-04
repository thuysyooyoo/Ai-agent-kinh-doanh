import os
import re
import shutil
import pandas as pd

downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"
original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"

# Clear old files
for d in [downloads_dir, workspace_dir]:
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d, exist_ok=True)

df_tcvn = pd.read_excel(original_excel_path, sheet_name="Chi tiết TCVN")

# Iterate rows and save with exact TCVN code as filename
for idx, row in df_tcvn.iterrows():
    # Read the TCVN code column explicitly by name
    tcvn_code_val = str(row["Tiêu chuẩn quốc gia (TCVN)"]).strip()
    # Extract main code line e.g. "TCVN 5699-1:2010"
    code_main = tcvn_code_val.split('\n')[0].strip()
    
    # Exact filename: "TCVN 5699-1-2010.txt"
    filename = re.sub(r'[/\\:*?"<>|]', '_', code_main).replace(":", "-") + ".txt"
    
    name = str(row["Tên Tiêu chuẩn (TCVN)"]).strip()
    scope = str(row["Phạm vi điều chỉnh chi tiết"]).strip()
    excl = str(row["Trường hợp / Đối tượng loại trừ"]).strip()
    req = str(row["Yêu cầu kỹ thuật tóm tắt"]).strip()
    qcvn = str(row["Quy chuẩn (QCVN) liên quan dẫn chiếu"]).strip()
    
    file_ind_lines = []
    file_ind_lines.append("====================================================================================================")
    file_ind_lines.append(f"TIÊU CHUẨN QUỐC GIA: {code_main}")
    file_ind_lines.append(f"TÊN TIÊU CHUẨN: {name}")
    file_ind_lines.append("====================================================================================================\n")
    file_ind_lines.append("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    file_ind_lines.append(scope + "\n")
    file_ind_lines.append("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    file_ind_lines.append(excl + "\n")
    file_ind_lines.append("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    file_ind_lines.append(req + "\n")
    file_ind_lines.append("4. VIỆN DẪN QUY CHUẨN QCVN:")
    file_ind_lines.append(f"Quy chuẩn dẫn chiếu: {qcvn}\n")
    file_ind_lines.append("====================================================================================================")
    
    ind_text = "\n".join(file_ind_lines)
    with open(os.path.join(downloads_dir, filename), "w", encoding="utf-8") as f: f.write(ind_text)
    with open(os.path.join(workspace_dir, filename), "w", encoding="utf-8") as f: f.write(ind_text)

print("ĐÃ LƯU CHÍNH XÁC CÁC TỆP THEO TÊN MÃ TCVN!")
print("SUCCESS_FLAG")
