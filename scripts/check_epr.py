# -*- coding: utf-8 -*-
"""
EPR CHECKER & CALCULATOR (Nghị định 110/2026/NĐ-CP & Thông tư 24/2026/TT-BNNMT)
Công cụ tra cứu, kiểm tra danh mục hàng hóa thuộc Phụ lục 1 & Phụ lục 2 và tự động tính toán mức đóng góp tài chính EPR.
"""

import os
import sys
import json
import argparse
import re
from unicodedata import normalize

CATALOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "knowledge", "customs_rules", "danh_muc_epr_catalog.json")

import unicodedata

def remove_accents(input_str):
    if not input_str:
        return ""
    text = str(input_str).replace('đ', 'd').replace('Đ', 'D')
    nfkd = unicodedata.normalize('NFKD', text)
    no_accent = "".join([c for c in nfkd if not unicodedata.combining(c)])
    return no_accent.lower().strip()

def load_catalog():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

# Negative keywords and context filters to prevent false positives from generic HS codes
EXCLUSION_RULES = [
    {
        "target_group": "Bếp điện, bếp từ, bếp hồng ngoại, lò nướng, lò vi sóng",
        "negative_keywords": ["uon toc", "say toc", "lam toc", "ban la", "ban ui", "noi com", "am nuoc", "pha ca phe", "may nuong banh mi"],
        "reason": "Thiết bị chăm sóc tóc/bàn là/đồ gia dụng nhiệt khác không thuộc danh mục Bếp điện/Lò nướng/Lò vi sóng Phụ lục I."
    },
    {
        "target_group": "Bóng đèn compact",
        "negative_keywords": ["den say", "hong ngoai", "den led", "day led", "den san khau", "den pha", "den chieu"],
        "reason": "Đèn sấy nhiệt/đèn LED/đèn sân khấu không thuộc danh mục Bóng đèn compact Phụ lục I."
    },
    {
        "target_group": "Bóng đèn huỳnh quang",
        "negative_keywords": ["den say", "hong ngoai", "den led", "day led", "den san khau", "den pha", "den chieu"],
        "reason": "Đèn sấy nhiệt/đèn LED/đèn sân khấu không thuộc danh mục Bóng đèn huỳnh quang Phụ lục I."
    },
    {
        "target_group": "Sản phẩm nhựa sử dụng một lần",
        "negative_keywords": ["dung nhieu lan", "hop bao quan", "lock", "thau", "chau", "ro nhua", "ra nhua", "khay ky thuat", "vo nhua", "dau noi", "phu kien", "bao trum tai"],
        "reason": "Đồ nhựa gia dụng dùng nhiều lần hoặc phụ kiện nhựa kỹ thuật không thuộc diện Sản phẩm nhựa dùng 1 lần phục vụ ăn uống Phụ lục II."
    },
    {
        "target_group": "Thiết bị màn hình: tivi, màn hình máy tính để bàn",
        "negative_keywords": ["ban mach", "day cap", "do ga", "tam nen roi", "kinh cuong luc", "khung vo"],
        "reason": "Linh kiện, dây cáp, đồ gá hoặc bản mạch rời không phải là Thiết bị màn hình nguyên chiếc Phụ lục I."
    },
    {
        "target_group": "Tủ lạnh, tủ đông",
        "negative_keywords": ["may nen", "block", "loc lanh", "canh cua", "gioang", "dan nong", "dan lanh", "phu tung"],
        "reason": "Linh kiện, máy nén khí hoặc phụ tùng rời không phải Tủ lạnh/tủ đông nguyên chiếc Phụ lục I."
    },
    {
        "target_group": "Điều hòa không khí",
        "negative_keywords": ["dan nong roi", "dan lanh roi", "ong dong", "loc lanh", "chiller", "phu tung"],
        "reason": "Linh kiện, phụ tùng rời không phải Máy điều hòa không khí nguyên chiếc Phụ lục I."
    },
    {
        "target_group": "Bao bì",
        "negative_keywords": ["bao quan van chuyen", "van chuyen kho", "dong linh kien", "dong may moc", "thung rong", "chai rong", "pallet", "mang quan pallet", "phu kien co khi"],
        "reason": "Bao bì vận chuyển kho hoặc bao bì đóng hàng công nghiệp không phải bao bì thương phẩm chứa 6 nhóm hàng theo K2 Đ4 NĐ 110."
    }
]

def match_item(query=None, hs_code=None, catalog=None):
    if catalog is None:
        catalog = load_catalog()
    
    matches = []
    
    clean_hs = re.sub(r'[^0-9]', '', str(hs_code)) if hs_code else ""
    clean_query = remove_accents(query) if query else ""
    query_lower = str(query).lower() if query else ""

    for item in catalog["items"]:
        score = 0
        match_reasons = []
        is_excluded = False
        exclusion_reason = ""
        
        # Check Exclusion Rules first
        for rule in EXCLUSION_RULES:
            if rule["target_group"].lower() in item["description"].lower() or rule["target_group"].lower() in item["group_name"].lower():
                for n_kw in rule["negative_keywords"]:
                    if n_kw in clean_query:
                        is_excluded = True
                        exclusion_reason = rule["reason"]
                        break
            if is_excluded:
                break
                
        if is_excluded:
            continue
        
        # Check HS Code match
        hs_matched = False
        if clean_hs:
            for prefix in item.get("hs_prefixes", []):
                clean_prefix = re.sub(r'[^0-9]', '', prefix)
                if clean_hs.startswith(clean_prefix) or clean_prefix.startswith(clean_hs):
                    score += 35
                    match_reasons.append(f"Khớp mã HS prefix: {prefix}")
                    hs_matched = True
                    break
        
        # Check Keyword match
        if clean_query:
            desc_clean = remove_accents(item["description"])
            group_clean = remove_accents(item["group_name"])
            
            # Direct full match in description or group
            if clean_query in desc_clean or clean_query in group_clean:
                score += 50
                match_reasons.append(f"Khớp mô tả danh mục: {item['description'][:40]}...")
            
            # Match specific keywords
            for kw in item.get("keywords", []):
                kw_clean = remove_accents(kw)
                if kw_clean in clean_query or clean_query in kw_clean:
                    score += 45
                    match_reasons.append(f"Khớp từ khóa sản phẩm: '{kw}'")
                    break
                
                # Check token overlap
                q_tokens = set(clean_query.split())
                kw_tokens = set(kw_clean.split())
                overlap = q_tokens.intersection(kw_tokens)
                if len(overlap) >= 3:
                    score += 35
                    match_reasons.append(f"Khớp cụm từ ({len(overlap)} từ): {overlap}")
                    break
                elif len(overlap) >= 2:
                    score += 25
                    match_reasons.append(f"Khớp cụm từ ({len(overlap)} từ): {overlap}")
                    break

        # If only matched HS code with generic heading (no keyword evidence and score <= 35), lower score
        if hs_matched and score <= 35 and not any("Khớp từ khóa" in r or "Khớp mô tả" in r for r in match_reasons):
            # Check if query text contradicts
            if clean_query and len(clean_query) > 5:
                # Potential HS false positive: require minimum score 40
                score = 20

        if score >= 25:
            matches.append({
                "item": item,
                "score": score,
                "reasons": match_reasons
            })

    # Sort matches by score descending
    matches.sort(key=lambda x: x["score"], reverse=True)
    return matches

def calculate_fee(item, volume=0.0, revenue=0.0, pieces=0.0):
    appendix_num = item["appendix_num"]
    r_percent = item.get("recycling_rate_r_percent")
    fs_rate = item.get("fs_rate_vnd", 0.0)
    dvt = item.get("unit", "").lower()
    
    total_fee = 0.0
    formula_detail = ""
    
    if appendix_num == 1:
        # F = R * V * Fs
        r_dec = (r_percent / 100.0) if r_percent is not None else 0.0
        v_kg = volume if volume > 0 else pieces
        total_fee = r_dec * v_kg * fs_rate
        formula_detail = f"F = {r_percent}% × {v_kg:,.2f} kg × {fs_rate:,.0f} đ/kg = {total_fee:,.0f} VNĐ"
    else:
        # Phụ lục 2
        if "doanh thu" in dvt:
            total_fee = (fs_rate) * revenue # fs_rate is 0.01 for 1%
            formula_detail = f"F = {fs_rate*100:.0f}% × {revenue:,.0f} đ (Doanh thu) = {total_fee:,.0f} VNĐ"
        elif "điếu" in dvt or "thuốc lá" in item["description"].lower():
            total_fee = (pieces / 20.0) * fs_rate
            formula_detail = f"F = ({pieces:,.0f} điếu / 20) × {fs_rate:,.0f} đ = {total_fee:,.0f} VNĐ"
        else:
            # F = V * Fs
            v_val = volume if volume > 0 else pieces
            unit_name = "kg" if "kg" in dvt else "cái"
            total_fee = v_val * fs_rate
            formula_detail = f"F = {v_val:,.2f} {unit_name} × {fs_rate:,.0f} đ/{unit_name} = {total_fee:,.0f} VNĐ"

    return total_fee, formula_detail

def format_result(item, fee=None, formula_detail=None):
    pl = item["appendix"]
    grp = item["group_name"]
    desc = item["description"]
    dvt = item["unit"]
    r_val = f"{item['recycling_rate_r_percent']}%" if item['recycling_rate_r_percent'] is not None else "Không áp dụng"
    fs_val = f"{item['fs_rate_vnd']:,.2f}".rstrip('0').rstrip('.') + " VNĐ" if item['fs_rate_vnd'] >= 1 else f"{item['fs_rate_vnd']*100:.1f}% Doanh thu"
    eff = item["effective_date"]
    
    out = []
    out.append("="*80)
    out.append(f"📦 PHÂN LOẠI EPR: {pl.upper()} - {grp.upper()}")
    out.append("="*80)
    out.append(f"• Tên/Mô tả danh mục: {desc}")
    out.append(f"• Thuộc Phụ lục:      {pl} ({'Trách nhiệm Tái chế bắt buộc' if item['appendix_num'] == 1 else 'Đóng góp Quỹ BVMT xử lý chất thải'})")
    out.append(f"• Tỉ lệ tái chế (R):  {r_val}")
    out.append(f"• Mức đóng góp (Fs):  {fs_val} / {dvt}")
    out.append(f"• Công thức luật định: {item['formula_str']}")
    out.append(f"• Thời điểm áp dụng:  {eff}")
    out.append(f"• Mã HS tham chiếu:   {', '.join(item.get('hs_prefixes', []))}")
    if item.get("applicable_products"):
        out.append(f"• Nhóm SP áp dụng:    {', '.join(item['applicable_products'])}")
    if item.get("qualifying_scope"):
        out.append(f"• Điều kiện xác định: {item['qualifying_scope']}")
    if item.get("exclusions"):
        out.append(f"• Lưu ý loại trừ:     {item['exclusions']}")
    if fee is not None and formula_detail:
        out.append("-" * 80)
        out.append(f"💰 TÍNH TOÁN CHI PHÍ ĐÓNG GÓP TÀI CHÍNH EPR:")
        out.append(f"• Chi tiết:  {formula_detail}")
        out.append(f"• TỔNG TIỀN: {fee:,.0f} VNĐ")
    out.append("="*80)
    return "\n".join(out)

def check_excel_file(file_path, output_path=None):
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    
    if not os.path.exists(file_path):
        print(f"Lỗi: Không tìm thấy tệp {file_path}")
        return
    
    catalog = load_catalog()
    wb = openpyxl.load_workbook(file_path)
    sheet = wb.active
    
    print(f"\n📂 Đang quét kiểm tra EPR cho tệp: {file_path}")
    print(f"📊 Sheet đang đọc: {sheet.title} (Số dòng: {sheet.max_row})")
    
    # Identify headers in first 5 rows
    header_row = 1
    col_mapping = {}
    for r in range(1, min(6, sheet.max_row + 1)):
        row_vals = [str(sheet.cell(r, c).value or "").strip().lower() for c in range(1, sheet.max_column + 1)]
        for c_idx, val in enumerate(row_vals, 1):
            if any(k in val for k in ["tên hàng", "mô tả", "description", "tên sản phẩm", "item name", "commodity"]):
                col_mapping["desc"] = c_idx
            elif any(k in val for k in ["mã hs", "hs code", "hs_code", "hscode"]):
                col_mapping["hs"] = c_idx
            elif any(k in val for k in ["khối lượng", "trọng lượng", "weight", "net weight", "gw", "nw", "kg"]):
                col_mapping["weight"] = c_idx
            elif any(k in val for k in ["số lượng", "quantity", "qty", "sl"]):
                col_mapping["qty"] = c_idx
            elif any(k in val for k in ["doanh thu", "trị giá", "thành tiền", "amount", "total value"]):
                col_mapping["revenue"] = c_idx
        if "desc" in col_mapping or "hs" in col_mapping:
            header_row = r
            break
            
    desc_col = col_mapping.get("desc", 2)
    hs_col = col_mapping.get("hs", 3 if sheet.max_column >= 3 else None)
    weight_col = col_mapping.get("weight")
    qty_col = col_mapping.get("qty")
    rev_col = col_mapping.get("revenue")
    
    # Prepare new columns
    start_new_col = sheet.max_column + 1
    new_headers = [
        "Thuộc Phụ Lục EPR", 
        "Nhóm Hàng EPR", 
        "Tỉ Lệ Tái Chế R (%)", 
        "Mức Phí Fs", 
        "Công Thức Áp Dụng", 
        "Số Tiền EPR Dự Tính (VNĐ)", 
        "Thời Điểm Hiệu Lực"
    ]
    
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    
    for idx, h_name in enumerate(new_headers):
        cell = sheet.cell(header_row, start_new_col + idx, h_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    fill_pl1 = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid") # Light green
    fill_pl2 = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid") # Light orange
    font_bold = Font(name="Calibri", size=11, bold=True)
    
    total_epr_fee = 0.0
    epr_rows_count = 0
    
    print("\n" + "="*100)
    print(f"{'DÒNG':<6} | {'TÊN HÀNG HÓA':<30} | {'MÃ HS':<10} | {'PHỤ LỤC EPR':<15} | {'MỨC PHÍ Fs':<15} | {'SỐ TIỀN EPR':<15}")
    print("="*100)
    
    for r in range(header_row + 1, sheet.max_row + 1):
        desc_val = str(sheet.cell(r, desc_col).value or "").strip()
        hs_val = str(sheet.cell(r, hs_col).value or "").strip() if hs_col else ""
        
        if not desc_val and not hs_val:
            continue
            
        weight_val = 0.0
        if weight_col:
            try:
                weight_val = float(sheet.cell(r, weight_col).value or 0.0)
            except:
                pass
                
        qty_val = 0.0
        if qty_col:
            try:
                qty_val = float(sheet.cell(r, qty_col).value or 0.0)
            except:
                pass
                
        rev_val = 0.0
        if rev_col:
            try:
                rev_val = float(sheet.cell(r, rev_col).value or 0.0)
            except:
                pass

        matches = match_item(query=desc_val, hs_code=hs_val, catalog=catalog)
        
        if matches and matches[0]["score"] >= 25:
            best = matches[0]["item"]
            fee, formula_det = calculate_fee(best, volume=weight_val, revenue=rev_val, pieces=qty_val)
            total_epr_fee += fee
            epr_rows_count += 1
            
            pl_str = best["appendix"]
            grp_str = best["group_name"]
            r_str = f"{best['recycling_rate_r_percent']}%" if best['recycling_rate_r_percent'] is not None else "-"
            fs_str = f"{best['fs_rate_vnd']:,.2f}".rstrip('0').rstrip('.') if best['fs_rate_vnd'] >= 1 else f"{best['fs_rate_vnd']*100:.0f}%"
            formula_str = best["formula_str"]
            eff_str = best["effective_date"]
            
            row_fill = fill_pl1 if best["appendix_num"] == 1 else fill_pl2
            
            sheet.cell(r, start_new_col, pl_str).fill = row_fill
            sheet.cell(r, start_new_col + 1, grp_str).fill = row_fill
            sheet.cell(r, start_new_col + 2, r_str).fill = row_fill
            sheet.cell(r, start_new_col + 3, fs_str).fill = row_fill
            sheet.cell(r, start_new_col + 4, formula_str).fill = row_fill
            fee_cell = sheet.cell(r, start_new_col + 5, fee)
            fee_cell.fill = row_fill
            fee_cell.number_format = '#,##0'
            sheet.cell(r, start_new_col + 6, eff_str).fill = row_fill
            
            short_desc = (desc_val[:28] + '..') if len(desc_val) > 28 else desc_val
            print(f"Row {r:<3} | {short_desc:<30} | {hs_val:<10} | {pl_str:<15} | {fs_str:<15} | {fee:>12,.0f} đ")
        else:
            sheet.cell(r, start_new_col, "Không thuộc EPR")
            sheet.cell(r, start_new_col + 1, "-")
            sheet.cell(r, start_new_col + 2, "-")
            sheet.cell(r, start_new_col + 3, "-")
            sheet.cell(r, start_new_col + 4, "-")
            sheet.cell(r, start_new_col + 5, 0)
            sheet.cell(r, start_new_col + 6, "-")
            
            short_desc = (desc_val[:28] + '..') if len(desc_val) > 28 else desc_val
            print(f"Row {r:<3} | {short_desc:<30} | {hs_val:<10} | {'Không thuộc EPR':<15} | {'-':<15} | {'0 đ':>14}")

    print("="*100)
    print(f"🎯 KẾT QUẢ TỔNG HỢP:")
    print(f"• Số dòng phát hiện kiểm soát EPR: {epr_rows_count} dòng")
    print(f"• Tổng số tiền đóng góp EPR dự tính: {total_epr_fee:,.0f} VNĐ")
    
    if output_path is None:
        base, ext = os.path.splitext(file_path)
        output_path = f"{base}_EPR_Checked{ext}"
        
    wb.save(output_path)
    print(f"💾 Đã lưu file kết quả có tô màu và chèn cột EPR tại: {output_path}\n")

def list_all_catalog():
    catalog = load_catalog()
    print("="*110)
    print(f"{'STT':<4} | {'PHỤ LỤC':<12} | {'NHÓM HÀNG':<18} | {'MÔ TẢ DANH MỤC HÀNG HÓA':<40} | {'R (%)':<6} | {'MỨC PHÍ Fs':<15}")
    print("="*110)
    for idx, item in enumerate(catalog["items"], 1):
        pl = item["appendix"]
        grp = item["group_name"]
        desc = (item["description"][:38] + '..') if len(item["description"]) > 38 else item["description"]
        r_str = f"{item['recycling_rate_r_percent']}%" if item['recycling_rate_r_percent'] is not None else "-"
        fs_str = f"{item['fs_rate_vnd']:,.2f}".rstrip('0').rstrip('.') + f" đ/{item['unit']}" if item['fs_rate_vnd'] >= 1 else f"{item['fs_rate_vnd']*100:.0f}% Doanh thu"
        print(f"{idx:<4} | {pl:<12} | {grp:<18} | {desc:<40} | {r_str:<6} | {fs_str:<15}")
    print("="*110)

def main():
    parser = argparse.ArgumentParser(description="Tra cứu và kiểm tra EPR hàng nhập khẩu theo Nghị định 110/2026/NĐ-CP & Thông tư 24/2026/TT-BNNMT")
    parser.add_argument("-q", "--query", help="Từ khóa tên hàng hóa cần kiểm tra (ví dụ: 'tủ lạnh', 'pin sạc', 'bao bì carton')")
    parser.add_argument("-c", "--hs", help="Mã HS cần tra cứu (ví dụ: '8418', '850760')")
    parser.add_argument("-v", "--volume", type=float, default=0.0, help="Khối lượng (kg) hoặc số lượng (cái) để tính phí F")
    parser.add_argument("--rev", "--revenue", type=float, default=0.0, help="Doanh thu thuần (VNĐ) đối với nhóm hàng tính theo %% doanh thu")
    parser.add_argument("-f", "--file", help="Đường dẫn file Excel Packing List / Tờ khai để quét toàn bộ")
    parser.add_argument("-o", "--output", help="Đường dẫn file Excel xuất kết quả sau khi quét")
    parser.add_argument("-l", "--list", action="store_true", help="Liệt kê toàn bộ 46 danh mục sản phẩm/bao bì kiểm soát EPR")

    args = parser.parse_args()

    if args.list:
        list_all_catalog()
        return

    if args.file:
        check_excel_file(args.file, args.output)
        return

    if not args.query and not args.hs:
        parser.print_help()
        print("\nVí dụ sử dụng:")
        print("  python scripts/check_epr.py -q 'tủ lạnh' -v 500")
        print("  python scripts/check_epr.py --hs 841810 -v 1200")
        print("  python scripts/check_epr.py -q 'pin sạc' -v 50")
        print("  python scripts/check_epr.py -q 'khay nhựa dùng 1 lần' -v 100")
        print("  python scripts/check_epr.py -q 'kẹo cao su' --rev 50000000")
        print("  python scripts/check_epr.py --file 'danh_sach_hang.xlsx'")
        print("  python scripts/check_epr.py --list")
        return

    matches = match_item(query=args.query, hs_code=args.hs)
    if not matches:
        print(f"\n❌ Không tìm thấy kết quả phù hợp trong danh mục EPR cho từ khóa: '{args.query}' / Mã HS: '{args.hs}'")
        print("👉 Hàng hóa có thể không thuộc diện kiểm soát EPR theo Phụ lục I & Phụ lục II Nghị định 110/2026/NĐ-CP.")
        return

    print(f"\n🔍 Tìm thấy {len(matches)} kết quả phù hợp (Đang hiển thị top 3 kết quả cao nhất):\n")
    for m in matches[:3]:
        item = m["item"]
        fee, formula_det = calculate_fee(item, volume=args.volume, revenue=args.rev, pieces=args.volume)
        print(format_result(item, fee if (args.volume > 0 or args.rev > 0) else None, formula_det if (args.volume > 0 or args.rev > 0) else None))
        print(f"💡 Căn cứ khớp: {', '.join(m['reasons'])}\n")

if __name__ == "__main__":
    main()
