import pytesseract
from PyPDF2 import PdfReader
from PIL import Image

def parse_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def parse_image(file_path):
    img = Image.open(file_path)
    text = pytesseract.image_to_string(img)
    return text

def parse_text(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()
