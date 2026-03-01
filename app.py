"""Streamlit UI for the Job Hunter starter app.

The goal is to keep this file focused on layout / interaction only.
Core logic (parsing, storage, heuristics) lives in the `src` package.
"""

import textwrap
from pathlib import Path

import streamlit as st

from src.job_parsing import extract_keywords, summarize_job
from src.ai_helpers import (
    generate_interview_questions,
    suggest_resume_bullets,
)
from src.tracking_store import (
    load_applications,
    save_application,
)


def configure_page() -> None:
    """Set global Streamlit page configuration such as title and layout."""
    st.set_page_config(
        page_title="Job Hunter – Starter",
        page_icon="🔍",
        layout="wide",
    )


def render_header() -> None:
    """Render the main page title and high-level description."""
    st.title("Job Hunter – Starter")
    st.caption(
        "A simple assistant to organize job applications, "
        "analyze job descriptions, and prepare for interviews."
    )


def view_applications() -> None:
    """Render the applications page and handle saving new entries."""
    st.subheader("Track your applications")

    with st.form("add_application"):
        col1, col2 = st.columns(2)
        with col1:
            role = st.text_input("Role / Title", placeholder="Data Analyst")
            company = st.text_input("Company", placeholder="Acme Corp")
            location = st.text_input("Location", placeholder="Remote / City")
        with col2:
            status = st.selectbox(
                "Status",
                [
                    "Interested",
                    "Applied",
                    "Interviewing",
                    "Offer",
                    "Rejected",
                ],
                index=0,
            )
            source = st.text_input(
                "Source",
                placeholder="LinkedIn, Indeed, Referral, ...",
            )
            url = st.text_input("Job URL (optional)")

        notes = st.text_area(
            "Notes",
            placeholder="Any notes, contacts, or follow-up reminders.",
        )

        submitted = st.form_submit_button("Save application")

    if submitted:
        if not role or not company:
            st.warning("Please fill in at least **Role** and **Company**.")
        else:
            save_application(
                {
                    "role": role,
                    "company": company,
                    "location": location,
                    "status": status,
                    "source": source,
                    "url": url,
                    "notes": notes,
                }
            )
            st.success("Application saved.")

    applications = load_applications()
    st.markdown("---")
    st.subheader("Your applications")
    if not applications:
        st.info("No applications saved yet. Use the form above to add one.")
        return

    st.dataframe(applications, use_container_width=True)


def analyze_job_description() -> None:
    """Provide a simple, heuristic analysis of a pasted job description."""
    st.subheader("Analyze a job description")
    job_text = st.text_area(
        "Paste a job description",
        height=250,
        placeholder="Paste the job posting text here...",
    )

    if st.button("Analyze job"):
        if not job_text.strip():
            st.warning("Please paste a job description first.")
            return

        summary = summarize_job(job_text)
        keywords = extract_keywords(job_text, top_n=12)

        st.markdown("#### Summary (heuristic, no AI yet)")
        st.write(summary)

        st.markdown("#### Top keywords")
        if keywords:
            cols = st.columns(3)
            for idx, (word, count) in enumerate(keywords):
                col = cols[idx % len(cols)]
                col.write(f"- **{word}** (x{count})")
        else:
            st.write("No meaningful keywords detected.")


def prepare_interview() -> None:
    """Offer interview practice questions and talking-point suggestions."""
    st.subheader("Interview preparation")
    st.write(
        "This section gives you simple, rule-based questions and resume bullet "
        "ideas based on a job description and your background."
    )

    col1, col2 = st.columns(2)
    with col1:
        job_text = st.text_area(
            "Job description (or summary)",
            height=220,
            key="job_for_interview",
        )
    with col2:
        profile_text = st.text_area(
            "Your background summary",
            height=220,
            placeholder=(
                "Short summary of your experience, skills, and projects.\n"
                "Example: 2 years in data analysis using Python and R..."
            ),
        )

    if st.button("Generate preparation prompts"):
        if not job_text.strip():
            st.warning("Please provide at least a job description or summary.")
            return

        questions = generate_interview_questions(job_text)
        bullets = suggest_resume_bullets(job_text, profile_text)

        st.markdown("#### Practice interview questions")
        for q in questions:
            st.write(f"- {q}")

        st.markdown("#### Possible resume / talking-point ideas")
        for b in bullets:
            st.write(f"- {b}")

        st.caption(
            "These are simple heuristic suggestions. "
            "You can later plug in an AI model to improve them."
        )


def main() -> None:
    """Main Streamlit entry point that wires together the different pages."""
    configure_page()
    render_header()

    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Go to",
        [
            "Applications",
            "Job description analysis",
            "Interview prep",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.write(
        textwrap.dedent(
            """
            **Tip for next steps**

            - Add real AI models (OpenAI, etc.)
            - Improve application filters and search
            - Connect to job board exports or APIs
            """
        )
    )

    if page == "Applications":
        view_applications()
    elif page == "Job description analysis":
        analyze_job_description()
    else:
        prepare_interview()


if __name__ == "__main__":
    main()

