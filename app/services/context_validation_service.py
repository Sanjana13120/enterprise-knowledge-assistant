import httpx
from app.services.llm_service import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def validate_context(question: str, retrieved_chunks: list) -> bool:
    if not retrieved_chunks:
        return False

    context = "\n\n".join(
        chunk.chunk_text
        for chunk, filename, distance in retrieved_chunks
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a context relevance evaluator.

                Determine whether the provided context contains
                information relevant to answering the question.

                Rules:
                1. Use only the provided context.
                2. Do not use external knowledge.
                3. Return YES if the context contains information
                   that directly helps answer the question.
                4. Return NO if the context is unrelated or
                   insufficient to answer the question.
                5. Return only YES or NO.
                """
            ),
            (
                "human",
                """
                Question: {question}

                Context:
                {context}
                """
            ),
        ]
    )

    chain = (prompt | get_llm() | StrOutputParser()).with_retry(retry_if_exception_type=(httpx.TimeoutException, httpx.ConnectError),stop_after_attempt=3,wait_exponential_jitter=True)

    result = chain.invoke(
        {
            "question": question,
            "context": context,
        }
    )

    return result.strip().upper() == "YES"
