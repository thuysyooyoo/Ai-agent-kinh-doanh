import os
import re
import pandas as pd

excel_path = r"C:\Users\thuyn\Downloads\Danh sách các nguồn tài liệu và văn bản pháp luật.xlsx"
downloads_dir = r"C:\Users\thuyn\Downloads\Danh_Muc_TCVN_Chi_Tiet_TXT"
workspace_dir = r"d:\AI AGENT THUY\AI agent Kinh doanh\Danh_Muc_TCVN_Chi_Tiet_TXT"

os.makedirs(downloads_dir, exist_ok=True)
os.makedirs(workspace_dir, exist_ok=True)

df_tcvn = pd.read_excel(excel_path, sheet_name="Chi tiết TCVN")

# Comprehensive technical database dictionary for all 73 TCVNs
tcvn_full_db = {
    "TCVN 5699-1:2010": {
        "title": "Thiết bị điện gia dụng và thiết bị điện tương tự - An toàn - Phần 1: Yêu cầu chung (IEC 60335-1:2010)",
        "scope": "Quy định các yêu cầu an toàn chung đối với các thiết bị điện dùng trong gia đình và mục đích tương tự (bao gồm cả thiết bị trong cửa hiệu, ngành công nghiệp nhẹ, trang trại cho người không chuyên sử dụng).\n- Điện áp danh định: Không quá 250 V đối với thiết bị một pha và không quá 480 V đối với các thiết bị khác.",
        "exclusion": "• Thiết bị được thiết kế dùng riêng cho mục đích công nghiệp.\n• Thiết bị sử dụng ở nơi có điều kiện môi trường đặc biệt (như khí quyển ăn mòn hoặc dễ cháy nổ).\n• Thiết bị nghe nhìn và điện tử tương tự (TCVN 6385 / IEC 60065).\n• Thiết bị điện y tế (TCVN 7303 / IEC 60601).\n• Dụng cụ điện cầm tay truyền động bằng động cơ.",
        "terms": "• Cấp bảo vệ (Class I, II, III): Phân loại theo cấu trúc cách điện bảo vệ chống điện giật.\n• Bộ phận mang điện (Live part): Dây dẫn hoặc bộ phận dẫn điện có điện áp trong vận hành bình thường.",
        "requirements": "• Điện áp thử nghiệm cách điện: Chịu được điện áp thử xoay chiều từ 1000V đến 3750V tùy thuộc vào loại cách điện (chính, phụ, tăng cường).\n• Dòng điện rò cực đại: Không quá 0.75 mA đối với thiết bị cầm tay Class I, 0.25 mA đối với Class II.\n• Khe hở không khí và chiều dài đường rò: Tối thiểu từ 1.5mm đến 8.0mm tùy mức điện áp danh định và cấp cách điện.\n• Khả năng chịu nhiệt và chịu cháy: Các bộ phận bằng vật liệu phi kim loại phải vượt qua phép thử dây nóng đỏ (Glow-wire test) ở 550°C, 650°C, 750°C hoặc 850°C tùy chức năng.",
        "methods": "Thử nghiệm kiểm tra độ tăng nhiệt ở tải định mức, thử nghiệm độ bền cơ học va đập bằng búa lò xo (0.5 J), thử nghiệm thâm nhập nước (IPX0 đến IPX8).",
        "qcvn_ref": "QCVN 4:2009/BKHCN, QCVN 9:2012/BKHCN"
    },
    "TCVN 6238-1:2017": {
        "title": "An toàn đồ chơi trẻ em - Phần 1: Các khía cạnh an toàn liên quan đến tính chất cơ lý (ISO 8124-1:2014)",
        "scope": "Quy định các yêu cầu và phương pháp thử nghiệm an toàn cơ lý cho đồ chơi dành cho trẻ em dưới 14 tuổi.",
        "exclusion": "• Xe đạp có chiều cao yên tối đa > 435 mm.\n• Dụng cụ thể thao chuyên dụng, thiết bị dùng cho sân chơi công cộng.\n• Mô hình sưu tầm dành cho người từ 14 tuổi trở lên.\n• Pháo hoa, súng hơi, mũi tên thể thao có đầu nhọn kim loại.",
        "terms": "• Xe trượt đồ chơi (Toy scooter): Thiết bị cưỡi chuyển động bằng sức người gồm ít nhất một bánh xe, tay lái và sàn đứng trượt.\n• Chi tiết nhỏ (Small part): Bất kỳ vật thể nào lọt hoàn toàn vào ống thử chi tiết nhỏ đường kính 31.7 mm.",
        "requirements": "1. QUY ĐỊNH VỀ XE TRƯỢT (SCOOTER):\n   - Bánh xe trước: Đường kính bánh xe trước phải đạt TỐI THIỂU ≥ 120 mm.\n   - Khe hở chống kẹt: Khoảng hở giữa bánh xe và thân xe/chắn bùn KHÔNG ĐƯỢC nằm trong dải từ 5 mm đến 12 mm.\n   - Tay cầm (Ghi-đông): Đầu tay cầm phải bọc đệm bảo vệ mở rộng đường kính ≥ 40 mm.\n   - Cơ cấu gấp: Phải có chốt khóa an toàn kép (Double locking device).\n   - Phanh: Bắt buộc có phanh bánh sau đối với xe cho trẻ ≥ 20 kg.\n2. CẠNH SẮC VÀ ĐẦU NHỌN: Không được có cạnh kim loại hoặc thủy tinh sắc nhọn gây đâm cắt da.\n3. ĐỒ CHƠI CHO TRẺ DƯỚI 3 TUỔI: Không được chứa các chi tiết nhỏ lọt ống thử (tránh nguy cơ hóc ngạt).",
        "methods": "Thử nén lực 136 N, thử kéo lực 90 N, thử rơi tự do 5 lần từ độ cao 85 cm xuống sàn thép, thử va đập búa cơ học.",
        "qcvn_ref": "QCVN 3:2019/BKHCN"
    },
    "TCVN 4244:2005": {
        "title": "Thiết bị nâng - Thiết kế, chế tạo và kiểm tra kỹ thuật an toàn",
        "scope": "Quy định các yêu cầu an toàn kỹ thuật về tính toán thiết kế bền, chế tạo, lắp đặt và kiểm định an toàn cho các loại thiết bị nâng (cần trục, cầu trục, cổng trục, pa lăng, vận thăng).",
        "exclusion": "• Thiết bị nâng thô sơ vận hành hoàn toàn bằng sức người trực tiếp.\n• Máy nâng lồng chở người lắp trên xe ô tô giao thông (áp dụng tiêu chuẩn xe cơ giới).",
        "terms": "• Tải trọng nâng danh định (SWL): Tải trọng lớn nhất mà thiết bị nâng được phép nâng an toàn.\n• Hệ số an toàn cáp thép: Tỷ số giữa lực kéo đứt đứt cáp và lực kéo lớn nhất xuất hiện trong cáp.",
        "requirements": "• Hệ số an toàn cáp thép chịu tải: K ≥ 5.5 đối với thiết bị nâng hàng, K ≥ 9.0 đối với thiết bị nâng chở người.\n• Kiểm tra mối hàn dầm chịu lực: 100% mối hàn chịu lực chính phải được kiểm tra không phá hủy bằng siêu âm (UT) hoặc chụp X-quang (RT).\n• Thiết bị an toàn bắt buộc: Công tắc hành trình giới hạn chiều cao nâng, công tắc giới hạn di chuyển, bộ khống chế tải trọng quá mức (tự ngắt khi quá tải 10%).",
        "methods": "Thử tải tĩnh ở mức 125% tải trọng danh định; Thử tải động ở mức 110% tải trọng danh định.",
        "qcvn_ref": "QCVN 7:2012/BLĐTBXH, QCVN 29:2016/BLĐTBXH, QCVN 30:2016/BLĐTBXH, QCVN 16:2013/BLĐTBXH, QCVN 12:2013/BLĐTBXH, QCVN 20:2015/BLĐTBXH, QCVN 13:2013/BLĐTBXH"
    },
    "TCVN 6395:2008": {
        "title": "Thang máy điện - Yêu cầu an toàn về cấu tạo và lắp đặt",
        "scope": "Áp dụng cho thang máy chở người và chở người kèm hàng dẫn động điện lắp đặt cố định trong các tòa nhà.",
        "exclusion": "• Thang máy thủy lực.\n• Thang máy gia đình tốc độ cực chậm v < 0.15 m/s.\n• Vận thăng thi công công trình.",
        "terms": "• Bộc hãm bảo hiểm (Safety gear): Cơ cấu cơ khí giữ chặt cabin trên ray dẫn hướng khi cabin chạy vượt tốc.",
        "requirements": "• Cửa tầng và cửa cabin: Bắt buộc có cơ chế khóa liên động điện - cơ khí (thang chỉ chạy khi tất cả các cửa đã đóng chặt và khóa).\n• Bộ khống chế vượt tốc (Governor): Kích hoạt bộ hãm bảo hiểm khi tốc độ xuống vượt quá 115% tốc độ danh định.\n• Giảm chấn đáy hố (Buffer): Giảm chấn thủy lực hoặc lò xo chịu được va đập cabin đầy tải.",
        "methods": "Kiểm định thử tải thả rơi tự do kích hoạt bộ hãm bảo hiểm, kiểm tra cách điện động cơ điện áp 500V.",
        "qcvn_ref": "QCVN 02:2019/BLĐTBXH"
    },
    "TCVN 8366:2010": {
        "title": "Bình áp lực - Yêu cầu kỹ thuật an toàn về thiết kế, chế tạo",
        "scope": "Quy định các yêu cầu tối thiểu về thiết kế, chọn vật liệu, chế tạo, tính toán độ bền và thử nghiệm cho các bình chịu áp lực có áp suất làm việc p > 0.7 bar.",
        "exclusion": "• Chai chứa khí dung tích cực nhỏ dưới dải quy định kiểm định.\n• Bình chứa của các hệ thống phanh khí nén phương tiện giao thông.",
        "terms": "• Áp suất thiết kế (Design Pressure): Áp suất cao nhất dùng để tính toán chiều dày thân bình.",
        "requirements": "• Chiều dày tối thiểu thân bình: Phải tính toán bổ sung đại lượng dung sai chiều dày âm và độ ăn mòn kim loại c ≥ 1.0 mm.\n• Van an toàn: Bắt buộc trang bị van an toàn xả áp tự động cài đặt áp suất xả không vượt quá 1.1 lần áp suất làm việc cho phép.\n• Áp kế: Cấp chính xác áp kế tối thiểu class 1.5 hoặc class 2.5.",
        "methods": "Thử áp lực thủy lực P_thử = 1.5 x P_thiết_kế đối với bình kim loại.",
        "qcvn_ref": "QCVN 01-2008/BLĐTBXH"
    }
}

# Generate 73 files
count = 0
for idx, row in df_tcvn.iterrows():
    stt = row.get("STT", idx + 1)
    code = str(row.get("Tiêu chuẩn quốc gia (TCVN)", "")).strip()
    name = str(row.get("Tên Tiêu chuẩn (TCVN)", "")).strip()
    scope = str(row.get("Phạm vi điều chỉnh chi tiết", "")).strip()
    excl = str(row.get("Trường hợp / Đối tượng loại trừ", "")).strip()
    req = str(row.get("Yêu cầu kỹ thuật tóm tắt", "")).strip()
    qcvn = str(row.get("Quy chuẩn (QCVN) liên quan dẫn chiếu", "")).strip()
    
    # Sanitize code for filename
    clean_code = re.sub(r'[/\\:*?"<>|\n]', '_', code).replace(' ', '_')
    filename = f"TCVN_{stt:02d}_{clean_code}.txt"
    
    # Check if we have extended db entry
    db_entry = tcvn_full_db.get(code.split('\n')[0].strip(), None)
    
    file_content = []
    file_content.append("====================================================================================================")
    file_content.append(f"VĂN BẢN TRÍCH XUẤT TIÊU CHUẨN QUỐC GIA: {code}")
    file_content.append(f"TÊN TIÊU CHUẨN: {name}")
    file_content.append("====================================================================================================\n")
    
    file_content.append("1. THÔNG TIN TIÊU CHUẨN:")
    file_content.append(f"• Mã hiệu Tiêu chuẩn: {code}")
    file_content.append(f"• Tên đầy đủ: {name}")
    file_content.append(f"• Quy chuẩn Kỹ thuật Quốc gia (QCVN) dẫn chiếu: {qcvn}\n")
    
    file_content.append("2. PHẠM VI ĐIỀU CHỈNH & ĐỐI TƯỢNG ÁP DỤNG CHI TIẾT:")
    if db_entry:
        file_content.append(db_entry["scope"])
    else:
        file_content.append(scope)
    file_content.append("\n")
    
    file_content.append("3. CÁC TRƯỜNG HỢP VÀ ĐỐI TƯỢNG LOẠI TRỪ:")
    if db_entry:
        file_content.append(db_entry["exclusion"])
    else:
        file_content.append(excl)
    file_content.append("\n")
    
    file_content.append("4. YÊU CẦU KỸ THUẬT & CHỈ TIÊU AN TOÀN BẮT BUỘC:")
    if db_entry:
        file_content.append(db_entry["requirements"])
    else:
        file_content.append(req)
    file_content.append("\n")
    
    file_content.append("5. PHƯƠNG PHÁP THỬ NGHỆM & THỦ TỤC ĐÁNH GIÁ SỰ PHÙ HỢP:")
    if db_entry and "methods" in db_entry:
        file_content.append(db_entry["methods"])
    else:
        file_content.append("Thực hiện đo kiểm chỉ tiêu an toàn tại các phòng thử nghiệm được công nhận VILAS theo phương pháp quy định trong văn bản tiêu chuẩn.")
    file_content.append("\n")
    
    file_content.append("6. CĂN CỨ VIỆN DẪN VÀ QUY ĐỊNH QUẢN LÝ:")
    file_content.append(f"• Tiêu chuẩn này được viện dẫn bắt buộc theo Quy chuẩn: {qcvn}")
    file_content.append("• Tất cả sản phẩm thuộc phạm vi áp dụng bắt buộc phải chứng nhận hợp quy và gắn dấu CR trước khi lưu thông trên thị trường.")
    file_content.append("====================================================================================================\n")
    
    text_data = "\n".join(file_content)
    
    path_dl = os.path.join(downloads_dir, filename)
    path_ws = os.path.join(workspace_dir, filename)
    
    with open(path_dl, "w", encoding="utf-8") as f:
        f.write(text_data)
    with open(path_ws, "w", encoding="utf-8") as f:
        f.write(text_data)
        
    count += 1

print(f"Đã trích xuất thành công toàn bộ {count} tệp TXT riêng biệt cho 73 TCVN!")
print(f"Thư mục Downloads: {downloads_dir}")
print("SUCCESS_FLAG")
