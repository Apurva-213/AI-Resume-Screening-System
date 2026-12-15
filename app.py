import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.document_parser import extract_text
from src.matcher import analyze_job_description, rank_resumes

st.set_page_config(
    page_title="HireSense AI | Resume Matching",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
.hero {
  padding: 1.6rem 1.8rem; border-radius: 18px;
  background: linear-gradient(115deg,#101b36 0%,#243b68 60%,#4b4d91 100%);
  color: white; margin-bottom: 1.25rem;
}
.hero h1 { font-family: Manrope,sans-serif; font-size: 2.25rem; margin: 0; }
.hero p { color: #d9e3fa; margin: .45rem 0 0 0; }
.metric-card {
  background: #f6f8fc; border: 1px solid #e7ebf3; padding: 1rem 1.1rem;
  border-radius: 14px; min-height: 105px;
}
.metric-label { color:#64748b; font-size:.82rem; }
.metric-value { color:#172554; font-family:Manrope,sans-serif; font-size:1.7rem; font-weight:800; }
.section-title { font-family:Manrope,sans-serif; color:#172554; font-size:1.2rem; font-weight:800; }
.small-muted { color:#64748b; font-size:.85rem; }
.stButton>button { border-radius:10px; font-weight:700; }
div[data-testid="stFileUploader"] { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🎯 HireSense AI")
    st.caption("Resume matching workspace")
    st.divider()
    st.markdown("### How it works")
    st.markdown(
        "1. Add a job description\n"
        "2. Upload PDF or DOCX resumes\n"
        "3. Review match evidence\n"
        "4. Export a screening report"
    )
    st.divider()
    st.caption("Privacy-first processing")
    st.caption("Uploaded documents are processed in this session and are not saved by this app.")

st.markdown("""
<div class="hero">
  <h1>Find the right skills. Faster.</h1>
  <p>Compare resumes against a role, understand the match, and review candidates with evidence.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.15, 0.85], gap="large")
with left:
    st.markdown('<div class="section-title">1. Job description</div>', unsafe_allow_html=True)
    job_description = st.text_area(
        "Paste the role description",
        placeholder="Example: We are looking for a Python developer with experience in SQL, machine learning, APIs...",
        height=245,
        label_visibility="collapsed",
        key="job_description",
    )
    if job_description.strip():
        job_analysis = analyze_job_description(job_description)
        st.caption(
            f"Detected **{len(job_analysis['skills'])} skills**: "
            + (", ".join(job_analysis["skills"][:12]) if job_analysis["skills"] else "No known skills detected yet.")
        )
with right:
    st.markdown('<div class="section-title">2. Upload resumes</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Upload candidate resumes",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="PDF and DOCX formats are supported. For scanned PDFs, run OCR before uploading.",
    )
    st.info("Tip: Use a clear job description with responsibilities, required skills, and preferred skills.")

run = st.button("✨ Analyse and rank resumes", type="primary", use_container_width=True)

if run:
    if not job_description.strip():
        st.error("Please add a job description first.")
    elif not uploaded_files:
        st.error("Please upload at least one PDF or DOCX resume.")
    else:
        documents = []
        errors = []
        progress = st.progress(0, text="Reading uploaded resumes...")
        for i, file in enumerate(uploaded_files):
            try:
                raw_text = extract_text(file.getvalue(), file.name)
                if len(raw_text.strip()) < 40:
                    errors.append(f"{file.name}: very little text was extracted. It may be a scanned PDF.")
                else:
                    documents.append({"filename": file.name, "text": raw_text})
            except Exception as exc:
                errors.append(f"{file.name}: {exc}")
            progress.progress((i + 1) / len(uploaded_files), text=f"Processed {i + 1} of {len(uploaded_files)} files")
        progress.empty()

        if errors:
            with st.expander(f"Files needing attention ({len(errors)})", expanded=True):
                for error in errors:
                    st.warning(error)

        if documents:
            with st.spinner("Analysing skills and calculating match scores..."):
                results = rank_resumes(job_description, documents)
            st.session_state["results"] = results
            st.session_state["job_analysis"] = analyze_job_description(job_description)
            st.success(f"Analysis complete. {len(results)} resume(s) ranked.")
        elif not errors:
            st.error("No readable resume text was found.")

if "results" in st.session_state:
    results = st.session_state["results"]
    analysis = st.session_state["job_analysis"]
    st.divider()
    st.markdown('<div class="section-title">3. Candidate overview</div>', unsafe_allow_html=True)

    avg_score = sum(r["match_score"] for r in results) / len(results)
    top_score = max(r["match_score"] for r in results)
    skills_count = len(analysis["skills"])
    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        (c1, "Resumes analysed", len(results)),
        (c2, "Average match", f"{avg_score:.1f}%"),
        (c3, "Highest match", f"{top_score:.1f}%"),
        (c4, "Role skills detected", skills_count),
    ]
    for col, label, value in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown(" ")
    chart_col, skill_col = st.columns([1.1, 0.9], gap="large")
    with chart_col:
        st.markdown("#### Match score distribution")
        chart_df = pd.DataFrame(results)
        fig = px.bar(
            chart_df.sort_values("match_score", ascending=True),
            x="match_score", y="candidate", orientation="h",
            color="match_score", color_continuous_scale=["#c7d2fe", "#3730a3"],
            labels={"match_score": "Match score", "candidate": "Resume"},
        )
        fig.update_layout(height=max(300, 55 * len(results)), margin=dict(l=5, r=5, t=10, b=5),
                          coloraxis_showscale=False, xaxis_range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)
    with skill_col:
        st.markdown("#### Skills found in the job description")
        if analysis["skills"]:
            st.write(", ".join(f"`{s}`" for s in analysis["skills"]))
        else:
            st.info("No skills from the built-in vocabulary were detected. The TF-IDF comparison still works.")
        st.caption("Skill detection uses a transparent built-in vocabulary. Add domain-specific terms in src/skills.py.")

    st.markdown("#### Ranked candidates")
    table = pd.DataFrame([
        {
            "Rank": i + 1,
            "Candidate file": r["candidate"],
            "Match score": f'{r["match_score"]:.1f}%',
            "Text similarity": f'{r["similarity_score"]:.1f}%',
            "Skill coverage": f'{r["skill_coverage"]:.1f}%',
            "Matched skills": ", ".join(r["matched_skills"]) or "—",
            "Missing skills": ", ".join(r["missing_skills"]) or "—",
        }
        for i, r in enumerate(results)
    ])
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.markdown("#### Candidate-level evidence")
    for i, result in enumerate(results):
        with st.expander(f"#{i+1} · {result['candidate']} · {result['match_score']:.1f}% match"):
            a, b, c = st.columns(3)
            a.metric("Overall match", f"{result['match_score']:.1f}%")
            b.metric("Text similarity", f"{result['similarity_score']:.1f}%")
            c.metric("Skill coverage", f"{result['skill_coverage']:.1f}%")
            st.markdown("**Matched skills**")
            st.write(", ".join(result["matched_skills"]) if result["matched_skills"] else "No known skills matched.")
            st.markdown("**Skills not detected in this resume**")
            st.write(", ".join(result["missing_skills"]) if result["missing_skills"] else "All detected role skills were found.")
            st.caption("A missing skill means it was not detected in the extracted text; it does not prove the candidate lacks that skill.")

    export_rows = []
    for i, r in enumerate(results):
        export_rows.append({
            "rank": i + 1,
            "candidate_file": r["candidate"],
            "overall_match_percent": round(r["match_score"], 2),
            "tfidf_similarity_percent": round(r["similarity_score"], 2),
            "skill_coverage_percent": round(r["skill_coverage"], 2),
            "matched_skills": "; ".join(r["matched_skills"]),
            "missing_skills": "; ".join(r["missing_skills"]),
        })
    csv_bytes = pd.DataFrame(export_rows).to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download candidate report (CSV)",
        data=csv_bytes,
        file_name="hiresense_candidate_ranking.csv",
        mime="text/csv",
        type="primary",
    )

    st.caption(
        "Decision-support notice: scores are approximate text/skill-match indicators, not measures of candidate quality. "
        "Review original resumes, validate qualifications consistently, and make all hiring decisions through human review."
    )
else:
    st.divider()
    st.markdown("### Your results will appear here")
    st.write("Add a job description, upload resumes, and select **Analyse and rank resumes** to start.")
    st.caption("No resume is evaluated until you explicitly start the analysis.")
