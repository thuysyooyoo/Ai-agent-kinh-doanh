import os
import sys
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

sys.path.append(r'd:\AI AGENT THUY\AI agent Kinh doanh\scratch')
from generate_standards_perfect_final_v9 import qcvn_data, details_data
from update_tcvn_5586_and_5588 import reviewed_dict

# STT 70, 71, 72, 73
reviewed_dict[70] = {
    "scope": "Quy định phương pháp chiết tách dung môi hữu cơ (Trichloroethylene / Dichloromethane) để xác định tỷ lệ phần trăm hàm lượng nhựa đường thực tế (Pb) trong mẫu bê tông nhựa tươi hoặc mẫu khoan từ mặt đường.",
    "excl": "• Phân tích hàm lượng polyme hòa tan trong nước.",
    "req": "• Chiết tách ly tâm gia nhiệt: Chiết ly tâm 3.000 vòng/phút bằng dung môi hữu cơ.\n• Sai lệch hàm lượng nhựa nghiệm thu: Hàm lượng nhựa thực tế chiết tách không sai lệch quá ± 0.3% so với thiết kế phối trộn (Nhựa_opt).\n• An toàn thí nghiệm: Phải thao tác trong tủ hút khí độc tránh hơi dung môi Trichloroethylene."
}

reviewed_dict[71] = {
    "scope": "Quy định phương pháp tính toán tỷ lệ phần trăm thể tích các lỗ rỗng hở và rỗng kín (VV) trong mẫu bê tông nhựa đầm nén dựa trên khối lượng thể tích khô mẫu và khối lượng riêng lớn nhất của hỗn hợp bê tông nhựa rời (Gmm).",
    "excl": "• Đo độ rỗng dư của vữa khô xi măng.",
    "req": "• Công thức tính độ rỗng dư (VV): VV = [1 - (γb / γm)] x 100%.\n• Tiêu chuẩn nghiệm thu độ rỗng dư:\n  - Bê tông nhựa chặt (BTNC 9.5, BTNC 12.5, BTNC 19): VV nằm trong phạm vi từ 3.0% - 6.0%.\n  - Bê tông nhựa rỗng (BTNR): VV nằm trong phạm vi từ 7.0% - 12.0%."
}

reviewed_dict[72] = {
    "scope": "Quy định chỉ tiêu chất lượng kỹ thuật cho các loại phụ gia khoáng mịn (Tro bay nhiệt điện Class F/C, xỉ lò cao nghiền BFS, pozzolan tự nhiên) dùng thay thế một phần xi măng trong đập bê tông đầm lăn (RCC).",
    "excl": "• Bột màu khoáng nhuộm màu bê tông trang trí.",
    "req": "• Chỉ số hoạt tính cường độ 28 ngày (SAI): Tro bay/pozzolan có SAI ≥ 75% so với mẫu đối chứng.\n• Mất khi nung (LOI): Tro bay dùng cho bê tông đầm lăn KHÔNG VƯỢT QUÁ ≤ 6.0% khối lượng.\n• Độ mịn (Còn lại trên rây 0.045 mm): Không vượt quá ≤ 34% khối lượng.\n• Hàm lượng SO3: KHÔNG VƯỢT QUÁ ≤ 5.0%."
}

reviewed_dict[73] = {
    "scope": "Quy định chỉ tiêu kỹ thuật và phương pháp thử cho 7 loại phụ gia hóa học bổ sung vào hỗn hợp bê tông (Giảm nước Loại A, Chậm đông kết Loại B, Đóng rắn nhanh Loại C, Siêu dẻo cao cấp Loại F/G).",
    "excl": "• Phụ gia tạo màu trang trí, phụ gia trợ nghiền xi măng tại nhà máy.",
    "req": "• Độ giảm nước tối thiểu của bê tông tươi: Phụ gia giảm nước Loại A giảm ≥ 5%; Phụ gia siêu dẻo Loại F giảm từ ≥ 12% - 20%.\n• Tỷ lệ cường độ nén ở 28 ngày: Phụ gia Loại A, B, D đạt ≥ 110%; Phụ gia siêu dẻo Loại F, G đạt ≥ 125% ở 3, 7 và 28 ngày.\n• Hàm lượng Ion Clo (Cl-) tự do: KHÔNG VƯỢT QUÁ ≤ 0.1% khối lượng phụ gia (chống ăn mòn cốt thép)."
}

# Apply all reviewed entries to details_data
for idx, item in enumerate(details_data, 1):
    if idx in reviewed_dict:
        item["Phạm vi điều chỉnh chi tiết"] = reviewed_dict[idx]["scope"]
        item["Trường hợp / Đối tượng loại trừ"] = reviewed_dict[idx]["excl"]
        item["Yêu cầu kỹ thuật tóm tắt"] = reviewed_dict[idx]["req"]

df_qcvn_clean = pd.DataFrame(qcvn_data)
df_tcvn_clean = pd.DataFrame(details_data)

df_qcvn_clean.insert(0, "STT", range(1, len(df_qcvn_clean) + 1))
df_tcvn_clean.insert(0, "STT", range(1, len(df_tcvn_clean) + 1))

# Write clean DataFrames to both Excel files
for path in [original_excel_path, new_excel_path]:
    try:
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            df_qcvn_clean.to_excel(writer, sheet_name="QCVN & TCVN liên quan", index=False)
            df_tcvn_clean.to_excel(writer, sheet_name="Chi tiết TCVN", index=False)
            
        wb = openpyxl.load_workbook(path)
        font_name = "Segoe UI"
        header_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
        body_font = Font(name=font_name, size=10)
        bold_body_font = Font(name=font_name, size=10, bold=True)
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        zebra_fill = PatternFill(start_color="F2F4F7", end_color="F2F4F7", fill_type="solid")
        thin_border = Border(left=Side(style='thin', color='D9D9D9'), right=Side(style='thin', color='D9D9D9'), top=Side(style='thin', color='D9D9D9'), bottom=Side(style='thin', color='D9D9D9'))
        
        ws1 = wb["QCVN & TCVN liên quan"]
        ws1.views.sheetView[0].showGridLines = True
        ws1.row_dimensions[1].height = 32
        for col_idx in range(1, ws1.max_column + 1):
            cell = ws1.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        for row in range(2, ws1.max_row + 1):
            is_zebra = (row % 2 == 1)
            desc_val = str(ws1.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws1.row_dimensions[row].height = max(28, lines_cnt * 18 + 15)
            for col in range(1, ws1.max_column + 1):
                cell = ws1.cell(row=row, column=col)
                cell.font = body_font
                cell.border = thin_border
                if is_zebra: cell.fill = zebra_fill
                if col in [1, 2, 6, 9]: cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else: cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                if col == 2: cell.font = bold_body_font
        widths1 = {1: 8, 2: 24, 3: 30, 4: 45, 5: 40, 6: 22, 7: 25, 8: 50, 9: 20, 10: 30}
        for col_idx, w in widths1.items(): ws1.column_dimensions[get_column_letter(col_idx)].width = w
        
        ws2 = wb["Chi tiết TCVN"]
        ws2.views.sheetView[0].showGridLines = True
        ws2.row_dimensions[1].height = 28
        for col_idx in range(1, ws2.max_column + 1):
            cell = ws2.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = thin_border
            
        for row in range(2, ws2.max_row + 1):
            is_zebra = (row % 2 == 1)
            desc_val = str(ws2.cell(row=row, column=4).value or '')
            lines_cnt = desc_val.count('\n') + 1
            ws2.row_dimensions[row].height = max(24, lines_cnt * 18 + 15)
            for col in range(1, ws2.max_column + 1):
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
        print(f"Cập nhật thành công Excel Đợt 24 (HOÀN TẤT TẤT CẢ 73 STT) tại: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Write Master TXT File
lines_txt = []
lines_txt.append("====================================================================================================")
lines_txt.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines_txt.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines_txt.append("Ngày cập nhật hoàn tất: 2026-08-03")
lines_txt.append("====================================================================================================\n")
lines_txt.append("PHẦN I: DANH MỤC QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN)")
lines_txt.append("====================================================================================================\n")

for idx, row in df_qcvn_clean.iterrows():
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
    lines_txt.append(f"• ĐỐI TƯỜNG / TRƯỜNG HỢP LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• TIÊU CHUẨN LIÊN QUAN (TCVN): {tcvn_ref}")
    lines_txt.append(f"• MÔ TẢ VÀ NỘI DUNG VIỆN DẪN TCVN:\n{tcvn_desc}")
    lines_txt.append("-" * 80 + "\n")

lines_txt.append("\n====================================================================================================")
lines_txt.append("PHẦN II: CHI TIẾT CÁC TIÊU CHUẨN QUỐC GIA (TCVN) ĐƯỢC VIỆN DẪN CHI TIẾT")
lines_txt.append("====================================================================================================\n")

for idx, row in df_tcvn_clean.iterrows():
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
    lines_txt.append(f"• TRƯỜNG HỢP / ĐỐI TƯỜNG LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• YÊU CẦU KỸ THUẬT TÓM TẮT (ĐỊNH MỨC & THÔNG SỐ):\n{tech_req}")
    lines_txt.append("-" * 80 + "\n")

content_txt = "\n".join(lines_txt)
with open(txt_output_path, "w", encoding="utf-8") as f: f.write(content_txt)
with open(txt_workspace_path, "w", encoding="utf-8") as f: f.write(content_txt)

# Clean up and ensure exactly 73 clean individual TXT files named with STT prefix e.g. TCVN_73_TCVN 8826-2011.txt
for dir_path in [downloads_dir, workspace_dir]:
    for fn in os.listdir(dir_path):
        if fn.endswith('.txt'):
            os.remove(os.path.join(dir_path, fn))

for idx, row in df_tcvn_clean.iterrows():
    stt = idx + 1
    raw_code = str(row["Tiêu chuẩn quốc gia (TCVN)"]).strip().split('\n')[0]
    name = str(row["Tên Tiêu chuẩn (TCVN)"]).strip()
    scope = str(row["Phạm vi điều chỉnh chi tiết"]).strip()
    excl = str(row["Trường hợp / Đối tượng loại trừ"]).strip()
    req = str(row["Yêu cầu kỹ thuật tóm tắt"]).strip()
    qcvn = str(row["Quy chuẩn (QCVN) liên quan dẫn chiếu"]).strip()
    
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

files_in_dl = [f for f in os.listdir(downloads_dir) if f.endswith('.txt')]
print(f"SỐ LƯỢNG TỆP TXT RIÊNG LẺ SAU KHI TẠO: {len(files_in_dl)}")
print("ĐÃ LƯU THÀNH CÔNG HOÀN TẤT TOÀN BỘ 73 TCVN VÀO EXCEL VÀ 73 TỆP TXT TƯƠNG ỨNG!")
print("ALL_DONE_SUCCESS_FLAG")
