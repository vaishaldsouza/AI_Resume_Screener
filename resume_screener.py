"""
AI-Powered Resume Screening & Ranking System
---------------------------------------------
Automates resume screening by extracting candidate info from resumes
(PDF/DOCX/TXT), comparing them against a job description using TF-IDF
based semantic similarity, and producing a ranked, explainable shortlist.

Usage:
    python resume_screener.py --resumes ./sample_resumes --jd ./job_description.txt --out ./output/shortlist.csv

Author: Vaishal Dsouza
Built for: AICTE | IBM SkillsBuild AI Automation & Intelligent Solutions Internship
"""

import os
import re
import csv
import argparse
from pathlib import Path

from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ----------------------------------------------------------------------
# A small, extensible skills vocabulary used for rule-based skill matching.
# In a production system this could be swapped for an LLM extraction call.
# ----------------------------------------------------------------------
SKILL_KEYWORDS = [
    "python", "java", "c++", "javascript", "react", "node.js", "sql", "mysql",
    "postgresql", "mongodb", "aws", "azure", "gcp", "docker", "kubernetes",
    "machine learning", "deep learning", "nlp", "computer vision", "pytorch",
    "tensorflow", "scikit-learn", "pandas", "numpy", "flask", "fastapi",
    "django", "git", "github", "html", "css", "rest api", "data analysis",
    "data visualization", "excel", "power bi", "tableau", "linux", "agile",
    "communication", "leadership", "teamwork", "problem solving"
]


def extract_text_from_pdf(path):
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_docx(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_txt(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_resume_text(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    elif ext == ".docx":
        return extract_text_from_docx(path)
    elif ext == ".txt":
        return extract_text_from_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def guess_candidate_name(text, filename):
    """Heuristic: first non-empty line of the resume, else the filename."""
    for line in text.splitlines():
        line = line.strip()
        if line and len(line.split()) <= 5 and not any(ch.isdigit() for ch in line):
            return line
    return Path(filename).stem


def extract_matched_skills(text, jd_text):
    text_lower = text.lower()
    jd_lower = jd_text.lower()
    resume_skills = {s for s in SKILL_KEYWORDS if s in text_lower}
    jd_skills = {s for s in SKILL_KEYWORDS if s in jd_lower}
    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills
    return matched, missing


def extract_years_experience(text):
    """Very lightweight regex heuristic for total years of experience."""
    matches = re.findall(r"(\d+)\+?\s*(?:years?|yrs?)", text.lower())
    years = [int(m) for m in matches if int(m) < 50]
    return max(years) if years else None


def compute_similarity_scores(resume_texts, jd_text):
    """TF-IDF + cosine similarity between each resume and the job description."""
    corpus = [jd_text] + resume_texts
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)
    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]
    scores = cosine_similarity(jd_vector, resume_vectors).flatten()
    return scores


def build_justification(matched_skills, missing_skills, years_exp, similarity_score):
    parts = []
    parts.append(f"Overall content match: {similarity_score * 100:.1f}%")
    if matched_skills:
        parts.append(f"Matched skills: {', '.join(sorted(matched_skills))}")
    if missing_skills:
        parts.append(f"Missing skills: {', '.join(sorted(missing_skills))}")
    if years_exp is not None:
        parts.append(f"Detected experience: ~{years_exp} years")
    return " | ".join(parts)


def screen_resumes(resume_dir, jd_path, output_path):
    jd_text = load_resume_text(Path(jd_path))
    resume_dir = Path(resume_dir)
    resume_files = [p for p in resume_dir.iterdir()
                     if p.suffix.lower() in (".pdf", ".docx", ".txt")]

    if not resume_files:
        raise FileNotFoundError(f"No resumes found in {resume_dir}")

    resume_texts = []
    metadata = []

    for path in resume_files:
        text = load_resume_text(path)
        resume_texts.append(text)
        name = guess_candidate_name(text, path.name)
        matched, missing = extract_matched_skills(text, jd_text)
        years_exp = extract_years_experience(text)
        metadata.append({
            "file": path.name,
            "name": name,
            "matched_skills": matched,
            "missing_skills": missing,
            "years_exp": years_exp,
        })

    scores = compute_similarity_scores(resume_texts, jd_text)

    results = []
    for meta, score in zip(metadata, scores):
        justification = build_justification(
            meta["matched_skills"], meta["missing_skills"],
            meta["years_exp"], score
        )
        results.append({
            "Candidate": meta["name"],
            "File": meta["file"],
            "Match Score (%)": round(score * 100, 1),
            "Matched Skills": ", ".join(sorted(meta["matched_skills"])) or "-",
            "Missing Skills": ", ".join(sorted(meta["missing_skills"])) or "-",
            "Years Experience": meta["years_exp"] if meta["years_exp"] is not None else "N/A",
            "Justification": justification,
        })

    results.sort(key=lambda r: r["Match Score (%)"], reverse=True)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    return results


def print_shortlist(results, top_n=10):
    print("\n" + "=" * 90)
    print(f"{'Rank':<5}{'Candidate':<25}{'Score %':<10}{'Experience':<12}")
    print("=" * 90)
    for i, r in enumerate(results[:top_n], start=1):
        print(f"{i:<5}{r['Candidate']:<25}{r['Match Score (%)']:<10}{str(r['Years Experience']):<12}")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI-Powered Resume Screening & Ranking System")
    parser.add_argument("--resumes", required=True, help="Folder containing resumes (PDF/DOCX/TXT)")
    parser.add_argument("--jd", required=True, help="Path to job description file (TXT/PDF/DOCX)")
    parser.add_argument("--out", default="output/shortlist.csv", help="Path to output CSV report")
    args = parser.parse_args()

    ranked_results = screen_resumes(args.resumes, args.jd, args.out)
    print_shortlist(ranked_results)
    print(f"Full shortlist saved to: {args.out}")
