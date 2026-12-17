from extractor import extract_fields, to_excel, to_json

instruction = ("Extract customer name, invoice number, invoice date, GSTIN, "
               "material code, quantity and total amount.")

for name in ["sample_readable.pdf", "sample_scanned.pdf"]:
    with open(name, "rb") as f:
        rows = extract_fields(f.read(), instruction)
    print(name)
    print(to_json(rows))
    with open(name.replace(".pdf", ".xlsx"), "wb") as f:
        f.write(to_excel(rows))