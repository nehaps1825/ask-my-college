from io import BytesIO
from pathlib import Path

import ollama
import pymupdf
import pytesseract
from PIL import Image
from pypdf import PdfReader

from rag import docs

DATA_DIR = Path(__file__).resolve().parent / "data"
MIN_EXTRACTED_TEXT_CHARS = 50
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def chunks(text, size=800, overlap=150):
    for start in range(0, len(text), size - overlap):
        yield text[start:start + size]


def index_pdf(pdf):
    with pymupdf.open(pdf) as rendered_pdf:
        for page_no, page in enumerate(PdfReader(pdf).pages, 1):
            text = (page.extract_text() or "").strip()
            if len(text) < MIN_EXTRACTED_TEXT_CHARS:
                pixmap = rendered_pdf[page_no - 1].get_pixmap(dpi=200)
                image_bytes = pixmap.tobytes("png")
                with Image.open(BytesIO(image_bytes)) as image:
                    text = pytesseract.image_to_string(
                        image, lang="eng+tam"
                    ).strip()

            for i, chunk in enumerate(chunks(text)):
                vector = ollama.embed(
                    model="nomic-embed-text", input=chunk
                )["embeddings"][0]
                docs.upsert(
                    ids=[f"{pdf.name}-{page_no}-{i}"],
                    embeddings=[vector],
                    documents=[chunk],
                    metadatas=[{"file": pdf.name, "page": page_no}],
                )
    print("Indexed", pdf.name)


if __name__ == "__main__":
    for pdf in DATA_DIR.glob("*.pdf"):
        index_pdf(pdf)