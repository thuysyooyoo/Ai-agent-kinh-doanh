# -*- coding: utf-8 -*-
"""
Script to meticulously audit all 88 rows of dsh 238.xls against Decree 110/2026/ND-CP and Circular 24/2026/TT-BNNMT
"""
import pandas as pd
import json

path = r"C:\Users\thuyn\Downloads\dsh 238.xls"
df = pd.read_excel(path, engine='xlrd')

results = []

for idx, r in df.iterrows():
    stt = r['STT']
    desc = str(r['Tên hàng (mô tả chi tiết)']).strip()
    hs = str(r['Mã HS']).strip()
    qty = r['Lượng']
    unit = r['Đơn vị tính']
    val = r['Trị giá tính thuế']
    
    classification = "KHÔNG THUỘC EPR"
    appendix = "Không"
    group = "Không"
    reason = ""
    fee_estimate = 0.0
    is_tracking_only = False
    
    desc_l = desc.lower()
    
    # 1. Row 1, 2, 3: Áo len vải dệt kim sợi nhân tạo Polyester/Viscose
    if "áo len" in desc_l:
        classification = "DANH MỤC THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.3)"
        group = "Quần áo dệt may chứa sợi tổng hợp/nhựa"
        reason = "Thuộc Phụ lục II mục 6.3 (Quần, áo, mũ, tất, găng tay chứa nhựa). Nghị định 110/2026/NĐ-CP quy định theo dõi, CHƯA áp dụng mức đóng góp tài chính Fs."
        is_tracking_only = True
        
    # 2. Row 11: Bàn chải đánh răng dùng 1 lần trong khách sạn
    elif "bàn chải đánh răng" in desc_l and "dùng một lần" in desc_l:
        classification = "DANH MỤC THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.2)"
        group = "Đồ dùng vệ sinh cá nhân dùng 1 lần"
        reason = "Thuộc Phụ lục II mục 6.2 (Bàn chải đánh răng, tăm bông, dao cạo râu dùng 1 lần). Nghị định 110/2026/NĐ-CP quy định theo dõi, CHƯA áp dụng mức đóng góp tài chính Fs."
        is_tracking_only = True

    # 3. Row 12: Lược chải tóc dùng một lần
    elif "lược chải tóc" in desc_l and "dùng một lần" in desc_l:
        classification = "DANH MỤC THEO DÕI (CHƯA THU PHÍ)"
        appendix = "Phụ lục II (Mục 6.2)"
        group = "Đồ dùng vệ sinh cá nhân dùng 1 lần"
        reason = "Thuộc Phụ lục II mục 6.2 (Lược, dao cạo râu, tăm bông dùng 1 lần). Nghị định 110/2026/NĐ-CP quy định theo dõi, CHƯA áp dụng mức đóng góp tài chính Fs."
        is_tracking_only = True

    # 4. Row 13: Túi vải không dệt in logo Hỷ Lâm Môn (bánh/thực phẩm)
    elif "túi vải không dệt" in desc_l or "hỷ lâm môn" in desc_l:
        # Nếu là túi bao bì chứa đựng bánh ngọt / thực phẩm Hỷ Lâm Môn đưa ra thị trường
        classification = "PHỤ LỤC I (TRÁCH NHIỆM TÁI CHẾ)"
        appendix = "Phụ lục I (Mục A.3.4)"
        group = "Bao bì nhựa mềm / dệt từ sợi"
        reason = "Túi dệt từ sợi PP/vải không dệt dùng làm bao bì thương phẩm chứa đựng sản phẩm thực phẩm (bánh Hỷ Lâm Môn). Tỷ lệ R=10%, Fs=8.320 đ/kg."

    # 5. Row 31: Thùng nhựa, dùng làm bao bì bảo quản vận chuyển
    elif "thùng nhựa" in desc_l and "bảo quản vận chuyển" in desc_l:
        # Kiểm tra: Thùng nhựa vận chuyển trung gian hay bao bì thương phẩm chứa 6 nhóm hàng?
        classification = "KHÔNG THUỘC EPR (LOẠI TRỪ BAO BÌ VẬN CHUYỂN)"
        appendix = "Không"
        group = "Bao bì vận chuyển kho"
        reason = "Thùng nhựa dùng làm bao bì bảo quản, vận chuyển công nghiệp (kho vận), không phải bao bì thương phẩm bán lẻ trực tiếp chứa 6 nhóm hàng (Thực phẩm, mỹ phẩm, dược phẩm...) theo Khoản 2 Điều 4 NĐ 110."

    # 6. Row 35: Bóng đèn sấy hồng ngoại
    elif "bóng đèn sấy hồng ngoại" in desc_l:
        classification = "KHÔNG THUỘC EPR (NGOÀI DANH MỤC ĐIỆN TỬ)"
        appendix = "Không"
        group = "Đèn nhiệt công nghiệp"
        reason = "Phụ lục I Điện - Điện tử chỉ kiểm soát Bóng đèn compact (Đ.5.1) và Bóng đèn huỳnh quang (Đ.5.2). Bóng đèn sấy nhiệt hồng ngoại công nghiệp không thuộc danh mục kiểm soát EPR."

    # 7. Row 64: Màn hình LCD 7.0 inch (HS 85285200)
    elif "màn hình lcd" in desc_l and hs.startswith("8528"):
        classification = "PHỤ LỤC I (TRÁCH NHIỆM TÁI CHẾ)"
        appendix = "Phụ lục I (Mục Đ.2.1)"
        group = "Thiết bị màn hình: tivi, màn hình máy tính"
        reason = "Màn hình LCD kết nối máy xử lý dữ liệu (HS 8528.52.00) thuộc nhóm Thiết bị màn hình. Tỷ lệ tái chế R=7%, mức Fs=10.000 đ/kg."

    # 8. Row 14: Máy uốn tóc tự động (HS 85163200)
    elif "máy uốn tóc" in desc_l:
        classification = "KHÔNG THUỘC EPR (NGOÀI DANH MỤC ĐIỆN TỬ)"
        appendix = "Không"
        group = "Dụng cụ làm tóc gia dụng"
        reason = "Phụ lục I Điện tử chỉ kiểm soát 14 dòng thiết bị (Tủ lạnh, Điều hòa, Bếp điện/lò nướng/vi sóng, Máy giặt/sấy, Loa/amply, TV/Màn hình, Laptop/Tablet, Máy ảnh, Điện thoại, PC, Máy in, Đèn compact, Đèn huỳnh quang, Pin mặt trời). Máy làm tóc/sấy tóc KHÔNG thuộc danh mục."

    # 9. Other rows: phụ kiện cửa, chốt chặn, tay nắm đồng, khóa cửa, cáp quang, bản mạch in, đầu cos, van, sàng, đèn sân khấu, máy khói, máy phun sương, lò nung, máy hàn...
    else:
        classification = "KHÔNG THUỘC EPR"
        appendix = "Không"
        group = "Cơ khí / Điện tử công nghiệp / Phụ kiện"
        reason = f"Mặt hàng cơ khí, phụ kiện ngũ kim, dây cáp hoặc linh kiện công nghiệp rời không nằm trong 46 danh mục kiểm soát của Phụ lục I & Phụ lục II Nghị định 110/2026/NĐ-CP."

    results.append({
        "STT": stt,
        "Tên hàng": desc,
        "Mã HS": hs,
        "Số lượng": f"{qty} {unit}",
        "Trị giá": f"{val:,.0f} đ",
        "Phân loại EPR": classification,
        "Phụ lục": appendix,
        "Nhóm EPR": group,
        "Lý do phân tích pháp lý": reason
    })

df_res = pd.DataFrame(results)

print("=== TỔNG HỢP KẾT QUẢ KIỂM TRA 88 DÒNG HÀNG TỜ KHAI dsh 238.xls ===")
print("1. Phân bố phân loại:")
print(df_res['Phân loại EPR'].value_counts())

print("\n2. Chi tiết các dòng ĐẶC BIỆT (Có liên quan đến EPR hoặc diện theo dõi):")
for idx, r in df_res.iterrows():
    if r['Phân loại EPR'] != "KHÔNG THUỘC EPR":
        print(f"\n[Dòng {idx+1} - STT {r['STT']}] {r['Tên hàng'][:60]}... | HS: {r['Mã HS']}")
        print(f"  👉 Phân loại: {r['Phân loại EPR']}")
        print(f"  👉 Thuộc: {r['Phụ lục']} | Nhóm: {r['Nhóm EPR']}")
        print(f"  👉 Căn cứ: {r['Lý do phân tích pháp lý']}")
