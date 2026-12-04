import os
import sys
import shutil
import argparse
import openpyxl
import pandas as pd
import re
from datetime import datetime
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

# Reconfigure stdout to UTF-8
sys.stdout.reconfigure(encoding='utf-8')

# Reference database paths (prefer E:\ERK\Quy định ở TQ, fallback to D:\ERK\Quy định ở TQ)
REF_DIR = r"E:\ERK\Quy định ở TQ" if os.path.exists(r"E:\ERK\Quy định ở TQ") else r"D:\ERK\Quy định ở TQ"
FILE_LOSS = os.path.join(REF_DIR, "Danh mục mất thuế khi XK.xlsx")
FILE_REFUND_ACTIVE = os.path.join(REF_DIR, "Danh mục tỉ lệ hoàn thuế XK ở trung quốc - hiệu lực.xlsx")
FILE_DUAL = os.path.join(REF_DIR, "Danh_muc_hang_hoa_luong_dung_2026.xlsx")
FILE_DUAL_VN = os.path.join(REF_DIR, "2026年度《两用物项和技术进出口许可证管理目录》_Dịch_Tiếng_Việt_Mới.xlsx")
FILE_LIC  = os.path.join(REF_DIR, "Danh mục hàng hóa quản lý theo giấy phép xuất khẩu (năm 2026).xlsx")

def clean_code(val):
    if pd.isna(val) or val is None:
        return ''
    s = str(val).strip()
    if s.endswith('.0'):
        s = s[:-2]
    s = s.replace('.', '')
    return s

def load_reference_databases():
    today_str = datetime.now().strftime('%Y-%m-%d')
    tax_dict_8 = {}
    tax_dict_10 = {}

    if os.path.exists(FILE_LOSS):
        df1 = pd.read_excel(FILE_LOSS)
        for _, r in df1.iterrows():
            c8 = clean_code(r.get('HS code 8 số'))
            c10 = clean_code(r.get('Mã hàng hóa / HS code'))
            val = (r.get('Thuế suất GTGT/VAT'), r.get('Thuế suất hoàn thuế xuất khẩu'), str(r.get('Tên hàng hóa tiếng Trung') or ''))
            if c8:
                tax_dict_8[c8] = val
            if c10:
                tax_dict_10[c10] = val

    # Load currently active tax refund table (catches 2026-04-01 cuts to 0% like 680430, 691410, 701090, 680510)
    if os.path.exists(FILE_REFUND_ACTIVE):
        df_act = pd.read_excel(FILE_REFUND_ACTIVE)
        for _, r in df_act.iterrows():
            start_d = str(r.get('Ngày bắt đầu hiệu lực') or '')[:10]
            end_d = str(r.get('Ngày kết thúc hiệu lực') or '')[:10]
            if start_d and end_d and not (start_d <= today_str <= end_d):
                continue
            try:
                vat = float(r.get('Thuế suất GTGT/VAT'))
                rf = float(r.get('Thuế suất hoàn thuế xuất khẩu'))
            except (TypeError, ValueError):
                continue
            if rf < vat:
                c8 = clean_code(r.get('HS code 8 số'))
                c10 = clean_code(r.get('Mã hàng hóa / HS code'))
                val = (r.get('Thuế suất GTGT/VAT'), r.get('Thuế suất hoàn thuế xuất khẩu'), str(r.get('Tên hàng hóa tiếng Trung') or ''))
                if c8 and c8 not in tax_dict_8:
                    tax_dict_8[c8] = val
                if c10 and c10 not in tax_dict_10:
                    tax_dict_10[c10] = val

    dual_dict_hs = {}
    if os.path.exists(FILE_DUAL):
        df2 = pd.read_excel(FILE_DUAL, header=3)
        for _, r in df2.iterrows():
            raw_codes = str(r.get('Mã HS (Customs Code)') or '')
            codes = re.findall(r'\d{6,10}', raw_codes.replace('.', ''))
            if codes:
                c_code = str(r.get('Mã kiểm soát (Control Code)')).strip() if pd.notna(r.get('Mã kiểm soát (Control Code)')) else ''
                if c_code.lower() == 'nan': c_code = ''
                note = str(r.get('Ghi chú / Dịch nghĩa mô tả')).strip() if pd.notna(r.get('Ghi chú / Dịch nghĩa mô tả')) else ''
                if note.lower() == 'nan': note = ''
                ref_name = str(r.get('Tên hàng tham khảo (参考商品名称)')).strip() if pd.notna(r.get('Tên hàng tham khảo (参考商品名称)')) else ''
                if ref_name.lower() == 'nan': ref_name = ''
                for code in codes:
                    dual_dict_hs.setdefault(code, (c_code, note, ref_name))

    if os.path.exists(FILE_DUAL_VN):
        df_vn = pd.read_excel(FILE_DUAL_VN)
        for _, r in df_vn.iterrows():
            raw_codes = str(r.get('Mã HS (HS Code)') or '')
            codes = re.findall(r'\d{6,10}', raw_codes.replace('.', ''))
            if codes:
                c_code = str(r.get('Mã kiểm soát kỹ thuật')).strip() if pd.notna(r.get('Mã kiểm soát kỹ thuật')) else ''
                if c_code.lower() == 'nan': c_code = ''
                vn_name = str(r.get('Tên sản phẩm (Tiếng Việt)')).strip() if pd.notna(r.get('Tên sản phẩm (Tiếng Việt)')) else ''
                if vn_name.lower() == 'nan': vn_name = ''
                vn_desc = str(r.get('Mô tả kỹ thuật (Tiếng Việt)')).strip() if pd.notna(r.get('Mô tả kỹ thuật (Tiếng Việt)')) else ''
                if vn_desc.lower() == 'nan': vn_desc = ''
                note = f"{vn_name}: {vn_desc}".strip(': ')
                for code in codes:
                    if code not in dual_dict_hs:
                        dual_dict_hs[code] = (c_code, note, vn_name)

    lic_dict_hs = {}
    if os.path.exists(FILE_LIC):
        df3 = pd.read_excel(FILE_LIC, header=1)
        for _, r in df3.iterrows():
            raw_codes = str(r.get('Mã HS (海关商品编号)') or '')
            codes = re.findall(r'\d{6,10}', raw_codes.replace('.', ''))
            if codes:
                item_type = str(r.get('Loại hàng hóa (Dịch tiếng Việt)')).strip() if pd.notna(r.get('Loại hàng hóa (Dịch tiếng Việt)')) else ''
                if item_type.lower() == 'nan': item_type = ''
                item_name = str(r.get('Tên hàng hóa (Dịch tiếng Việt)')).strip() if pd.notna(r.get('Tên hàng hóa (Dịch tiếng Việt)')) else ''
                if item_name.lower() == 'nan': item_name = ''
                for code in codes:
                    lic_dict_hs[code] = (item_type, item_name)

    return tax_dict_8, tax_dict_10, dual_dict_hs, lic_dict_hs

# Keywords under GACC Announcement No. 77/2026 (Machine tools & Material processing equipment: 8456 - 8466)
gacc_77_machine_kw = [
    'máy tiện', 'máy phay', 'máy mài', 'trung tâm gia công', 'trung tâm tiện', 'trung tâm phay',
    'máy gia công cnc', 'máy cắt dây', 'máy xung điện', 'máy edm', 'máy cưa kim loại',
    'máy bào', 'máy xọc', 'máy chuốt', 'máy doa', 'máy dập kim loại', 'máy uốn kim loại',
    'máy cán kim loại', 'máy dập', 'máy rèn', 'bầu kẹp dao', 'đầu phân độ', 'máy taro tự động',
    'máy cắt đá', 'máy cưa đá', 'máy mài đá', 'máy gia công đá', 'máy cưa gỗ', 'máy phay gỗ',
    'máy bào gỗ', 'máy khoan gỗ', 'máy dán cạnh', 'máy chà nhám', 'máy cưa bàn', 'máy cưa lọng',
    'máy tiện gỗ', 'máy gia công kính', 'máy mài kính', 'máy cắt kính', 'máy tán đinh',
    'máy gia công kim loại', 'gia công kim loại',
    'khuôn dập đầu cos', 'bộ phận của máy dập', 'khuôn dập'
]

suspicious_equipment_kw = [
    'máy nghiền', 'máy bơm chân không', 'bơm chân không', 'máy hút chân không', 'máy lọc hóa chất', 'van điện từ',
    'bơm dầu', 'biến tần', 'máy dò', 'máy đo độ dày', 'phớt cơ khí',
    'bộ điều khiển', 'kèm điều khiển', 'mô đun điều khiển', 'plc', 'logic lập trình', 'máy in phun', 'máy đếm tiền', 'tủ ấm', 'vòi rửa mắt',
    'thiết bị rửa mắt', 'rửa mắt khẩn cấp', 'tắm khẩn cấp', 'vi điều khiển', 'esp32', 'arduino', 'bo mạch vi điều khiển', 'bo mạch phát triển',
    'mũi phay', 'mũi khoan', 'mũi soi', 'dao cnc', 'cắt gọt cnc', 'taro',
    'mỏ hàn', 'máy hàn', 'máy đo quang phổ', 'thẻ rfid', 'tần số', 'bầu phay', 'gông từ', 'khuyết tật bề mặt',
    'máy quét tài liệu', 'đầu móc lỗ tinh', 'dụng cụ doa', 'modul 4g',
    'cảm biến gia tốc', 'accelerometer', 'bơm màng khí nén', 'bơm hóa chất', 'bơm thủy lực',
    'laser fiber', 'nguồn laser', 'đầu cắt của máy cắt laser', 'tia laser', 'encoder servo về bộ cnc',
    'công tắc tơ chân không', 'van điều khiển tốc độ', 'giám sát điện áp', 'cảm biến mức'
]

def extract_brand(desc):
    desc_l = desc.lower()
    if any(k in desc_l for k in ['không hiệu', 'ko hiệu', 'k hiệu', 'không nhãn hiệu', 'k nhãn', 'k brand', 'no brand']):
        return 'Không hiệu'
    m = re.search(r'(?:nhãn hiệu|thương hiệu|hiệu|brand)\s*[:\s]*([a-zA-Z0-9\s\.\-_]+?)(?=[,\.\;\n]|$|\s+kt|\s+mới|\s+nsx|\s+model|\s+mã)', desc, re.IGNORECASE)
    if m:
        b = m.group(1).strip()
        if not b or b.lower() in ['không', 'ko', 'k', 'không hiệu', 'ko hiệu', 'k hiệu', 'không có', 'none', 'k có', 'khong', 'no brand', 'oem']:
            return 'Không hiệu'
        return b
    return 'Không rõ nhãn hiệu'

def check_fashion_textile(hs, desc):
    desc_l = desc.lower()
    # Exclude industrial/machinery/furniture false positives unless HS is explicitly fashion/textile
    fashion_hs_prefixes = ('41', '42', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63', '64', '67', '71', '9615')
    if hs.startswith(('84', '85', '90', '68', '69', '70', '72', '73', '74', '76', '78', '82', '83')):
        return False, ''
    if any(x in desc_l for x in ['máy đóng khuy', 'bấm cúc nhựa', 'miếng chà nhám', 'hạt mài', 'giường đa năng', 'túi khí', 'băng tải', 'túi lọc', 'rũ bụi', 'máy đầm', 'đầm rung', 'đầm cóc', 'đầm bàn', 'đầm bê tông', 'móc khóa', 'móc khoá', 'hộp đựng và bảo quản mũ', 'ống mềm']):
        if not hs.startswith(fashion_hs_prefixes):
            return False, ''
    if hs.startswith(('41', '42', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63', '64', '67', '9615')):
        return True, f'Mã HS nhóm da thuộc/dệt may/thời trang/giày dép/phụ kiện tóc (Chương/Nhóm {hs[:4] if hs.startswith("9615") else hs[:2]})'
    if hs.startswith(('7113', '7114', '7115', '7116', '7117')):
        return True, f'Mã HS nhóm trang sức/vật phẩm đá quý, kim loại quý (Nhóm {hs[:4]})'
    textile_kw = [
        'túi xách', 'túi đeo', 'túi đựng điện thoại', 'túi đựng phụ kiện', 'túi đựng giày', 'túi vải', 'ví ', 'ba lô', 'balo', 
        'quần', 'áo', 'tất', 'quần tất', 'vớ', 'socks', 'váy', 'đầm', 'giày', 'dép', 'boot', 'búp bê', 'mũ', 'nón', 'găng tay', 
        'vòng tay', 'lắc tay', 'lắc chân', 'dây chuyền', 'vải', 'dệt', 'khăn', 'bông lau', 'sợi polyester', 'sợi nylon', 'vải oxford', 'microfiber', 
        'dệt kim', 'da cừu', 'da thuộc', 'da pu', 'giả da pu', 'hộp bảo quản trang sức', 'lông mi thô', 'kẹp tóc',
        'ghim cài tóc', 'cài tóc', 'bờm tóc', 'dây buộc tóc', 'băng đô',
        'charm xỏ vòng', 'mặt charm', 'trang sức', 'bông tai', 'hoa tai', 'nhẫn', 'đá thạch anh'
    ]
    for kw in textile_kw:
        pattern = r'(?<![a-zàáảãạăắằẳẵặâấầẩẫậeéèẻẽẹêếềểễệiíìỉĩịoóòỏõọôốồổỗộơớờởỡợuúùủũụưứừửữựyýỳỷỹỵ])' + re.escape(kw) + r'(?![a-zàáảãạăắằẳẵặâấầẩẫậeéèẻẽẹêếềểễệiíìỉĩịoóòỏõọôốồổỗộơớờởỡợuúùủũụưứừửữựyýỳỷỹỵ])'
        if re.search(pattern, desc_l):
            return True, f'Chất liệu/Mô tả dệt may/thời trang/trang sức/đá quý chứa từ khóa: [{kw}]'
    return False, ''

def check_battery(hs, desc):
    desc_l = desc.lower()
    if any(neg in desc_l for neg in ['ko dùng pin', 'không dùng pin', 'không pin', 'ko pin', 'k dùng pin', 'không có pin', 'ko có pin', 'không tích điện', 'ko tích điện', 'ko dùng điện', 'không dùng điện']):
        return False, ''
    # Exclude mechanical dowel/fixing pin false positives
    clean_desc = desc_l.replace('chốt pin', 'chốt định vị').replace('đinh pin', 'đinh').replace('pin cắm', 'chốt cắm').replace('fixing pin', 'fixing_peg').replace('dowel pin', 'dowel_peg').replace('pin sạc', 'PIN_SAC')
    battery_kw = ['lithium', 'ắc quy', 'tích điện', 'sạc dự phòng', 'powerbank', 'tông đơ', 'quạt sạc', 'quạt tích điện', 'đèn sạc', 'pin sạc', 'hợppin', 'nlmt', 'pin solar', 'mah', 'pin aa', 'pin aaa']
    for kw in battery_kw:
        if kw in desc_l:
            return True, f'Mô tả chứa sản phẩm/từ khóa pin/tích điện/dùng điện: [{kw}]'
    if ('massage' in desc_l or 'mát xa' in desc_l) and 'giường đa năng' not in desc_l and 'ko dùng điện' not in desc_l and 'không dùng điện' not in desc_l:
        return True, 'Thiết bị massage cần kiểm tra có tích hợp pin/điện: [massage]'
    # Check 'pin' with strict word boundaries on clean_desc
    if re.search(r'(?<![a-zA-Z0-9àáảãạăắằẳẵặâấầẩẫậeéèẻẽẹêếềểễệiíìỉĩịoóòỏõọôốồổỗộơớờởỡợuúùủũụưứừửữựyýỳỷỹỵ])pin(?![a-zA-Z0-9àáảãạăắằẳẵặâấầẩẫậeéèẻẽẹêếềểễệiíìỉĩịoóòỏõọôốồổỗộơớờởỡợuúùủũụưứừửữựyýỳỷỹỵ])', clean_desc):
        return True, 'Mô tả chứa từ khóa pin/tích điện: [pin]'
    return False, ''

def process_excel(file_path):
    if not os.path.exists(file_path):
        print(f"Error: Target file not found at {file_path}")
        return

    dir_name, base_name = os.path.split(file_path)
    name_part, ext_part = os.path.splitext(base_name)
    backup_path = os.path.join(dir_name, f"{name_part}_backup{ext_part}")
    shutil.copyfile(file_path, backup_path)
    print(f"Created backup file at: {backup_path}")

    tax_dict_8, tax_dict_10, dual_dict_hs, lic_dict_hs = load_reference_databases()

    wb = openpyxl.load_workbook(file_path)
    sheet_name = wb.sheetnames[0]
    for s in wb.sheetnames:
        if any(k in s for k in ['Commercial', 'Packing', 'List', '2.', '3.']):
            sheet_name = s
            break
    ws = wb[sheet_name]

    # Find Header Row and Columns intelligently
    header_row = 1
    hs_col = None
    desc_col = None
    eng_col = None
    model_col = None

    for r in range(1, 15):
        row_vals = [str(ws.cell(row=r, column=c).value or '').lower() for c in range(1, ws.max_column + 1)]
        if any(('product' in v or 'item' in v or 'description' in v or 'mô tả' in v or 'tên' in v or 'quantity' in v or 'unit' in v) for v in row_vals):
            header_row = r
            for c, v in enumerate(row_vals, 1):
                if 'product' in v or 'tên tiếng anh' in v or 'english' in v:
                    eng_col = c
                elif 'desc' in v or 'quy cách' in v or 'model' in v:
                    model_col = c
            break

    # Scan sample data rows to find the exact HS column and Description column
    best_hs_col = None
    best_desc_col = None
    max_avg_len = 0

    for c in range(1, ws.max_column + 1):
        samples = [str(ws.cell(row=r, column=c).value or '').strip() for r in range(header_row + 1, min(header_row + 25, ws.max_row + 1))]
        hs_matches = sum(1 for s in samples if s.isdigit() and len(s) in (6, 8, 10))
        if hs_matches >= 3 and best_hs_col is None:
            best_hs_col = c
        
        avg_len = sum(len(s) for s in samples) / max(len(samples), 1)
        if avg_len > max_avg_len and avg_len > 25:
            max_avg_len = avg_len
            best_desc_col = c

    hs_col = best_hs_col if best_hs_col is not None else 9
    desc_col = best_desc_col if best_desc_col is not None else 10
    if eng_col is None: eng_col = 2
    if model_col is None: model_col = 3

    print(f"Detected Header: Row {header_row} | Eng Col: {eng_col} | Model Col: {model_col} | HS Col: {hs_col} | Desc Col: {desc_col}")

    # Set proper header labels if blank
    if not str(ws.cell(row=header_row, column=hs_col).value or '').strip():
        ws.cell(row=header_row, column=hs_col, value='Mã HS')
    if not str(ws.cell(row=header_row, column=desc_col).value or '').strip():
        ws.cell(row=header_row, column=desc_col, value='Tên / Mô tả hàng hóa')

    yellow_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
    header_fill = PatternFill(start_color='1F497D', end_color='1F497D', fill_type='solid')
    header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')

    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    audit_headers = [
        'Thương hiệu / Nhãn hiệu',
        'TH1: Phải xin GPXK',
        'TH2: Nghi ngờ Lưỡng dụng & TB 77/2026 GACC (HS 8456-8466)',
        'TH3: Thời trang & Dệt may chất liệu vải',
        'TH4: Hàng Pin & Thiết bị dùng điện',
        'TH5: Mất thuế hoàn XK (Hoàn < VAT)',
        'Chi tiết Căn cứ đối chiếu (D:\\ERK\\Quy định ở TQ)',
        'Tư vấn Hồ sơ giải trình nghi ngờ (TB 77/2026 GACC & Cam kết phi lưỡng dụng)'
    ]

    base_cols = max(desc_col, hs_col, 11 if ws.max_column >= 11 else ws.max_column)

    for idx, h_text in enumerate(audit_headers, 1):
        cell = ws.cell(row=header_row, column=base_cols + idx, value=h_text)
        cell.font = header_font
        cell.fill = header_fill

    for c in range(1, base_cols + 1):
        cell = ws.cell(row=header_row, column=c)
        cell.font = header_font
        cell.fill = header_fill

    flagged_count = 0
    total_scanned = 0

    for r in range(header_row + 1, ws.max_row + 1):
        col1_val = str(ws.cell(row=r, column=1).value or '').strip().lower()
        if col1_val.startswith(('total', 'in words', 'tổng')) or 'total' in col1_val:
            continue

        row_cells = [ws.cell(row=r, column=c).value for c in range(1, base_cols + 1)]
        if not any(row_cells):
            continue

        hs_raw = ws.cell(row=r, column=hs_col).value
        desc_raw = ws.cell(row=r, column=desc_col).value
        eng_raw = ws.cell(row=r, column=eng_col).value if eng_col else ''
        model_raw = ws.cell(row=r, column=model_col).value if model_col else ''

        hs = clean_code(hs_raw)
        desc = str(desc_raw or '').strip()
        eng = str(eng_raw or '').strip()
        model = str(model_raw or '').strip()

        if not hs and not desc and not eng:
            continue

        total_scanned += 1
        full_desc = f"{eng} {model} {desc}".strip()
        desc_l = full_desc.lower()

        brand = extract_brand(desc if desc else full_desc)

        th1_val, th2_val, th3_val, th4_val, th5_val = 'Bình thường', 'Bình thường', 'Bình thường', 'Bình thường', 'Bình thường'
        details = []
        advisory_docs = []
        is_suspected = False

        is_solid_wood = any(w in desc_l for w in ['gỗ óc chó', 'gỗ mun', 'gỗ du', 'gỗ tự nhiên', 'chất liệu gỗ tự nhiên', 'tay cầm bằng gỗ', 'bằng gỗ tự nhiên'])
        is_glass_mirror = (hs.startswith('70') and not any(w in desc_l for w in ['búa'])) or (any(w in desc_l for w in ['gương thủy tinh', 'gương cầm tay', 'kính cường lực', 'kính tôi', 'tấm kính', 'kính râm', 'gương soi', 'kính nổi']) and not any(w in desc_l for w in ['búa', 'kẹp']) and 'camera tempered glass' not in desc_l)
        is_cnc_tool = any(w in desc_l for w in ['mũi phay', 'mũi khoan cnc', 'mũi soi', 'phay gỗ cnc', 'phay cnc', 'bầu phay', 'mũi khoan rút lõi', 'tay quay taro', 'đầu móc lỗ tinh', 'dụng cụ doa', 'taro', 'lưỡi cắt']) or hs.startswith(('8207', '8208'))
        is_sanitary_faucet = any(w in desc_l for w in ['vòi nước lavabo', 'vòi lavabo', 'sen cây tắm', 'vòi xịt vệ sinh', 'tay sen tắm'])
        is_crypto_comm = hs.startswith(('851762', '851718', '852589'))

        # GACC 77/2026 Detection (Complete HS range 8456 to 8466)
        is_gacc_77_hs = hs.startswith(('8456', '8457', '8458', '8459', '8460', '8461', '8462', '8463', '8464', '8465', '8466'))
        matched_gacc_77_kw = [kw for kw in gacc_77_machine_kw if kw in desc_l]
        matched_sus_kw = [kw for kw in suspicious_equipment_kw if kw in desc_l]

        # 1. License Check
        for k_hs, val in lic_dict_hs.items():
            if hs and (hs == k_hs or (len(hs)>=6 and len(k_hs)>=6 and hs[:6] == k_hs[:6])):
                th1_val = 'Cảnh báo: Dính GPXK'
                details.append(f'GPXK: Nhóm [{val[0]}] - {val[1]}')
                break
        if is_solid_wood and th1_val == 'Bình thường':
            th1_val = 'Cảnh báo: Dính GPXK / Kiểm dịch gỗ'
            details.append('Cần Giấy phép kiểm dịch lâm sản / nguồn gốc gỗ tự nhiên (và kiểm tra CITES nếu là gỗ mun/óc chó quý hiếm TQ)')
            is_suspected = True
            advisory_docs.append('Cần cung cấp: Chứng thư xác minh nguồn gốc & tên khoa học gỗ tự nhiên, Giấy kiểm dịch lâm sản TQ / xác nhận không thuộc CITES.')
        if any(w in desc_l for w in ['bông tai bạc', 'nhẫn bạc', 'lắc tay bạc', 'dây chuyền bạc', 'lắc chân bạc']) and 's999' in desc_l:
            th1_val = 'Cảnh báo: Rà soát GPXK Bạc (S999 99,9%)'
            details.append('Trang sức bạc hàm lượng 99,9% (S999): Hải quan TQ dễ kiểm tra phân biệt với Bạc nguyên liệu (Mục 114 GPXK HS 7106)')
            is_suspected = True
            advisory_docs.append('Cần cung cấp: Chứng từ chứng minh là trang sức thành phẩm (HS 7113.11) kèm ảnh thực tế, không phải bạc thỏi/nguyên liệu (HS 7106).')

        # 2. Dual-use Check & GACC Announcement No. 77/2026
        dual_hit = False
        if not is_sanitary_faucet:
            for k_hs, val in dual_dict_hs.items():
                if hs and (hs == k_hs or (len(hs)>=6 and len(k_hs)>=6 and hs[:6] == k_hs[:6])):
                    if hs == '85176299' and 'poe' in desc_l and ('không mật mã' in desc_l or 'cctv' in desc_l or 'camera' in desc_l):
                        continue
                    dual_hit = True
                    th2_val = 'Cảnh báo: Nghi ngờ Lưỡng dụng'
                    c_code_str = f"Mã KS [{val[0]}]" if val[0] else "Theo dõi TSKT Lưỡng dụng"
                    details.append(f'Lưỡng dụng (HS trùng 6 số đầu {hs[:6]}): {c_code_str} - {val[1][:60]}')
                    is_suspected = True
                    advisory_docs.append('Cần cung cấp: Catalogue / Technical DataSheet NSX & Giấy cam kết hàng không thuộc danh mục lưỡng dụng (非两用物项声明).')
                    break
        else:
            details.append('Lưu ý HS 848180: Là vòi/sen vệ sinh dân dụng, khai rõ tên hàng dân dụng để tránh nhầm với van công nghiệp 2A226/2B350')

        if is_crypto_comm and not dual_hit:
            th2_val = 'Cảnh báo: Nghi ngờ Lưỡng dụng (Mật mã/Camera)'
            details.append(f'Nhóm {hs[:6]} có phân nhóm kiểm soát mật mã thương mại/camera hồng ngoại lưỡng dụng; cần kiểm tra thêm thương hiệu thiết bị mạng/hội nghị')
            is_suspected = True
            advisory_docs.append('Cần cung cấp: Catalogue TSKT xác nhận không tích hợp mật mã kiểm soát / không hồng ngoại quân sự & bản cam kết phi lưỡng dụng.')

        if is_gacc_77_hs or matched_gacc_77_kw:
            kw_name = matched_gacc_77_kw[0] if matched_gacc_77_kw else f"HS {hs[:4]}"
            th2_val = 'Cảnh báo: TB 77/2026 GACC (Máy tiện/phay/mài/công cụ gia công)'
            details.append(f'Thuộc phạm vi Thông báo 77/2026/TB-TCHQ TQ (GACC) về quy chuẩn khai báo xuất khẩu máy gia công / bộ phận máy dập [{kw_name}]')
            is_suspected = True
            advisory_docs.append('BẮT BUỘC THEO TB 77/2026 GACC: 1) Nộp kèm Hợp đồng, Hóa đơn, Catalogue/DataSheet TSKT NSX; 2) Ghi chú Tờ khai: Ghi rõ "Thuộc mặt hàng kiểm soát xuất khẩu" (kèm Mã KS) hoặc "Không thuộc mặt hàng kiểm soát xuất khẩu"; 3) Khai tên đầy đủ Người nhận hàng nước ngoài (EN/CN).')
        elif is_cnc_tool:
            th2_val = 'Cảnh báo: Nghi ngờ Lưỡng dụng (Dụng cụ CNC/Gọt cắt)'
            details.append('Dụng cụ cắt gọt/doa/taro thuộc Nhóm 8207/8208 - Hải quan TQ soi TSKT độ cứng hợp kim/lớp phủ & Cần Giấy cam kết lưỡng dụng')
            is_suspected = True
            advisory_docs.append('Cần cung cấp: Thông số kỹ thuật độ cứng HRC, vật liệu hợp kim & Giấy cam kết hàng không dùng cho quân sự/lưỡng dụng.')
        elif matched_sus_kw and not dual_hit:
            th2_val = 'Cảnh báo: Nghi ngờ Lưỡng dụng (Tên hàng nghi ngờ)'
            details.append(f'Tên hàng [{matched_sus_kw[0]}] thuộc diện Hải quan TQ dễ soi TSKT & Yêu cầu Giấy cam kết hàng lưỡng dụng')
            is_suspected = True
            advisory_docs.append('Cần cung cấp: Catalogue / Specification DataSheet chi tiết của NSX & Giấy cam kết hàng không thuộc danh mục lưỡng dụng (非两用物项声明) để trình Hải quan TQ khi mở tờ khai.')

        # 3. Fashion & Textile Check
        is_fashion_tex, ft_reason = check_fashion_textile(hs, full_desc)
        if is_fashion_tex:
            th3_val = 'Cảnh báo: Dính Thời trang / Dệt may'
            details.append(ft_reason)

        # 4. Battery Check
        is_battery, b_reason = check_battery(hs, full_desc)
        if is_battery:
            th4_val = 'Cảnh báo: Dính Hàng pin / Dùng điện'
            details.append(b_reason)

        # 5. Tax Refund Loss Check
        tax_hit = False
        tax_info = None
        if hs in tax_dict_10:
            tax_hit = True
            tax_info = tax_dict_10[hs]
        elif hs in tax_dict_8:
            tax_hit = True
            tax_info = tax_dict_8[hs]
        else:
            for k_hs, val in tax_dict_8.items():
                if hs and len(hs)>=6 and len(k_hs)>=6 and hs[:6] == k_hs[:6]:
                    tax_hit = True
                    tax_info = val
                    break
        if tax_hit:
            th5_val = 'Cảnh báo: Mất thuế XK (Hoàn < VAT)'
            details.append(f'Mất thuế XK: VAT {tax_info[0]}% | Hoàn thuế {tax_info[1]}% ({tax_info[2]})')
        elif is_glass_mirror:
            th5_val = 'Cảnh báo: Mất thuế XK (Kính/Gương Hoàn < VAT hoặc 0%)'
            details.append('Kính/Gương thuộc Chương 70 bị cắt thuế hoàn (Hoàn 0% hoặc 9% < VAT 13%) theo Danh mục thuế TQ')
        elif is_solid_wood:
            th5_val = 'Cảnh báo: Mất thuế XK (Hoàn 0%)'
            details.append('Đồ gỗ tự nhiên thuộc Danh mục Chương 44/94 cắt hoàn thuế XK (Hoàn 0% < VAT 13%)')
        elif any(w in desc_l for w in ['ngọc phỉ thúy', 'đá quý', 'đá bán quý', 'obsidian', 'ngọc bích', 'đá thạch anh']):
            th5_val = 'Cảnh báo: Mất thuế XK (Hoàn 0%)'
            details.append('Sản phẩm đá quý/bán quý tự nhiên (dự kiến HS 7116.2000) cắt hoàn thuế XK (Hoàn 0% < VAT 13%)')
        elif any(w in desc_l for w in ['bông tai bạc', 'nhẫn bạc', 'lắc tay bạc', 'dây chuyền bạc', 'lắc chân bạc']):
            th5_val = 'Cảnh báo: Kiểm tra Mất thuế XK (Nhóm 7113.11)'
            details.append('Trang sức bạc (dự kiến HS 7113.11): Nếu đính kim cương/vật liệu nguy cấp hoàn 0% (71131110/7113119010); không đính đá quý hoàn 13% nhưng soi sát hàm lượng bạc')
        elif 'dây chì trung thế' in desc_l or 'chì mạ đồng' in desc_l:
            th5_val = 'Cảnh báo: Nguy cơ Mất thuế XK nếu sai mã HS'
            details.append('Chưa có HS: Nếu áp nhầm mã dây chì (780600) hoặc dây đồng (740811) sẽ mất trắng hoàn thuế (Hoàn 0% < VAT 13%). Cần áp đúng mã cầu chì trung thế (8535.1000) để giữ hoàn thuế 13%')
        elif 'da cừu' in desc_l or 'da thuộc' in desc_l:
            th5_val = 'Cảnh báo: Mất thuế XK (Hoàn 0%)'
            details.append('Sản phẩm da cừu/da thuộc tự nhiên thuộc Chương 41 cắt hoàn thuế (Hoàn 0%)')
        elif any(w in desc_l for w in ['đồng nguyên chất', 'đồng đỏ', 'cọc ren đồng', 'bu lông đồng', 'đầu cốt đồng']) or (hs.startswith('74') and not any(w in desc_l for w in ['van', 'vòi'])):
            th5_val = 'Cảnh báo: Mất thuế XK (Hoàn 0%)'
            details.append('Sản phẩm đồng nguyên chất / vật liệu đồng thuộc Chương 74 cắt thuế hoàn (Hoàn 0% < VAT 13%)')

        # Check HS mismatch / missing HS
        if 'tempered glass' in desc_l and hs.startswith('3919'):
            details.append('CẢNH BÁO LỆCH MÃ HS: Tên tiếng Anh ghi "TEMPERED GLASS" (kính cường lực Chương 70 - Hoàn 0%) nhưng mô tả VN ghi "nhựa PET" áp HS 39199099')
            is_suspected = True
            advisory_docs.append('Cần thống nhất tên tiếng Anh và chất liệu thực tế (nhựa PET hay kính cường lực) trên Invoice/Tờ khai để tránh kiểm hóa sai mô tả hoặc truy thu hoàn thuế Chương 70.')
        if hs == '42022100' and 'da pu' in desc_l:
            details.append('CẢNH BÁO LỆCH MÃ HS: Áp HS 4202.2100 (túi xách da thật/da thuộc - soi hoàn 0% nếu da động vật nguy cấp) trong khi mô tả ghi "da PU tổng hợp" (đúng phải là 4202.22)')
            is_suspected = True
            advisory_docs.append('Kiểm tra lại chất liệu bề mặt túi (da thật vs da PU tổng hợp) để áp chuẩn HS 4202.21 hay 4202.22 và chuẩn bị ủy quyền thương hiệu JINGPINDAISHU.')
        if hs == '64051000' and 'da pu' in desc_l:
            details.append('LƯU Ý MÃ HS: Áp HS 6405.10 (mũ giày bằng da thật/da tổng hợp) - Cần xác minh mũ da PU để tránh Hải quan TQ đối chiếu phân nhóm 64051090 (da động vật nguy cấp hoàn 0%) và kiểm tra ủy quyền hiệu MAISHOES')

        if not hs:
            details.append('LƯU Ý: Chưa có Mã HS trên Invoice - Bắt buộc áp mã HS chuẩn trước khi mở tờ khai Hải quan TQ')

        # Check suspected branded models even when brand field wasn't explicitly written
        known_industrial_models = {
            'fr-e720s': 'Mitsubishi',
            'acs580': 'ABB',
            'a860-2000-t301': 'FANUC',
            'dp725': 'Grandstream',
            'l298': 'STMicroelectronics (IC)'
        }
        for mdl_kw, br_guess in known_industrial_models.items():
            if mdl_kw in desc_l:
                details.append(f'RỦI RO NHÃN HIỆU / IPR: Model [{mdl_kw.upper()}] trùng mã dòng sản phẩm thương hiệu quốc tế ({br_guess}) nhưng chưa khai rõ thương hiệu / ủy quyền hãng')
                is_suspected = True
                advisory_docs.append(f'Kiểm tra lại nguồn gốc hàng hóa & Giấy ủy quyền thương hiệu (授权书) nếu đúng là hàng hãng {br_guess}, tránh bị Hải quan TQ bắt vi phạm SHTT.')

        # Populate Columns
        ws.cell(row=r, column=base_cols + 1, value=brand)
        ws.cell(row=r, column=base_cols + 2, value=th1_val)
        ws.cell(row=r, column=base_cols + 3, value=th2_val)
        ws.cell(row=r, column=base_cols + 4, value=th3_val)
        ws.cell(row=r, column=base_cols + 5, value=th4_val)
        ws.cell(row=r, column=base_cols + 6, value=th5_val)
        ws.cell(row=r, column=base_cols + 7, value=' || '.join(details) if details else 'Không dính 5 trường hợp rủi ro')
        
        if is_suspected and advisory_docs:
            ws.cell(row=r, column=base_cols + 8, value=' || '.join(advisory_docs))
        else:
            ws.cell(row=r, column=base_cols + 8, value='')

        has_risk = any(v != 'Bình thường' for v in [th1_val, th2_val, th3_val, th4_val, th5_val]) or any('CẢNH BÁO' in d or 'RỦI RO NHÃN HIỆU' in d for d in details)
        total_cols = base_cols + len(audit_headers)

        if has_risk:
            flagged_count += 1
            for col_idx in range(1, total_cols + 1):
                cell = ws.cell(row=r, column=col_idx)
                cell.fill = yellow_fill
                cell.border = thin_border
        else:
            for col_idx in range(1, total_cols + 1):
                cell = ws.cell(row=r, column=col_idx)
                cell.fill = PatternFill(fill_type=None)
                cell.border = thin_border

    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 12
    ws.column_dimensions['H'].width = 15
    ws.column_dimensions['I'].width = 16
    ws.column_dimensions['J'].width = 12
    ws.column_dimensions['K'].width = 45
    ws.column_dimensions['L'].width = 20
    ws.column_dimensions['M'].width = 22
    ws.column_dimensions['N'].width = 35
    ws.column_dimensions['O'].width = 28
    ws.column_dimensions['P'].width = 25
    ws.column_dimensions['Q'].width = 25
    ws.column_dimensions['R'].width = 50
    ws.column_dimensions['S'].width = 55


    try:
        wb.save(file_path)
        final_path = file_path
    except PermissionError:
        final_path = os.path.join(dir_name, f"{name_part}_audited{ext_part}")
        wb.save(final_path)
        print(f"LƯU Ý: File gốc đang được mở trong Excel. Đã lưu bản Audit vào: '{final_path}'")

    print(f"DONE: Successfully audited {total_scanned} items. Highlighted {flagged_count} risk items in YELLOW in '{final_path}'.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Master Audit Tool for China Export Policy & 5 Risk Categories")
    parser.add_argument("file_path", type=str, help="Path to Excel Packing List file")
    args = parser.parse_args()
    process_excel(args.file_path)
