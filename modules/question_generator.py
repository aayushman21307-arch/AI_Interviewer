import json
from typing import Any, Dict, List

from services.groq_service import GroqService


class QuestionGenerator:
    def __init__(self, groq: GroqService):
        self.groq = groq

    @staticmethod
    def fallback(role: str, resume_summary: Dict[str, Any], difficulty: str, count: int) -> List[Dict[str, Any]]:
        skills = resume_summary.get("skills") or []
        projects = resume_summary.get("projects") or []
        skill_text = ", ".join(skills[:3]) if skills else "the core concepts for this role"
        project_text = projects[0][:120] if projects else "a project you have completed"
        prompts = [
            ("Introduction and background", f"Please introduce yourself and explain why you are preparing for a {role} role."),
            ("Resume-based", f"How do your skills in {skill_text} prepare you for this role?"),
            ("Project-based", f"Walk me through {project_text}. What was your contribution and the outcome?"),
            ("Role-specific technical", f"What are two important concepts or tools used in {role}, and how would you apply them?"),
            ("Problem-solving", f"Describe a technical problem you solved. Explain how you identified, evaluated, and addressed it."),
            ("Behavioural", f"Tell me about a time you had to learn a new technology or adapt to a difficult change."),
            ("Role-specific technical", f"What are the strengths and limitations of an approach commonly used in {role}?"),
            ("Problem-solving", "How would you structure a solution when requirements are incomplete or ambiguous?"),
            ("Resume-based", f"Which of your resume experiences is most relevant to {role}, and why?"),
            ("Behavioural", "How do you prioritize work when several tasks have different deadlines and importance?"),
        ]
        return [
            {
                "question_id": f"q{i + 1}",
                "category": category,
                "question": question,
                "answer": "",
                "follow_ups": [],
                "evaluation": {},
                "evidence": "",
            }
            for i, (category, question) in enumerate(prompts[:count])
        ]

    def generate(
        self,
        role: str,
        resume_summary: Dict[str, Any],
        difficulty: str,
        count: int,
    ) -> List[Dict[str, Any]]:
        if not self.groq.configured():
            return self.fallback(role, resume_summary, difficulty, count)
        result = self.groq.complete_json(
            "question_generation.txt",
            {
                "JOB_ROLE": role,
                "RESUME_SUMMARY": json.dumps(resume_summary, ensure_ascii=False),
                "DIFFICULTY": difficulty,
                "QUESTION_COUNT": str(count),
            },
        )
        questions = result.get("questions") if isinstance(result, dict) else None
        if not isinstance(questions, list) or not questions:
            raise RuntimeError("Question generation returned no usable questions.")
        normalized = []
        for i, item in enumerate(questions[:count]):
            if not isinstance(item, dict) or not str(item.get("question", "")).strip():
                continue
            normalized.append({
                "question_id": str(item.get("question_id") or f"q{i + 1}"),
                "category": str(item.get("category") or "General"),
                "question": str(item["question"]).strip(),
                "answer": "",
                "follow_ups": [],
                "evaluation": {},
                "evidence": str(item.get("evidence") or ""),
            })
        if not normalized:
            raise RuntimeError("Question generation returned malformed questions.")
        return normalized
