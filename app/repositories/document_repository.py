from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk

def save_document_with_chunks(db: Session, filename: str, stored_filename: str, chunks: list, embeddings = list[list[float]]):
    try:
        document = Document(
            logical_document_id=stored_filename,
            filename=filename,
            version=1,
            is_active=True,
            file_type="pdf",
        )

        db.add(document)
        db.flush()

        document_chunks = []

        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=True)):
            document_chunk = DocumentChunk(
                document_id=document.id,
                chunk_index=index,
                chunk_text=chunk.page_content,
                page_number=int(chunk.metadata["page"]) + 1,
                embedding = embedding
            )
            document_chunks.append(document_chunk)

        db.add_all(document_chunks)
        db.commit()

        return {
            "document_id": document.id,
            "total_chunks": len(document_chunks),
        }

    except Exception:
        db.rollback()
        raise