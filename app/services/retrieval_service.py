from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.embedding_service import generate_embeddings
from app.repositories.retrieval_repository import search_similar_chunks


def retrieve_relevant_chunks(db: Session, query: str, top_k: int = 5):
    query_embeddings = generate_embeddings([query])
    query_embedding = query_embeddings[0]

    results = search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=top_k,
    )

    for chunk, filename, distance in results:
        print(
            f"Source: {filename} | "
            f"Page: {chunk.page_number} | "
            f"Distance: {distance:.4f} | "
            f"Content: {chunk.chunk_text[:200]}"
        )

    relevant_results = [
        result
        for result in results
        if result[2] <= settings.RETRIEVAL_DISTANCE_THRESHOLD
    ]

    return relevant_results