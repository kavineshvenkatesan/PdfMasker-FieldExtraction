from masker import mask_pdf

instruction = ("Mask customer name, email address, phone number, GSTIN and bank "
               "account number. Do not mask invoice number, date or total amount.")

for name in ["sample_readable.pdf", "sample_scanned.pdf"]:
    with open(name, "rb") as f:
        result = mask_pdf(f.read(), instruction)
    with open("masked_" + name, "wb") as f:
        f.write(result.pop("pdf"))
    print(name, result)