import io
import logging
import os

import pymupdf
import pytesseract
from PIL import Image

# On Windows, point to Tesseract. On the Linux server it is found automatically.
if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
log = logging.getLogger(__name__)
DPI = 300


def is_scanned(page):
    images = sum(abs(pymupdf.Rect(i["bbox"]) & page.rect) for i in page.get_image_info())
    return len(page.get_text("words")) < 5 or images > 0.5 * abs(page.rect)


def ocr_words(page):
    pix = page.get_pixmap(dpi=DPI)
    image = Image.open(io.BytesIO(pix.tobytes("png")))
    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
    words = []
    for i, text in enumerate(data["text"]):
        if not text.strip():
            continue
        x, y = data["left"][i], data["top"][i]
        w, h = data["width"][i], data["height"][i]
        # convert image pixels to PDF coordinates
        rect = pymupdf.Rect(x, y, x + w, y + h) * (72 / DPI)
        rect = rect * page.derotation_matrix
        line = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        words.append({"text": text, "bbox": tuple(rect), "line": line})
    return words


def read_pdf(pdf_bytes):
    pages = []
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise ValueError("This PDF is password protected.")
        for number, page in enumerate(doc, start=1):
            scanned = is_scanned(page)
            if scanned:
                words = ocr_words(page)
            else:
                words = [{"text": w[4], "bbox": w[:4], "line": (w[5], w[6])}
                         for w in page.get_text("words")]
            lines = {}
            for word in words:
                lines.setdefault(word["line"], []).append(word["text"])
            text = "\n".join(" ".join(parts) for parts in lines.values())
            log.info("Page %s: scanned=%s, words=%s", number, scanned, len(words))
            pages.append({"page": number, "scanned": scanned,
                          "words": words, "text": text})
    return pages