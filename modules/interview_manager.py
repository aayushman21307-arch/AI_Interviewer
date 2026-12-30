from typing import Any, Dict, Optional

from models.session_models import InterviewSession


class InterviewManager:
    @staticmethod
    def current_index(session: InterviewSession) -> int:
        return sum(1 for question in session.questions if question.get("answer"))

    @staticmethod
    def record_answer(session: InterviewSession, answer: str, evaluation: Dict[str, Any]) -> None:
        index = InterviewManager.current_index(session)
        if index >= len(session.questions):
            return
        question = session.questions[index]
        question["answer"] = answer
        question["evaluation"] = evaluation
