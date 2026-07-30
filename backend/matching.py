"""
Matching and scoring engine using TF-IDF and cosine similarity.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List


def compute_similarity_scores(resume_texts: List[str], jd_text: str) -> List[float]:
    """
    Compute TF-IDF + cosine similarity between each resume and job description.
    
    Args:
        resume_texts: List of resume text strings
        jd_text: Job description text
        
    Returns:
        List of similarity scores (0-1) for each resume
    """
    corpus = [jd_text] + resume_texts
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)
    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]
    scores = cosine_similarity(jd_vector, resume_vectors).flatten()
    return scores.tolist()


def build_justification(matched_skills: List[str], missing_skills: List[str], 
                       years_exp: int, similarity_score: float) -> str:
    """Build human-readable justification for the match score."""
    parts = []
    parts.append(f"Overall content match: {similarity_score * 100:.1f}%")
    if matched_skills:
        parts.append(f"Matched skills: {', '.join(matched_skills)}")
    if missing_skills:
        parts.append(f"Missing skills: {', '.join(missing_skills)}")
    if years_exp is not None:
        parts.append(f"Detected experience: ~{years_exp} years")
    return " | ".join(parts)
