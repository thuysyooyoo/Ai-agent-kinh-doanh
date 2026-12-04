# -*- coding: utf-8 -*-
"""
Script to build comprehensive JSON catalog of EPR items mapped to HS codes and keywords
"""
import openpyxl
import json
import os

excel_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\knowledge\customs_rules\DANH_MUC_EPR_VA_MUC_DONG_GOP_TAI_CHINH.xlsx"
wb = openpyxl.load_workbook(excel_path, data_only=True)
sheet = wb['Table 1']

# Detailed HS code mapping & keywords for each category
MAPPING = {
    1: {
        "code_id": "PL1-BB-01",
        "hs_prefixes": ["4819", "4808", "4811", "4817", "4823"],
        "keywords": ["bao bì giấy", "thùng carton", "hộp carton", "hộp giấy", "túi giấy", "carton", "giấy tráng phủ", "paper packaging", "carton box", "paper box"]
    },
    2: {
        "code_id": "PL1-BB-02",
        "hs_prefixes": ["392321", "392329", "6305", "3920", "3921"],
        "keywords": ["bao bì đơn vật liệu mềm", "túi pe", "túi pp", "túi nilon đơn chất", "màng co", "túi nhựa mềm", "bao dệt pp", "túi nhựa linh hoạt", "flexible plastic packaging"]
    },
    3: {
        "code_id": "PL1-BB-03",
        "hs_prefixes": ["392329", "3920", "3921", "7607"],
        "keywords": ["bao bì đa vật liệu mềm", "túi ghép nhôm", "túi màng ghép", "túi phức hợp", "túi hút chân không đa lớp", "multi-layer flexible packaging"]
    },
    4: {
        "code_id": "PL1-BB-04",
        "hs_prefixes": ["7010", "7013"],
        "keywords": ["bao bì thủy tinh", "chai thủy tinh", "lọ thủy tinh", "bình thủy tinh", "hũ thủy tinh", "glass bottle", "glass container"]
    },
    5: {
        "code_id": "PL1-PIN-01",
        "hs_prefixes": ["850760", "850750"],
        "keywords": ["pin lithium giao thông", "pin xe điện", "pin ev", "pin nickel-metal hydrid ô tô", "lithium battery for vehicle", "traction battery"]
    },
    6: {
        "code_id": "PL1-PIN-02",
        "hs_prefixes": ["850710", "850720"],
        "keywords": ["ắc quy chì", "bình ắc quy chì", "ắc quy axit chì", "lead-acid battery", "lead accumulator"]
    },
    7: {
        "code_id": "PL1-DAU-01",
        "hs_prefixes": ["27101943", "27101944", "3403"],
        "keywords": ["dầu hộp số", "dầu bôi trơn", "dầu cầu", "dầu thủy lực", "gear oil", "lubricating oil", "transmission fluid"]
    },
    8: {
        "code_id": "PL1-PIN-03",
        "hs_prefixes": ["850730", "850740", "850780", "850790"],
        "keywords": ["ắc quy khác chì", "ắc quy niken", "ắc quy kiềm", "non-lead accumulator"]
    },
    9: {
        "code_id": "PL1-PIN-04",
        "hs_prefixes": ["850760", "850780"],
        "keywords": ["pin sạc nhiều lần", "pin li-ion", "pin sạc lithium", "pin sạc dự phòng", "rechargeable battery", "power bank", "pin 18650 sạc"]
    },
    10: {
        "code_id": "PL1-DAU-02",
        "hs_prefixes": ["27101941", "27101942", "27101943"],
        "keywords": ["dầu nhớt động cơ", "dầu động cơ 4 thì", "dầu nhờn xe máy", "dầu ô tô", "engine oil", "motor oil"]
    },
    11: {
        "code_id": "PL1-LOP-01",
        "hs_prefixes": ["4011", "4012", "4013"],
        "keywords": ["săm lốp cao su", "lốp ô tô", "lốp xe máy", "lốp xe tải", "săm cao su", "pneumatic tyre", "rubber inner tube"]
    },
    12: {
        "code_id": "PL1-DT-01",
        "hs_prefixes": ["841810", "841821", "841829", "841830", "841840", "841850"],
        "keywords": ["tủ lạnh", "tủ đông", "tủ mát", "tủ ướp lạnh", "refrigerator", "freezer"]
    },
    13: {
        "code_id": "PL1-DT-02",
        "hs_prefixes": ["841510", "841520", "841581", "841582", "841583"],
        "keywords": ["điều hòa không khí", "máy lạnh", "điều hòa 2 cục", "điều hòa âm trần", "air conditioner", "air conditioning"]
    },
    14: {
        "code_id": "PL1-BB-05",
        "hs_prefixes": ["4819", "481159", "481190"],
        "keywords": ["bao bì giấy hỗn hợp đa lớp", "vỏ hộp sữa giấy", "hộp tetrapak", "hộp giấy tráng nhôm nhựa", "composite paper packaging"]
    },
    15: {
        "code_id": "PL1-DT-03",
        "hs_prefixes": ["851650", "851660"],
        "keywords": ["bếp điện", "bếp từ", "bếp hồng ngoại", "lò nướng điện", "lò vi sóng", "induction cooker", "electric stove", "microwave oven"]
    },
    16: {
        "code_id": "PL1-DT-04",
        "hs_prefixes": ["845011", "845012", "845019", "845020", "845121", "845129"],
        "keywords": ["máy giặt", "máy sấy quần áo", "máy giặt sấy", "washing machine", "clothes dryer"]
    },
    17: {
        "code_id": "PL1-DT-05",
        "hs_prefixes": ["851821", "851822", "851829", "851840", "851850"],
        "keywords": ["loa", "loa bluetooth", "âm ly", "amply", "soundbar", "amplifier", "loudspeaker"]
    },
    18: {
        "code_id": "PL1-DT-06",
        "hs_prefixes": ["852872", "852873", "852852", "852859"],
        "keywords": ["tivi", "ti vi", "màn hình tivi", "màn hình máy tính để bàn", "màn hình lcd", "monitor", "television"]
    },
    19: {
        "code_id": "PL1-DT-07",
        "hs_prefixes": ["847130", "847141"],
        "keywords": ["máy tính xách tay", "laptop", "máy tính bảng", "tablet", "ipad", "notebook"]
    },
    20: {
        "code_id": "PL1-DT-08",
        "hs_prefixes": ["852581", "852582", "852583", "852589", "9006"],
        "keywords": ["máy ảnh", "máy quay phim", "đèn flash máy ảnh", "camera", "digital camera", "camcorder"]
    },
    21: {
        "code_id": "PL1-DT-09",
        "hs_prefixes": ["851712", "851713", "851714"],
        "keywords": ["điện thoại di động", "smartphone", "iphone", "điện thoại thông minh", "mobile phone", "cellular phone"]
    },
    22: {
        "code_id": "PL1-DT-10",
        "hs_prefixes": ["847149", "847150"],
        "keywords": ["máy tính để bàn", "case máy tính", "pc", "desktop computer", "máy tính cá nhân không màn hình"]
    },
    23: {
        "code_id": "PL1-DT-11",
        "hs_prefixes": ["844331", "844332", "844339"],
        "keywords": ["máy in", "máy photocopy", "máy in laser", "máy in phun", "máy in đa năng", "printer", "photocopier"]
    },
    24: {
        "code_id": "PL1-DT-12",
        "hs_prefixes": ["853931"],
        "keywords": ["bóng đèn compact", "đèn compact cfl", "compact fluorescent lamp"]
    },
    25: {
        "code_id": "PL1-BB-06",
        "hs_prefixes": ["7612"],
        "keywords": ["bao bì nhôm", "lon nhôm", "hộp nhôm", "vỏ lon bia nhôm", "aluminum can", "aluminum container"]
    },
    26: {
        "code_id": "PL1-DT-13",
        "hs_prefixes": ["853931", "853932"],
        "keywords": ["bóng đèn huỳnh quang", "đèn tuýp huỳnh quang", "fluorescent tube"]
    },
    27: {
        "code_id": "PL1-DT-14",
        "hs_prefixes": ["854143", "854140"],
        "keywords": ["tấm quang năng", "pin năng lượng mặt trời", "tấm pin mặt trời", "solar panel", "photovoltaic module"]
    },
    28: {
        "code_id": "PL1-XE-01",
        "hs_prefixes": ["8702", "8703", "8704"],
        "keywords": ["ô tô chở hàng", "xe tải", "ô tô chở người từ 9 chỗ", "xe bus", "xe 4 bánh có động cơ", "truck", "commercial vehicle"]
    },
    29: {
        "code_id": "PL1-BB-07",
        "hs_prefixes": ["7310", "7311"],
        "keywords": ["bao bì sắt", "lon sắt", "hộp kim loại", "thùng phi sắt", "hộp thiếc", "tin can", "steel drum"]
    },
    30: {
        "code_id": "PL1-BB-08",
        "hs_prefixes": ["392330", "392310"],
        "keywords": ["bao bì nhựa pet cứng", "chai pet", "hũ pet cứng", "hộp pet", "pet bottle", "rigid pet container"]
    },
    31: {
        "code_id": "PL1-BB-09",
        "hs_prefixes": ["392330", "392310", "392390"],
        "keywords": ["bao bì nhựa hdpe cứng", "can hdpe", "chai hdpe", "bao bì ldpe", "hộp pp cứng", "hộp ps cứng", "hdpe container", "pp container"]
    },
    32: {
        "code_id": "PL1-BB-10",
        "hs_prefixes": ["392310", "392390"],
        "keywords": ["bao bì nhựa eps cứng", "thùng xốp eps", "hộp xốp định hình", "eps foam packaging"]
    },
    33: {
        "code_id": "PL1-BB-11",
        "hs_prefixes": ["392310", "392330", "392390"],
        "keywords": ["bao bì nhựa pvc cứng", "khay pvc cứng", "hộp pvc", "rigid pvc packaging"]
    },
    34: {
        "code_id": "PL1-BB-12",
        "hs_prefixes": ["392310", "392330", "392390"],
        "keywords": ["bao bì nhựa cứng khác", "chai nhựa khác", "hộp nhựa cứng khác", "other rigid plastic container"]
    },
    35: {
        "code_id": "PL2-PIN-01",
        "hs_prefixes": ["850610", "850630", "850640", "850650", "850680"],
        "keywords": ["pin dùng một lần", "pin con thỏ", "pin aa 1 lần", "pin aaa", "pin cút áo", "primary battery", "non-rechargeable battery"]
    },
    36: {
        "code_id": "PL2-VS-01",
        "hs_prefixes": ["9619", "330790"],
        "keywords": ["tã lót", "bỉm", "băng vệ sinh", "khăn ướt dùng một lần", "diaper", "sanitary pad", "wet wipes"]
    },
    37: {
        "code_id": "PL2-KS-01",
        "hs_prefixes": ["170410"],
        "keywords": ["kẹo cao su", "singum", "chewing gum", "bubble gum"]
    },
    38: {
        "code_id": "PL2-TL-01",
        "hs_prefixes": ["240220"],
        "keywords": ["thuốc lá điếu", "thuốc lá có đầu lọc", "cigarettes", "tobacco sticks"]
    },
    39: {
        "code_id": "PL2-NHUA-01",
        "hs_prefixes": ["392410", "392490", "392310"],
        "keywords": ["khay nhựa dùng 1 lần", "hộp xốp cơm", "bát nhựa 1 lần", "đũa nhựa 1 lần", "ly nhựa 1 lần", "cốc nhựa 1 lần", "dao thìa dĩa nhựa 1 lần", "ống hút nhựa", "màng bọc thực phẩm", "disposable plastic tableware"]
    },
    40: {
        "code_id": "PL2-BVTV-01",
        "hs_prefixes": ["392330"],
        "keywords": ["bao bì thuốc bảo vệ thực vật chai nhựa dưới 500ml", "chai thuốc trừ sâu nhỏ hơn 500ml", "pesticide plastic bottle < 500ml"]
    },
    41: {
        "code_id": "PL2-BVTV-02",
        "hs_prefixes": ["392330"],
        "keywords": ["bao bì thuốc bảo vệ thực vật chai nhựa từ 500ml trở lên", "chai thuốc trừ sâu 500ml 1 lít", "pesticide plastic bottle >= 500ml"]
    },
    42: {
        "code_id": "PL2-BVTV-03",
        "hs_prefixes": ["392321", "392329"],
        "keywords": ["bao bì thuốc bảo vệ thực vật túi nhựa dưới 100g", "gói thuốc trừ sâu nhỏ hơn 100g", "pesticide plastic pouch < 100g"]
    },
    43: {
        "code_id": "PL2-BVTV-04",
        "hs_prefixes": ["392321", "392329"],
        "keywords": ["bao bì thuốc bảo vệ thực vật túi nhựa 100g đến 500g", "gói thuốc trừ sâu 100g đến 500g", "pesticide plastic pouch 100g-500g"]
    },
    44: {
        "code_id": "PL2-BVTV-05",
        "hs_prefixes": ["392321", "392329"],
        "keywords": ["bao bì thuốc bảo vệ thực vật túi nhựa từ 500g trở lên", "gói thuốc trừ sâu lớn hơn 500g", "pesticide plastic pouch >= 500g"]
    },
    45: {
        "code_id": "PL2-BVTV-06",
        "hs_prefixes": ["7010", "7310", "7612"],
        "keywords": ["bao bì thuốc bvtv chai thủy tinh dưới 500ml", "hộp kim loại thuốc bvtv < 500ml", "pesticide glass metal bottle < 500ml"]
    },
    46: {
        "code_id": "PL2-BVTV-07",
        "hs_prefixes": ["7010", "7310", "7612"],
        "keywords": ["bao bì thuốc bvtv chai thủy tinh từ 500ml", "hộp kim loại thuốc bvtv >= 500ml", "pesticide glass metal bottle >= 500ml"]
    }
}

headers = [sheet.cell(1, c).value for c in range(1, sheet.max_column + 1) if sheet.cell(1, c).value is not None]
items = []

for r in range(2, sheet.max_row + 1):
    vals = [sheet.cell(r, c).value for c in range(1, len(headers) + 1)]
    if any(vals):
        row_dict = dict(zip(headers, vals))
        idx = len(items) + 1
        
        pl = str(row_dict.get('Phụ lục danh mục', '')).strip()
        grp = str(row_dict.get('Nhóm sản phẩm, bao bì', '')).strip()
        desc = str(row_dict.get('Mô tả hàng hóa', '')).strip()
        dvt = str(row_dict.get('Đơn vị V', '')).strip()
        r_val = row_dict.get('Tỉ lệ tái chế bắt buộc R (%)')
        r_num = float(r_val) if (r_val is not None and str(r_val).strip() != '' and str(r_val).lower() != 'none') else None
        fs_val = row_dict.get('Mức đóng góp \nFs (VND đóng góp)')
        fs_num = float(fs_val) if fs_val is not None else 0.0
        formula = str(row_dict.get('Công thức', '')).strip()
        eff_date = str(row_dict.get('Thời điểm áp dụng', '')).strip()
        
        mapping_info = MAPPING.get(idx, {})
        
        item_obj = {
            "id": idx,
            "code_id": mapping_info.get("code_id", f"EPR-{idx:02d}"),
            "appendix": pl,
            "appendix_num": 2 if ("phụ lục ii" in pl.lower() or "phu luc ii" in pl.lower()) else 1,
            "group_name": grp,
            "description": desc,
            "unit": dvt,
            "recycling_rate_r_percent": r_num,
            "fs_rate_vnd": fs_num,
            "formula_str": formula,
            "effective_date": eff_date,
            "hs_prefixes": mapping_info.get("hs_prefixes", []),
            "keywords": mapping_info.get("keywords", [])
        }
        items.append(item_obj)

catalog = {
    "version": "2026.1",
    "legal_basis": [
        "Nghị định số 110/2026/NĐ-CP ngày 01/04/2026",
        "Thông tư số 24/2026/TT-BNNMT ngày 25/05/2026",
        "Luật Bảo vệ môi trường số 72/2020/QH14 (Điều 54, 55)"
    ],
    "total_items": len(items),
    "items": items
}

out_json = r"d:\AI AGENT THUY\AI agent Kinh doanh\knowledge\customs_rules\danh_muc_epr_catalog.json"
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"Generated {out_json} with {len(items)} items successfully.")
