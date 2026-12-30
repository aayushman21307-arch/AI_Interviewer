from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import httpx


class BeyondPresenceService:
    def __init__(
        self,
        agent_id: str = "",
        api_key: str = "",
        api_url: str = "https://api.bey.dev",
        timeout: float = 30,
    ):
        normalized_agent_id = agent_id.strip().strip("/")
        if "bey.chat/" in normalized_agent_id:
            normalized_agent_id = (
                normalized_agent_id.split("bey.chat/", 1)[1]
                .split("?", 1)[0]
                .strip("/")
            )
        self.agent_id = normalized_agent_id
        self.api_key = api_key.strip()
        self.api_url = api_url.strip().rstrip("/")
        self.timeout = timeout

    def status(self) -> Dict[str, object]:
        missing = []
        if not self.agent_id:
            missing.append("BEYOND_PRESENCE_AGENT_ID")
        if not self.api_key:
            missing.append("BEYOND_PRESENCE_API_KEY")
        return {
            "available": not missing,
            "message": (
                "Beyond Presence is configured."
                if not missing
                else f"Set {', '.join(missing)} in .env to enable video interviews."
            ),
        }

    def start_session(self) -> Dict[str, object]:
        status = self.status()
        if not status["available"]:
            return {"ok": False, "message": str(status["message"])}
        return {
            "ok": True,
            "embed_url": f"https://bey.chat/{quote(self.agent_id, safe='')}",
        }

    def fetch_latest_transcript(
        self,
        started_after: datetime,
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        if not self.api_key:
            raise RuntimeError(
                "Beyond Presence API key is not configured. "
                "Set BEYOND_PRESENCE_API_KEY in .env."
            )
        if not self.agent_id:
            raise RuntimeError("Beyond Presence agent ID is not configured.")

        conversations = self._get_json("/v1/conversations", params={"limit": 50})
        if (
            not isinstance(conversations, dict)
            or not isinstance(conversations.get("data"), list)
        ):
            raise RuntimeError(
                "Beyond Presence returned an invalid conversations response."
            )

        started_after_utc = self._as_utc(started_after)
        matching: List[Tuple[datetime, Dict[str, Any]]] = []
        for conversation in conversations["data"]:
            if not isinstance(conversation, dict):
                continue
            status = conversation.get("status")
            if (
                conversation.get("agent_id") != self.agent_id
                or not isinstance(status, dict)
                or status.get("type") != "completed"
            ):
                continue

            started_at = status.get("started_at")
            if not isinstance(started_at, str):
                continue
            try:
                started_at_utc = self._as_utc(
                    datetime.fromisoformat(started_at.replace("Z", "+00:00"))
                )
            except ValueError:
                continue
            if started_at_utc >= started_after_utc:
                matching.append((started_at_utc, conversation))

        if not matching:
            raise RuntimeError(
                "No completed Beyond Presence conversation was found for this "
                "interview yet. End the avatar call, wait a few seconds, and retry."
            )

        _, conversation = min(matching, key=lambda item: item[0])
        conversation_id = conversation.get("id")
        if not isinstance(conversation_id, str) or not conversation_id:
            raise RuntimeError(
                "Beyond Presence returned a conversation without an ID."
            )

        messages = self._get_json(
            f"/v1/conversations/{quote(conversation_id, safe='')}/messages"
        )
        if not isinstance(messages, list):
            raise RuntimeError(
                "Beyond Presence returned an invalid transcript response."
            )
        return conversation, messages

    @staticmethod
    def transcript_turns(messages: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        turns: List[Dict[str, str]] = []
        agent_messages: List[str] = []
        user_messages: List[str] = []

        def append_turn() -> None:
            if agent_messages and user_messages:
                turns.append({
                    "question": " ".join(agent_messages),
                    "answer": " ".join(user_messages),
                })
            agent_messages.clear()
            user_messages.clear()

        for message in messages:
            if not isinstance(message, dict):
                continue
            sender = message.get("sender")
            text = message.get("message")
            if not isinstance(text, str) or not text.strip():
                continue
            if sender == "ai":
                if user_messages:
                    append_turn()
                agent_messages.append(text.strip())
            elif sender == "user":
                user_messages.append(text.strip())

        append_turn()
        return turns

    @staticmethod
    def _as_utc(value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    def _get_json(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        try:
            response = httpx.get(
                f"{self.api_url}{path}",
                headers={"x-api-key": self.api_key},
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            try:
                detail = exc.response.json().get("detail", "")
            except (ValueError, AttributeError):
                detail = ""
            if detail:
                raise RuntimeError(
                    f"Beyond Presence API returned HTTP "
                    f"{exc.response.status_code}: {detail}"
                ) from exc
            raise RuntimeError(
                f"Beyond Presence API returned HTTP {exc.response.status_code}."
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(
                f"Could not reach Beyond Presence API: {exc}"
            ) from exc

        try:
            return response.json()
        except ValueError as exc:
            raise RuntimeError(
                "Beyond Presence API returned invalid JSON."
            ) from exc
