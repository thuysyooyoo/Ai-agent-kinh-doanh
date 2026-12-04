import openpyxl

excel_1 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
excel_2 = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

# Load sheets
wb1 = openpyxl.load_workbook(excel_1)
ws1 = wb1['QCVN & TCVN liên quan']

wb2 = openpyxl.load_workbook(excel_2)
ws2 = wb2['Chi tiết TCVN']

with open(txt_path, 'w', encoding='utf-8') as f:
    # 1. Write QCVN Part
    f.write("=== HỆ THỐNG DỮ LIỆU RAGMASTER - TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) HÀNG HÓA RỦI RO ===\n")
    f.write(f"Cập nhật mới nhất: 2026-08-04. Tổng số mục QCVN: {ws1.max_row - 1} | Tổng số mục TCVN: {ws2.max_row - 1}\n")
    f.write("=" * 80 + "\n\n")
    
    f.write("=== PHẦN I: DANH MỤC QUY CHUẨN KỸ THUẬT QUỐC GIA (QCVN) ===\n")
    f.write("=" * 80 + "\n")
    
    for r in range(2, ws1.max_row + 1):
        stt = ws1.cell(row=r, column=1).value
        qcvn = ws1.cell(row=r, column=2).value
        ten_qcvn = ws1.cell(row=r, column=3).value
        pham_vi = ws1.cell(row=r, column=4).value
        loai_tru = ws1.cell(row=r, column=5).value
        bo_quan_ly = ws1.cell(row=r, column=6).value
        tcvn = ws1.cell(row=r, column=7).value
        mo_ta_tcvn = ws1.cell(row=r, column=8).value
        linh_vuc = ws1.cell(row=r, column=9).value
        van_ban = ws1.cell(row=r, column=10).value
        
        f.write(f"\n[MỤC {stt}]\n")
        f.write(f"Bộ quản lý chuyên ngành: {bo_quan_ly}\n")
        f.write(f"Quy chuẩn kỹ thuật (QCVN): {qcvn}\n")
        f.write(f"Tên Quy chuẩn: {ten_qcvn}\n")
        f.write(f"Phạm vi áp dụng chi tiết: {pham_vi}\n")
        f.write(f"Đối tượng/Trường hợp loại trừ: {loai_tru}\n")
        f.write(f"Tiêu chuẩn liên quan (TCVN): {tcvn}\n")
        f.write(f"Mô tả TCVN & Nội dung viện dẫn: {mo_ta_tcvn}\n")
        f.write(f"Lĩnh vực quản lý: {linh_vuc}\n")
        f.write(f"Văn bản pháp luật ban hành/liên quan: {van_ban}\n")
        f.write("-" * 60 + "\n")
        
    f.write("\n\n" + "=" * 80 + "\n")
    f.write("=== PHẦN II: DANH MỤC TIÊU CHUẨN QUỐC GIA (TCVN) CHI TIẾT ===\n")
    f.write("=" * 80 + "\n")
    
    # 2. Write TCVN Part
    for r in range(2, ws2.max_row + 1):
        stt = ws2.cell(row=r, column=1).value
        tcvn_code = ws2.cell(row=r, column=2).value
        tcvn_name = ws2.cell(row=r, column=3).value
        pham_vi_tcvn = ws2.cell(row=r, column=4).value
        loai_tru_tcvn = ws2.cell(row=r, column=5).value
        yeu_cau_tcvn = ws2.cell(row=r, column=6).value
        qcvn_ref = ws2.cell(row=r, column=7).value
        
        f.write(f"\n[TCVN MỤC {stt}]\n")
        f.write(f"Tiêu chuẩn quốc gia (TCVN): {tcvn_code}\n")
        f.write(f"Tên Tiêu chuẩn (TCVN): {tcvn_name}\n")
        f.write(f"Phạm vi điều chỉnh chi tiết: {pham_vi_tcvn}\n")
        f.write(f"Trường hợp / Đối tượng loại trừ: {loai_tru_tcvn}\n")
        f.write(f"Yêu cầu kỹ thuật tóm tắt: {yeu_cau_tcvn}\n")
        f.write(f"Quy chuẩn (QCVN) liên quan dẫn chiếu: {qcvn_ref}\n")
        f.write("-" * 60 + "\n")

print(f"Successfully generated clean synchronized RAG TXT file: {txt_path} with QCVNs and TCVNs.")
