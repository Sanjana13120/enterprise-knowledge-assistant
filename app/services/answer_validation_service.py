
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import httpx

from app.services.llm_service import get_llm


def validate_answer(answer: str, context: str) -> bool:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are an answer evidence validator.

                Determine whether every factual claim in the
                proposed answer is supported by the provided context.

                Rules:
                1. Use only the provided context as evidence.
                2. Do not use external knowledge.
                3. Return YES only if all factual claims are supported.
                4. Return NO if any factual claim is unsupported,
                   invented, or contradicts the context.
                5. Return only YES or NO.
                """
            ),
            (
                "human",
                """
                Context:
                {context}

                Proposed answer:
                {answer}
                """
            ),
        ]
    )

    chain = (prompt | get_llm() | StrOutputParser()).with_retry(retry_if_exception_type=(httpx.TimeoutException, httpx.ConnectError), stop_after_attempt=3, wait_exponential_jitter=True)

    result = chain.invoke(
        {
            "context": context,
            "answer": answer,
        }
    )

    return result.strip().upper() == "YES"
