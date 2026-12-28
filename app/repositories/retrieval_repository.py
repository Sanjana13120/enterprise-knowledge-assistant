from sqlalchemy import select, func, select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk


def search_similar_chunks(db: Session, query_embedding: list[float], top_k: int = 5):
    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")
    statement = (
        select(DocumentChunk, Document.filename, distance).join(Document, DocumentChunk.document_id == Document.id).where(DocumentChunk.embedding.is_not(None), Document.is_active.is_(True)).order_by(distance).limit(top_k)
    )

    return db.execute(statement).all()


def search_keyword_chunks(db: Session, query: str, top_k: int = 5):
    search_query = func.plainto_tsquery("english", query)

    relevance = func.ts_rank(
        DocumentChunk.search_vector,
        search_query
    ).label("relevance")

    statement = (
        select(DocumentChunk, Document.filename, relevance)
        .join(Document, DocumentChunk.document_id == Document.id)
        .where(
            DocumentChunk.search_vector.op("@@")(search_query),
            Document.is_active.is_(True),
        )
        .order_by(relevance.desc())
        .limit(top_k)
    )

    return db.execute(statement).all()