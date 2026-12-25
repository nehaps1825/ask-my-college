import chromadb
import ollama

db = chromadb.PersistentClient(path="db")
docs = db.get_or_create_collection("college", metadata={"hnsw:space": "cosine"})

def ask(question):
    vector = ollama.embed(model="nomic-embed-text", input=question)["embeddings"][0]
    found = docs.query(query_embeddings=[vector], n_results=4)
    context = "\n\n".join(found["documents"][0])
    prompt = (
        "Answer only from the context. If the answer is not there, "
        "say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    reply = ollama.chat(model="llama3.2", messages=[{"role": "user", "content": prompt}])
    sources = sorted({f"{m['file']}, page {m['page']}" for m in found["metadatas"][0]})
    return reply["message"]["content"], sources