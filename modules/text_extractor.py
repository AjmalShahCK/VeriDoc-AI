import pytesseract
from PIL import Image
import pymupdf


def extract_text(pdf_path):
    document = pymupdf.open(pdf_path)

    extracted_text = ""

    try:
        for page in document:
            extracted_text += page.get_text() + "\n"

    finally:
        document.close()

    return extracted_text.strip()

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_ocr(pdf_path):
    document = pymupdf.open(pdf_path)

    extracted_text = ""

    try:
        for page in document:
            pix = page.get_pixmap(dpi=300)

            image = Image.frombytes(
                "RGB",
                [pix.width, pix.height],
                pix.samples
            )

            page_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            extracted_text += page_text + "\n"

    finally:
        document.close()

    return extracted_text.strip()