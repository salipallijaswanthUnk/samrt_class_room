import os
import uuid

from PyPDF2 import PdfReader
from docx import Document


def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def unique_filename(filename):
    extension = filename.rsplit(".", 1)[1].lower()
    return f"{uuid.uuid4().hex}.{extension}"


def extract_text(path):
    extension = path.rsplit(".", 1)[1].lower()
    if extension == "txt":
        with open(path, "r", encoding="utf-8", errors="replace") as file:
            return file.read()
    if extension == "pdf":
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if extension == "docx":
        document = Document(path)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    return ""
