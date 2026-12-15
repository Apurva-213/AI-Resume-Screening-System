"""Explainable resume-to-job-description matching."""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.skills import SKILL_VOCABULARY
from src.text_processing import preprocess_text


def _contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(phrase.lower()) + r"(?![a-z0-9])"
    return re.search(pattern, text.lower()) is not None


def extract_skills(text: str) -> list[str]:
    """Return known skill phrases found in text, preserving vocabulary order."""
    return [skill for skill in SKILL_VOCABULARY if _contains_phrase(text or "", skill)]


def analyze_job_description(job_description: str) -> dict:
    return {
        "skills": extract_skills(job_description),
        "processed_text": preprocess_text(job_description),
    }


def rank_resumes(job_description: str, documents: list[dict]) -> list[dict]:
    """Rank resumes using 55% TF-IDF similarity and 45% skill coverage.

    This transparent baseline is not a hiring-quality prediction model.
    """
    if not job_description.strip():
        raise ValueError("Job description cannot be empty.")
    if not documents:
        return []

    job_skills = extract_skills(job_description)
    corpus = [preprocess_text(job_description)] + [
        preprocess_text(doc.get("text", "")) for doc in documents
    ]

    # TF-IDF is fitted on the job description and the resumes being compared.
    # If all text is empty after cleaning, return a clear zero similarity.
    if any(text.strip() for text in corpus):
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=12000)
        try:
            matrix = vectorizer.fit_transform(corpus)
            similarities = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
        except ValueError:
            similarities = [0.0] * len(documents)
    else:
        similarities = [0.0] * len(documents)

    results = []
    for doc, similarity in zip(documents, similarities):
        resume_text = doc.get("text", "")
        resume_skills = extract_skills(resume_text)
        matched = [skill for skill in job_skills if skill in resume_skills]
        missing = [skill for skill in job_skills if skill not in resume_skills]
        coverage = (len(matched) / len(job_skills) * 100) if job_skills else 0.0
        similarity_pct = float(similarity) * 100
        score = (0.55 * similarity_pct) + (0.45 * coverage)

        results.append({
            "candidate": doc.get("filename", "Unnamed resume"),
            "match_score": round(max(0.0, min(100.0, score)), 2),
            "similarity_score": round(similarity_pct, 2),
            "skill_coverage": round(coverage, 2),
            "matched_skills": matched,
            "missing_skills": missing,
        })

    return sorted(results, key=lambda item: item["match_score"], reverse=True)
