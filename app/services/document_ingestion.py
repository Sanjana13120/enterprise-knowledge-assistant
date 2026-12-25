from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.embedding_service import generate_embeddings


def extract_text_from_pdf(file_path: Path):
    reader = PdfReader(str(file_path))

    pages = []

    for page_number, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""

        document = Document(
            page_content=page_text,
            metadata={
                "source": str(file_path),
                "page": page_number,
                "page_label": str(page_number + 1),
                "total_pages": len(reader.pages),
            },
        )

        pages.append(document)

    return pages


def split_documents(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    chunks = splitter.split_documents(pages)

    return chunks


def process_pdf(file_path: Path):
    pages = extract_text_from_pdf(file_path)
    chunks = split_documents(pages)

    texts =  [chunk.page_content for chunk in chunks]
    embeddings =  generate_embeddings(texts)

    return chunks, embeddings
