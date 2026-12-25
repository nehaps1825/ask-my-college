from pathlib import Path

import ollama
from pypdf import PdfReader

from rag import docs

DATA_DIR = Path(__file__).resolve().parent / "data"

def chunks(text, size=800, overlap=150):
    for start in range(0, len(text), size - overlap):
        yield text[start:start + size]


def index_pdf(pdf):
    for page_no, page in enumerate(PdfReader(pdf).pages, 1):
        text = (page.extract_text() or "").strip()
        for i, chunk in enumerate(chunks(text)):
            vector = ollama.embed(model="nomic-embed-text", input=chunk)["embeddings"][0]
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