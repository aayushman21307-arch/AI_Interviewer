from typing import Any, Dict, Iterable, List

from models.session_models import InterviewSession


WEIGHTS = {
    "Technical knowledge": 30,
    "Relevance and completeness": 25,
    "Communication clarity": 15,
    "Problem-solving": 20,
    "Resume and project understanding": 10,
}


class ScorecardGenerator:
    @staticmethod
    def _average(values: Iterable[float]) -> float:
        values = list(values)
        return round(sum(values) / len(values)) if values else 0

    def generate(self, session: InterviewSession) -> Dict[str, Any]:
        all_questions = session.questions + session.transcript_turns
        evaluations = [q.get("evaluation", {}) for q in all_questions]
        evaluated = [e for e in evaluations if e.get("evaluated")]

        category_sources = {
            "Technical knowledge": [e.get("technical_correctness") for e in evaluated if isinstance(e.get("technical_correctness"), (int, float))],
            "Relevance and completeness": [
                (e.get("relevance", 0) + e.get("completeness", 0)) / 2
                for e in evaluated
                if isinstance(e.get("relevance"), (int, float)) and isinstance(e.get("completeness"), (int, float))
            ],
            "Communication clarity": [e.get("clarity") for e in evaluated if isinstance(e.get("clarity"), (int, float))],
            "Problem-solving": [e.get("problem_solving") for e in evaluated if isinstance(e.get("problem_solving"), (int, float))],
            "Resume and project understanding": [
                e.get("relevance") for e in evaluated
                if isinstance(e.get("relevance"), (int, float))
                and any(
                    word in str(q.get("category", "")).lower()
                    for q in all_questions
                    for word in ("resume", "project")
                )
            ],
        }

        category_scores = []
        weighted_total = 0
        active_weight = 0
        strengths = []
        areas = []
        topics = set()
        for category, weight in WEIGHTS.items():
            values = [v for v in category_sources[category] if isinstance(v, (int, float))]
            if not values:
                category_scores.append({
                    "category": category,
                    "score": None,
                    "explanation": "Not assessed because no valid evaluation was available.",
                    "improvement_suggestions": ["Answer questions in this category more fully."],
                })
                continue
            score = self._average(values)
            weighted_total += score * weight
            active_weight += weight
            suggestions = []
            if score >= 75:
                strengths.append(f"{category}: demonstrated at approximately {score}/100.")
            else:
                areas.append(f"{category}: current practice score is {score}/100.")
                suggestions.append(f"Review and practise {category.lower()} examples.")
                topics.add(category)
            category_scores.append({
                "category": category,
                "score": score,
                "explanation": f"Based on {len(values)} available answer evaluation(s), with evidence from answer content.",
                "improvement_suggestions": suggestions,
            })

        overall = round(weighted_total / active_weight) if active_weight else 0
        if not evaluated:
            overall = 0
            areas.append("No answer evaluations were available.")
        answered = sum(1 for q in all_questions if q.get("answer"))
        overall_summary = (
            f"{session.candidate_name} showed a practice performance score of {overall}/100 "
            f"for the {session.job_role} interview."
        )
        if not strengths:
            strengths.append("You completed a practice interview and provided an evidence trail for feedback.")
        if not topics:
            topics.update({"Mock interview practice", "Role-specific fundamentals"})

        return {
            "candidate_name": session.candidate_name,
            "job_role": session.job_role,
            "interview_date": session.created_at,
            "interview_mode": session.interview_mode,
            "questions_answered": answered,
            "transcript": session.transcript_turns,
            "overall_score": overall,
            "category_scores": category_scores,
            "strengths": strengths,
            "areas_to_improve": areas,
            "suggested_topics": sorted(topics),
            "overall_summary": overall_summary,
            "disclaimer": "This is an AI practice estimate for learning purposes, not a hiring prediction.",
            "scoring_weights": WEIGHTS,
        }
