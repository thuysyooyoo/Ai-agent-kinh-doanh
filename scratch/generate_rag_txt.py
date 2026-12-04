import openpyxl

file_src = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

wb = openpyxl.load_workbook(file_src)
ws = wb['QCVN & TCVN liên quan']

with open(txt_path, 'w', encoding='utf-8') as f:
    f.write("=== HỆ THỐNG DỮ LIỆU RAGMASTER - TRA CỨU QUY CHUẨN (QCVN) VÀ TIÊU CHUẨN (TCVN) HÀNG HÓA RỦI RO ===\n")
    f.write(f"Cập nhật mới nhất: 2026-08-04. Tổng số mục: {ws.max_row - 1}\n")
    f.write("=" * 80 + "\n")
    
    for r in range(2, ws.max_row + 1):
        stt = ws.cell(row=r, column=1).value
        qcvn = ws.cell(row=r, column=2).value
        ten_qcvn = ws.cell(row=r, column=3).value
        pham_vi = ws.cell(row=r, column=4).value
        loai_tru = ws.cell(row=r, column=5).value
        bo_quan_ly = ws.cell(row=r, column=6).value
        tcvn = ws.cell(row=r, column=7).value
        mo_ta_tcvn = ws.cell(row=r, column=8).value
        linh_vuc = ws.cell(row=r, column=9).value
        van_ban = ws.cell(row=r, column=10).value
        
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

print(f"Successfully generated clean RAG TXT file: {txt_path} with {ws.max_row - 1} entries.")
