from __future__ import annotations

"""Heuristic interview and resume helpers for the Job Hunter app.

These utilities intentionally avoid external AI calls. They generate
structured prompts and ideas that can later be upgraded to use real
LLM-backed suggestions while keeping the same interface.
"""

from typing import List

from .job_parsing import extract_keywords


def generate_interview_questions(job_text: str, max_questions: int = 10) -> List[str]:
    """Create practice interview questions based on JD keywords and soft skills."""
    keywords = [w for w, _ in extract_keywords(job_text, top_n=20)]

    questions: List[str] = []
    if keywords:
        k_main = ", ".join(keywords[:5])
        questions.append(
            f"Walk me through a project where you used {k_main}."
        )

    questions.extend(
        [
            "Tell me about a time you had to learn a new tool or technology quickly for a project.",
            "Describe a challenging problem you faced in your studies or work and how you approached solving it.",
            "How do you typically plan and organize your work when you have multiple deadlines?",
            "Give an example of a time you received critical feedback and how you responded.",
        ]
    )

    if keywords:
        questions.append(
            "Looking at this job description, which 2–3 requirements do you think you are strongest in, and why?"
        )

    return questions[:max_questions]
def suggest_resume_bullets(job_text: str, profile_text: str, max_bullets: int = 8) -> List[str]:
    """Suggest high-level resume or talking-point ideas aligned with the JD."""
    keywords = [w for w, _ in extract_keywords(job_text, top_n=15)]
    bullets: List[str] = []

    if keywords:
        bullets.append(
            "Quantified bullet about using "
            f"{', '.join(keywords[:3])} to deliver a specific result."
        )
        bullets.append(
            "Example: 'Used "
            f"{keywords[0] if keywords else 'Python'} "
            "to analyse X data, improving Y metric by Z%.'"
        )

    if profile_text.strip():
        bullets.append(
            "Turn one of your past projects into a STAR-format bullet "
            "(Situation, Task, Action, Result)."
        )
        bullets.append(
            "Highlight how your existing projects relate to the main tools or domains "
            "in this job description."
        )

    bullets.append(
        "Add one bullet about collaborating with others (teamwork, communication, or cross-functional work)."
    )
    bullets.append(
        "Add one bullet about dealing with ambiguity or an open-ended problem."
    )

    return bullets[:max_bullets]

