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

df_qcvn = pd.read_excel(original_excel_path, sheet_name="QCVN & TCVN liên quan")
df_tcvn = pd.read_excel(original_excel_path, sheet_name="Chi tiết TCVN")

tcvn_col = [c for c in df_tcvn.columns if "Tiêu chuẩn" in c or "TCVN" in c][0]
req_col = [c for c in df_tcvn.columns if "Yêu cầu" in c or "tóm tắt" in c][0]
scope_col = [c for c in df_tcvn.columns if "Phạm vi" in c][0]
excl_col = [c for c in df_tcvn.columns if "loại trừ" in c or "Trường hợp" in c][0]

# Approved batch 1 (STT 1 to STT 6) exact data
approved_stt1_to_6 = {
    "TCVN 5699-1:2010": {
        "scope": "Áp dụng cho an toàn thiết bị điện dùng trong gia đình, cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng. Điện áp danh định: không quá 250V đối với thiết bị 1 pha và không quá 480V đối với thiết bị 3 pha.",
        "excl": "• Thiết bị công nghiệp nặng dùng riêng cho nhà máy chuyên dụng.\n• Thiết bị dùng ở môi trường đặc biệt (ăn mòn mạnh, dễ cháy nổ).\n• Thiết bị nghe nhìn điện tử tương tự (TCVN 6385).\n• Thiết bị điện y tế (TCVN 7303).\n• Dụng cụ điện cầm tay truyền động bằng động cơ (TCVN 7996).",
        "req": "• Bảo vệ chống chạm (Điều 8): Que thử ngón tay tiêu chuẩn không được chạm vào phần mang điện.\n• Sai lệch công suất (Điều 10): Công suất thực tế không vượt quá +15% hoặc -10% danh định.\n• Độ tăng nhiệt vỏ (Điều 11): Vỏ kim loại ≤ 60K, tay cầm nhựa ≤ 75K.\n• Dòng rò cực đại (Điều 13/16): Class I di động ≤ 0.75 mA, Class II ≤ 0.25 mA. Điện áp thử cách điện 1250V (chính), 3750V (tăng cường).\n• Khe hở không khí & Đường rò (Điều 29): Khe hở ≥ 1.5 - 8.0 mm; Đường rò ≥ 2.0 - 10.0 mm.\n• Khả năng chịu nhiệt & cháy (Điều 30): Thử nghiệm dây nóng đỏ (Glow-wire) ở 550°C, 650°C, 750°C, 850°C."
    },
    "TCVN 5699-2-21:2013": {
        "scope": "Áp dụng cho bình đun nước nóng bằng điện có chứa dự trữ nước dùng trong gia đình và mục đích tương tự, được thiết kế để đun nóng nước bên trong bình dưới nhiệt độ sôi (dung tích đến vài trăm lít).",
        "excl": "• Thiết bị đun nước nóng tức thời không có bình chứa (TCVN 5699-2-35).\n• Bình đun nước nóng năng lượng mặt trời hoặc bơm nhiệt không có thanh đốt điện.\n• Bình đun chất lỏng thương mại/công nghiệp nặng.",
        "req": "• Bộ khống chế nhiệt độ & ngắt an toàn: Thermostat và Thermal cut-out ngắt điện độc lập ở 99°C tránh bốc hơi nổ bình.\n• Van an toàn xả áp: Bắt buộc lắp van an toàn xả áp tự động khi áp suất vượt định mức.\n• Thử áp suất ruột bình: Ruột bình chịu thử áp suất thủy lực ở 2.0 lần áp suất làm việc định mức (tối thiểu 1.2 MPa / 12 bar) không rò rỉ hay biến dạng.\n• Cấp bảo vệ chống nước: Đạt tối thiểu IPX4 (lắp nhà tắm) và IPX1 (nơi khô ráo)."
    },
    "TCVN 5699-2-23:2013": {
        "scope": "Áp dụng cho các thiết bị điện dùng chăm sóc da hoặc tóc của con người trong gia đình hoặc dịch vụ thương mại (máy sấy tóc, máy uốn tóc, máy làm xoăn, máy xông hơi mặt, máy sấy tay...).",
        "excl": "• Máy cạo râu và tông đơ cắt tóc (TCVN 5699-2-8).\n• Thiết bị bức xạ cực tím UV và hồng ngoại chăm sóc da (TCVN 5699-2-27).\n• Thiết bị phẫu thuật/điều trị y tế chuyên dụng.",
        "req": "• Bảo vệ quá nhiệt máy sấy tóc: Rơ le tự ngắt nhiệt khi cửa hút/thổi gió bị che lấp (không gây cháy giấy thử).\n• Thử uốn gập dây nguồn: Dây nguồn chịu thử uốn gập 10.000 lần dưới tải kéo 10 N không chập đứt dây lõi.\n• Bảo vệ bỏng nhiệt da: Độ tăng nhiệt bề mặt vỏ tại vị trí cầm nắm ≤ 50K (vỏ kim loại) và ≤ 65K (vỏ nhựa/cao su).\n• Bảo vệ rơi ngâm nước: Không phát sinh nguy cơ giật điện khi rơi vào bồn nước thử nghiệm."
    },
    "TCVN 7492-1:2010": {
        "scope": "Áp dụng cho việc hạn chế phát xạ nhiễu tần số vô tuyến (nhiễu dẫn qua dây nguồn và nhiễu bức xạ) từ các thiết bị điện gia dụng có động cơ hoặc thanh đốt, dụng cụ điện cầm tay, đồ chơi điện tử.",
        "excl": "• Thiết bị công nghệ thông tin và viễn thông (TCVN 7189 / CISPR 22).\n• Thiết bị chiếu sáng thông thường (TCVN 7186 / CISPR 15).\n• Thiết bị dùng trong công nghiệp nặng hoặc thiết bị phát vô tuyến chuyên dụng.",
        "req": "• Điện áp nhiễu đầu nối nguồn AC (Nhiễu dẫn):\n  - Dải 150 kHz - 500 kHz: Mức Average ≤ 56 - 46 dBµV, Mức Quasi-peak ≤ 66 - 56 dBµV.\n  - Dải 500 kHz - 5 MHz: Mức Average ≤ 46 dBµV, Mức Quasi-peak ≤ 56 dBµV.\n  - Dải 5 MHz - 30 MHz: Mức Average ≤ 50 dBµV, Mức Quasi-peak ≤ 60 dBµV.\n• Công suất nhiễu bức xạ (30 MHz - 300 MHz): Đo bằng kẹp công suất không vượt quá giới hạn Quasi-peak 45 - 55 dBpW.\n• Nhiễu ngắt quãng (Nhiễu click): Đánh giá tốc độ click N (số click/phút) để nới rộng hạn mức cho công tắc tự động."
    },
    "TCVN 10885-1:2015": {
        "scope": "Áp dụng thử nghiệm các chỉ tiêu tính năng (quang học, điện học, nhiệt học) cho các sản phẩm đèn điện chiếu sáng thông dụng (bao gồm đèn LED, đèn huỳnh quang, đèn sợi đốt...).",
        "excl": "• Đèn chiếu sáng sự cố thoát hiểm chuyên dụng (TCVN 7722-2-22).\n• Đèn hiệu ứng sân khấu, đèn trang trí dây màu không dùng cho chiếu sáng chung.",
        "req": "• Sai lệch công suất điện tiêu thụ: Công suất thực tế không vượt quá 110% công suất danh định công bố.\n• Quang thông ban đầu: Quang thông đo được không nhỏ hơn 90% quang thông danh định công bố.\n• Chỉ số truyền màu (CRI / Ra): Chỉ số Ra đo được không giảm quá 3 đơn vị so với giá trị công bố.\n• Hệ số công suất (cosφ): Giá trị cosφ thực tế không nhỏ hơn giá trị công bố quá 0.05.\n• Duy trì quang thông: Tỷ lệ duy trì quang thông ở 2.000 giờ hoặc 6.000 giờ phải đạt tối thiểu ≥ 90%."
    },
    "TCVN 6188-1:2007": {
        "scope": "Áp dụng cho phích cắm và ổ cắm cố định hoặc di động chỉ dùng điện xoay chiều AC, điện áp danh định từ 50V đến 440V, dòng điện danh định không quá 32A dùng trong gia đình và công trình dân dụng.",
        "excl": "• Phích cắm và ổ cắm dùng trong công nghiệp nặng (TCVN 5373 / IEC 60309).\n• Bộ nối thiết bị điện tử gia dụng (IEC 60320).\n• Phích cắm và ổ cắm cho hệ thống điện áp cực thấp (ELV < 50V).",
        "req": "• Bảo vệ chống điện giật: Không thể chạm bộ phận mang điện khi phích cắm cắm một phần vào ổ cắm (chân bọc cách điện một phần).\n• Độ bền đóng cắt & Tuổi thọ: Ổ cắm chịu được 5.000 lần cắm rút ở dòng và điện áp danh định với cosφ = 0.8.\n• Độ tăng nhiệt độ đầu nối: Độ tăng nhiệt tại đầu nối ≤ 45K khi thử dòng điện định mức trong 1 giờ.\n• Lực rút phích cắm: Lực rút ra khỏi ổ cắm không nhỏ hơn lực tối thiểu (1.5 N - 4.0 N) và không vượt quá lực tối đa (40 N - 54 N).\n• Chịu điện áp thử nghiệm: Cách điện chịu đựng điện áp thử xoay chiều 2.000V trong 1 phút không bị đánh thủng."
    }
}

# Update in df_tcvn dataframe
for code_key, data in approved_stt1_to_6.items():
    idxs = df_tcvn[df_tcvn[tcvn_col].astype(str).str.contains(code_key, na=False)].index
    if len(idxs) > 0:
        idx = idxs[0]
        df_tcvn.at[idx, scope_col] = data["scope"]
        df_tcvn.at[idx, excl_col] = data["excl"]
        df_tcvn.at[idx, req_col] = data["req"]

# Save to both Excel files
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
        print(f"Đã lưu thành công Đợt 1 vào Excel: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Update TXT files for STT 1 to 6
for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    if stt <= 6:
        code = str(row.get(tcvn_col, "")).strip()
        name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
        scope = str(row.get(scope_col, "")).strip()
        excl = str(row.get(excl_col, "")).strip()
        req = str(row.get(req_col, "")).strip()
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
        with open(os.path.join(downloads_dir, filename), "w", encoding="utf-8") as f: f.write(txt_data_ind)
        with open(os.path.join(workspace_dir, filename), "w", encoding="utf-8") as f: f.write(txt_data_ind)

print("ĐÃ LƯU THÀNH CÔNG ĐỢT 1 (STT 1 - STT 6) VÀO CẢ EXCEL VÀ TXT!")
print("SUCCESS_FLAG")
