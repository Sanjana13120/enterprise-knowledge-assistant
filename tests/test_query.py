
import httpx
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app


client = TestClient(app)


def test_query_success():
    with patch(
        "app.api.query.retrieve_relevant_chunks",
        return_value=[("dummy_chunk", "sample.pdf", 0.5)],
    ), patch(
        "app.api.query.generate_answer",
        return_value={
            "answer": "The token expires after its validity period.",
            "sources": [
                {
                    "filename": "sample.pdf",
                    "page_number": 1,
                    "chunk_id": 1,
                }
            ],
            "context_found": True,
        },
    ):
        response = client.post(
            "/query/",
            json={"question": "What is token expiry?"},
        )

    assert response.status_code == 200
    assert response.json()["context_found"] is True
    assert response.json()["answer"] == (
        "The token expires after its validity period."
    )
    assert len(response.json()["sources"]) == 1


def test_query_without_relevant_documents():
    with patch(
        "app.api.query.retrieve_relevant_chunks",
        return_value=[],
    ), patch(
        "app.api.query.generate_answer",
        return_value={
            "answer": "I couldn't find sufficient information.",
            "sources": [],
            "context_found": False,
        },
    ):
        response = client.post(
            "/query/",
            json={"question": "What is token expiry?"},
        )

    assert response.status_code == 200
    assert response.json()["context_found"] is False
    assert response.json()["sources"] == []


def test_query_timeout():
    with patch(
        "app.api.query.retrieve_relevant_chunks",
        side_effect=httpx.TimeoutException("AI service timeout"),
    ):
        response = client.post(
            "/query/",
            json={"question": "What is token expiry?"},
        )

    assert response.status_code == 504


def test_query_service_unavailable():
    with patch(
        "app.api.query.retrieve_relevant_chunks",
        side_effect=httpx.ConnectError("Service unavailable"),
    ):
        response = client.post(
            "/query/",
            json={"question": "What is token expiry?"},
        )

    assert response.status_code == 503
