import openpyxl

path = r"D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx"
try:
    wb = openpyxl.load_workbook(path, read_only=True)
    print("Sheets in rui ro excel:", wb.sheetnames)
except Exception as e:
    print("Error:", e)
