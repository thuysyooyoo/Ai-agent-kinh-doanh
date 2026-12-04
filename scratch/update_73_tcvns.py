import os
import glob
import re
import openpyxl

txt_dir = r'C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT'
excel_path = r'C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx'

txt_files = glob.glob(os.path.join(txt_dir, "TCVN_*.txt"))
print(f"Found {len(txt_files)} text files.")

def parse_tcvn_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    stt_match = re.search(r"STT\s+SHEET\s+2:\s*(\d+)", content, re.IGNORECASE)
    stt = int(stt_match.group(1)) if stt_match else None
    
    tcvn_match = re.search(r"TIÊU\s+CHUẨN\s+QUỐC\s+GIA\s+VIỆT\s+NAM:\s*(.*)", content, re.IGNORECASE)
    tcvn_code = tcvn_match.group(1).strip() if tcvn_match else ""
    
    ten_match = re.search(r"TÊN\s+TIÊU\s+CHUẨN:\s*(.*)", content, re.IGNORECASE)
    ten_tcvn = ten_match.group(1).strip() if ten_match else ""
    
    idx_pham_vi = content.find("1. PHẠM VI ÁP DỤNG CHI TIẾT:")
    idx_loai_tru = content.find("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    idx_yeu_cau = content.find("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:")
    idx_vien_dan = content.find("4. VIỆN DẪN QUY CHUẨN QCVN:")
    
    pham_vi = ""
    loai_tru = ""
    yeu_cau = ""
    qcvn_ref = ""
    
    if idx_pham_vi != -1 and idx_loai_tru != -1:
        pham_vi = content[idx_pham_vi + len("1. PHẠM VI ÁP DỤNG CHI TIẾT:"):idx_loai_tru].strip()
    if idx_loai_tru != -1 and idx_yeu_cau != -1:
        loai_tru = content[idx_loai_tru + len("2. TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:"):idx_yeu_cau].strip()
    if idx_yeu_cau != -1 and idx_vien_dan != -1:
        yeu_cau = content[idx_yeu_cau + len("3. YÊU CẦU KỸ THUẬT & ĐỊNH MỨC AN TOÀN BẮT BUỘC:"):idx_vien_dan].strip()
        
    qcvn_match = re.search(r"Quy\s+chuẩn\s+dẫn\s+chiếu:\s*(.*)", content, re.IGNORECASE)
    if qcvn_match:
        qcvn_ref = qcvn_match.group(1).strip().replace("===", "").strip()
        
    return {
        'stt': stt,
        'tcvn_code': tcvn_code,
        'ten_tcvn': ten_tcvn,
        'pham_vi': pham_vi,
        'loai_tru': loai_tru,
        'yeu_cau': yeu_cau,
        'qcvn_ref': qcvn_ref
    }

# Parse all files
parsed_data = {}
for file_path in txt_files:
    data = parse_tcvn_file(file_path)
    if data['stt'] is not None:
        parsed_data[data['stt']] = data

print(f"Parsed data for {len(parsed_data)} STTs.")

# Load Excel
wb = openpyxl.load_workbook(excel_path)
ws = wb['Chi tiết TCVN']

updated_count = 0
for r in range(2, ws.max_row + 1):
    stt_val = ws.cell(row=r, column=1).value
    try:
        stt_num = int(stt_val)
        if stt_num in parsed_data:
            d = parsed_data[stt_num]
            ws.cell(row=r, column=2).value = d['tcvn_code']
            ws.cell(row=r, column=3).value = d['ten_tcvn']
            ws.cell(row=r, column=4).value = d['pham_vi']
            ws.cell(row=r, column=5).value = d['loai_tru']
            ws.cell(row=r, column=6).value = d['yeu_cau']
            ws.cell(row=r, column=7).value = d['qcvn_ref']
            updated_count += 1
    except Exception as e:
        continue

wb.save(excel_path)
print(f"Successfully updated {updated_count} rows in Excel sheet 'Chi tiết TCVN' from txt source files!")
