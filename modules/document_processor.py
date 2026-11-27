import io
import re
import pymupdf

from docx import Document


def extract_pdf_text(file_bytes):

    pages = []

    with pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    ) as pdf:

        for page in pdf:
            pages.append(page.get_text(sort=True))

    return "\n\n".join(pages)


def extract_docx_text(file_bytes):

    document = Document(io.BytesIO(file_bytes))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
    ]

    for table in document.tables:
        for row in table.rows:
            paragraphs.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(paragraphs)


def clean_text(text):

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def process_document(uploaded_file):

    filename = uploaded_file.name.lower().strip()
    file_bytes = uploaded_file.getvalue()

    print("Uploaded file:", filename)
    print("File type:", uploaded_file.type)

    if filename.endswith(".pdf"):

        print("Using PDF processor")
        text = extract_pdf_text(file_bytes)

    elif filename.endswith(".docx"):

        print("Using DOCX processor")
        text = extract_docx_text(file_bytes)

    elif filename.endswith(".txt"):

        print("Using TXT processor")
        text = file_bytes.decode(
            "utf-8-sig",
            errors="replace"
        )

    else:

        raise ValueError("Unsupported file format")

    return clean_text(text)