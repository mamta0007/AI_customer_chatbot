from pypdf import PdfReader
from docx import Document

def extract_text(file,extension):
    if extension=="pdf":
        reader=PdfReader(file.file)
        text=""
        for page in reader.pages:
            text+=page.extract_text() or ""
        return text
    
    elif extension=="docx":
        doc=Document(file.file)
        text=""
        for para in doc.paragraphs:
            text+=para.text+ "\n"
        return text
    
    elif extension =="txt":
        text=file.file.read().decode("utf-8")
        return text
        
    