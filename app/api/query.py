from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import httpx
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_db
from app.schemas.query import QueryRequest
from app.services.retrieval_service import retrieve_relevant_chunks
from app.services.answer_generation_service import generate_answer



router = APIRouter(prefix="/query", tags=["Query"])


@router.post("/")
def query_documents(request: QueryRequest, db: Session = Depends(get_db)):
    try:
        retrieved_chunks = retrieve_relevant_chunks(
            db=db,
            query=request.question,
        )

        result = generate_answer(
            question=request.question,
            retrieved_chunks=retrieved_chunks,
        )

    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long to respond. Please try again later.",
        ) from exc

    except (SQLAlchemyError, httpx.RequestError) as exc:
        raise HTTPException(
            status_code=503,
            detail="A required service is temporarily unavailable. Please try again later.",
        ) from exc

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"],
        "context_found": result["context_found"],
    }