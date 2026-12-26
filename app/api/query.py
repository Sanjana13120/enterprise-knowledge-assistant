from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.query import QueryRequest
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.answer_generation_service import generate_answer

router = APIRouter(prefix="/query", tags=["Query"])


@router.post("/")
def query_documents(
    request: QueryRequest,
    db: Session = Depends(get_db),
):
    retrieved_chunks = retrieve_relevant_chunks(
        db=db,
        query=request.question,
    )

    result = generate_answer(
        question=request.question,
        retrieved_chunks=retrieved_chunks,
    )

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"],
        "context_found": result["context_found"],
    }