import docx

doc_path = r"D:\AI AGENT THUY\AI agent Kinh doanh\PhanTich_NghiDinh110_2026_Eureka.docx"

try:
    doc = docx.Document(doc_path)
    print("--- DOCUMENT SECTIONS / HEADINGS ---")
    for i, paragraph in enumerate(doc.paragraphs[:40]):
        if paragraph.text.strip():
            print(f"{i}: {paragraph.text}")
except Exception as e:
    print("Error reading docx:", e)
