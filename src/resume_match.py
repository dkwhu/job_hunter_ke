"""Resume / job matching using Google Gemini (free tier-friendly).

Set GOOGLE_API_KEY in your environment before running the app.
This uses the 'gemini-1.5-flash' model via the google-generativeai SDK.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import List

import google.generativeai as genai


@dataclass
class ResumeMatchResult:
    match_percentage: int
    advantages: List[str]
    disadvantages: List[str]
    improved_resume: str


def _build_model(system_instruction: str) -> genai.GenerativeModel:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Please set it in your environment."
        )
    genai.configure(api_key=api_key)
    # Gemini 2.5 Flash (standard generateContent; Native Audio Dialog is Live-only).
    return genai.GenerativeModel(
        "gemini-2.5-flash",
        system_instruction=system_instruction,
    )


def quick_gemini_health_check() -> str:
    """Lightweight check to verify Gemini model is reachable.

    Returns a short string if successful, or raises RuntimeError with details.
    """
    model = _build_model("You answer with a single short sentence.")
    try:
        resp = model.generate_content("Say 'ok' if you received this.")
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Gemini health check failed: {exc}") from exc
    return (resp.text or "").strip()


def evaluate_and_improve_resume(job_text: str, resume_text: str) -> ResumeMatchResult:
    """Call Gemini to score and lightly rewrite a resume for a specific job.

    The model is instructed NOT to fabricate experience or add unrelated
    technologies: it may only rephrase and re-order existing content to
    better match the job description.
    """
    if not job_text.strip():
        raise RuntimeError("Job description is empty.")
    if not resume_text.strip():
        raise RuntimeError("Resume text is empty.")

    system_prompt = (
        "You are a cautious career assistant. You evaluate how well a resume "
        "matches a specific job description and then rewrite the resume ONLY "
        "by reordering, re-grouping, and rephrasing existing experience and "
        "skills. You must NOT fabricate projects, employers, dates, or skills "
        "that are not clearly present in the original resume."
    )

    user_prompt = f"""
You are given:
- JOB DESCRIPTION:
{job_text}

- ORIGINAL RESUME:
{resume_text}

Tasks:
1. Estimate how well this resume matches the job as a percentage from 0 to 100.
2. List up to 3 concrete advantages (areas where the candidate matches the job well).
3. List up to 3 concrete disadvantages or gaps (only if truly supported by the text).
4. Produce an improved version of the resume that is more aligned with the job, but:
   - Do NOT fabricate or invent experience, employers, degrees, dates, or technologies.
   - You may only rephrase, re-order sections, and emphasize or de-emphasize information
     that is already in the original resume.

Respond in valid JSON with this structure:
{{
  "match_percentage": <integer between 0 and 100>,
  "advantages": [<string>, ...],      // up to 3 items
  "disadvantages": [<string>, ...],   // up to 3 items, can be empty
  "improved_resume": "<full rewritten resume as plain text>"
}}
"""

    model = _build_model(system_prompt)

    try:
        response = model.generate_content(user_prompt)
    except Exception as exc:
        raise RuntimeError(f"Gemini API call failed: {exc}") from exc

    text = response.text or "{}"
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini response was not valid JSON.") from exc

    match_percentage = int(data.get("match_percentage", 0))
    match_percentage = max(0, min(100, match_percentage))

    advantages = [str(a).strip() for a in data.get("advantages", []) if str(a).strip()]
    disadvantages = [
        str(d).strip() for d in data.get("disadvantages", []) if str(d).strip()
    ]
    improved_resume = str(data.get("improved_resume", "")).strip()

    return ResumeMatchResult(
        match_percentage=match_percentage,
        advantages=advantages,
        disadvantages=disadvantages,
        improved_resume=improved_resume or resume_text,
    )
