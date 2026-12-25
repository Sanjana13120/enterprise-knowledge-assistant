from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk


def search_similar_chunks(db: Session, query_embedding: list[float], top_k: int = 5):
    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")
    statement = (
        select(DocumentChunk, Document.filename, distance).join(Document, DocumentChunk.document_id == Document.id).where(DocumentChunk.embedding.is_not(None), Document.is_active.is_(True)).order_by(distance).limit(top_k)
    )

    return db.execute(statement).all()