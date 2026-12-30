from models.session_models import InterviewSession
from modules.scorecard_generator import ScorecardGenerator


def test_scorecard_associates_answers_and_uses_weights():
    session = InterviewSession.create(
        candidate_name="Asha",
        job_role="Python Developer",
        interview_mode="text",
        resume={"skills": ["Python"]},
        resume_file_name="asha.pdf",
    )
    session.questions = [{
        "question_id": "q1",
        "category": "resume",
        "question": "Explain your Python project.",
        "answer": "I built a Python dashboard.",
        "follow_ups": [],
        "evaluation": {
            "evaluated": True,
            "relevance": 80,
            "technical_correctness": 70,
            "clarity": 75,
            "completeness": 65,
            "problem_solving": 60,
            "explanation": "Clear evidence.",
        },
    }]
    result = ScorecardGenerator().generate(session)
    assert result["candidate_name"] == "Asha"
    assert result["job_role"] == "Python Developer"
    assert result["questions_answered"] == 1
    assert result["overall_score"] > 0
    assert result["scoring_weights"]["Technical knowledge"] == 30


def test_scorecard_includes_evaluated_video_transcript_answers():
    session = InterviewSession.create(
        candidate_name="Asha",
        job_role="Python Developer",
        interview_mode="video",
        resume={"skills": ["Python"]},
        resume_file_name="asha.pdf",
    )
    session.transcript_turns = [{
        "question": "Tell me about your Python project.",
        "answer": "I built a calculator using Python functions.",
        "category": "Beyond Presence interview",
        "evaluation": {
            "evaluated": True,
            "relevance": 80,
            "technical_correctness": 70,
            "clarity": 75,
            "completeness": 65,
            "problem_solving": 60,
            "explanation": "Clear evidence.",
        },
    }]

    result = ScorecardGenerator().generate(session)

    assert result["questions_answered"] == 1
    assert result["overall_score"] > 0
    assert result["transcript"] == session.transcript_turns
