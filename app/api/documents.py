from fastapi import APIRouter, UploadFile, HTTPException, File, Depends
from pathlib import Path
from uuid import uuid4
from app.services.document_ingestion import process_pdf

from app.db.session import get_db
from sqlalchemy.orm import Session
from app.repositories.document_repository import save_document_with_chunks

router = APIRouter(prefix="/documents", tags= ["Documents"])

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    MAX_FILE_SIZE = 10*1024*1024

    file_content = await file.read()

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File size exceeds the 10 MB limit")

    if not file_content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    await file.seek(0)

    UPLOAD_DIR = Path("uploads")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4()}.pdf"
    file_path = UPLOAD_DIR / stored_filename

    with file_path.open("wb") as buffer:
        buffer.write(file_content)

    try:
        chunks, embeddings = process_pdf(file_path)

        result = save_document_with_chunks(
            db=db,
            filename=file.filename,
            stored_filename=stored_filename,
            chunks=chunks,
            embeddings= embeddings
        )

    except Exception:
        file_path.unlink(missing_ok=True)
        raise

    return {
        "message": "PDF uploaded and saved successfully",
        "filename": file.filename,
        "stored_filename": stored_filename,
        "document_id": result["document_id"],
        "total_chunks": result["total_chunks"],
        "total_pages": len(set(chunk.metadata["page"] for chunk in chunks)),
    }