import pymupdf
from pdf_reader import read_pdf

text = """TAX INVOICE
Invoice Number: INV-1001
Invoice Date: 05-12-2026
Customer Name: Ravi Test
Email: ravi.test@example.com
Phone: 90000 00000
Total Amount: 11,800.00"""

doc = pymupdf.open()
for _ in range(2):
    doc.new_page().insert_text((72, 72), text, fontsize=14)
doc.save("sample_readable.pdf")

scan = pymupdf.open()
for page in doc:
    new = scan.new_page()
    new.insert_image(new.rect, pixmap=page.get_pixmap(dpi=200))
scan.save("sample_scanned.pdf")

for name in ["sample_readable.pdf", "sample_scanned.pdf"]:
    with open(name, "rb") as f:
        for p in read_pdf(f.read()):
            print(f"\n{name} | page {p['page']} | scanned={p['scanned']}")
            print(p["text"])