# -*- coding: utf-8 -*-
"""
Export comprehensive audit of dsh 238.xls with color coding and legal notes to reports/
"""
import os
import pandas as pd
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

source_path = r"C:\Users\thuyn\Downloads\dsh 238.xls"
df_source = pd.read_excel(source_path, engine='xlrd')

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Báo_Cáo_Kiểm_Tra_EPR"

# Title
ws.merge_cells("A1:K1")
title_cell = ws.cell(1, 1, "BÁO CÁO RÀ SOÁT KIỂM TRA TRÁCH NHIỆM EPR (NGHỊ ĐỊNH 110/2026/NĐ-CP & THÔNG TƯ 24/2026/TT-BNNMT)")
title_cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
title_cell.fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
title_cell.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 35

ws.merge_cells("A2:K2")
sub_cell = ws.cell(2, 1, f"Tệp tin nguồn: dsh 238.xls | Tổng số dòng hàng: {len(df_source)} dòng | Đơn vị thực hiện: Eureka Logistics - Agent 6 (EPR Consultant)")
sub_cell.font = Font(name="Calibri", size=10, italic=True, color="595959")
sub_cell.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[2].height = 20

headers = [
    "STT", 
    "Tên hàng hóa (Mô tả chi tiết tờ khai)", 
    "Mã HS", 
    "Số lượng", 
    "ĐVT", 
    "Trị giá tính thuế (VNĐ)",
    "Phân loại EPR", 
    "Phụ lục kiểm soát", 
    "Định mức EPR (R / Fs)", 
    "Nghĩa vụ đóng góp tài chính", 
    "Căn cứ pháp lý & Tiêu chí xác định chi tiết"
]

header_fill = PatternFill(start_color="2F5597", end_color="2F5597", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

for col_idx, h in enumerate(headers, 1):
    c = ws.cell(4, col_idx, h)
    c.fill = header_fill
    c.font = header_font
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[4].height = 28

fill_pl1 = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid") # Light green
fill_tracking = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid") # Light yellow
fill_none = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid") # White

thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

for idx, r in df_source.iterrows():
    row_num = idx + 5
    stt = int(r['STT'])
    desc = str(r['Tên hàng (mô tả chi tiết)']).strip()
    hs = str(r['Mã HS']).strip()
    qty = r['Lượng']
    unit = str(r['Đơn vị tính']).strip()
    val = float(r['Trị giá tính thuế'] or 0.0)
    
    desc_l = desc.lower()
    
    classification = "KHÔNG THUỘC EPR"
    appendix = "Không"
    rate_str = "-"
    fee_str = "0 đ"
    legal_reason = "Mặt hàng cơ khí, ngũ kim hoặc linh kiện điện tử rời không thuộc 46 danh mục của Phụ lục I & II."
    row_fill = fill_none
    
    if "áo len" in desc_l:
        classification = "THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.3)"
        rate_str = "Đăng ký theo dõi"
        fee_str = "Chưa áp dụng thu phí"
        legal_reason = "Quần áo dệt may chứa sợi nhân tạo thuộc danh mục theo dõi quản lý nhựa mục 6.3 Phụ lục II. Nghị định 110/2026/NĐ-CP chưa thu phí Fs."
        row_fill = fill_tracking
    elif "bàn chải đánh răng" in desc_l and "dùng một lần" in desc_l:
        classification = "THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.2)"
        rate_str = "Đăng ký theo dõi"
        fee_str = "Chưa áp dụng thu phí"
        legal_reason = "Bàn chải đánh răng khách sạn dùng 1 lần thuộc danh mục theo dõi mục 6.2 Phụ lục II. Chưa áp dụng thu phí Fs."
        row_fill = fill_tracking
    elif "lược chải tóc" in desc_l and "dùng một lần" in desc_l:
        classification = "THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.2)"
        rate_str = "Đăng ký theo dõi"
        fee_str = "Chưa áp dụng thu phí"
        legal_reason = "Lược dùng 1 lần thuộc danh mục theo dõi mục 6.2 Phụ lục II. Chưa áp dụng thu phí Fs."
        row_fill = fill_tracking
    elif "túi vải không dệt" in desc_l or "hỷ lâm môn" in desc_l:
        classification = "PHỤ LỤC I (TRÁCH NHIỆM TÁI CHẾ)"
        appendix = "Phụ lục I (Mục A.3.4)"
        rate_str = "R = 10% | Fs = 8.320 đ/kg"
        fee_str = "F = 10% × V(kg) × 8.320 đ/kg"
        legal_reason = "Túi dệt mềm PP chứa đựng sản phẩm thực phẩm (bánh Hỷ Lâm Môn) theo Khoản 2 Điều 4 NĐ 110. Cần kê khai khối lượng thực tế (kg) để nộp Quỹ BVMT."
        row_fill = fill_pl1
    elif "màn hình lcd" in desc_l and hs.startswith("8528"):
        classification = "PHỤ LỤC I (TRÁCH NHIỆM TÁI CHẾ)"
        appendix = "Phụ lục I (Mục Đ.2.1)"
        rate_str = "R = 7% | Fs = 10.000 đ/kg"
        fee_str = "F = 7% × V(kg) × 10.000 đ/kg"
        legal_reason = "Thiết bị màn hình kết nối máy xử lý dữ liệu (HS 85285200) thuộc Phụ lục I nhóm Điện - điện tử. Cần kê khai khối lượng để tính tiền nộp."
        row_fill = fill_pl1
    elif "thùng nhựa" in desc_l and "bảo quản vận chuyển" in desc_l:
        classification = "KHÔNG THUỘC EPR (LOẠI TRỪ)"
        appendix = "Không"
        rate_str = "-"
        fee_str = "0 đ"
        legal_reason = "Thùng nhựa bảo quản vận chuyển kho hàng hóa công nghiệp, không phải bao bì thương phẩm bán lẻ chứa 6 nhóm hàng theo Khoản 2 Điều 4 NĐ 110."
        row_fill = fill_none
    elif "máy uốn tóc" in desc_l:
        classification = "KHÔNG THUỘC EPR (LOẠI TRỪ)"
        appendix = "Không"
        rate_str = "-"
        fee_str = "0 đ"
        legal_reason = "Thiết bị chăm sóc cá nhân (máy làm tóc/uốn tóc) không nằm trong 14 nhóm thiết bị điện tử bị kiểm soát của Phụ lục I."
        row_fill = fill_none
    elif "bóng đèn sấy hồng ngoại" in desc_l:
        classification = "KHÔNG THUỘC EPR (LOẠI TRỪ)"
        appendix = "Không"
        rate_str = "-"
        fee_str = "0 đ"
        legal_reason = "Đèn sấy nhiệt hồng ngoại công nghiệp không thuộc diện bóng đèn compact hay bóng huỳnh quang chiếu sáng của Phụ lục I."
        row_fill = fill_none

    ws.cell(row_num, 1, stt).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 2, desc).alignment = Alignment(horizontal="left", wrap_text=True)
    ws.cell(row_num, 3, hs).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 4, qty).alignment = Alignment(horizontal="right")
    ws.cell(row_num, 5, unit).alignment = Alignment(horizontal="center")
    val_c = ws.cell(row_num, 6, val)
    val_c.number_format = '#,##0'
    val_c.alignment = Alignment(horizontal="right")
    
    ws.cell(row_num, 7, classification).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 8, appendix).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 9, rate_str).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 10, fee_str).alignment = Alignment(horizontal="center")
    ws.cell(row_num, 11, legal_reason).alignment = Alignment(horizontal="left", wrap_text=True)

    for c_i in range(1, 12):
        cell_obj = ws.cell(row_num, c_i)
        cell_obj.border = thin_border
        if row_fill != fill_none:
            cell_obj.fill = row_fill

# Adjust column widths
ws.column_dimensions['A'].width = 6
ws.column_dimensions['B'].width = 45
ws.column_dimensions['C'].width = 12
ws.column_dimensions['D'].width = 10
ws.column_dimensions['E'].width = 8
ws.column_dimensions['F'].width = 16
ws.column_dimensions['G'].width = 24
ws.column_dimensions['H'].width = 18
ws.column_dimensions['I'].width = 22
ws.column_dimensions['J'].width = 22
ws.column_dimensions['K'].width = 45

out_report_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\reports"
os.makedirs(out_report_dir, exist_ok=True)
out_excel = os.path.join(out_report_dir, "Ket_Qua_Kiem_Tra_EPR_Tờ_Khai_dsh_238.xlsx")
wb.save(out_excel)
print(f"Exported detailed audit report successfully to: {out_excel}")
