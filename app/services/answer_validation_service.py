import httpx

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.services.llm_service import get_llm


def validate_answer(answer: str, context: str) -> bool:

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a factual consistency validator.

            Your task is to determine whether the proposed answer
            is supported by the provided documentation.

            Validation rules:

            1. Compare the meaning, not the exact wording.
            2. Accept paraphrased statements with equivalent meaning.
            3. Accept answers that summarize the documentation.
            4. Reject facts that contradict the documentation.
            5. Reject additional facts that are not supported
               by the documentation.
            6. Use only the provided documentation as evidence.

            Examples:

            Context: The presented token is no longer valid.
            Answer: The token has expired and is invalid.
            Output: YES

            Context: The presented token is no longer valid.
            Answer: The token is valid.
            Output: NO

            Context: Obtain a fresh token when the access token
            has expired.
            Answer: Request a new token after expiration.
            Output: YES

            Return only YES or NO.
            """
        ),
        (
            "human",
            """
            Documentation:
            {context}

            Proposed answer:
            {answer}

            Is the proposed answer factually supported
            by the documentation?
            """
        ),
    ])

    chain = (
        prompt | get_llm() | StrOutputParser()
    ).with_retry(
        retry_if_exception_type=(
            httpx.TimeoutException,
            httpx.ConnectError,
        ),
        stop_after_attempt=3,
        wait_exponential_jitter=True,
    )

    result = chain.invoke({
        "context": context,
        "answer": answer,
    })

    return result.strip().upper() == "YES"