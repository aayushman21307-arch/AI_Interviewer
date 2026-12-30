from modules.question_generator import QuestionGenerator
from services.groq_service import GroqService


def test_fallback_questions_are_role_and_resume_aware():
    generator = QuestionGenerator(GroqService(api_key="", model="test"))
    summary = {"skills": ["Python", "SQL"], "projects": ["Inventory dashboard"]}
    questions = generator.generate("Python Developer", summary, "Intermediate", 5)
    assert len(questions) == 5
    assert all(q["question"] for q in questions)
    assert "Python" in questions[1]["question"]
    assert "Inventory dashboard" in questions[2]["question"]
