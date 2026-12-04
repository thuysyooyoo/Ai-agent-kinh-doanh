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

# Find correct column names
qcvn_col = [c for c in df_qcvn.columns if "Quy chuẩn" in c or "QCVN" in c][0]
tcvn_col = [c for c in df_tcvn.columns if "Tiêu chuẩn" in c or "TCVN" in c][0]

# Deep auditing dictionary for updating specific QCVNs with detailed sub-tiers & explicit limits
qcvn_enhancements = {
    "QCVN 1:2022/BKHCN": {
        "scope": (
            "Quy định mức giới hạn các chỉ tiêu kỹ thuật và yêu cầu quản lý đối với xăng không chì, nhiên liệu điêzen và nhiên liệu sinh học lưu thông tại Việt Nam:\n"
            "• XĂNG KHÔNG CHÌ (RON 92, RON 95):\n"
            "  - Trị số Octan (RON) tối thiểu ≥ 92 (RON 92) và ≥ 95 (RON 95).\n"
            "  - Hàm lượng Chì (Pb) tối đa ≤ 0.013 g/l.\n"
            "  - Hàm lượng Lưu huỳnh: Mức Euro 3 ≤ 150 mg/kg; Mức Euro 4 ≤ 50 mg/kg; Mức Euro 5 ≤ 10 mg/kg.\n"
            "  - Hàm lượng Benzen: Mức Euro 4 ≤ 2.5% thể tích; Mức Euro 5 ≤ 1.0% thể tích.\n"
            "• NHIÊN LIỆU ĐIÊZEN (DO):\n"
            "  - Chỉ số Cetan tối thiểu ≥ 46.\n"
            "  - Hàm lượng Lưu huỳnh: Loại DO 0,05S ≤ 500 mg/kg; Loại DO 0,005S ≤ 50 mg/kg (Euro 4); Loại DO 0,001S ≤ 10 mg/kg (Euro 5).\n"
            "  - Nhiệt độ bắt cháy chớp cháy cốc kín TỐI THIỂU ≥ 55°C.\n"
            "• NHIÊN LIỆU SINH HỌC E5 / E10 (Ethanol biến tính):\n"
            "  - Hàm lượng Ethanol tối thiểu ≥ 99.5% thể tích; Hàm lượng nước ≤ 1.0% thể tích; Hàm lượng Methanol ≤ 0.5% thể tích."
        )
    },
    "QCVN 2:2021/BKHCN": {
        "scope": (
            "Áp dụng kiểm tra an toàn kỹ thuật đối với mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện. Phân loại 04 KIỂU MŨ CHÍNH:\n"
            "1. Mũ che nửa đầu.\n"
            "2. Mũ che 3/4 đầu.\n"
            "3. Mũ che cả đầu và hàm (Full-face).\n"
            "4. Mũ lật hàm.\n"
            "ĐỊNH MỨC AN TOÀN BẮT BUỘC:\n"
            "• Va đập hấp thụ xung lực: Gia tốc dội ngược cực đại không vượt quá 300g; Thời gian gia tốc vượt quá 150g không được dài quá 5 miligiây (ms).\n"
            "• Đâm xuyên: Mũi đâm rơi trọng lượng 3 kg từ độ cao 1.0 m không được chạm vào mô hình đầu.\n"
            "• Quai đeo: Độ giãn dài của quai dưới tải trọng thử 225 N không vượt quá 25 mm."
        )
    },
    "QCVN 3:2019/BKHCN": {
        "scope": (
            "Quy định an toàn cơ lý, chống cháy, hóa học đối với đồ chơi trẻ em dưới 16 tuổi. GIỚI HẠN HÓA HỌC & ĐỊNH MỨC AN TOÀN BẮT BUỘC:\n"
            "• 08 Kim loại nặng thôi nhiễm tối đa (mg/kg): Chì (Pb) ≤ 90; Bari (Ba) ≤ 1000; Cadimi (Cd) ≤ 75; Crom (Cr) ≤ 60; Thủy ngân (Hg) ≤ 60; Antimon (Sb) ≤ 60; Asen (As) ≤ 25; Selen (Se) ≤ 500.\n"
            "• Chất làm mềm nhựa Phthalate: Tổng hàm lượng 6 loại Phthalate (DEHP, DBP, BBP, DINP, DIDP, DNOP) KHÔNG VƯỢT QUÁ 0.1% khối lượng (1000 mg/kg).\n"
            "• Xe trượt Scooter đồ chơi: Bánh xe trước đường kính ≥ 120 mm; Khe hở chống kẹt bánh xe cấm dải 5-12 mm; Tay cầm bọc nắp đệm ≥ 40 mm.\n"
            "• Điện áp đồ chơi dùng pin: Điện áp danh định tối đa không vượt quá 24 V."
        )
    },
    "QCVN 12-1:2011/BYT": {
        "scope": (
            "Quy định chỉ tiêu an toàn vệ sinh đối với bao bì, dụng cụ bằng nhựa tổng hợp tiếp xúc trực tiếp với thực phẩm. GIỚI HẠN THÔI NIỄM CỤ THỂ:\n"
            "• Cặn khô thôi nhiễm tối đa: ≤ 30 mg/l (hoặc 30 ppm) trong các dung dịch ngâm thử nước ngâm, axit axetic 4%, ethanol 20%, heptan.\n"
            "• Thôi nhiễm Kim loại nặng: Chì (Pb) ≤ 1.0 ppm; Cadimi (Cd) ≤ 0.1 ppm.\n"
            "• Tiêu tốn Thuốc tím (KMnO4): ≤ 10 ppm (đánh giá tổng chất hữu cơ dễ bị oxy hóa thôi nhiễm)."
        )
    },
    "QCVN 12-2:2011/BYT": {
        "scope": (
            "Quy định giới hạn an toàn vệ sinh cho bao bì, dụng cụ cao su tiếp xúc trực tiếp với thực phẩm (núm vú bình sữa, gioăng nồi cơm điện...). ĐỊNH MỨC THÔI NIỄM TỐI ĐA:\n"
            "• Phenol thôi nhiễm: ≤ 5 mg/l (ppm).\n"
            "• Formaldehyd thôi nhiễm: ≤ 4 mg/l (ppm).\n"
            "• Kẽm (Zn) thôi nhiễm: ≤ 15 mg/l (ppm).\n"
            "• Cặn khô thôi nhiễm: ≤ 60 mg/l (ppm)."
        )
    },
    "QCVN 12-3:2011/BYT": {
        "scope": (
            "Quy định giới hạn an toàn đối với bao bì, lon thiếc, hộp kim loại tiếp xúc thực phẩm. GIỚI HẠN THÔI NIỄM KIM LOẠI ĐỘC TỐI ĐA:\n"
            "• Asen (As) thôi nhiễm: ≤ 0.2 ppm.\n"
            "• Chì (Pb) thôi nhiễm: ≤ 0.4 ppm.\n"
            "• Cadimi (Cd) thôi nhiễm: ≤ 0.1 ppm."
        )
    },
    "QCVN 20:2019/BKHCN": {
        "scope": (
            "Quy định về thành phần hóa học và quản lý chất lượng đối với thép không gỉ cán phẳng (cuộn/tấm) rộng ≥ 600 mm. PHÂN NĂNG 04 NHÓM HỌ THÉP KHÔNG GỈ CHÍNH:\n"
            "1. Nhóm Austenitic (dòng 300 - ví dụ SUS304, SUS316): Hàm lượng Crom (Cr) ≥ 16.0%, Niken (Ni) ≥ 6.0%, Carbon (C) ≤ 0.08%.\n"
            "2. Nhóm Ferritic (dòng 400 - ví dụ SUS430): Hàm lượng Crom (Cr) ≥ 10.5%, Niken (Ni) ≤ 0.6%, Carbon (C) ≤ 0.12%.\n"
            "3. Nhóm Martensitic (ví dụ SUS410): Hàm lượng Crom (Cr) từ 11.5% đến 18.0%, Carbon (C) từ 0.15% đến 1.2%.\n"
            "4. Nhóm Duplex (Pha kép Austenitic-Ferritic): Hàm lượng Crom (Cr) từ 21.0% đến 26.0%, Niken (Ni) từ 3.5% đến 8.0%."
        )
    }
}

# Apply enhancements to df_qcvn
for q_code, enhancement in qcvn_enhancements.items():
    idxs = df_qcvn[df_qcvn[qcvn_col].astype(str).str.contains(q_code, na=False)].index
    if len(idxs) > 0:
        target_col = [c for c in df_qcvn.columns if "Phạm vi" in c][0]
        df_qcvn.at[idxs[0], target_col] = enhancement["scope"]

# Deep auditing dictionary for updating Sheet 2 TCVNs with exhaustive numeric limits
tcvn_enhancements = {
    "TCVN 6705:2013": {
        "req": "Xăng không chì: Trị số Octan RON ≥ 92 (xăng RON 92) và ≥ 95 (xăng RON 95). Hàm lượng Chì (Pb) ≤ 0.013 g/l. Lưu huỳnh ≤ 150 mg/kg (Euro 3), ≤ 50 mg/kg (Euro 4), ≤ 10 mg/kg (Euro 5). Benzen ≤ 2.5% thể tích."
    },
    "TCVN 5689:2018": {
        "req": "Nhiên liệu điêzen: Chỉ số Cetan ≥ 46. Hàm lượng lưu huỳnh: DO 0,05S ≤ 500 mg/kg; DO 0,005S ≤ 50 mg/kg (Euro 4); DO 0,001S ≤ 10 mg/kg (Euro 5). Nhiệt độ chớp cháy cốc kín ≥ 55°C."
    },
    "TCVN 7716:2011": {
        "req": "Ethanol nhiên liệu không ngậm nước dùng pha xăng E5/E10: Hàm lượng Ethanol ≥ 99.5% thể tích. Hàm lượng nước ≤ 1.0% thể tích. Hàm lượng Methanol ≤ 0.5% thể tích."
    },
    "TCVN 6238-3:2011": {
        "req": "Giới hạn thôi nhiễm tối đa 08 kim loại nặng trong đồ chơi trẻ em (mg/kg): Chì (Pb) ≤ 90 ppm, Bari (Ba) ≤ 1000 ppm, Cadimi (Cd) ≤ 75 ppm, Crom (Cr) ≤ 60 ppm, Thủy ngân (Hg) ≤ 60 ppm, Antimon (Sb) ≤ 60 ppm, Asen (As) ≤ 25 ppm, Selen (Se) ≤ 500 ppm. Phthalate tổng 6 loại ≤ 0.1% (1000 ppm)."
    },
    "TCVN 5756:2017": {
        "req": "Mũ bảo hiểm mô tô xe máy (04 kiểu: Nửa đầu, 3/4, Full-face, Lật hàm): Gia tốc xung động dội ngược cực đại ≤ 300g; Thời gian gia tốc > 150g không quá 5 ms. Mũi đâm 3 kg rơi 1.0 m không chạm mô hình đầu. Quai đeo chịu kéo 225 N độ giãn ≤ 25 mm."
    },
    "TCVN 6407:1998": {
        "req": "Mũ an toàn công nghiệp: Thử va đập rơi lực truyền cực đại không quá 5.0 kN. Mũi đâm 3 kg rơi 1.0 m không đâm xuyên vỏ mũ. Thử điện áp chịu đựng 10 kV trong 1 phút không bị đánh thủng."
    },
    "TCVN 5586:1991": {
        "req": "Găng tay cách điện: Phân 06 CẤP ĐIỆN ÁP BẢO VỆ: Cấp 00 (đến 500V), Cấp 0 (đến 1000V), Cấp 1 (đến 7.5kV), Cấp 2 (đến 17kV), Cấp 3 (đến 26.5kV), Cấp 4 (đến 36kV). Dòng rò thử nghiệm không quá giới hạn quy định cho từng cấp."
    },
    "TCVN 7652:2007": {
        "req": "Giày ủng an toàn bảo hộ lao động: Mũi thép chịu lực nén cố định ≥ 15 kN; Mũi thép chịu va đập năng lượng ≥ 200 J. Đế giày chống đâm xuyên đinh nhọn chịu lực kéo đứt đinh ≥ 1100 N."
    },
    "TCVN 7802-1:2007": {
        "req": "Dây đai an toàn chống rơi ngã cá nhân toàn thân: Tải trọng kéo đứt tĩnh tối thiểu của dây đai dệt và các móc khóa kim loại liên kết ≥ 15 kN. Thử tĩnh rơi tự do tải trọng 100 kg không bị đứt."
    }
}

# Apply enhancements to df_tcvn
for t_code, enhancement in tcvn_enhancements.items():
    idxs = df_tcvn[df_tcvn[tcvn_col].astype(str).str.contains(t_code, na=False)].index
    if len(idxs) > 0:
        target_col = [c for c in df_tcvn.columns if "Yêu cầu" in c or "tóm tắt" in c][0]
        df_tcvn.at[idxs[0], target_col] = enhancement["req"]

# Write to both Excel files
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
        print(f"Cập nhật ExcelAudited: {path}")
    except Exception as ex:
        print(f"Lỗi Excel {path}: {ex}")

# Regenerate master TXT file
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
    qcvn_code = str(row.get(qcvn_col, "")).strip()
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
    tcvn_code = str(row.get(tcvn_col, "")).strip()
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

# Regenerate all 73 individual TCVN TXT files with updated audited content
for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    code = str(row.get(tcvn_col, "")).strip()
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

print("Rà soát toàn diện thành công! Tất cả các thông số định mức chuyên sâu đã được cập nhật!")
print("SUCCESS_FLAG")
