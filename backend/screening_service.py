"""
Main screening service that orchestrates the resume screening pipeline.
"""

from pathlib import Path
from typing import List, Dict, Optional
import shutil

from .parsers import load_resume_text
from .extraction import extract_candidate_info
from .matching import compute_similarity_scores, build_justification
from .llm_extractor import LLMExtractor


class ScreeningService:
    """Service for screening and ranking resumes."""
    
    def __init__(self, use_llm: bool = False, llm_provider: str = "openai", 
                 llm_api_key: Optional[str] = None):
        """
        Initialize screening service.
        
        Args:
            use_llm: Whether to use LLM for enhanced extraction
            llm_provider: 'openai' or 'anthropic'
            llm_api_key: API key for LLM provider
        """
        self.use_llm = use_llm
        if use_llm:
            self.llm_extractor = LLMExtractor(provider=llm_provider, api_key=llm_api_key)
        else:
            self.llm_extractor = None
    
    def screen_resumes(self, resume_files: List[Path], jd_text: str) -> List[Dict]:
        """
        Screen and rank resumes against job description.
        
        Args:
            resume_files: List of paths to resume files
            jd_text: Job description text
            
        Returns:
            List of ranked candidate results
        """
        if not resume_files:
            raise ValueError("No resume files provided")
        
        # Extract information from all resumes
        candidates = []
        resume_texts = []
        
        for resume_path in resume_files:
            text = load_resume_text(resume_path)
            resume_texts.append(text)
            
            if self.use_llm and self.llm_extractor:
                # Use LLM for enhanced extraction
                try:
                    llm_info = self.llm_extractor.extract_candidate_info(text, jd_text)
                    candidate_info = {
                        "name": llm_info.get("candidate_name", resume_path.stem),
                        "matched_skills": llm_info.get("skills", []),
                        "missing_skills": [],  # LLM doesn't provide missing skills
                        "years_experience": llm_info.get("years_experience"),
                        "education": llm_info.get("education", ""),
                        "certifications": llm_info.get("certifications", []),
                        "file": resume_path.name
                    }
                except Exception as e:
                    # Fallback to rule-based extraction if LLM fails
                    print(f"LLM extraction failed for {resume_path.name}, using rule-based: {e}")
                    candidate_info = extract_candidate_info(text, resume_path.name, jd_text)
                    candidate_info["file"] = resume_path.name
            else:
                # Use rule-based extraction
                candidate_info = extract_candidate_info(text, resume_path.name, jd_text)
                candidate_info["file"] = resume_path.name
            
            candidates.append(candidate_info)
        
        # Compute similarity scores
        scores = compute_similarity_scores(resume_texts, jd_text)
        
        # Build results with justifications
        results = []
        for candidate, score in zip(candidates, scores):
            if self.use_llm and self.llm_extractor:
                try:
                    justification = self.llm_extractor.generate_match_explanation(
                        resume_texts[candidates.index(candidate)],
                        jd_text,
                        score
                    )
                except Exception as e:
                    print(f"LLM justification failed, using rule-based: {e}")
                    justification = build_justification(
                        candidate["matched_skills"],
                        candidate["missing_skills"],
                        candidate["years_experience"],
                        score
                    )
            else:
                justification = build_justification(
                    candidate["matched_skills"],
                    candidate["missing_skills"],
                    candidate["years_experience"],
                    score
                )
            
            result = {
                "candidate": candidate["name"],
                "file": candidate["file"],
                "match_score": round(score * 100, 1),
                "matched_skills": ", ".join(candidate["matched_skills"]) if candidate["matched_skills"] else "-",
                "missing_skills": ", ".join(candidate["missing_skills"]) if candidate.get("missing_skills") else "-",
                "years_experience": candidate["years_experience"] if candidate["years_experience"] is not None else "N/A",
                "justification": justification,
                "education": candidate.get("education", "N/A"),
                "certifications": ", ".join(candidate.get("certifications", [])) if candidate.get("certifications") else "-"
            }
            results.append(result)
        
        # Sort by match score (descending)
        results.sort(key=lambda x: x["match_score"], reverse=True)
        
        # Add rank
        for i, result in enumerate(results, start=1):
            result["rank"] = i
        
        return results
    
    def process_uploaded_files(self, upload_dir: Path, jd_text: str) -> List[Dict]:
        """
        Process uploaded resume files from a directory.
        
        Args:
            upload_dir: Directory containing uploaded resume files
            jd_text: Job description text
            
        Returns:
            List of ranked candidate results
        """
        resume_files = [
            f for f in upload_dir.iterdir() 
            if f.suffix.lower() in ('.pdf', '.docx', '.txt')
        ]
        
        if not resume_files:
            raise ValueError(f"No resume files found in {upload_dir}")
        
        return self.screen_resumes(resume_files, jd_text)
