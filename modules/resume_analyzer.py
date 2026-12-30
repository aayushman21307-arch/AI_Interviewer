import re
from typing import Any, Dict

from services.groq_service import GroqService


class ResumeAnalyzer:
    def __init__(self, groq: GroqService):
        self.groq = groq

    @staticmethod
    def fallback(text: str) -> Dict[str, Any]:
        known_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "React", "Node.js",
            "SQL", "PostgreSQL", "MySQL", "MongoDB", "Django", "FastAPI",
            "Flask", "Git", "Docker", "AWS", "Azure", "Machine Learning",
            "HTML", "CSS", "REST", "Linux",
        ]
        lower = text.lower()
        skills = [skill for skill in known_skills if skill.lower() in lower]
        lines = [line.strip(" -*\t") for line in text.splitlines() if len(line.strip()) > 20]
        return {
            "candidate_name": None,
            "education": [line for line in lines if re.search(r"\b(university|college|bachelor|master|degree|b\.?tech|b\.?e\.?)\b", line, re.I)][:5],
            "skills": skills,
            "experience": [line for line in lines if re.search(r"\b(intern|experience|developer|engineer|analyst)\b", line, re.I)][:5],
            "projects": [line for line in lines if re.search(r"\b(project|built|developed|created|implemented)\b", line, re.I)][:5],
            "certifications": [line for line in lines if re.search(r"\b(certif|certification|course)\b", line, re.I)][:5],
            "tools": [skill for skill in known_skills if skill.lower() in lower],
            "achievements": [line for line in lines if re.search(r"\b(achieved|improved|reduced|increased|awarded|won)\b", line, re.I)][:5],
            "missing": ["Detailed review unavailable because Groq API is not configured."],
            "inferences": [],
        }

    def analyze(self, resume_text: str, job_role: str) -> Dict[str, Any]:
        if not self.groq.configured():
            return self.fallback(resume_text)
        try:
            result = self.groq.complete_json(
                "resume_analysis.txt",
                {"JOB_ROLE": job_role, "RESUME_TEXT": resume_text[:18000]},
            )
        except RuntimeError:
            raise
        required = ["candidate_name", "education", "skills", "experience", "projects",
                    "certifications", "tools", "achievements", "missing", "inferences"]
        if not isinstance(result, dict):
            raise RuntimeError("Resume analysis returned an invalid JSON structure.")
        for key in required:
            if key not in result:
                result[key] = [] if key not in ("candidate_name",) else None
        return result
