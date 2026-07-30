"""
Information extraction module for candidate data.
"""

import re
from typing import Dict, Set, Optional
from pathlib import Path


# Extensible skills vocabulary for rule-based skill matching
SKILL_KEYWORDS = [
    "python", "java", "c++", "javascript", "react", "node.js", "sql", "mysql",
    "postgresql", "mongodb", "aws", "azure", "gcp", "docker", "kubernetes",
    "machine learning", "deep learning", "nlp", "computer vision", "pytorch",
    "tensorflow", "scikit-learn", "pandas", "numpy", "flask", "fastapi",
    "django", "git", "github", "html", "css", "rest api", "data analysis",
    "data visualization", "excel", "power bi", "tableau", "linux", "agile",
    "communication", "leadership", "teamwork", "problem solving"
]


def guess_candidate_name(text: str, filename: str) -> str:
    """Heuristic: first non-empty line of the resume, else the filename."""
    for line in text.splitlines():
        line = line.strip()
        if line and len(line.split()) <= 5 and not any(ch.isdigit() for ch in line):
            return line
    return Path(filename).stem


def extract_matched_skills(text: str, jd_text: str) -> tuple[Set[str], Set[str]]:
    """Extract matched and missing skills from resume compared to job description."""
    text_lower = text.lower()
    jd_lower = jd_text.lower()
    resume_skills = {s for s in SKILL_KEYWORDS if s in text_lower}
    jd_skills = {s for s in SKILL_KEYWORDS if s in jd_lower}
    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills
    return matched, missing


def extract_years_experience(text: str) -> Optional[int]:
    """Extract years of experience using regex heuristic."""
    matches = re.findall(r"(\d+)\+?\s*(?:years?|yrs?)", text.lower())
    years = [int(m) for m in matches if int(m) < 50]
    return max(years) if years else None


def extract_candidate_info(text: str, filename: str, jd_text: str) -> Dict:
    """Extract comprehensive candidate information from resume text."""
    name = guess_candidate_name(text, filename)
    matched_skills, missing_skills = extract_matched_skills(text, jd_text)
    years_exp = extract_years_experience(text)
    
    return {
        "name": name,
        "matched_skills": sorted(list(matched_skills)),
        "missing_skills": sorted(list(missing_skills)),
        "years_experience": years_exp,
        "raw_text": text
    }
