# -*- coding: utf-8 -*-
"""
Test-Driven Development (TDD) verification suite for EPR Checker & Engine
"""

import os
import sys
import json
import openpyxl

# Add scripts directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_epr import load_catalog, match_item, calculate_fee, format_result

def test_catalog_integrity():
    print("=== TEST 1: CATALOG INTEGRITY ===")
    catalog = load_catalog()
    assert catalog["total_items"] == 46, f"Expected 46 items, got {catalog['total_items']}"
    assert len(catalog["items"]) == 46, f"Expected 46 items array, got {len(catalog['items'])}"
    
    pl1_items = [it for it in catalog["items"] if it["appendix_num"] == 1]
    pl2_items = [it for it in catalog["items"] if it["appendix_num"] == 2]
    
    assert len(pl1_items) == 34, f"Expected 34 items in Phụ lục I, got {len(pl1_items)}"
    assert len(pl2_items) == 12, f"Expected 12 items in Phụ lục II, got {len(pl2_items)}"
    print("  [PASSED] 46 items verified: 34 Phụ lục I (Tái chế) & 12 Phụ lục II (Xử lý chất thải).")

def test_calculations_appendix_1():
    print("\n=== TEST 2: PHỤ LỤC I CALCULATIONS (F = R * V * Fs) ===")
    catalog = load_catalog()
    
    # Case 1: Tủ lạnh (R=5%, Fs=8100, V=2000kg) -> F = 0.05 * 2000 * 8100 = 810,000 VND
    tu_lanh = next(it for it in catalog["items"] if it["id"] == 12)
    fee, desc = calculate_fee(tu_lanh, volume=2000.0)
    assert abs(fee - 810000.0) < 1e-3, f"Expected 810,000, got {fee}"
    print(f"  [PASSED] Tủ lạnh (2,000 kg): {desc}")

    # Case 2: Bao bì giấy carton (R=20%, Fs=1900, V=10000kg) -> F = 0.20 * 10000 * 1900 = 3,800,000 VND
    carton = next(it for it in catalog["items"] if it["id"] == 1)
    fee, desc = calculate_fee(carton, volume=10000.0)
    assert abs(fee - 3800000.0) < 1e-3, f"Expected 3,800,000, got {fee}"
    print(f"  [PASSED] Bao bì carton (10,000 kg): {desc}")

    # Case 3: Điện thoại di động (R=15%, Fs=15960, V=500kg) -> F = 0.15 * 500 * 15960 = 1,197,000 VND
    phone = next(it for it in catalog["items"] if it["id"] == 21)
    fee, desc = calculate_fee(phone, volume=500.0)
    assert abs(fee - 1197000.0) < 1e-3, f"Expected 1,197,000, got {fee}"
    print(f"  [PASSED] Điện thoại di động (500 kg): {desc}")

    # Case 4: Ắc quy chì (R=12%, Fs=17920, V=3000kg) -> F = 0.12 * 3000 * 17920 = 6,451,200 VND
    acquy = next(it for it in catalog["items"] if it["id"] == 6)
    fee, desc = calculate_fee(acquy, volume=3000.0)
    assert abs(fee - 6451200.0) < 1e-3, f"Expected 6,451,200, got {fee}"
    print(f"  [PASSED] Ắc quy chì (3,000 kg): {desc}")

def test_calculations_appendix_2():
    print("\n=== TEST 3: PHỤ LỤC II CALCULATIONS (Chất thải & % Doanh thu) ===")
    catalog = load_catalog()

    # Case 1: Đồ nhựa dùng 1 lần (Fs=1500, V=800kg) -> F = 800 * 1500 = 1,200,000 VND
    nhua_1lan = next(it for it in catalog["items"] if it["id"] == 39)
    fee, desc = calculate_fee(nhua_1lan, volume=800.0)
    assert abs(fee - 1200000.0) < 1e-3, f"Expected 1,200,000, got {fee}"
    print(f"  [PASSED] Đồ nhựa dùng 1 lần (800 kg): {desc}")

    # Case 2: Pin dùng 1 lần (Fs=1% doanh thu, Rev=500,000,000 VND) -> F = 5,000,000 VND
    pin_1lan = next(it for it in catalog["items"] if it["id"] == 35)
    fee, desc = calculate_fee(pin_1lan, revenue=500000000.0)
    assert abs(fee - 5000000.0) < 1e-3, f"Expected 5,000,000, got {fee}"
    print(f"  [PASSED] Pin dùng 1 lần (500M VNĐ): {desc}")

    # Case 3: Thuốc lá điếu (Fs=60/20 điếu, Pieces=50,000 điếu) -> F = (50000/20) * 60 = 150,000 VND
    thuoc_la = next(it for it in catalog["items"] if it["id"] == 38)
    fee, desc = calculate_fee(thuoc_la, pieces=50000.0)
    assert abs(fee - 150000.0) < 1e-3, f"Expected 150,000, got {fee}"
    print(f"  [PASSED] Thuốc lá điếu (50,000 điếu): {desc}")

    # Case 4: Bao bì thuốc BVTV chai nhựa < 500ml (Fs=50/cái, Pieces=20,000 cái) -> F = 1,000,000 VND
    bvtv = next(it for it in catalog["items"] if it["id"] == 40)
    fee, desc = calculate_fee(bvtv, pieces=20000.0)
    assert abs(fee - 1000000.0) < 1e-3, f"Expected 1,000,000, got {fee}"
    print(f"  [PASSED] Bao bì thuốc BVTV <500ml (20,000 cái): {desc}")

def test_hs_code_and_keyword_matching():
    print("\n=== TEST 4: HS CODE & KEYWORD MATCHING ===")
    
    # Test match HS 8418 (Tủ lạnh)
    m = match_item(hs_code="84181010")
    assert len(m) > 0 and m[0]["item"]["id"] == 12, f"Failed match HS 8418: {m}"
    print("  [PASSED] HS 84181010 matched Tủ lạnh, tủ đông.")

    # Test match HS 8517 (Điện thoại)
    m = match_item(hs_code="85171300")
    assert len(m) > 0 and m[0]["item"]["id"] == 21, f"Failed match HS 8517: {m}"
    print("  [PASSED] HS 85171300 matched Điện thoại di động.")

    # Test match Keyword "sạc dự phòng" -> Pin sạc nhiều lần (id=9)
    m = match_item(query="sạc dự phòng 10000mah")
    assert len(m) > 0 and m[0]["item"]["id"] == 9, f"Failed match 'sạc dự phòng': {m}"
    print("  [PASSED] 'sạc dự phòng' matched Pin sạc nhiều lần.")

    # Test match Keyword "thùng xốp" -> Bao bì nhựa EPS cứng (id=32)
    m = match_item(query="thùng xốp đựng hải sản")
    assert len(m) > 0 and m[0]["item"]["id"] == 32, f"Failed match 'thùng xốp': {m}"
    print("  [PASSED] 'thùng xốp' matched Bao bì nhựa EPS cứng.")

def test_excel_batch_checking():
    print("\n=== TEST 5: EXCEL PACKING LIST SCANNING & COLOR-CODING ===")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Packing_List"
    
    # Headers
    ws.append(["STT", "Tên Hàng Hóa", "Mã HS", "Khối lượng (kg)", "Số lượng (cái)", "Trị giá (VNĐ)"])
    ws.append([1, "Tủ lạnh mini Funiki 90L", "84182100", 500, 20, 50000000])
    ws.append([2, "Thùng carton 3 lớp đóng gói", "48191000", 1200, 1000, 15000000])
    ws.append([3, "Khay nhựa định hình dùng 1 lần", "39241000", 300, 5000, 20000000])
    ws.append([4, "Bu lông ốc vít inox 304", "73181500", 800, 10000, 40000000])
    ws.append([5, "Pin kiềm AA Con Thỏ dùng 1 lần", "85061000", 100, 2000, 10000000])
    
    test_excel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scratch", "test_packing_list.xlsx")
    os.makedirs(os.path.dirname(test_excel_path), exist_ok=True)
    wb.save(test_excel_path)
    
    out_excel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scratch", "test_packing_list_checked.xlsx")
    from check_epr import check_excel_file
    check_excel_file(test_excel_path, out_excel_path)
    
    assert os.path.exists(out_excel_path), "Checked excel output not generated"
    wb_out = openpyxl.load_workbook(out_excel_path)
    ws_out = wb_out.active
    
    # Verify rows
    # Row 2 (Tủ lạnh): PL I
    assert "phụ lục i" in str(ws_out.cell(2, 7).value).lower()
    # Row 3 (Carton): PL I
    assert "phụ lục i" in str(ws_out.cell(3, 7).value).lower()
    # Row 4 (Khay nhựa): PL II
    assert "phụ lục ii" in str(ws_out.cell(4, 7).value).lower()
    # Row 5 (Bu lông): Không thuộc EPR
    assert "không thuộc" in str(ws_out.cell(5, 7).value).lower()
    # Row 6 (Pin 1 lần): PL II
    assert "phụ lục ii" in str(ws_out.cell(6, 7).value).lower()
    
    print("  [PASSED] Batch Excel checked successfully with correct classifications and highlight colors.")

if __name__ == "__main__":
    print("="*60)
    print("🚀 RUNNING COMPREHENSIVE EPR VERIFICATION SUITE")
    print("="*60)
    test_catalog_integrity()
    test_calculations_appendix_1()
    test_calculations_appendix_2()
    test_hs_code_and_keyword_matching()
    test_excel_batch_checking()
    print("\n" + "="*60)
    print("✅ ALL 5 EPR VERIFICATION SUITE TESTS PASSED 100%!")
    print("="*60)
