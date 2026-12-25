from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.retrieval_service import retrieve_relevant_chunks
from app.schemas.query import QueryRequest

router = APIRouter(prefix="/query", tags= ["Query"])

@router.post("/")
def query_documents(request: QueryRequest, db: Session = Depends(get_db)):
    results = retrieve_relevant_chunks(db=db, query=request.question)

    return {
    "question": request.question,
    "results": [
        {
            "chunk_id": chunk.id,
            "content": chunk.chunk_text,
            "source": filename,
            "page_number": chunk.page_number,
            "distance": float(distance),
        }
        for chunk, filename, distance in results
    ],
    }