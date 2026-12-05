# Yeh Python function kisi PDF file ke har page se text nikalta (extract karta) hai aur unhe ek single string mein jod kar return karta hai.


from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from research.vector_store import store_documents, search_documents

def extract_pdf_text(file_path: str):
    reader = PdfReader(file_path)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n".join(pages)



def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks



embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embeddings(chunks: list[str]):
    embeddings = embedding_model.encode(chunks)

    return embeddings.tolist()



from research.vector_store import store_documents


def process_pdf(file_path: str):
    text = extract_pdf_text(file_path)

    if not text.strip():
        raise ValueError("No readable text found in PDF")

    chunks = chunk_text(text)

    embeddings = generate_embeddings(chunks)

    store_documents(chunks, embeddings)

    return {
        "total_chunks": len(chunks),
        "message": "PDF processed and stored successfully"
    }

def retrieve_relevant_chunks(query: str, limit: int = 5):
    query_embedding = embedding_model.encode([query])[0].tolist()

    results = search_documents(query_embedding, limit)

    return results