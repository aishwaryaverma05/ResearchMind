from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from config.config import get_qdrant_config


config = get_qdrant_config()

client = QdrantClient(":memory:")


def create_collection():
    collections = client.get_collections().collections

    if config["collection_name"] not in [
        collection.name for collection in collections
    ]:
        client.create_collection(
            collection_name=config["collection_name"],
            vectors_config=VectorParams(
                size=config["vector_size"],
                distance=Distance.COSINE
            )
        )


def store_documents(chunks: list[str], embeddings: list[list[float]]):
    create_collection()

    points = []

    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        points.append(
            PointStruct(
                id=index,
                vector=embedding,
                payload={"text": chunk}
            )
        )

    client.upsert(
        collection_name=config["collection_name"],
        points=points
    )


def search_documents(query_embedding: list[float], limit: int = 5):
    results = client.query_points(
        collection_name=config["collection_name"],
        query=query_embedding,
        limit=limit,
        with_payload=True
    ).points

    return [
        {
            "text": result.payload["text"],
            "score": result.score
        }
        for result in results
    ]