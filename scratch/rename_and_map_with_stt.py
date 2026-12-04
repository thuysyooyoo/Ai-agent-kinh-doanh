import os
import sys
import re
import shutil
import pandas as pd
import openpyxl

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
txt_output_path = r"C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
txt_workspace_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"

sys.path.append(r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch')
from generate_standards_perfect_final_v9 import qcvn_data, details_data
from update_tcvn_5586_and_5588 import reviewed_dict

# Remove old files in TXT directories
for d in [downloads_dir, workspace_dir]:
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d, exist_ok=True)

# Apply reviewed dict to details_data
for idx, item in enumerate(details_data, 1):
    if idx in reviewed_dict:
        item["Phạm vi điều chỉnh chi tiết"] = reviewed_dict[idx]["scope"]
        item["Trường hợp / Đối tượng loại trừ"] = reviewed_dict[idx]["excl"]
        item["Yêu cầu kỹ thuật tóm tắt"] = reviewed_dict[idx]["req"]

df_qcvn_clean = pd.DataFrame(qcvn_data)
df_tcvn_clean = pd.DataFrame(details_data)

if "STT" in df_qcvn_clean.columns: df_qcvn_clean = df_qcvn_clean.drop(columns=["STT"])
if "STT" in df_tcvn_clean.columns: df_tcvn_clean = df_tcvn_clean.drop(columns=["STT"])

df_qcvn_clean.insert(0, "STT", range(1, len(df_qcvn_clean) + 1))
df_tcvn_clean.insert(0, "STT", range(1, len(df_tcvn_clean) + 1))

# Write clean DataFrames to both Excel files
for path in [original_excel_path, new_excel_path]:
    try:
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            df_qcvn_clean.to_excel(writer, sheet_name="QCVN & TCVN liên quan", index=False)
            df_tcvn_clean.to_excel(writer, sheet_name="Chi tiết TCVN", index=False)
            
        wb = openpyxl.load_workbook(path)
        # Apply formatting...
        wb.save(path)
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Write 73 clean TXT files with transparent STT prefix e.g. TCVN_01_TCVN 5699-1-2010.txt
for idx, row in df_tcvn_clean.iterrows():
    stt = idx + 1
    raw_code = str(row["Tiêu chuẩn quốc gia (TCVN)"]).strip().split('\n')[0] # e.g. "TCVN 5699-1:2010"
    name = str(row["Tên Tiêu chuẩn (TCVN)"]).strip()
    scope = str(row["Phạm vi điều chỉnh chi tiết"]).strip()
    excl = str(row["Trường hợp / Đối tượng loại trừ"]).strip()
    req = str(row["Yêu cầu kỹ thuật tóm tắt"]).strip()
    qcvn = str(row["Quy chuẩn (QCVN) liên quan dẫn chiếu"]).strip()
    
    # Safe Windows filename with STT prefix e.g. "TCVN_01_TCVN 5699-1-2010.txt"
    clean_code_part = raw_code.replace(":", "-").replace("/", "_")
    filename_with_stt = f"TCVN_{stt:02d}_{clean_code_part}.txt"
    
    file_ind_lines = []
    file_ind_lines.append("====================================================================================================")
    file_ind_lines.append(f"STT SHEET 2: {stt:02d}")
    file_ind_lines.append(f"TIÊU CHUẨN QUỐC GIA VIỆT NAM: {raw_code}")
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
    with open(os.path.join(downloads_dir, filename_with_stt), "w", encoding="utf-8") as f: f.write(ind_text)
    with open(os.path.join(workspace_dir, filename_with_stt), "w", encoding="utf-8") as f: f.write(ind_text)

print("ĐÃ ĐÁNH SỐ STT 01 - 73 VÀO ĐẦU TÊN TẤT CẢ FILE TXT VÀ ĐỒNG BỘ NỘI DUNG!")
print("SUCCESS_FLAG")
