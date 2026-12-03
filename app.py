import csv
import io

import streamlit as st

from src.analyzer import AnalysisResult, analyze_resume
from src.config import API_KEY, MAX_JD_CHARS, MAX_RESUME_CHARS
from src.extractor import extract_text


def render_list(title: str, items: list):
    st.subheader(title)
    if not items:
        st.write("None found.")
        return
    for item in items:
        st.markdown(f"- {item}")


def to_csv(result: AnalysisResult, filename: str) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["file", "match_score", "summary", "matched_skills",
                     "missing_skills", "strengths", "improvements", "ats_issues"])
    writer.writerow([
        filename,
        result.match_score,
        result.summary,
        "; ".join(result.matched_skills),
        "; ".join(result.missing_skills),
        "; ".join(result.strengths),
        "; ".join(result.improvements),
        "; ".join(result.ats_issues),
    ])
    return buf.getvalue()


def show_result(result: AnalysisResult, filename: str, resume_text: str):
    st.divider()
    st.header(f"Results: {filename}")
    st.metric("Match score", f"{result.match_score}/100")
    st.progress(result.match_score / 100)
    st.write(result.summary)

    c1, c2 = st.columns(2)
    with c1:
        render_list("✅ Matched skills", result.matched_skills)
        render_list("💪 Strengths", result.strengths)
    with c2:
        render_list("❌ Missing skills", result.missing_skills)
        render_list("🛠 Improvements", result.improvements)
    render_list("⚠️ ATS issues", result.ats_issues)

    with st.expander("Parsed candidate profile"):
        st.json(result.candidate.model_dump())
    with st.expander("Extracted resume text"):
        st.text(resume_text)

    st.download_button(
        "Download results (CSV)",
        to_csv(result, filename),
        file_name=f"{filename.rsplit('.', 1)[0]}_analysis.csv",
        mime="text/csv",
        key=f"dl_{filename}",
    )


def main():
    st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
    st.title("📄 AI Resume Analyzer")
    st.caption("Upload one or more resumes, paste a job description, and get a scored analysis.")

    with st.sidebar:
        st.header("Settings")
        api_key = st.text_input("Anthropic API key", value=API_KEY, type="password",
                                help="Or put it in a .env file as ANTHROPIC_API_KEY.")
        st.info("Resumes contain personal data. Treat results as decision support, "
                "not a final hiring verdict.")

    col_left, col_right = st.columns(2)
    with col_left:
        uploads = st.file_uploader("Resumes (PDF, DOCX, TXT)",
                                   type=["pdf", "docx", "txt"],
                                   accept_multiple_files=True)
    with col_right:
        job_desc = st.text_area("Job description", height=250)

    if st.button("Analyze", type="primary"):
        if not api_key:
            st.error("Please provide an API key.")
            return
        if not uploads or not job_desc.strip():
            st.error("Please upload at least one resume and paste a job description.")
            return

        scores = []
        for f in uploads:
            try:
                with st.spinner(f"Analyzing {f.name}..."):
                    text = extract_text(f.name, f.read())
                    if len(text.strip()) < 50:
                        st.error(f"{f.name}: couldn't extract text (scanned image? OCR is not included).")
                        continue
                    result = analyze_resume(text[:MAX_RESUME_CHARS],
                                            job_desc[:MAX_JD_CHARS], api_key)
                scores.append((f.name, result.match_score))
                show_result(result, f.name, text)
            except Exception as e:
                st.error(f"{f.name}: {e}")

        if len(scores) > 1:
            st.divider()
            st.header("Ranking")
            for rank, (name, score) in enumerate(sorted(scores, key=lambda x: -x[1]), 1):
                st.write(f"{rank}. **{name}**: {score}/100")


if __name__ == "__main__":
    main()
