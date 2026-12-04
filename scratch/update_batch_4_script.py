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

# STT 10, 11, 12
reviewed_dict[10] = {
    "scope": "Áp dụng kiểm tra an toàn kỹ thuật đối với 04 kiểu mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện (Mũ che nửa đầu, che 3/4 đầu, che cả đầu và hàm - Full-face, mũ lật hàm).",
    "excl": "• Mũ an toàn dùng trong thể thao chuyên nghiệp (đua xe công thức 1, leo núi).\n• Mũ an toàn công nghiệp bảo hộ lao động (TCVN 6407).\n• Mũ bảo hiểm quân sự, công an chuyên dụng.",
    "req": "• Gia tốc va đập hấp thụ xung lực: Gia tốc dội ngược cực đại ≤ 300g; Thời gian gia tốc > 150g không kéo dài quá 5 ms.\n• Thử đâm xuyên: Mũi đâm 3.0 kg rơi 1.0 m không đâm xuyên qua vỏ mũ chạm mô hình đầu.\n• Quai đeo & Khóa quai: Tải trọng kéo 225 N độ giãn ≤ 25 mm; Khả năng chịu lực kéo đứt ≥ 500 N không tuột khóa.\n• Kính che mặt mũ: Độ truyền quang ≥ 85% (kính trong); Chịu va đập viên thép 6.0 mm bắn tốc độ 60 m/s không rạn nứt nát."
}

reviewed_dict[11] = {
    "scope": "Quy định bắt buộc về loại, số lượng, vị trí trang bị và bố trí phương tiện PCCC (bình chữa cháy, hệ thống báo cháy, họng nước, vòi phun, mặt nạ phòng độc) cho các nhà và công trình dân dụng, công nghiệp.",
    "excl": "• Công trình hầm ngầm giao thông đặc biệt có quy định PCCC riêng.\n• Tàu thủy, máy bay và phương tiện giao thông vận tải chuyên dụng.",
    "req": "• Bố trí bình chữa cháy xách tay: Bán kính bảo vệ tối đa của 01 bình chữa cháy không vượt quá 15.0 m (nhà nguy hiểm cháy cao) và 20.0 m (nhà nguy hiểm cháy trung bình/thấp).\n• Mặt nạ lọc độc sự cố: Khách sạn, nhà chung cư cao tầng trên 9 tầng bắt buộc trang bị tối thiểu 01 mặt nạ lọc độc cách ly cho mỗi người sinh sống/làm việc.\n• Định mức vòi chữa cháy: Đường kính họng nước tối thiểu 50 mm hoặc 65 mm, áp suất nước lăng phun ≥ 0.2 MPa (2.0 bar)."
}

reviewed_dict[12] = {
    "scope": "Quy định các yêu cầu an toàn chung về quản lý, đóng gói, ghi nhãn, bảo quản, sản xuất và vận chuyển các loại hóa chất nguy hiểm (dễ cháy, dễ nổ, độc hại, ăn mòn, oxy hóa mạnh).",
    "excl": "• Thuốc bảo vệ thực vật và phân bón hóa học (Bộ NN&PTNT).\n• Hóa chất chất phóng xạ hạt nhân (Luật Năng lượng nguyên tử).\n• Dược phẩm và mỹ phẩm sử dụng cho người (Bộ Y tế).",
    "req": "• Phiếu an toàn hóa chất (MSDS): Bắt buộc có MSDS gồm 16 mục bằng tiếng Việt.\n• Nhà kho bảo quản hóa chất: Thông gió kho độc hại đạt 6-12 lần thể tích/giờ; Nền kho chống thấm dung dịch hóa chất và có đê bao thu gom rò rỉ dung tích tối thiểu bằng 110% thể tích bồn lớn nhất.\n• Trang bị bảo hộ cá nhân: Bố trí vòi rửa mắt và vòi tắm khẩn cấp trong bán kính không quá 15.0 m từ vị trí thao tác hóa chất ăn mòn."
}

# Apply to details_data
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
        print(f"Cập nhật thành công Excel Đợt 4 (STT 10-12) tại: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Write Master TXT File
lines_txt = []
lines_txt.append("====================================================================================================")
lines_txt.append("CƠ SỞ DỮ LIỆU TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) QUẢN LÝ HÀNG HÓA RỦI RO")
lines_txt.append("Dùng cho Hệ thống AI, RAG Tra cứu, Biên soạn Hồ sơ Pháp lý & Hợp quy")
lines_txt.append("Ngày cập nhật: 2026-08-03")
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
    lines_txt.append(f"• ĐỐI TƯỢNG / TRƯỜNG HỢP LOẠI TRỪ:\n{exclusion}")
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
    lines_txt.append(f"• TRƯỜNG HỢP / ĐỐI TƯỢNG LOẠI TRỪ:\n{exclusion}")
    lines_txt.append(f"• YÊU CẦU KỸ THUẬT TÓM TẮT (ĐỊNH MỨC & THÔNG SỐ):\n{tech_req}")
    lines_txt.append("-" * 80 + "\n")

content_txt = "\n".join(lines_txt)
with open(txt_output_path, "w", encoding="utf-8") as f: f.write(content_txt)
with open(txt_workspace_path, "w", encoding="utf-8") as f: f.write(content_txt)

# Write 73 clean individual TXT files named with STT prefix e.g. TCVN_10_TCVN 5756-2017.txt
for idx, row in df_tcvn_clean.iterrows():
    stt = idx + 1
    raw_code = str(row["Tiêu chuẩn quốc gia (TCVN)"]).strip().split('\n')[0] # e.g. "TCVN 5756:2017"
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

print("ĐÃ LƯU THÀNH CÔNG ĐỢT 4 (STT 10, STT 11, STT 12) VÀO EXCEL VÀ CÁC TỆP TXT TƯƠNG ỨNG!")
print("SUCCESS_FLAG")
