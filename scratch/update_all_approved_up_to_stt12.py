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

# Comprehensive reviewed dictionary up to STT 12
reviewed_data_up_to_12 = {
    1: {
        "scope": "Áp dụng cho an toàn thiết bị điện dùng trong gia đình, cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng. Điện áp danh định: không quá 250V đối với thiết bị 1 pha và không quá 480V đối với thiết bị 3 pha.",
        "excl": "• Thiết bị công nghiệp nặng dùng riêng cho nhà máy chuyên dụng.\n• Thiết bị dùng ở môi trường đặc biệt (ăn mòn mạnh, dễ cháy nổ).\n• Thiết bị nghe nhìn điện tử tương tự (TCVN 6385).\n• Thiết bị điện y tế (TCVN 7303).\n• Dụng cụ điện cầm tay truyền động bằng động cơ (TCVN 7996).",
        "req": "• Bảo vệ chống chạm (Điều 8): Que thử ngón tay tiêu chuẩn không được chạm vào phần mang điện.\n• Sai lệch công suất (Điều 10): Công suất thực tế không vượt quá +15% hoặc -10% danh định.\n• Độ tăng nhiệt vỏ (Điều 11): Vỏ kim loại ≤ 60K, tay cầm nhựa ≤ 75K.\n• Dòng rò cực đại (Điều 13/16): Class I di động ≤ 0.75 mA, Class II ≤ 0.25 mA. Điện áp thử cách điện 1250V (chính), 3750V (tăng cường).\n• Khe hở không khí & Đường rò (Điều 29): Khe hở ≥ 1.5 - 8.0 mm; Đường rò ≥ 2.0 - 10.0 mm.\n• Khả năng chịu nhiệt & cháy (Điều 30): Thử nghiệm dây nóng đỏ (Glow-wire) ở 550°C, 650°C, 750°C, 850°C."
    },
    2: {
        "scope": "Áp dụng cho bình đun nước nóng bằng điện có chứa dự trữ nước dùng trong gia đình và mục đích tương tự, được thiết kế để đun nóng nước bên trong bình dưới nhiệt độ sôi (dung tích đến vài trăm lít).",
        "excl": "• Thiết bị đun nước nóng tức thời không có bình chứa (TCVN 5699-2-35).\n• Bình đun nước nóng năng lượng mặt trời hoặc bơm nhiệt không có thanh đốt điện.\n• Bình đun chất lỏng thương mại/công nghiệp nặng.",
        "req": "• Bộ khống chế nhiệt độ & ngắt an toàn: Thermostat và Thermal cut-out ngắt điện độc lập ở 99°C tránh bốc hơi nổ bình.\n• Van an toàn xả áp: Bắt buộc lắp van an toàn xả áp tự động khi áp suất vượt định mức.\n• Thử áp suất ruột bình: Ruột bình chịu thử áp suất thủy lực ở 2.0 lần áp suất làm việc định mức (tối thiểu 1.2 MPa / 12 bar) không rò rỉ hay biến dạng.\n• Cấp bảo vệ chống nước: Đạt tối thiểu IPX4 (lắp nhà tắm) và IPX1 (nơi khô ráo)."
    },
    3: {
        "scope": "Áp dụng cho các thiết bị điện dùng chăm sóc da hoặc tóc của con người trong gia đình hoặc dịch vụ thương mại (máy sấy tóc, máy uốn tóc, máy làm xoăn, máy xông hơi mặt, máy sấy tay...).",
        "excl": "• Máy cạo râu và tông đơ cắt tóc (TCVN 5699-2-8).\n• Thiết bị bức xạ cực tím UV và hồng ngoại chăm sóc da (TCVN 5699-2-27).\n• Thiết bị phẫu thuật/điều trị y tế chuyên dụng.",
        "req": "• Bảo vệ quá nhiệt máy sấy tóc: Rơ le tự ngắt nhiệt khi cửa hút/thổi gió bị che lấp (không gây cháy giấy thử).\n• Thử uốn gập dây nguồn: Dây nguồn chịu thử uốn gập 10.000 lần dưới tải kéo 10 N không chập đứt dây lõi.\n• Bảo vệ bỏng nhiệt da: Độ tăng nhiệt bề mặt vỏ tại vị trí cầm nắm ≤ 50K (vỏ kim loại) và ≤ 65K (vỏ nhựa/cao su).\n• Bảo vệ rơi ngâm nước: Không phát sinh nguy cơ giật điện khi rơi vào bồn nước thử nghiệm."
    },
    4: {
        "scope": "Áp dụng cho việc hạn chế phát xạ nhiễu tần số vô tuyến (nhiễu dẫn qua dây nguồn và nhiễu bức xạ) từ các thiết bị điện gia dụng có động cơ hoặc thanh đốt, dụng cụ điện cầm tay, đồ chơi điện tử.",
        "excl": "• Thiết bị công nghệ thông tin và viễn thông (TCVN 7189 / CISPR 22).\n• Thiết bị chiếu sáng thông thường (TCVN 7186 / CISPR 15).\n• Thiết bị dùng trong công nghiệp nặng hoặc thiết bị phát vô tuyến chuyên dụng.",
        "req": "• Điện áp nhiễu đầu nối nguồn AC (Nhiễu dẫn):\n  - Dải 150 kHz - 500 kHz: Mức Average ≤ 56 - 46 dBµV, Mức Quasi-peak ≤ 66 - 56 dBµV.\n  - Dải 500 kHz - 5 MHz: Mức Average ≤ 46 dBµV, Mức Quasi-peak ≤ 56 dBµV.\n  - Dải 5 MHz - 30 MHz: Mức Average ≤ 50 dBµV, Mức Quasi-peak ≤ 60 dBµV.\n• Công suất nhiễu bức xạ (30 MHz - 300 MHz): Đo bằng kẹp công suất không vượt quá giới hạn Quasi-peak 45 - 55 dBpW.\n• Nhiễu ngắt quãng (Nhiễu click): Đánh giá tốc độ click N (số click/phút) để nới rộng hạn mức cho công tắc tự động."
    },
    5: {
        "scope": "Áp dụng thử nghiệm các chỉ tiêu tính năng (quang học, điện học, nhiệt học) cho các sản phẩm đèn điện chiếu sáng thông dụng (bao gồm đèn LED, đèn huỳnh quang, đèn sợi đốt...).",
        "excl": "• Đèn chiếu sáng sự cố thoát hiểm chuyên dụng (TCVN 7722-2-22).\n• Đèn hiệu ứng sân khấu, đèn trang trí dây màu không dùng cho chiếu sáng chung.",
        "req": "• Sai lệch công suất điện tiêu thụ: Công suất thực tế không vượt quá 110% công suất danh định công bố.\n• Quang thông ban đầu: Quang thông đo được không nhỏ hơn 90% quang thông danh định công bố.\n• Chỉ số truyền màu (CRI / Ra): Chỉ số Ra đo được không giảm quá 3 đơn vị so với giá trị công bố.\n• Hệ số công suất (cosφ): Giá trị cosφ thực tế không nhỏ hơn giá trị công bố quá 0.05.\n• Duy trì quang thông: Tỷ lệ duy trì quang thông ở 2.000 giờ hoặc 6.000 giờ phải đạt tối thiểu ≥ 90%."
    },
    6: {
        "scope": "Áp dụng cho phích cắm và ổ cắm cố định hoặc di động chỉ dùng điện xoay chiều AC, điện áp danh định từ 50V đến 440V, dòng điện danh định không quá 32A dùng trong gia đình và công trình dân dụng.",
        "excl": "• Phích cắm và ổ cắm dùng trong công nghiệp nặng (TCVN 5373 / IEC 60309).\n• Bộ nối thiết bị điện tử gia dụng (IEC 60320).\n• Phích cắm và ổ cắm cho hệ thống điện áp cực thấp (ELV < 50V).",
        "req": "• Bảo vệ chống điện giật: Không thể chạm bộ phận mang điện khi phích cắm cắm một phần vào ổ cắm (chân bọc cách điện một phần).\n• Độ bền đóng cắt & Tuổi thọ: Ổ cắm chịu được 5.000 lần cắm rút ở dòng và điện áp danh định với cosφ = 0.8.\n• Độ tăng nhiệt độ đầu nối: Độ tăng nhiệt tại đầu nối ≤ 45K khi thử dòng điện định mức trong 1 giờ.\n• Lực rút phích cắm: Lực rút ra khỏi ổ cắm không nhỏ hơn lực tối thiểu (1.5 N - 4.0 N) và không vượt quá lực tối đa (40 N - 54 N).\n• Chịu điện áp thử nghiệm: Cách điện chịu đựng điện áp thử xoay chiều 2.000V trong 1 phút không bị đánh thủng."
    },
    7: {
        "scope": "Áp dụng cho các công tắc đóng cắt thao tác bằng tay (cố định trên tường hoặc tủ điện) dùng cho mạch điện xoay chiều AC hạ áp không vượt quá 440V, dòng điện danh định không vượt quá 63A trong công trình dân dụng.",
        "excl": "• Công tắc lắp đặt tích hợp bên trong thiết bị điện gia dụng (TCVN 5699-1).\n• Cầu dao/Áptômát tự động chống dòng rò (TCVN 6951 / TCVN 6418).\n• Bộ đóng cắt công nghiệp dòng lớn (IEC 60947).",
        "req": "• Vận hành bình thường (Thử độ bền): Chịu được 40.000 lần đóng cắt liên tục dưới dòng và điện áp danh định với cosφ = 0.6.\n• Độ tăng nhiệt độ đầu nối: Độ tăng nhiệt tại các đầu nối dây không vượt quá 45K khi cho dòng định mức chạy qua.\n• Thử nhiệt & chống cháy vỏ nhựa: Vượt qua thử nén viên bi nhiệt (Ball pressure) ở 125°C và thử dây nóng đỏ (Glow-wire) ở 850°C đối với bộ phận giữ phần mang điện.\n• Chịu điện áp thử nghiệm: Cách điện chịu đựng điện áp xoay chiều 2.000V trong 1 phút."
    },
    8: {
        "scope": "Quy định các yêu cầu và phương pháp thử nghiệm an toàn cơ lý cho đồ chơi dành cho trẻ em dưới 14 tuổi.",
        "excl": "• Xe đạp trẻ em có chiều cao yên tối đa > 435 mm.\n• Dụng cụ thể thao chuyên dụng, thiết bị dùng cho sân chơi công cộng.\n• Mô hình sưu tầm dành cho người từ 14 tuổi trở lên.\n• Pháo hoa, súng hơi, mũi tên thể thao có đầu nhọn kim loại.",
        "req": "1. SCOOTER ĐỒ CHƠI: Bánh xe trước đường kính TỐI THIỂU ≥ 120 mm; Khe hở chống kẹt bánh xe cấm dải 5 - 12 mm; Tay cầm bọc nắp đệm mở rộng ≥ 40 mm; Chốt khóa an toàn kép; Phanh bánh sau cho xe cho trẻ ≥ 20 kg.\n2. CẠNH SẮC & ĐẦU NHỌN: Không có bavia kim loại hoặc mảnh kính sắc nhọn gây đâm cắt da.\n3. CHI TIẾT NHỎ (DƯỚI 3 TUỔI): Đồ chơi không chứa chi tiết lọt hoàn toàn vào ống thử 31.7 mm."
    },
    9: {
        "scope": "Quy định mức giới hạn thôi nhiễm (hòa tan) tối đa của 08 kim loại nặng và chất làm mềm nhựa trong vật liệu làm đồ chơi trẻ em dưới 14 tuổi.",
        "excl": "• Các vật liệu không thể tiếp xúc trực tiếp bằng miệng, da hoặc nuốt phải trong điều kiện chơi thông thường.",
        "req": "• Giới hạn thôi nhiễm tối đa 08 Kim loại nặng (mg/kg): Chì (Pb) ≤ 90; Bari (Ba) ≤ 1000; Cadimi (Cd) ≤ 75; Crom (Cr) ≤ 60; Thủy ngân (Hg) ≤ 60; Antimon (Sb) ≤ 60; Asen (As) ≤ 25; Selen (Se) ≤ 500.\n• Giới hạn Phthalate: Tổng hàm lượng 06 loại Phthalate (DEHP, DBP, BBP, DINP, DIDP, DNOP) KHÔNG VƯỢT QUÁ 0.1% khối lượng (1000 mg/kg)."
    },
    10: {
        "scope": "Áp dụng kiểm tra khả năng chống cháy đối với các nhóm đồ chơi trẻ em có nguy cơ bắt cháy cao (trang phục hóa trang, râu tóc giả, lều chơi, nhà chơi bằng vải, đồ chơi nhồi bông...).",
        "excl": "• Đồ chơi nhỏ chiều dài dưới 30 mm không có phần vải nhô ra.\n• Sách bài học và bộ bài bằng giấy cứng thông thường.",
        "req": "• Tốc độ cháy lan ngọn lửa tối đa (v_max): Trang phục hóa trang, râu tóc giả, lều chơi, đồ chơi nhồi bông không quá 30 mm/s.\n• Cấm tuyệt đối sử dụng Xenlulo Nitrat (Celluloid), vật liệu bùng cháy tức thì."
    },
    11: {
        "scope": "Áp dụng kiểm tra an toàn kỹ thuật đối với 04 kiểu mũ bảo hiểm cho người đi xe mô tô, xe gắn máy, xe đạp điện, xe máy điện.",
        "excl": "• Mũ an toàn dùng trong thể thao chuyên nghiệp (đua xe công thức 1, leo núi).\n• Mũ an toàn công nghiệp bảo hộ lao động (TCVN 6407).\n• Mũ bảo hiểm quân sự, công an chuyên dụng.",
        "req": "• Gia tốc dội ngược cực đại va đập ≤ 300g; Thời gian gia tốc > 150g không kéo dài quá 5 ms.\n• Mũi đâm 3.0 kg rơi 1.0 m không xuyên qua vỏ mũ chạm mô hình đầu.\n• Quai đeo chịu kéo 225 N độ giãn ≤ 25 mm; Chịu kéo đứt 500 N không tuột khóa.\n• Kính che mặt độ truyền quang ≥ 85%; Chịu va đập viên thép 6.0 mm tốc độ 60 m/s."
    },
    12: {
        "scope": "Áp dụng cho các loại mũ an toàn bảo hộ lao động dùng để bảo vệ đầu công nhân, kỹ sư trên công trường xây dựng, nhà máy, mỏ khai khoáng tránh va đập vật rơi và điện giật.",
        "excl": "• Mũ bảo hiểm cho người đi mô tô xe máy (TCVN 5756).\n• Mũ cứu hỏa chữa cháy chuyên dụng (TCVN 3890).",
        "req": "• Lực va đập rơi truyền xuống mô hình đầu ≤ 5.0 kN (với đầu rơi 5.0 kg).\n• Mũi đâm 3.0 kg rơi 1.0 m không đâm chạm mô hình đầu.\n• Điện áp chịu đựng 10 kV trong 1 phút dòng rò ≤ 1.2 mA, vỏ không bị đánh thủng.\n• Chịu nhiệt độ cao 50°C và âm -10°C không bị giòn nứt vỏ."
    }
}

# Update details_data list in memory
for idx, item in enumerate(details_data, 1):
    if idx in reviewed_data_up_to_12:
        item["Phạm vi điều chỉnh chi tiết"] = reviewed_data_up_to_12[idx]["scope"]
        item["Trường hợp / Đối tượng loại trừ"] = reviewed_data_up_to_12[idx]["excl"]
        item["Yêu cầu kỹ thuật tóm tắt"] = reviewed_data_up_to_12[idx]["req"]

# Create DataFrames
df_qcvn_clean = pd.DataFrame(qcvn_data)
df_tcvn_clean = pd.DataFrame(details_data)

# Add STT column at index 0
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
        print(f"Cập nhật thành công Excel tới STT 12 tại: {path}")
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

# Write 73 clean individual TXT files named strictly as "TCVN 5699-1-2010.txt"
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

print("ĐÃ LƯU THÀNH CÔNG ĐỒNG BỘ STT 1 ĐẾN STT 12 VÀO TỆP EXCEL, TỆP MASTER TXT VÀ 73 TỆP TXT RIÊNG LẺ!")
print("SUCCESS_FLAG")
