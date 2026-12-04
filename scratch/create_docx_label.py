import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_background(cell, fill_hex):
    shading_xml = f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="{fill_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

from docx.oxml import parse_xml

def create_label_docx():
    doc = docx.Document()
    
    # Page setup
    section = doc.sections[0]
    section.page_width = Inches(8.27)  # A4 width
    section.page_height = Inches(11.69) # A4 height
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    
    # Document Title
    title = doc.add_paragraph()
    title_run = title.add_run("THIẾT KẾ NHÃN PHỤ TIẾNG VIỆT & SHIPPING MARK")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run.font.name = 'Arial'
    title_run.font.size = Pt(14)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(0, 51, 102)
    
    sub = doc.add_paragraph()
    sub_run = sub.add_run("Dự án: AI Agent Kinh Doanh | Đã tối giản ký tự & Để trống thông tin NSX")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run.font.name = 'Arial'
    sub_run.font.size = Pt(10)
    sub_run.font.italic = True
    
    doc.add_paragraph("\n")
    
    # Section 1 Header
    h1 = doc.add_paragraph()
    h1_run = h1.add_run("1. Mẫu Nhãn Phụ Tiếng Việt (Dán sản phẩm lưu thông nội địa)")
    h1_run.font.name = 'Arial'
    h1_run.font.size = Pt(11)
    h1_run.font.bold = True
    h1_run.font.color.rgb = RGBColor(51, 51, 51)
    
    # Create Table for Label 1
    table1 = doc.add_table(rows=1, cols=1)
    table1.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
    table1.autofit = False
    
    cell1 = table1.cell(0, 0)
    cell1.width = Inches(4.5)  # Label width in Word
    set_cell_margins(cell1, top=144, bottom=144, left=216, right=216) # Add margins inside cell
    
    # Set borders for table cell (thin black border)
    tcPr = cell1._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        '<w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    
    # Content of Label 1
    p1 = cell1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1_run = p1.add_run("NHÃN PHỤ HÀNG HÓA")
    p1_run.font.name = 'Arial'
    p1_run.font.size = Pt(9.5)
    p1_run.font.bold = True
    
    label_text_1 = (
        "\n"
        "TÊN HÀNG: BỘ BODY ĐÙI TRẺ EM\n"
        "MÃ HÀNG: ERK-KIDS-09-NAVY\n"
        "XUẤT XỨ: Trung Quốc (Made in China)\n"
        "NHÀ SẢN XUẤT: ........................................................................\n"
        "ĐỊA CHỈ: ..................................................................................\n"
        "NHÀ NK: CÔNG TY TNHH THƯƠNG MẠI XUẤT NHẬP KHẨU EUREKA\n"
        "ĐỊA CHỈ: SỐ 3, HÈM 56, NGÕ AN SƠN, PHỐ ĐẠI LA, PHƯỜNG TẢI, THÀNH PHỐ HÀ NỘI, VIỆT NAM.\n"
        "THÀNH PHẦN: 95% Cotton, 5% Spandex\n"
        "THÔNG SỐ: Size 90 (9-12 tháng, 73-80cm, 9-11kg)\n"
        "NĂM SX: Tháng 07/2026 | LÔ: ERK2607-K09\n"
        "HẠN DÙNG: Không hạn định\n"
        "HD BẢO QUẢN: Giặt nhẹ (<40°C). Không tẩy Clo. Không giặt khô. Phơi mát.\n"
        "CẢNH BÁO: Giặt sạch trước khi mặc. Tránh xa lửa.\n"
        "------------------------------------------------------------------------\n"
        "HỢP QUY QCVN 01:2017/BCT - DẤU CR"
    )
    
    # Add body lines
    for line in label_text_1.split('\n'):
        p_line = cell1.add_paragraph()
        run = p_line.add_run(line)
        run.font.name = 'Arial'
        run.font.size = Pt(8.5)
        if "TÊN HÀNG" in line or "NHÀ NK" in line or "HỢP QUY" in line:
            run.font.bold = True
        if "CẢNH BÁO" in line:
            run.font.bold = True
            run.font.color.rgb = RGBColor(180, 0, 0)
        p_line.paragraph_format.line_spacing = 1.15
        p_line.paragraph_format.space_after = Pt(2)
        if "HỢP QUY" in line or "NHÃN PHỤ" in line:
            p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
    doc.add_paragraph("\n")
    
    # Section 2 Header
    h2 = doc.add_paragraph()
    h2_run = h2.add_run("2. Mẫu Nhãn Gốc / Shipping Mark (Tiếng Anh - Dán kiện ngoài)")
    h2_run.font.name = 'Arial'
    h2_run.font.size = Pt(11)
    h2_run.font.bold = True
    h2_run.font.color.rgb = RGBColor(51, 51, 51)
    
    # Create Table for Label 2
    table2 = doc.add_table(rows=1, cols=1)
    table2.alignment = docx.enum.table.WD_TABLE_ALIGNMENT.CENTER
    table2.autofit = False
    
    cell2 = table2.cell(0, 0)
    cell2.width = Inches(4.5)
    set_cell_margins(cell2, top=144, bottom=144, left=216, right=216)
    
    tcPr2 = cell2._tc.get_or_add_tcPr()
    tcBorders2 = parse_xml(
        '<w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '</w:tcBorders>'
    )
    tcPr2.append(tcBorders2)
    
    # Content of Label 2
    p2 = cell2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2_run = p2.add_run("SHIPPING MARK")
    p2_run.font.name = 'Arial'
    p2_run.font.size = Pt(9.5)
    p2_run.font.bold = True
    
    label_text_2 = (
        "\n"
        "PRODUCT NAME: BABY ROMPER WITH DINOSAUR PRINT\n"
        "MODEL: ERK-KIDS-09-NAVY\n"
        "MADE IN: CHINA\n"
        "MANUFACTURER: ........................................................................\n"
        "ADDRESS: ..................................................................................\n"
        "IMPORTER: EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED\n"
        "ADDRESS: NO. 3, ALLEY 56, AN SON LANE, DAI LA STREET, TUONG MAI WARD, HANOI CITY, VIETNAM.\n"
        "QTY: 100 PCS\n"
        "N.W: 15.0 KGS | G.W: 16.5 KGS\n"
        "C/NO: 1/1"
    )
    
    for line in label_text_2.split('\n'):
        p_line = cell2.add_paragraph()
        run = p_line.add_run(line)
        run.font.name = 'Arial'
        run.font.size = Pt(8.5)
        if "PRODUCT NAME" in line or "IMPORTER" in line or "MADE IN" in line:
            run.font.bold = True
        p_line.paragraph_format.line_spacing = 1.15
        p_line.paragraph_format.space_after = Pt(2)
        if "SHIPPING MARK" in line:
            p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
    # Save document
    doc_path = "d:\\AI AGENT THUY\\AI agent Kinh doanh\\reports\\nhan_phu_tieng_viet.docx"
    doc.save(doc_path)
    print(f"Successfully generated Word document at: {doc_path}")

if __name__ == '__main__':
    create_label_docx()
