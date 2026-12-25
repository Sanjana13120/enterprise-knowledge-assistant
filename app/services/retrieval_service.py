from sqlalchemy.orm import Session

from app.services.embedding_service import generate_embeddings
from app.repositories.retrieval_repository import search_similar_chunks


def retrieve_relevant_chunks(db: Session, query: str, top_k: int = 5,):
    query_embeddings = generate_embeddings([query])
    query_embedding = query_embeddings[0]

    results = search_similar_chunks(db=db, query_embedding=query_embedding, top_k=top_k)

    return results