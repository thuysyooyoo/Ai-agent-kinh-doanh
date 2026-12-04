import pandas as pd
import openpyxl

ref_path = r'D:\ERK\VBPL\DANH MỤC HÀNG HÓA RỦI RO\DANH_MUC_HANG_HOA_RUI_RO_TONG_HOP.xlsx'
my_path = r'C:\Users\thuyn\Downloads\Danh_sach_QCVN_TCVN_Lien_Quan_Moi.xlsx'

# Read reference file
bca_rows = []
bgtvt_rows = []
btttt_rows = []

for sn in ['Rủi ro cao', 'Rủi ro trung bình']:
    df = pd.read_excel(ref_path, sheet_name=sn)
    for idx, row in df.iterrows():
        val = str(row.get('Quy chuẩn kỹ thuật/Tiêu chuẩn', '')).strip()
        if val == 'nan' or not val:
            continue
        
        stt = str(row.get('STT', '')).strip()
        product_name = str(row.get('Tên sản phẩm, hàng hóa', '')).strip()
        hs_code = str(row.get('Mã số HS', '')).strip()
        description = str(row.get('Mô tả sản phẩm, hàng hóa', '')).strip()
        requirement = str(row.get('Yêu cầu quản lý chất lượng tương ứng', '')).strip()
        ministry = str(row.get('Bộ ban ngành quản lý', '')).strip()
        thongtu = str(row.get('Thông tư tương ứng', '')).strip()

        row_data = {
            'sheet': sn,
            'stt': stt,
            'product': product_name,
            'qcvn': val,
            'hs': hs_code if hs_code != 'nan' else '',
            'desc': description if description != 'nan' else '',
            'req': requirement if requirement != 'nan' else '',
            'ministry': ministry if ministry != 'nan' else '',
            'thongtu': thongtu if thongtu != 'nan' else ''
        }

        if 'BCA' in val or 'Bộ Công an' in ministry:
            bca_rows.append(row_data)
        elif 'BGTVT' in val or 'Bộ Giao thông' in ministry:
            bgtvt_rows.append(row_data)
        elif 'BTTTT' in val:
            # Telecom specialized keywords
            keywords = ['trạm gốc', 'radar', 'hàng hải', 'tàu', 'cứu nạn', 'EPIRB', 'AIS', 
                       'DSC', 'VHF', 'MF', 'HF', 'UHF', 'phát hình', 'truyền thanh',
                       'lặp', 'khuếch đại', 'vi ba', 'nghiệp dư', 'Radiotelex',
                       'DVB', 'điều khiển từ xa', 'LPWAN', 'âm thanh không dây',
                       'DECT', 'đa công nghệ', 'băng tần 6', 'băng tần 60',
                       'trạm mặt đất', 'vệ tinh']
            if any(k in product_name.lower() for k in keywords):
                btttt_rows.append(row_data)

print(f"BCA rows: {len(bca_rows)}")
print(f"BGTVT rows: {len(bgtvt_rows)}")
print(f"BTTTT telecom rows: {len(btttt_rows)}")
