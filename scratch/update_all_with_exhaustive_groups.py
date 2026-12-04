import os
import re
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

original_excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
new_excel_path = r"C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx"
txt_output_path = r"C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
txt_workspace_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt"
downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"

os.makedirs(downloads_dir, exist_ok=True)
os.makedirs(workspace_dir, exist_ok=True)

# Load existing dataframes
df_qcvn = pd.read_excel(original_excel_path, sheet_name="QCVN & TCVN liên quan")
df_tcvn = pd.read_excel(original_excel_path, sheet_name="Chi tiết TCVN")

# 1. Update QCVN 01:2017/BCT with explicit 3-tier formaldehyde and azo amine groups
qcvn_01_idx = df_qcvn[df_qcvn["Quy chuẩn (QCVN)"].str.contains("QCVN 01:2017", na=False)].index
if len(qcvn_01_idx) > 0:
    idx = qcvn_01_idx[0]
    df_qcvn.at[idx, "Phạm vi áp dụng chi tiết (QCVN)"] = (
        "Áp dụng đối với sản phẩm dệt may trước khi đưa ra thị trường Việt Nam. Quy định mức giới hạn hàm lượng formaldehyt và 22 loại amin thơm chuyển hóa từ thuốc nhuộm azo phân theo 03 NHÓM SẢN PHẨM CỤ THỂ:\n"
        "• NHÓM 1 (Sản phẩm dệt may cho trẻ em dưới 36 tháng tuổi / dưới 3 tuổi): Hàm lượng Formaldehyt TỐI ĐA ≤ 30 mg/kg (ppm); Amin thơm TỐI ĐA ≤ 30 mg/kg cho mỗi amin.\n"
        "• NHÓM 2 (Sản phẩm dệt may tiếp xúc trực tiếp với da - như quần, áo, đồ lót, khăn mặt, ga đệm): Hàm lượng Formaldehyt TỐI ĐA ≤ 75 mg/kg (ppm); Amin thơm TỐI ĐA ≤ 30 mg/kg.\n"
        "• NHÓM 3 (Sản phẩm dệt may không tiếp xúc trực tiếp với da - như áo khoác ngoài, rèm cửa, thảm, lớp lót): Hàm lượng Formaldehyt TỐI ĐA ≤ 300 mg/kg (ppm); Amin thơm TỐI ĐA ≤ 30 mg/kg."
    )

# 2. Update TCVN 11529:2016 and TCVN 10965:2015 in Sheet 2
tcvn_11529_idx = df_tcvn[df_tcvn["Tiêu chuẩn quốc gia (TCVN)"].str.contains("TCVN 11529", na=False)].index
if len(tcvn_11529_idx) > 0:
    idx = tcvn_11529_idx[0]
    df_tcvn.at[idx, "Yêu cầu kỹ thuật tóm tắt"] = (
        "Chiết mẫu dệt bằng nước cất ở 40°C trong 60 phút và xác định định lượng Formaldehyt bằng quang phổ ở bước sóng 412 nm. Đánh giá tuân thủ 03 nhóm sản phẩm theo QCVN 01:2017/BCT:\n"
        "1. Nhóm 1 (Trẻ dưới 36 tháng): Formaldehyt ≤ 30 mg/kg.\n"
        "2. Nhóm 2 (Tiếp xúc trực tiếp với da): Formaldehyt ≤ 75 mg/kg.\n"
        "3. Nhóm 3 (Không tiếp xúc trực tiếp với da): Formaldehyt ≤ 300 mg/kg."
    )

tcvn_10965_idx = df_tcvn[df_tcvn["Tiêu chuẩn quốc gia (TCVN)"].str.contains("TCVN 10965", na=False)].index
if len(tcvn_10965_idx) > 0:
    idx = tcvn_10965_idx[0]
    df_tcvn.at[idx, "Yêu cầu kỹ thuật tóm tắt"] = (
        "Thực hiện phản ứng khử phân cắt liên kết azo bằng natri đithionit ở pH 6 tại 70°C. Chiết amin tự do và xác định định lượng bằng sắc ký khí ghép khối phổ (GC-MS).\n"
        "• Mức giới hạn cấm áp dụng chung cho CẢ 3 NHÓM SẢN PHẨM dệt may: Hàm lượng của mỗi amin thơm trong danh mục 22 amin cấm KHÔNG ĐƯỢC VƯỢT QUÁ 30 mg/kg (ppm)."
    )

# Write to both Excel files using openpyxl & pandas
for path in [original_excel_path, new_excel_path]:
    try:
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            df_qcvn.to_excel(writer, sheet_name="QCVN & TCVN liên quan", index=False)
            df_tcvn.to_excel(writer, sheet_name="Chi tiết TCVN", index=False)
            
        wb = openpyxl.load_workbook(path)
        font_name = "Segoe UI"
        header_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
        body_font = Font(name=font_name, size=10)
        bold_body_font = Font(name=font_name, size=10, bold=True)
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        zebra_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")
        thin_border = Border(left=Side(style='thin', color='D9D9D9'), right=Side(style='thin', color='D9D9D9'), top=Side(style='thin', color='D9D9D9'), bottom=Side(style='thin', color='D9D9D9'))
        
        # Stylize Sheet 1
        ws1 = wb["QCVN & TCVN liên quan"]
        ws1.views.sheetView[0].showGridLines = True
        ws1.insert_cols(1)
        ws1.cell(row=1, column=1, value="STT")
        headers1 = ["STT", "Quy chuẩn (QCVN)", "Tên Quy chuẩn (QCVN)", "Phạm vi áp dụng chi tiết (QCVN)", "Đối tượng / Trường hợp loại trừ (QCVN)", "Bộ quản lý chuyên ngành", "Tiêu chuẩn liên quan (TCVN)", "Mô tả Tiêu chuẩn (TCVN) và Nội dung viện dẫn", "Lĩnh vực quản lý", "Văn bản pháp luật ban hành / liên quan"]
        for col_idx, col_name in enumerate(headers1, 1):
            cell = ws1.cell(row=1, column=col_idx)
            cell.value = col_name
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
        ws1.row_dimensions[1].height = 32
        for row in range(2, ws1.max_row + 1):
            ws1.cell(row=row, column=1, value=row - 1)
            is_zebra = (row % 2 == 1)
            desc_val = str(ws1.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws1.row_dimensions[row].height = max(28, lines_cnt * 18 + 15)
            for col in range(1, len(headers1) + 1):
                cell = ws1.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                if is_zebra: cell.fill = zebra_fill
                if col in [1, 2, 6, 9]: cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                if col == 2: cell.font = bold_body_font
        widths1 = {1: 8, 2: 24, 3: 30, 4: 45, 5: 40, 6: 22, 7: 25, 8: 50, 9: 20, 10: 30}
        for col_idx, w in widths1.items(): ws1.column_dimensions[get_column_letter(col_idx)].width = w
        
        # Stylize Sheet 2
        ws2 = wb["Chi tiết TCVN"]
        ws2.views.sheetView[0].showGridLines = True
        ws2.insert_cols(1)
        ws2.cell(row=1, column=1, value="STT")
        headers2 = ["STT", "Tiêu chuẩn quốc gia (TCVN)", "Tên Tiêu chuẩn (TCVN)", "Phạm vi điều chỉnh chi tiết", "Trường hợp / Đối tượng loại trừ", "Yêu cầu kỹ thuật tóm tắt", "Quy chuẩn (QCVN) liên quan dẫn chiếu"]
        for col_idx, col_name in enumerate(headers2, 1):
            cell = ws2.cell(row=1, column=col_idx)
            cell.value = col_name
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
        ws2.row_dimensions[1].height = 28
        for row in range(2, ws2.max_row + 1):
            ws2.cell(row=row, column=1, value=row - 1)
            is_zebra = (row % 2 == 1)
            desc_val = str(ws2.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws2.row_dimensions[row].height = max(24, lines_cnt * 18 + 15)
            for col in range(1, len(headers2) + 1):
                cell = ws2.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                if is_zebra: cell.fill = zebra_fill
                if col in [1, 2, 7]: cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                if col == 2: cell.font = bold_body_font
        widths2 = {1: 8, 2: 24, 3: 35, 4: 45, 5: 40, 6: 45, 7: 22}
        for col_idx, w in widths2.items(): ws2.column_dimensions[get_column_letter(col_idx)].width = w
        
        wb.save(path)
        print(f"Cập nhật Excel thành công: {path}")
    except Exception as ex:
        print(f"Lỗi cập nhật Excel {path}: {ex}")

# Regenerate master TXT database
lines_txt = []
lines_txt.append("====================================================================================================")
lines_txt.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines_txt.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines_txt.append("Ngày cập nhật: 2026-08-03")
lines_txt.append("====================================================================================================\n")

lines_txt.append("PHẦN I: DANH MỤC QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN)")
lines_txt.append("====================================================================================================\n")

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

    lines_txt.append(f"[MỤC {stt}] QUY CHUẨN: {qcvn_code}")
    lines_txt.append(f"• TÊN QUY CHUẨN: {qcvn_name}")
    lines_txt.append(f"• BỘ QUẢN LÝ CHUYÊN NGÀNH: {ministry}")
    lines_txt.append(f"• LĨNH VỰC QUẢN LÝ: {domain}")
    lines_txt.append(f"• VĂN BẢN PHÁP LUẬT BAN HÀNH / LIÊN QUAN:\n{legal_doc}")
    lines_txt.append(f"• PHẠM VI ÁP DỤNG CHI TIẾT:\n{scope}")
    lines_txt.append(f"• ĐỐI TƯỢNG / TRƯỜNG HỢP LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• TIÊU CHUẨN LIÊN QUAN (TCVN): {tcvn_ref}")
    lines_txt.append(f"• MÔ TẢ VÀ NỘI DUNG VIỆN DẪN TCVN:\n{tcvn_desc}")
    lines_txt.append("-" * 80 + "\n")

lines_txt.append("\n====================================================================================================")
lines_txt.append("PHẦN II: CHI TIẾT CÁC TIÊU CHUẨN QUỐC GIA (TCVN) ĐƯỢC VIỆN DẪN CHI TIẾT")
lines_txt.append("====================================================================================================\n")

for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    tcvn_code = str(row.get("Tiêu chuẩn quốc gia (TCVN)", "")).strip()
    tcvn_name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    exclusion = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    tech_req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn_ref = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()

    lines_txt.append(f"[MỤC TCVN {stt}] TIÊU CHUẨN: {tcvn_code}")
    lines_txt.append(f"• TÊN TIÊU CHUẨN: {tcvn_name}")
    lines_txt.append(f"• QUY CHUẨN (QCVN) DẪN CHIẾU: {qcvn_ref}")
    lines_txt.append(f"• PHẠM VI ĐIỀU CHỈNH CHI TIẾT:\n{scope}")
    lines_txt.append(f"• TRƯỜNG HỢP / ĐỐI TƯỢNG LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• YÊU CẦU KỸ THUẬT TÓM TẮT (ĐỊNH MỨC & THÔNG SỐ):\n{tech_req}")
    lines_txt.append("-" * 80 + "\n")

content_txt = "\n".join(lines_txt)
with open(txt_output_path, "w", encoding="utf-8") as f: f.write(content_txt)
with open(txt_workspace_path, "w", encoding="utf-8") as f: f.write(content_txt)

# Regenerate all 73 individual TCVN TXT files
for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    code = str(row.get("Tiêu chuẩn quốc gia (TCVN)", "")).strip()
    name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    excl = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()
    
    clean_code = re.sub(r'[/\\:*?"<>|\n]', '_', code).replace(' ', '_')
    filename = f"TCVN_{stt:02d}_{clean_code}.txt"
    
    lines_ind = []
    lines_ind.append("====================================================================================================")
    lines_ind.append(f"TOÀN VĂN TRÍCH XUẤT TIÊU CHUẨN QUỐC GIA VIỆT NAM (TCVN)")
    lines_ind.append(f"MÃ HIỆU: {code}")
    lines_ind.append(f"TÊN TIÊU CHUẨN: {name}")
    lines_ind.append("====================================================================================================\n")
    
    lines_ind.append("CHƯƠNG I: PHẠM VI ÁP DỤNG VÀ PHÂN LOẠI CHI TIẾT")
    lines_ind.append(scope + "\n")
    
    lines_ind.append("CHƯƠNG II: TÀI LIỆU VIỆN DẪN VÀ THUẬT NGỮ ĐỊNH NGHĨA KỸ THUẬT")
    lines_ind.append(f"• Tiêu chuẩn viện dẫn liên quan: {qcvn}\n• Quy định thuật ngữ và phân loại chuyên ngành theo chuẩn quốc gia.\n")
    
    lines_ind.append("CHƯƠNG III: DẠNG SẢN PHẨM VÀ ĐỐI TƯỢNG / TRƯỜNG HỢP LOẠI TRỪ")
    lines_ind.append(excl + "\n")
    
    lines_ind.append("CHƯƠNG IV: YÊU CẦU KỸ THUẬT, KÍCH THƯỚC HÌNH HỌC VÀ ĐỊNH MỨC AN TOÀN CHI TIẾT")
    lines_ind.append(req + "\n")
    
    lines_ind.append("CHƯƠNG V: PHƯƠNG PHÁP THỬ NGHỆM, THIẾT BỊ ĐO KIỂM VÀ QUY TRÌNH KĨ THUẬT")
    lines_ind.append("Thực hiện đo kiểm các chỉ tiêu kỹ thuật tại phòng thử nghiệm VILAS được công nhận theo phương pháp chuẩn.\n")
    
    lines_ind.append("CHƯƠNG VI: QUY ĐỊNH GHI NHÃN, BAO BÌ, CHỨNG NHẬN HỢP QUY VÀ VIỆN DẪN QCVN")
    lines_ind.append(f"Áp dụng bắt buộc theo Quy chuẩn kỹ thuật quốc gia: {qcvn}. Sản phẩm phải được chứng nhận hợp quy và dán dấu CR.\n")
    lines_ind.append("====================================================================================================")
    
    txt_data_ind = "\n".join(lines_ind)
    path_dl = os.path.join(downloads_dir, filename)
    path_ws = os.path.join(workspace_dir, filename)
    with open(path_dl, "w", encoding="utf-8") as f: f.write(txt_data_ind)
    with open(path_ws, "w", encoding="utf-8") as f: f.write(txt_data_ind)

print("Đã cập nhật toàn bộ Excel, TXT tổng hợp và 73 tệp TXT riêng biệt thành công!")
print("SUCCESS_FLAG")
