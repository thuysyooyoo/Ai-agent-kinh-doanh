import openpyxl

excel_1 = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

wb = openpyxl.load_workbook(excel_1)
ws = wb['QCVN & TCVN liên quan']

# Find STT 2
row_num = None
for r in range(2, ws.max_row + 1):
    if ws.cell(row=r, column=1).value == 2:
        row_num = r
        break

if row_num:
    # Update TCVN list
    current_tcvn = ws.cell(row=row_num, column=7).value
    additional_tcvn = "TCVN 6610-1:2014 (IEC 60227-1), TCVN 6610-3:2014, TCVN 6610-4:2014, TCVN 6610-5:2014"
    ws.cell(row=row_num, column=7).value = current_tcvn + ", " + additional_tcvn
    
    # Update Description
    current_desc = ws.cell(row=row_num, column=8).value
    additional_desc = "\n• TCVN 6610 (IEC 60227): Cáp cách điện bằng polyvinyl clorua có điện áp danh định đến và bằng 450/750 V (Phần 1: Yêu cầu chung; Phần 3: Cáp không vỏ cho lắp đặt cố định; Phần 4: Cáp có vỏ cho lắp đặt cố định; Phần 5: Cáp mềm)."
    ws.cell(row=row_num, column=8).value = current_desc + additional_desc
    
    print("Successfully updated source Excel sheet for STT 2 with TCVN 6610!")

wb.save(excel_1)
