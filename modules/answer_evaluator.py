import json
import re
from typing import Any, Dict

from services.groq_service import GroqService


class AnswerEvaluator:
    def __init__(self, groq: GroqService):
        self.groq = groq

    @staticmethod
    def fallback(answer: str, category: str) -> Dict[str, Any]:
        length = len(answer.strip())
        structure_bonus = 10 if any(mark in answer.lower() for mark in ("first", "because", "example", "result")) else 0
        base = 25 if length >= 40 else 15
        score = min(80, base + min(length // 25, 35) + structure_bonus)
        return {
            "relevance": min(100, score),
            "technical_correctness": min(100, score),
            "clarity": min(100, score + 5),
            "completeness": min(100, score - 5),
            "problem_solving": min(100, score),
            "explanation": "This is a local fallback estimate because Groq is not configured.",
            "evidence": answer[:240],
            "evaluated": True,
            "category_hint": category,
        }

    def evaluate(
        self,
        question: str,
        answer: str,
        role: str,
        resume_summary: Dict[str, Any],
        category: str,
    ) -> Dict[str, Any]:
        if not self.groq.configured():
            return self.fallback(answer, category)
        try:
            result = self.groq.complete_json(
                "answer_evaluation.txt",
                {
                    "QUESTION": question,
                    "ANSWER": answer,
                    "JOB_ROLE": role,
                    "CATEGORY": category,
                    "RESUME_SUMMARY": json.dumps(resume_summary, ensure_ascii=False),
                },
            )
        except RuntimeError:
            return {
                "evaluated": False,
                "explanation": "Evaluation was unavailable due to an AI provider error.",
                "evidence": "",
            }
        required_dimensions = ["relevance", "technical_correctness", "clarity", "completeness", "problem_solving"]
        valid = isinstance(result, dict)
        if valid:
            for key in required_dimensions:
                value = result.get(key)
                if not isinstance(value, (int, float)) or not 0 <= value <= 100:
                    valid = False
            if not isinstance(result.get("explanation"), str):
                valid = False
        if not valid:
            return {
                "evaluated": False,
                "explanation": "Evaluation output was invalid and was not scored.",
                "evidence": "",
            }
        result["evaluated"] = True
        result.setdefault("evidence", answer[:240])
        return result
