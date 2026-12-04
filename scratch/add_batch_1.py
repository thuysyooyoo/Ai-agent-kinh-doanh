import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

my_excel = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'
txt_path = r'C:\Users\thuyn\Downloads\Tra_cuu_QCVN_TCVN_Hang_Hoa_Rui_Ro.txt'

batch_1_data = [
    {
        'stt': 45,
        'qcvn': 'QCVN 03:2023/BCA',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Phương tiện phòng cháy và chữa cháy',
        'pham_vi': 'Quy định mức giới hạn đặc tính kỹ thuật và quản lý hoạt động kiểm định các phương tiện phòng cháy và chữa cháy (PCCC) sản xuất, lắp ráp, đóng mới trong nước, nhập khẩu hoặc lưu thông trên thị trường Việt Nam (vòi chữa cháy, lăng chữa cháy, đầu nối, đầu phun sprinkler, bình chữa cháy, bơm chữa cháy, hệ thống báo cháy, chất chữa cháy...).',
        'loai_tru': 'Không áp dụng đối với phương tiện PCCC nhập khẩu phục vụ mục đích an ninh, quốc phòng đặc biệt hoặc hàng tạm nhập tái xuất.',
        'bo_quan_ly': 'Bộ Công an',
        'tcvn': 'TCVN 5739:2023, TCVN 5740:2023, TCVN 6102:2020 (ISO 7202), TCVN 6305-1:2007 (ISO 6182-1), TCVN 4208:2009, TCVN 7161-1:2022, TCVN 3890:2023',
        'mo_ta_tcvn': 'Viện dẫn các tiêu chuẩn quốc gia về đặc tính kỹ thuật, phương pháp thử nghiệm và yêu cầu an toàn đối với thiết bị đầu nối, vòi đẩy chữa cháy, chất chữa cháy bột/khí, đầu phun sprinkler tự động, bơm cánh chữa cháy và trang bị PCCC cho công trình.',
        'linh_vuc': 'Phòng cháy, chữa cháy và cứu nạn, cứu hộ',
        'van_ban': 'Thông tư số 56/2023/TT-BCA ngày 31/10/2023 của Bộ trưởng Bộ Công an ban hành QCVN 03:2023/BCA; Luật Phòng cháy và chữa cháy; Nghị định 136/2020/NĐ-CP và các văn bản sửa đổi, bổ sung.'
    },
    {
        'stt': 46,
        'qcvn': 'QCVN 04:2021/BCA',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về An toàn trong sản xuất, kinh doanh, bảo quản, sử dụng và tiêu hủy pháo hoa, pháo hoa nổ',
        'pham_vi': 'Quy định các yêu cầu kỹ thuật và an toàn trong hoạt động sản xuất, thử nghiệm, kinh doanh, bảo quản, vận chuyển, sử dụng và tiêu hủy các loại pháo hoa, pháo hoa nổ và các sản phẩm pháo hoa tại Việt Nam.',
        'loai_tru': 'Không áp dụng đối với pháo tín hiệu sử dụng trong hàng hải, hàng không và các loại vật liệu nổ công nghiệp không thuộc chủng loại pháo hoa.',
        'bo_quan_ly': 'Bộ Công an',
        'tcvn': 'TCVN 2622:1995, TCVN 3890:2009, TCVN 5738:2001, TCVN 7336:2003, TCVN 9385:2012, TCVN 4255:2008, QCVN 01:2019/BCT, QCVN 06:2021/BXD',
        'mo_ta_tcvn': 'Viện dẫn quy chuẩn an toàn vật liệu nổ, an toàn cháy cho nhà và công trình, hệ thống báo cháy tự động, hệ thống chữa cháy bằng nước/bọt, cấp bảo vệ vỏ ngoài thiết bị điện (IP) và hệ thống chống sét cho công trình chứa/sản xuất pháo hoa.',
        'linh_vuc': 'An ninh trật tự, quản lý vũ khí, vật liệu nổ và pháo hoa',
        'van_ban': 'Thông tư số 125/2021/TT-BCA ngày 30/12/2021 của Bộ trưởng Bộ Công an; Nghị định 137/2020/NĐ-CP ngày 27/11/2020 về quản lý, sử dụng pháo; Nghị định 56/2023/NĐ-CP.'
    },
    {
        'stt': 47,
        'qcvn': 'QCVN 10:2025/BCA',
        'ten_qcvn': 'Quy chuẩn kỹ thuật quốc gia về Trang bị, bố trí phương tiện phòng cháy, chữa cháy và cứu nạn, cứu hộ cho nhà và công trình',
        'pham_vi': 'Quy định các yêu cầu an toàn, chủng loại, số lượng, vị trí và nguyên tắc bố trí, trang bị phương tiện PCCC, hệ thống báo cháy, chữa cháy tự động, bình chữa cháy, dụng cụ phá dỡ, phương tiện cứu nạn cứu hộ cho các loại hình nhà và công trình xây dựng.',
        'loai_tru': 'Không áp dụng đối với công trình quốc phòng, an ninh có quy định đặc biệt riêng hoặc tàu thủy, máy bay.',
        'bo_quan_ly': 'Bộ Công an',
        'tcvn': 'TCVN 3890:2023, TCVN 5738:2021, TCVN 7336:2021, TCVN 7161-1:2022, TCVN 13316-1:2021, TCVN 5739:2023',
        'mo_ta_tcvn': 'Viện dẫn tiêu chuẩn trang bị bố trí phương tiện PCCC, hệ thống báo cháy tự động, hệ thống chữa cháy sprinkler/khí/bọt, xe ô tô chữa cháy và thiết bị đầu nối chữa cháy.',
        'linh_vuc': 'Phòng cháy, chữa cháy và cứu nạn, cứu hộ',
        'van_ban': 'Thông tư số 103/2025/TT-BCA của Bộ trưởng Bộ Công an ban hành QCVN 10:2025/BCA; Luật Phòng cháy và chữa cháy.'
    }
]

# Update Excel file
wb = openpyxl.load_workbook(my_excel)
ws = wb['QCVN & TCVN liên quan']

thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)
fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
font_main = Font(name="Segoe UI", size=10, color="1F2937")

start_row = 46 # After 44 QCVNs + 1 header = row 46

for i, item in enumerate(batch_1_data):
    current_row = start_row + i
    row_vals = [
        item['stt'],
        item['qcvn'],
        item['ten_qcvn'],
        item['pham_vi'],
        item['loai_tru'],
        item['bo_quan_ly'],
        item['tcvn'],
        item['mo_ta_tcvn'],
        item['linh_vuc'],
        item['van_ban']
    ]
    ws.append(row_vals)
    
    fill = fill_zebra if item['stt'] % 2 == 1 else fill_white
    for c_idx in range(1, 11):
        cell = ws.cell(row=current_row, column=c_idx)
        cell.font = font_main
        cell.fill = fill
        cell.border = thin_border
        if c_idx in [1, 2, 6, 9]:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

wb.save(my_excel)
print(f"Successfully added Batch 1 (QCVNs 45-47) to {my_excel}. Max rows: {ws.max_row}")

# Update TXT RAG file
with open(txt_path, 'a', encoding='utf-8') as f:
    for item in batch_1_data:
        f.write(f"\n[MỤC {item['stt']}]\n")
        f.write(f"Bộ quản lý chuyên ngành: {item['bo_quan_ly']}\n")
        f.write(f"Quy chuẩn kỹ thuật (QCVN): {item['qcvn']}\n")
        f.write(f"Tên Quy chuẩn: {item['ten_qcvn']}\n")
        f.write(f"Phạm vi áp dụng chi tiết: {item['pham_vi']}\n")
        f.write(f"Đối tượng/Trường hợp loại trừ: {item['loai_tru']}\n")
        f.write(f"Tiêu chuẩn liên quan (TCVN): {item['tcvn']}\n")
        f.write(f"Mô tả TCVN & Nội dung viện dẫn: {item['mo_ta_tcvn']}\n")
        f.write(f"Lĩnh vực quản lý: {item['linh_vuc']}\n")
        f.write(f"Văn bản pháp luật ban hành/liên quan: {item['van_ban']}\n")
        f.write("-" * 60 + "\n")

print(f"Successfully appended Batch 1 to RAG TXT: {txt_path}")
