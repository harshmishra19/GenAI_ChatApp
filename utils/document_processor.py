
from io import BytesIO
from pypdf import PdfReader
from docx import Document


def extract_text(file_bytes, file_name):

    extension = file_name.lower().split(".")[-1]

    pages = []

    # Extract PDF text page by page
    if extension == "pdf":

        reader = PdfReader(BytesIO(file_bytes))

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():
                pages.append({
                    "text": text,
                    "page": page_number
                })

    # Extract DOCX text
    elif extension == "docx":

        document = Document(BytesIO(file_bytes))

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

        if text.strip():
            pages.append({
                "text": text,
                "page": 1
            })

    # Extract TXT text
    elif extension == "txt":

        try:
            text = file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = file_bytes.decode("cp1252")

        if text.strip():
            pages.append({
                "text": text,
                "page": 1
            })

    else:
        raise ValueError("Unsupported file format")

    if not pages:
        raise ValueError(
            "No readable text found in this document. "
            "Scanned PDFs require OCR processing."
        )

    return pages
