import os
import openpyxl
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
txt_output_path = r"C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
txt_workspace_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"

# Read excel sheets
df_qcvn = pd.read_excel(excel_path, sheet_name="QCVN & TCVN liên quan")
df_tcvn = pd.read_excel(excel_path, sheet_name="Chi tiết TCVN")

lines = []
lines.append("====================================================================================================")
lines.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines.append("Ngày cập nhật: 2026-08-03")
lines.append("====================================================================================================\n")

lines.append("CẤU TRÚC DỮ LIỆU:")
lines.append("1. PHẦN I: DANH MỤC 44 QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN) THEO BỘ QUẢN LÝ CHUYÊN NGÀNH")
lines.append("2. PHẦN II: CHI TIẾT 73 TIÊU CHUẨN QUỐC GIA (TCVN) ĐƯỢC VIỆN DẪN VÀ ÁNH XẠ 1-1\n")
lines.append("====================================================================================================\n")

# ----------------- PHẦN 1: QCVN -----------------
lines.append("====================================================================================================")
lines.append("PHẦN I: DANH MỤC QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN)")
lines.append("====================================================================================================\n")

for idx, row in df_qcvn.iterrows():
    stt = row.get("STT", idx + 1)
    qcvn_code = str(row.get("Quy chuẩn (QCVN)", "")).strip()
    qcvn_name = str(row.get("Tên Quy chuẩn (QCVN)", "")).strip()
    scope = str(row.get("Phạm vi áp dụng chi tiết (QCVN)", "")).strip()
    exclusion = str(row.get("Đối tượng / Trường hợp loại trừ (QCVN)", "")).strip()
    ministry = str(row.get("Bộ quản lý chuyên ngành", "")).strip()
    tcvn_ref = str(row.get("Tiêu chuẩn liên quan (TCVN)", "")).strip()
    tcvn_desc = str(row.get("Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", "")).strip()
    domain = str(row.get("Lĩnh vực quản lý", "")).strip()
    legal_doc = str(row.get("Văn bản pháp luật ban hành / liên quan", "")).strip()

    lines.append(f"[MỤC {stt}] QUY CHUẨN: {qcvn_code}")
    lines.append(f"• TÊN QUY CHUẨN: {qcvn_name}")
    lines.append(f"• BỘ QUẢN LÝ CHUYÊN NGÀNH: {ministry}")
    lines.append(f"• LĨNH VỰC QUẢN LÝ: {domain}")
    lines.append(f"• VĂN BẢN PHÁP LUẬT BAN HÀNH / LIÊN QUAN:\n{legal_doc}")
    lines.append(f"• PHẠM VI ÁP DỤNG CHI TIẾT:\n{scope}")
    lines.append(f"• ĐỐI TƯỢNG / TRƯỜNG HỢP LOẠI TRỪ:\n{exclusion}")
    lines.append(f"• TIÊU CHUẨN LIÊN QUAN (TCVN): {tcvn_ref}")
    lines.append(f"• MÔ TẢ VÀ NỘI DUNG VIỆN DẪN TCVN:\n{tcvn_desc}")
    lines.append("-" * 80 + "\n")

# ----------------- PHẦN 2: TCVN -----------------
lines.append("\n====================================================================================================")
lines.append("PHẦN II: CHI TIẾT CÁC TIÊU CHUẨN QUỐC GIA (TCVN) ĐƯỢC VIỆN DẪN CHI TIẾT")
lines.append("====================================================================================================\n")

for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    tcvn_code = str(row.get("Tiêu chuẩn quốc gia (TCVN)", "")).strip()
    tcvn_name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    exclusion = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    tech_req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn_ref = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()

    lines.append(f"[MỤC TCVN {stt}] TIÊU CHUẨN: {tcvn_code}")
    lines.append(f"• TÊN TIÊU CHUẨN: {tcvn_name}")
    lines.append(f"• QUY CHUẨN (QCVN) DẪN CHIẾU: {qcvn_ref}")
    lines.append(f"• PHẠM VI ĐIỀU CHỈNH CHI TIẾT:\n{scope}")
    lines.append(f"• TRƯỜNG HỢP / ĐỐI TƯỢNG LOẠI TRỪ:\n{exclusion}")
    lines.append(f"• YÊU CẦU KỸ THUẬT TÓM TẮT (ĐỊNH MỨC & THÔNG SỐ):\n{tech_req}")
    lines.append("-" * 80 + "\n")

content = "\n".join(lines)

# Write to Downloads
with open(txt_output_path, "w", encoding="utf-8") as f:
    f.write(content)

# Write to Workspace
with open(txt_workspace_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Xuất tệp tra cứu TXT thành công tại: {txt_output_path}")
print(f"Đã lưu bản sao workspace tại: {txt_workspace_path}")
print("SUCCESS_FLAG")
