import io
import re
from pdfminer.high_level import extract_text as pdf_extract
import docx

def read_text_from_file(file_storage):
    filename = file_storage.filename.lower()
    b = file_storage.read()
    if filename.endswith('.pdf'):
        return pdf_extract(io.BytesIO(b))
    elif filename.endswith('.docx'):
        d = docx.Document(io.BytesIO(b))
        return "\n".join(p.text for p in d.paragraphs)
    else:
        return b.decode('utf-8', errors='ignore')

def clean_text(t: str) -> str:
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t