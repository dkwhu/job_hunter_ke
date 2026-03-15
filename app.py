"""Streamlit UI for the Job Hunter starter app.

The goal is to keep this file focused on layout / interaction only.
Core logic (parsing, storage, heuristics) lives in the `src` package.
"""

import textwrap
from pathlib import Path

import streamlit as st

from src.job_parsing import extract_keywords, summarize_job
from src.job_intake import fetch_job_description
from src.resume_match import evaluate_and_improve_resume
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
    """Analyze a job description fetched from a user-provided URL."""
    st.subheader("Analyze a job description from URL")

    url = st.text_input(
        "Job posting URL",
        placeholder="https://jobs.example.com/your-role",
    )

    col_fetch, col_manual = st.columns(2)
    with col_fetch:
        fetch_clicked = st.button("Fetch and analyze from URL")
    with col_manual:
        st.caption("Or paste / edit manually below after fetching.")

    job_text = st.text_area(
        "Job description (editable)",
        height=280,
        key="job_description_textarea",
    )

    if fetch_clicked:
        if not url.strip():
            st.warning("Please enter a job URL first.")
        else:
            try:
                fetched = fetch_job_description(url)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Could not extract job description: {exc}")
            else:
                st.session_state["job_description_textarea"] = fetched
                st.success("Job description fetched. You can edit it below if needed.")

    if st.button("Analyze current job text"):
        if not job_text.strip():
            st.warning("Please provide some job description text first.")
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


def resume_match_page() -> None:
    """Upload a resume and match it against a job description using an AI model."""
    st.subheader("Resume match and edits")
    st.write(
        "Provide a job URL or description and upload your resume as plain text. "
        "The app will estimate match percentage, list top advantages and "
        "disadvantages, and suggest an edited version of your resume."
    )

    col_job, col_resume = st.columns(2)

    with col_job:
        job_url = st.text_input(
            "Job URL (optional but recommended)",
            placeholder="https://jobs.example.com/your-role",
            key="match_job_url",
        )
        # Use a separate key for fetched content so we don't assign to the widget key.
        if st.button("Fetch job from URL", key="fetch_job_for_match"):
            if not job_url.strip():
                st.warning("Please enter a job URL first.")
            else:
                try:
                    fetched = fetch_job_description(job_url)
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Could not extract job description: {exc}")
                else:
                    st.session_state["match_job_fetched"] = fetched
                    # Clear widget state so the text area re-inits with fetched content.
                    if "match_job_text" in st.session_state:
                        del st.session_state["match_job_text"]
                    st.rerun()

        # Show fetched text when present and widget not yet filled; otherwise show widget value.
        job_default = (
            st.session_state.get("match_job_text")
            if "match_job_text" in st.session_state
            else st.session_state.get("match_job_fetched", "")
        )
        job_text = st.text_area(
            "Job description (editable)",
            height=220,
            value=job_default,
            key="match_job_text",
            placeholder="Fetched job description or paste manually.",
        )

    with col_resume:
        uploaded = st.file_uploader(
            "Upload your resume (plain .txt for now)",
            type=["txt"],
        )
        resume_text = ""
        if uploaded is not None:
            try:
                resume_text = uploaded.read().decode("utf-8", errors="ignore")
            except Exception as exc:  # noqa: BLE001
                st.error(f"Could not read resume file: {exc}")

    if st.button("Evaluate match and improve resume"):
        if not job_text.strip():
            st.warning("Please provide a job description (URL or text).")
            return
        if not resume_text.strip():
            st.warning("Please upload a non-empty .txt resume file.")
            return

        with st.spinner("Calling AI model to evaluate match..."):
            try:
                result = evaluate_and_improve_resume(job_text, resume_text)
            except Exception as exc:  # noqa: BLE001
                st.error(str(exc))
                return

        st.markdown("### Match result")
        st.metric("Match percentage", f"{result.match_percentage}%")

        col_adv, col_dis = st.columns(2)
        with col_adv:
            st.markdown("#### Top advantages")
            if result.advantages:
                for a in result.advantages:
                    st.write(f"- {a}")
            else:
                st.write("No strong advantages identified.")

        with col_dis:
            st.markdown("#### Top disadvantages / gaps")
            if result.disadvantages:
                for d in result.disadvantages:
                    st.write(f"- {d}")
            else:
                st.write("No clear disadvantages identified.")

        st.markdown("---")
        st.markdown("### Resume before and after (side by side)")

        col_orig, col_new = st.columns(2)
        with col_orig:
            st.markdown("#### Original resume")
            st.text_area(
                label="",
                value=resume_text,
                height=400,
                key="orig_resume_display",
            )
        with col_new:
            st.markdown("#### AI-suggested resume (no fabricated experience)")
            st.text_area(
                label="",
                value=result.improved_resume,
                height=400,
                key="new_resume_display",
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
            "Resume match and edits",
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
        resume_match_page()


if __name__ == "__main__":
    main()

