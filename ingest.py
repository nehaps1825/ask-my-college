from pathlib import Path
import chromadb
import ollama
from pypdf import PdfReader

db = chromadb.PersistentClient(path="db")
docs = db.get_or_create_collection("college", metadata={"hnsw:space": "cosine"})

def chunks(text, size=800, overlap=150):
    for start in range(0, len(text), size - overlap):
        yield text[start:start + size]

for pdf in Path("data").glob("*.pdf"):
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