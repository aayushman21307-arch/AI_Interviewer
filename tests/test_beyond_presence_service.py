from datetime import datetime, timezone

import httpx
import pytest

from services.beyond_presence_service import BeyondPresenceService


def test_status_requires_agent_and_api_key():
    service = BeyondPresenceService()

    assert service.status() == {
        "available": False,
        "message": (
            "Set BEYOND_PRESENCE_AGENT_ID, BEYOND_PRESENCE_API_KEY in .env "
            "to enable video interviews."
        ),
    }


def test_start_session_accepts_agent_url_and_builds_embed_url():
    service = BeyondPresenceService(
        agent_id="https://bey.chat/agent-id?share=1",
        api_key="test-key",
    )

    assert service.start_session() == {
        "ok": True,
        "embed_url": "https://bey.chat/agent-id",
    }


def test_fetch_latest_transcript_selects_completed_agent_session(monkeypatch):
    service = BeyondPresenceService(agent_id="agent-id", api_key="test-key")
    started_after = datetime(2026, 1, 1, tzinfo=timezone.utc)
    conversation = {
        "id": "conversation-id",
        "agent_id": "agent-id",
        "status": {
            "type": "completed",
            "started_at": "2026-01-01T00:01:00Z",
        },
    }
    calls = []

    def fake_get_json(path, params=None):
        calls.append((path, params))
        if path == "/v1/conversations":
            return {
                "data": [
                    {
                        "id": "wrong-agent",
                        "agent_id": "another-agent",
                        "status": conversation["status"],
                    },
                    {
                        "id": "in-progress",
                        "agent_id": "agent-id",
                        "status": {"type": "in_progress", "started_at": "2026-01-01T00:02:00Z"},
                    },
                    conversation,
                ]
            }
        return [{"sender": "ai", "message": "Tell me about your project."}]

    monkeypatch.setattr(service, "_get_json", fake_get_json)

    result = service.fetch_latest_transcript(started_after)

    assert result == (
        conversation,
        [{"sender": "ai", "message": "Tell me about your project."}],
    )
    assert calls == [
        ("/v1/conversations", {"limit": 50}),
        ("/v1/conversations/conversation-id/messages", None),
    ]


def test_fetch_latest_transcript_reports_missing_completed_call(monkeypatch):
    service = BeyondPresenceService(agent_id="agent-id", api_key="test-key")
    monkeypatch.setattr(service, "_get_json", lambda *args, **kwargs: {"data": []})

    with pytest.raises(RuntimeError, match="No completed Beyond Presence conversation"):
        service.fetch_latest_transcript(datetime.now(timezone.utc))


def test_transcript_turns_group_ai_and_user_messages():
    messages = [
        {"sender": "ai", "message": "Tell me about your project."},
        {"sender": "user", "message": "I built a calculator."},
        {"sender": "user", "message": "It supports four operations."},
        {"sender": "ai", "message": "What did you learn?"},
        {"sender": "user", "message": "I learned Python functions."},
    ]

    assert BeyondPresenceService.transcript_turns(messages) == [
        {
            "question": "Tell me about your project.",
            "answer": "I built a calculator. It supports four operations.",
        },
        {
            "question": "What did you learn?",
            "answer": "I learned Python functions.",
        },
    ]


def test_api_requests_use_beyond_presence_auth_header(monkeypatch):
    service = BeyondPresenceService(
        agent_id="agent-id",
        api_key="test-key",
        api_url="https://api.bey.dev/",
    )
    requests = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"data": []}

    def fake_get(url, **kwargs):
        requests.append((url, kwargs))
        return Response()

    monkeypatch.setattr("services.beyond_presence_service.httpx.get", fake_get)

    assert service._get_json("/v1/conversations", params={"limit": 50}) == {
        "data": []
    }
    assert requests[0][0] == "https://api.bey.dev/v1/conversations"
    assert requests[0][1]["headers"] == {"x-api-key": "test-key"}


def test_fetch_latest_transcript_requires_api_key():
    service = BeyondPresenceService(agent_id="agent-id")

    with pytest.raises(RuntimeError, match="BEYOND_PRESENCE_API_KEY"):
        service.fetch_latest_transcript(datetime.now(timezone.utc))


def test_api_errors_are_reported(monkeypatch):
    service = BeyondPresenceService(agent_id="agent-id", api_key="test-key")
    response = httpx.Response(
        401,
        json={"detail": "Invalid API key"},
        request=httpx.Request("GET", "https://api.bey.dev/v1/conversations"),
    )
    monkeypatch.setattr(
        "services.beyond_presence_service.httpx.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(RuntimeError, match="Beyond Presence API returned HTTP 401"):
        service.fetch_latest_transcript(datetime.now(timezone.utc))
