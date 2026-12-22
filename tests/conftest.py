import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "apps" / "api"))

from app.main import create_app  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    app = create_app(db_path=tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client


def webhook_payload(**overrides):
    payload = {
        "event": "message.received",
        "message_id": "msg-1",
        "conversation_id": "conv-1",
        "channel": "easychat",
        "sender": {"id": "user-sintetico-1", "name": "Usuário Sintético"},
        "text": "não emite nota, dá rejeição",
        "attachments": [],
        "timestamp": "2026-12-22T12:00:00Z",
    }
    payload.update(overrides)
    return payload
