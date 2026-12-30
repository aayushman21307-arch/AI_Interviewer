import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List


@dataclass
class InterviewSession:
    session_id: str
    candidate_name: str
    job_role: str
    interview_mode: str
    resume: Dict[str, Any]
    resume_file_name: str
    questions: List[Dict[str, Any]] = field(default_factory=list)
    transcript_turns: List[Dict[str, Any]] = field(default_factory=list)
    transcript_started_at: str = ""
    transcript_session_id: str = ""
    scorecard: Dict[str, Any] = field(default_factory=dict)
    status: str = "in_progress"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    @classmethod
    def create(
        cls,
        candidate_name: str,
        job_role: str,
        interview_mode: str,
        resume: Dict[str, Any],
        resume_file_name: str,
    ) -> "InterviewSession":
        return cls(
            session_id=str(uuid.uuid4()),
            candidate_name=candidate_name,
            job_role=job_role,
            interview_mode=interview_mode,
            resume=resume,
            resume_file_name=resume_file_name,
        )
