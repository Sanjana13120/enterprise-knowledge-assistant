from langchain_core.output_parsers import StrOutputParser
import httpx

from app.services.llm_service import get_llm
from app.services.prompt_service import get_answer_prompt
from app.services.context_validation_service import validate_context
from app.services.answer_validation_service import validate_answer


INSUFFICIENT_CONTEXT_MESSAGE = (
    "I couldn't find sufficient information in the available documentation "
    "to answer your question. Please rephrase your question or contact "
    "the relevant support team."
)


def generate_answer(question: str, retrieved_chunks: list):
    if not validate_context(question, retrieved_chunks):
        return {
            "answer": INSUFFICIENT_CONTEXT_MESSAGE,
            "sources": [],
            "context_found": False,
        }

    context_parts = []
    sources = []

    for chunk, filename, distance in retrieved_chunks:
        context_parts.append(
            f"Source: {filename}\n"
            f"Page: {chunk.page_number}\n"
            f"Content: {chunk.chunk_text}"
        )

        sources.append({
            "filename": filename,
            "page_number": chunk.page_number,
            "chunk_id": chunk.id,
        })

    context = "\n\n".join(context_parts)

    prompt = get_answer_prompt()
    llm = get_llm()

    chain = (prompt | llm | StrOutputParser()).with_retry(retry_if_exception_type=(httpx.TimeoutException, httpx.ConnectError), stop_after_attempt=3, wait_exponential_jitter=True)

    answer = chain.invoke({
        "context": context,
        "question": question,
    })

    if not validate_answer(answer, context):
        return {
            "answer": INSUFFICIENT_CONTEXT_MESSAGE,
            "sources": [],
            "context_found": True,
        }

    return {
        "answer": answer,
        "sources": sources,
        "context_found": True
    }