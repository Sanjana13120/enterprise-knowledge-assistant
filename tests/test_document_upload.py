from fastapi.testclient import TestClient
from pathlib import Path
from unittest.mock import patch

from app.main import app

def test_upload_cleanup_when_processing_fails(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    with patch(
        "app.api.documents.process_pdf",
        side_effect=RuntimeError("Simulated PDF processing failure"),
    ):
        test_client = TestClient(app, raise_server_exceptions=False)

        response = test_client.post(
            "/documents/upload",
            files={
                "file": (
                    "failure_test.pdf",
                    b"%PDF-test-content",
                    "application/pdf",
                )
            },
        )

    assert response.status_code == 500
    assert list(upload_dir.iterdir()) == []