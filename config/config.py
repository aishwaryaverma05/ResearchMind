import os
from dotenv import load_dotenv

load_dotenv()


def get_tavily_api_key():
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from .env")

    return api_key

def get_groq_api_key():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    return api_key

def get_qdrant_config():
    return {
        "collection_name": "research_documents", #Qdrant mein documents ke vectors is collection mein store honge
        "vector_size": 384,  #Hum all-MiniLM-L6-v2 embedding model use karenge, jo 384-dimensional embeddings generate karta hai.
        "distance": "Cosine" # Similarity measure, jo query aur document embeddings ki similarity compare karega.
    }


def get_database_config():
    return {
        "host": os.getenv("DATABASE_HOST", "localhost"),
        "port": int(os.getenv("DATABASE_PORT", "5432")),
        "dbname": os.getenv("DATABASE_NAME", "researchmind_db"),
        "user": os.getenv("DATABASE_USER", "postgres"),
        "password": os.getenv("DATABASE_PASSWORD")
    }