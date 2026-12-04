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
from update_all_approved_up_to_stt12 import reviewed_data_up_to_12

# Add STT 13, 14, 15, and 48 (TCVN 5586:1991)
reviewed_dict = reviewed_data_up_to_12.copy()

# STT 13: TCVN 7802-1:2007 (Dây đai an toàn toàn thân)
reviewed_dict[13] = {
    "scope": "Áp dụng kiểm tra an toàn kỹ thuật đối với dây đai an toàn chống rơi ngã cá nhân đeo toàn thân (Full body harness) dùng cho công nhân làm việc trên cao (xây dựng, ngầm, cột điện, giàn giáo).",
    "excl": "• Dây đai an toàn dùng trong môn thể thao leo núi mạo hiểm.\n• Dây đai thắt lưng an toàn ngồi đơn thuần không có bộ phận ôm vai/đùi.",
    "req": "• Tải trọng kéo đứt tĩnh cực đại: Dây đai dệt và các móc khóa kim loại chịu lực kéo đứt tĩnh tối thiểu ≥ 15.0 kN (1.500 kg) trong 3 phút không đứt hay biến dạng chốt.\n• Thử rơi tự do động: Hình nộm 100 kg rơi tự do từ độ cao 2.0 m dây không bị đứt và hình nộm không bị văng ra ngoài.\n• Chịu ăn mòn kim loại: Vòng D-ring kim loại chịu thử nghiệm sương muối 24 giờ không bị gỉ sét."
}

# STT 14: TCVN 7652:2007 (Giày ủng an toàn bảo hộ lao động)
reviewed_dict[14] = {
    "scope": "Áp dụng cho các loại giày ủng an toàn bảo vệ chân người lao động khỏi nguy cơ va đập nặng, dập ngón chân, đinh nhọn đâm xuyên, trượt ngã và hóa chất.",
    "excl": "• Giày dép thời trang thông thường.\n• Giày thi đấu thể thao.\n• Giày cách điện cao áp chuyên dụng (TCVN 5588).",
    "req": "• Chống va đập mũi giày: Nắp lót mũi thép chịu năng lượng va đập ≥ 200 J (khối lượng 20 kg rơi từ 1.0 m) khoảng trống an toàn ngón chân ≥ 14.0 mm.\n• Chống nén ép cố định: Mũi thép chịu lực nén tĩnh ≥ 15.0 kN (1.500 kg).\n• Chống đâm xuyên đế: Lót chống đâm xuyên chịu lực đâm đinh nhọn ≥ 1.100 N.\n• Độ bền uốn & chống trượt: Đế chịu uốn gập 30.000 lần không nứt vỡ; Chống trượt bề mặt gạch men phủ xà phòng."
}

# STT 15: TCVN 5588:1991 (Ủng cao su cách điện)
reviewed_dict[15] = {
    "scope": "Áp dụng cho ủng cao su cách điện dùng bảo vệ chân người lao động khỏi bị điện giật khi làm việc trên mạng điện hạ áp và trung áp.",
    "excl": "• Ủng cao su bảo hộ chống hóa chất hoặc ủng đi mưa thông thường không có tính năng cách điện.",
    "req": "• Điện áp thử nghiệm chịu đựng: Ủng hạ áp chịu điện áp thử 5 kV AC; Ủng trung áp chịu điện áp thử 15 kV AC trong thời gian 1 phút không bị đánh thủng.\n• Dòng điện rò cực đại: Dòng rò thử nghiệm không vượt quá 9.0 mA.\n• Độ bền cơ học: Độ bền kéo đứt cao su đế ủng ≥ 12 MPa, độ giãn dài khi đứt ≥ 450%."
}

# STT 48: TCVN 5586:1991 (Găng tay cách điện - exact match!)
reviewed_dict[48] = {
    "scope": "Áp dụng cho găng tay làm bằng cao su hoặc vật liệu polyme cách điện dùng để bảo vệ thợ điện khi làm việc trực tiếp trên mạng điện hạ áp, trung áp và cao áp.",
    "excl": "• Găng tay y tế khám bệnh/phẫu thuật.\n• Găng tay bảo hộ chống hóa chất hoặc chống cắt cơ học không có tính năng cách điện.",
    "req": "• Phân 06 CẤP ĐIỆN ÁP BẢO VỆ: Cấp 00 (đến 500V, thử 2.5kV), Cấp 0 (đến 1000V, thử 5kV), Cấp 1 (đến 7.5kV, thử 10kV), Cấp 2 (đến 17kV, thử 20kV), Cấp 3 (đến 26.5kV, thử 30kV), Cấp 4 (đến 36kV, thử 40kV).\n• Dòng điện rò thử nghiệm: Dòng rò trong 3 phút thử điện áp không vượt quá giới hạn (2 - 16 mA) cho từng cấp.\n• Độ bền cơ học: Độ bền kéo đứt cao su găng tay ≥ 14 MPa, độ giãn dài khi đứt ≥ 600%."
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
        print(f"Cập nhật thành công TCVN 5586:1991 (STT 48) tại: {path}")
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

# Write 73 clean individual TXT files
for idx, row in df_tcvn_clean.iterrows():
    raw_code = str(row["Tiêu chuẩn quốc gia (TCVN)"]).strip().split('\n')[0] # e.g. "TCVN 5699-1:2010"
    name = str(row["Tên Tiêu chuẩn (TCVN)"]).strip()
    scope = str(row["Phạm vi điều chỉnh chi tiết"]).strip()
    excl = str(row["Trường hợp / Đối tượng loại trừ"]).strip()
    req = str(row["Yêu cầu kỹ thuật tóm tắt"]).strip()
    qcvn = str(row["Quy chuẩn (QCVN) liên quan dẫn chiếu"]).strip()
    
    clean_filename = raw_code.replace(":", "-").replace("/", "_") + ".txt"
    
    file_ind_lines = []
    file_ind_lines.append("====================================================================================================")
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
    with open(os.path.join(downloads_dir, clean_filename), "w", encoding="utf-8") as f: f.write(ind_text)
    with open(os.path.join(workspace_dir, clean_filename), "w", encoding="utf-8") as f: f.write(ind_text)

print("ĐÃ CẬP NHẬT THÀNH CÔNG TCVN 5586:1991 VÀO TỆP TXT TƯƠNG ỨNG TCVN 5586-1991.txt!")
print("SUCCESS_FLAG")
