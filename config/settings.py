import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str
    beyond_presence_api_key: str
    beyond_presence_api_url: str
    beyond_presence_agent_id: str
    max_upload_bytes: int
    interview_question_count: int
    interview_duration_minutes: int
    request_timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> "Settings":
        max_mb = int(os.getenv("MAX_UPLOAD_MB", "5"))
        question_count = int(os.getenv("INTERVIEW_QUESTION_COUNT", "5"))
        duration = int(os.getenv("INTERVIEW_DURATION_MINUTES", "20"))
        return cls(
            groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
            groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            beyond_presence_api_key=os.getenv(
                "BEYOND_PRESENCE_API_KEY", ""
            ).strip(),
            beyond_presence_api_url=os.getenv(
                "BEYOND_PRESENCE_API_URL", "https://api.bey.dev"
            ).strip(),
            beyond_presence_agent_id=os.getenv(
                "BEYOND_PRESENCE_AGENT_ID", ""
            ).strip(),
            max_upload_bytes=max_mb * 1024 * 1024,
            interview_question_count=max(3, min(question_count, 10)),
            interview_duration_minutes=max(5, duration),
        )
