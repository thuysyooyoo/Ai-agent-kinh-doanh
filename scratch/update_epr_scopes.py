# -*- coding: utf-8 -*-
"""
Update danh_muc_epr_catalog.json with precise qualifying scope and exclusions for every single line item
according to Decree 110/2026/ND-CP (Khoản 2 Điều 4 & Phụ lục I & Phụ lục II) and Circular 24/2026/TT-BNNMT.
"""
import json
import os

catalog_path = r"d:\AI AGENT THUY\AI agent Kinh doanh\knowledge\customs_rules\danh_muc_epr_catalog.json"
with open(catalog_path, "r", encoding="utf-8") as f:
    catalog = json.load(f)

# Define exact qualifying criteria & exclusions for each category
SCOPES = {
    # Nhóm Bao bì Phụ lục I (Chỉ áp dụng cho bao bì thương phẩm trực tiếp & bao bì ngoài của 6 nhóm sản phẩm theo Khoản 2 Điều 4 NĐ 110)
    1: {
        "qualifying_scope": "Bao bì thương phẩm (gồm bao bì trực tiếp và bao bì ngoài) bằng giấy, carton (kể cả tráng phủ 1-2 mặt) chứa đựng 6 nhóm sản phẩm: (1) Thực phẩm (trừ kẹo cao su); (2) Mỹ phẩm; (3) Thuốc chữa bệnh; (4) Phân bón, thức ăn chăn nuôi, thuốc thú y; (5) Xà phòng, chất tẩy rửa, làm bóng, chế phẩm vệ sinh; (6) Xi măng.",
        "exclusions": "Bao bì carton vận chuyển trung gian không bán kèm tới người tiêu dùng cuối; bao bì đóng gói các mặt hàng công nghiệp, máy móc cơ khí, linh kiện điện tử, may mặc, da giày...; sản phẩm bao bì carton rỗng nhập khẩu làm nguyên liệu sản xuất.",
        "applicable_products": ["Thực phẩm", "Mỹ phẩm", "Thuốc", "Phân bón, TĂCN, Thuốc thú y", "Chất tẩy rửa, xà phòng", "Xi măng"]
    },
    2: {
        "qualifying_scope": "Bao bì thương phẩm đơn vật liệu mềm (dệt từ sợi, màng co, túi nhựa linh hoạt PE, PP đơn chất) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN, Thuốc thú y; Xà phòng, chất tẩy rửa; Xi măng.",
        "exclusions": "Màng co công nghiệp, túi bọc hàng máy móc thiết bị; bao bì đóng gói hàng điện tử, dệt may; túi nilon rỗng bán thương mại chưa chứa đựng 6 nhóm hàng trên.",
        "applicable_products": ["Thực phẩm", "Mỹ phẩm", "Thuốc", "Phân bón, TĂCN, Thuốc thú y", "Chất tẩy rửa, xà phòng", "Xi măng"]
    },
    3: {
        "qualifying_scope": "Bao bì thương phẩm đa vật liệu mềm (túi ghép màng nhôm, màng ghép nhiều lớp, túi hút chân không đa lớp) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN, Thuốc thú y; Xà phòng, chất tẩy rửa; Xi măng.",
        "exclusions": "Màng chống sốc, màng cách nhiệt công nghiệp; bao bì đa lớp đóng gói linh kiện cơ khí, điện tử.",
        "applicable_products": ["Thực phẩm", "Mỹ phẩm", "Thuốc", "Phân bón, TĂCN, Thuốc thú y", "Chất tẩy rửa, xà phòng", "Xi măng"]
    },
    4: {
        "qualifying_scope": "Bao bì thương phẩm bằng thủy tinh (chai, lọ, bình, hũ thủy tinh) chứa đựng 6 nhóm sản phẩm: Thực phẩm (rượu bia, nước giải khát, nước mắm, sốt...); Mỹ phẩm (nước hoa, serum, kem dưỡng...); Thuốc; Phân bón, TĂCN, Thuốc thú y; Hóa chất tẩy rửa gia dụng/y tế; Xi măng.",
        "exclusions": "Đồ gia dụng thủy tinh (cốc, bát đĩa thủy tinh ăn uống); chai lọ thủy tinh rỗng chưa chứa đựng sản phẩm; bao bì thủy tinh đóng hàng hóa không thuộc 6 nhóm sản phẩm quy định.",
        "applicable_products": ["Thực phẩm", "Mỹ phẩm", "Thuốc", "Phân bón, TĂCN, Thuốc thú y", "Chất tẩy rửa, xà phòng", "Xi măng"]
    },
    5: {
        "qualifying_scope": "Pin Lithium, Pin Nickel-Metal Hydrid (Ni-MH) chuyên dụng gắn hoặc sử dụng cho các phương tiện giao thông đường bộ (ô tô điện EV, xe máy điện, xe buýt điện...). Tỷ lệ tái chế bắt buộc hiện hành R=0%, mức Fs=53.800 đ/kg.",
        "exclusions": "Pin lithium dùng cho điện thoại, laptop, máy ảnh, flycam, đồ gia dụng (thuộc nhóm 9 Pin sạc nhiều lần); pin dùng 1 lần (thuộc Phụ lục II).",
        "applicable_products": ["Phương tiện giao thông điện, ô tô điện, xe máy điện"]
    },
    6: {
        "qualifying_scope": "Ắc quy axit chì hoàn chỉnh (kể cả ắc quy chì kín khí, ắc quy chì hở) dùng cho ô tô, xe máy, trạm nguồn UPS, tàu thuyền, thiết bị công nghiệp.",
        "exclusions": "Các loại pin khô, ắc quy kiềm, pin lithium (thuộc các nhóm khác); phế liệu chì thu hồi.",
        "applicable_products": ["Ắc quy ô tô, xe máy, viễn thông, lưu điện"]
    },
    7: {
        "qualifying_scope": "Dầu hộp số, dầu cầu, dầu bôi trơn công nghiệp, dầu thủy lực hoàn chỉnh (R=0%, mức Fs=8.400 đ/kg).",
        "exclusions": "Dầu động cơ xe cơ giới (thuộc nhóm 10); dầu gốc thô chưa pha chế phụ gia; mỡ bôi trơn dạng đặc.",
        "applicable_products": ["Hộp số, hệ thống thủy lực, máy công cụ"]
    },
    8: {
        "qualifying_scope": "Ắc quy các loại khác ắc quy chì (ắc quy Niken-Cadmium Ni-Cd, ắc quy Niken-Sắt Ni-Fe, ắc quy kiềm công nghiệp).",
        "exclusions": "Ắc quy chì (nhóm 6); pin nhỏ dùng 1 lần (thuộc Phụ lục II).",
        "applicable_products": ["Thiết bị chuyên dụng, tàu điện, hệ thống công nghiệp"]
    },
    9: {
        "qualifying_scope": "Pin sạc nhiều lần (Secondary cells/batteries) như Pin Li-ion, Pin Li-Po, Pin Ni-MH sạc lại được dùng cho thiết bị di động, laptop, máy ảnh, flycam, robot hút bụi; Pin sạc dự phòng (Power Bank).",
        "exclusions": "Pin Lithium/Ni-MH cho xe giao thông (nhóm 5); pin tiểu dùng 1 lần (thuộc Phụ lục II).",
        "applicable_products": ["Thiết bị điện tử cầm tay, sạc dự phòng, dụng cụ điện cầm tay"]
    },
    10: {
        "qualifying_scope": "Dầu nhớt bôi trơn dùng cho động cơ đốt trong (động cơ 4 thì xe máy, ô tô, tàu thuyền, máy phát điện).",
        "exclusions": "Dầu động cơ 2 thì (2T); dầu hộp số, dầu thủy lực (nhóm 7); dầu biến thế cách điện.",
        "applicable_products": ["Động cơ 4 thì ô tô, xe máy, máy công trình"]
    },
    11: {
        "qualifying_scope": "Săm và lốp cao su bơm hơi mới 100% hoặc đã qua sử dụng dùng cho ô tô, xe máy, xe đạp, xe tải, máy kéo, máy bay, xe nông lâm nghiệp.",
        "exclusions": "Lốp đặc cao su hoàn toàn; băng tải cao su; phụ tùng cao su khác không phải săm lốp.",
        "applicable_products": ["Phương tiện giao thông, xe máy công trình, xe đạp"]
    },
    12: {
        "qualifying_scope": "Thiết bị tủ lạnh, tủ đông, tủ mát, tủ ướp rượu hoàn chỉnh dùng trong gia đình hoặc thương mại.",
        "exclusions": "Linh kiện rời (máy nén khí lốc lạnh rời, cánh cửa tủ, gioăng cao su, dàn nóng/lạnh rời); hệ thống kho lạnh công nghiệp lắp đặt cố định tại công trình.",
        "applicable_products": ["Thiết bị lạnh gia dụng và thương mại"]
    },
    13: {
        "qualifying_scope": "Máy điều hòa không khí hoàn chỉnh (kể cả loại 2 cục dàn nóng/dàn lạnh, điều hòa 1 cục cửa sổ, điều hòa âm trần/cây di động công suất đến 90.000 BTU).",
        "exclusions": "Cụm dàn nóng rời hoặc dàn lạnh rời nhập khẩu làm linh kiện thay thế; hệ thống Chiller trung tâm làm lạnh nước công nghiệp.",
        "applicable_products": ["Điều hòa dân dụng và thương mại"]
    },
    14: {
        "qualifying_scope": "Bao bì giấy hỗn hợp đa lớp (từ 2 lớp trở lên có lớp giấy, như vỏ hộp sữa tiệt trùng Tetrapak, hộp nước trái cây đa lớp giấy-nhôm-nhựa) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Bao bì giấy đa lớp đóng gói linh kiện máy móc, đồ chơi, may mặc; bao bì giấy đơn lớp (thuộc nhóm 1).",
        "applicable_products": ["Sữa, nước giải khát, thực phẩm lỏng, mỹ phẩm"]
    },
    15: {
        "qualifying_scope": "Bếp điện gia dụng (bếp từ, bếp hồng ngoại, bếp điện mayso, bếp đơn/đôi/ba), lò nướng điện gia đình, lò vi sóng (kể cả có nướng).",
        "exclusions": "Bếp gas; bếp than; lò nướng công nghiệp bánh mì nhà xưởng; linh kiện mặt kính bếp từ rời.",
        "applicable_products": ["Thiết bị nấu nướng gia đình"]
    },
    16: {
        "qualifying_scope": "Máy giặt quần áo (cửa trên, cửa trước, lồng đứng, lồng ngang), máy sấy quần áo gia dụng hoàn chỉnh.",
        "exclusions": "Máy giặt công nghiệp công suất lớn cho bệnh viện/khách sạn; động cơ máy giặt rời, lồng giặt rời.",
        "applicable_products": ["Thiết bị giặt sấy gia đình"]
    },
    17: {
        "qualifying_scope": "Loa hoàn chỉnh (loa thùng, loa bluetooth, loa vi tính, soundbar), âm ly (amplifier), bộ tăng âm, dàn âm thanh gia đình.",
        "exclusions": "Củ loa rời, màng loa rời, dây cáp âm thanh; hệ thống loa truyền thanh công cộng ngoài trời cố định.",
        "applicable_products": ["Thiết bị âm thanh gia dụng và giải trí"]
    },
    18: {
        "qualifying_scope": "Thiết bị màn hình hoàn chỉnh: Tivi (Smart TV, LED/OLED/QLED) và Màn hình máy tính để bàn (Computer Monitor LCD/LED).",
        "exclusions": "Màn hình laptop gắn liền (thuộc nhóm 19); màn hình quảng cáo ngoài trời khổ lớn; tấm nền panel hiển thị rời chưa ráp mạch.",
        "applicable_products": ["Tivi và màn hình máy tính"]
    },
    19: {
        "qualifying_scope": "Máy tính xách tay (Laptop, Notebook), máy tính bảng (Tablet, iPad) nguyên chiếc hoàn chỉnh.",
        "exclusions": "Máy đọc sách không có tính năng máy tính; bàn phím rời, pin laptop rời (thuộc nhóm 9); bo mạch chủ rời.",
        "applicable_products": ["Máy tính cá nhân di động"]
    },
    20: {
        "qualifying_scope": "Máy ảnh kỹ thuật số (kể cả đèn flash đi kèm), máy quay phim kỹ thuật số (Camcorder, Action cam).",
        "exclusions": "Camera giám sát an ninh (CCTV); ống kính máy ảnh rời (Lens); thẻ nhớ.",
        "applicable_products": ["Thiết bị ghi hình cá nhân"]
    },
    21: {
        "qualifying_scope": "Điện thoại di động nguyên chiếc (Điện thoại thông minh Smartphone, điện thoại phổ thông phím bấm).",
        "exclusions": "Điện thoại bàn cố định kéo dây; tai nghe điện thoại; ốp lưng; củ sạc rời.",
        "applicable_products": ["Điện thoại viễn thông di động"]
    },
    22: {
        "qualifying_scope": "Máy tính để bàn nguyên chiếc (Desktop PC, Workstation, Mini PC) - Không bao gồm màn hình rời.",
        "exclusions": "Máy chủ Server chuyên dụng phòng dữ liệu; linh kiện tháo rời (card đồ họa, thanh ram, nguồn máy tính).",
        "applicable_products": ["Máy tính để bàn cá nhân và văn phòng"]
    },
    23: {
        "qualifying_scope": "Máy in văn phòng (máy in laser, in phun, in đa năng print-copy-scan), máy photocopy văn phòng.",
        "exclusions": "Máy in công nghiệp bạt quảng cáo, máy in flexo bao bì; hộp mực in rỗng; giấy in.",
        "applicable_products": ["Thiết bị in ấn văn phòng"]
    },
    24: {
        "qualifying_scope": "Bóng đèn huỳnh quang compact (đèn CFL tiết kiệm điện có đuôi xoắn hoặc đuôi gài).",
        "exclusions": "Bóng đèn LED bulb; bóng đèn sợi đốt vonfram halogen.",
        "applicable_products": ["Chiếu sáng dân dụng"]
    },
    25: {
        "qualifying_scope": "Bao bì thương phẩm bằng nhôm (lon bia nhôm, lon nước ngọt nhôm, hộp nhôm, khay nhôm) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Thanh nhôm định hình xây dựng; cửa nhôm kính; lon nhôm rỗng nhập khẩu làm nguyên liệu sản xuất; vỏ nhôm linh kiện máy móc.",
        "applicable_products": ["Thực phẩm, đồ uống, mỹ phẩm đóng lon nhôm"]
    },
    26: {
        "qualifying_scope": "Bóng đèn huỳnh quang dạng ống (đèn tuýp T8, T10, T5 huỳnh quang chiếu sáng thông dụng).",
        "exclusions": "Đèn tuýp LED; đèn cao áp thủy ngân; đèn xenon.",
        "applicable_products": ["Chiếu sáng dân dụng và công nghiệp"]
    },
    27: {
        "qualifying_scope": "Tấm quang năng (Photovoltaic Solar Panel - Tấm pin năng lượng mặt trời dạng tấm silicon hoặc màng mỏng).",
        "exclusions": "Biến tần năng lượng mặt trời (Inverter); dây cáp điện mặt trời; khung giá đỡ nhôm.",
        "applicable_products": ["Hệ thống phát điện mặt trời"]
    },
    28: {
        "qualifying_scope": "Ô tô chở hàng (xe tải các loại), ô tô chở người từ 09 chỗ trở lên (xe khách, xe buýt), xe bốn bánh có động cơ (áp dụng từ 01/01/2027).",
        "exclusions": "Ô tô con dưới 9 chỗ (chưa có quy định thu đợt này); xe mô tô, xe gắn máy 2 bánh; xe chuyên dùng quân sự.",
        "applicable_products": ["Xe tải, xe khách, xe buýt"]
    },
    29: {
        "qualifying_scope": "Bao bì thương phẩm bằng sắt, thép, kim loại khác (lon sắt, hộp sữa đặc kim loại, thùng phuy sắt, hộp bánh thiếc) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Thùng phuy rỗng làm két chứa dầu mỏ công nghiệp; vỏ tủ điện; két sắt kim loại; lon sắt đóng gói đinh ốc linh kiện.",
        "applicable_products": ["Thực phẩm đóng hộp thiếc, hóa chất tẩy rửa đóng thùng sắt"]
    },
    30: {
        "qualifying_scope": "Bao bì thương phẩm nhựa PET cứng (chai nước khoáng PET, chai trà PET, hũ PET cứng đựng bánh kẹo) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Chai PET rỗng chưa chứa sản phẩm nhập khẩu làm bao bì phôi; sản phẩm nhựa PET kỹ thuật, tấm mica PET; bao bì PET đóng gói hàng dệt may, linh kiện.",
        "applicable_products": ["Nước uống đóng chai, mỹ phẩm, thực phẩm"]
    },
    31: {
        "qualifying_scope": "Bao bì thương phẩm nhựa HDPE, LDPE, PP, PS cứng (can nước giặt HDPE, chai dầu gội HDPE, hộp sữa chua PS, hộp bơ thực vật PP) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Xô chậu nhựa gia dụng dùng nhiều lần; can nhựa rỗng chứa hóa chất công nghiệp sản xuất; hộp nhựa đựng linh kiện điện tử.",
        "applicable_products": ["Mỹ phẩm, chất tẩy rửa, thực phẩm đóng chai can cứng"]
    },
    32: {
        "qualifying_scope": "Bao bì thương phẩm nhựa EPS cứng (thùng xốp, khay xốp định hình EPS) chứa đựng 6 nhóm sản phẩm: Thực phẩm (thùng xốp ướp hải sản/trái cây thương phẩm xuất bán); Mỹ phẩm; Thuốc; Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Tấm xốp EPS chống nóng công trình xây dựng; xốp chèn lót máy giặt tủ lạnh (bao bì vận chuyển trung gian).",
        "applicable_products": ["Thực phẩm đông lạnh, thủy hải sản đóng thùng xốp"]
    },
    33: {
        "qualifying_scope": "Bao bì thương phẩm nhựa PVC cứng (vỉ định hình PVC, hộp PVC cứng) chứa đựng 6 nhóm sản phẩm: Thực phẩm; Mỹ phẩm; Thuốc (vỉ thuốc bấm PVC); Phân bón, TĂCN; Chất tẩy rửa; Xi măng.",
        "exclusions": "Ống nhựa PVC xây dựng; cửa nhựa PVC; vỉ PVC đóng đồ chơi trẻ em, linh kiện cơ khí.",
        "applicable_products": ["Vỉ thuốc tân dược, mỹ phẩm, thực phẩm đóng vỉ PVC"]
    },
    34: {
        "qualifying_scope": "Bao bì thương phẩm nhựa cứng khác ngoài PET, HDPE, LDPE, PP, PS, EPS, PVC (trừ nhựa phân hủy sinh học hoàn toàn) chứa đựng 6 nhóm sản phẩm luật định.",
        "exclusions": "Bao bì phân hủy sinh học có chứng nhận thân thiện môi trường; bao bì nhựa cứng đóng hàng ngoài 6 nhóm quy định.",
        "applicable_products": ["Thực phẩm, mỹ phẩm, dược phẩm"]
    },

    # Nhóm Phụ lục II (Trách nhiệm Xử lý chất thải)
    35: {
        "qualifying_scope": "Pin dùng một lần (Primary batteries - Không thể sạc lại): Pin carbon-kẽm, pin kiềm (Alkaline AA, AAA, C, D, 9V), pin cúc áo 1 lần (cho đồng hồ, đồ chơi). Mức đóng góp 1% doanh thu thuần.",
        "exclusions": "Pin sạc nhiều lần (Li-ion, Ni-MH có cổng sạc hoặc sạc dock sạc lại được - thuộc Phụ lục I).",
        "applicable_products": ["Pin tiểu con thỏ, pin kiềm, pin cúc áo 1 lần"]
    },
    36: {
        "qualifying_scope": "Sản phẩm vệ sinh dùng một lần: Tã lót trẻ em, bỉm người lớn, băng vệ sinh phụ nữ, khăn ướt dùng 1 lần đưa ra thị trường tiêu dùng. Mức đóng góp 1% doanh thu thuần.",
        "exclusions": "Khăn vải lau dùng nhiều lần giặt được; tã vải giặt được; gạc y tế phẫu thuật vô trùng.",
        "applicable_products": ["Bỉm tã trẻ em/người lớn, BVS, khăn ướt"]
    },
    37: {
        "qualifying_scope": "Kẹo cao su các loại (kẹo singum dạng vỉ, hũ, thanh nhai thổi bóng). Mức đóng góp 1% doanh thu thuần.",
        "exclusions": "Kẹo cứng, kẹo dẻo gelatin, sô-cô-la, bánh quy thông thường.",
        "applicable_products": ["Kẹo singum, kẹo cao su nhai"]
    },
    38: {
        "qualifying_scope": "Thuốc lá điếu thành phẩm hoàn chỉnh (có đầu lọc hoặc không đầu lọc). Mức đóng góp 60 đ / 20 điếu.",
        "exclusions": "Lá thuốc lá thô chưa chế biến; xì gà (chưa thuộc danh mục này); thuốc lá điện tử.",
        "applicable_products": ["Thuốc lá điếu tiêu dùng"]
    },
    39: {
        "qualifying_scope": "Sản phẩm nhựa sử dụng một lần phục vụ ăn uống và bảo quản thực phẩm: Khay nhựa 1 lần, hộp xốp cơm, bát nhựa 1 lần, đũa nhựa 1 lần, ly cốc nhựa 1 lần, dao thìa dĩa nhựa 1 lần, ống hút nhựa, màng bọc thực phẩm nhựa. Mức phí: 1.500 đ/kg nhựa.",
        "exclusions": "Đồ dùng nhà bếp nhựa dùng nhiều lần (hộp bảo quản Lock&Lock, thau chậu, rổ rá nhựa, ca cốc nhựa cứng dùng nhiều lần); ống hút cỏ/tre/giấy.",
        "applicable_products": ["Hộp cơm xốp, ly trà sữa 1 lần, dao thìa ống hút nhựa, màng bọc thực phẩm"]
    },
    40: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc bảo vệ thực vật thành phẩm dạng chai, hộp nhựa có dung tích nhỏ hơn 500 ml. Mức phí: 50 đ/cái.",
        "exclusions": "Chai hộp nhựa đóng hóa chất tẩy rửa gia dụng (thuộc Phụ lục I); chai rỗng chưa đóng thuốc trừ sâu.",
        "applicable_products": ["Thuốc trừ sâu, diệt cỏ, diệt nấm < 500ml"]
    },
    41: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc bảo vệ thực vật thành phẩm dạng chai, hộp nhựa có dung tích từ 500 ml trở lên. Mức phí: 100 đ/cái.",
        "exclusions": "Can hóa chất công nghiệp không phải thuốc bảo vệ thực vật.",
        "applicable_products": ["Thuốc BVTV dạng chai can >= 500ml"]
    },
    42: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc bảo vệ thực vật thành phẩm dạng bao, gói, túi nhựa có khối lượng nhỏ hơn 100 g. Mức phí: 20 đ/cái.",
        "exclusions": "Gói hạt giống cây trồng; gói phân bón (thuộc Phụ lục I).",
        "applicable_products": ["Gói thuốc bảo vệ thực vật dạng bột/cốm < 100g"]
    },
    43: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc bảo vệ thực vật thành phẩm dạng bao, gói, túi nhựa có khối lượng từ 100 g đến dưới 500 g. Mức phí: 50 đ/cái.",
        "exclusions": "Bao gói đựng hàng hóa ngoài thuốc BVTV.",
        "applicable_products": ["Gói thuốc BVTV từ 100g đến < 500g"]
    },
    44: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc bảo vệ thực vật thành phẩm dạng bao, gói, túi nhựa có khối lượng từ 500 g trở lên. Mức phí: 100 đ/cái (Hiệu lực: 25/05/2027).",
        "exclusions": "Bao phân bón 25-50kg (thuộc Phụ lục I bao bì).",
        "applicable_products": ["Bao gói thuốc BVTV >= 500g"]
    },
    45: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc BVTV thành phẩm dạng chai, lọ, bình thủy tinh, hộp kim loại dung tích nhỏ hơn 500 ml. Mức phí: 150 đ/cái (Hiệu lực: 25/05/2028).",
        "exclusions": "Chai thủy tinh đóng rượu bia thực phẩm (thuộc Phụ lục I).",
        "applicable_products": ["Chai thủy tinh, hộp thiếc thuốc BVTV < 500ml"]
    },
    46: {
        "qualifying_scope": "Bao bì trực tiếp chứa đựng thuốc BVTV thành phẩm dạng chai, lọ, bình thủy tinh, hộp kim loại dung tích từ 500 ml trở lên. Mức phí: 250 đ/cái (Hiệu lực: 25/05/2029).",
        "exclusions": "Chai lọ bình kim loại không chứa thuốc BVTV.",
        "applicable_products": ["Chai thủy tinh, bình kim loại thuốc BVTV >= 500ml"]
    }
}

for item in catalog["items"]:
    i_id = item["id"]
    if i_id in SCOPES:
        item["qualifying_scope"] = SCOPES[i_id]["qualifying_scope"]
        item["exclusions"] = SCOPES[i_id]["exclusions"]
        item["applicable_products"] = SCOPES[i_id]["applicable_products"]

with open(catalog_path, "w", encoding="utf-8") as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

print(f"Updated {catalog_path} with detailed qualifying scopes and exclusions for all 46 items.")
