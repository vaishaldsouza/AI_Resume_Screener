"""
LLM-based extraction module for enhanced information extraction.
Supports OpenAI and Anthropic APIs.
"""

import os
from typing import Dict, Optional
import json


class LLMExtractor:
    """LLM-based extractor for candidate information."""
    
    def __init__(self, provider: str = "openai", api_key: Optional[str] = None):
        """
        Initialize LLM extractor.
        
        Args:
            provider: 'openai' or 'anthropic'
            api_key: API key (if None, will try to get from environment)
        """
        self.provider = provider
        self.api_key = api_key or os.getenv(f"{provider.upper()}_API_KEY")
        
        if not self.api_key:
            raise ValueError(f"API key not found for {provider}. Set {provider.upper()}_API_KEY environment variable.")
        
        if provider == "openai":
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("OpenAI package not installed. Install with: pip install openai")
        elif provider == "anthropic":
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("Anthropic package not installed. Install with: pip install anthropic")
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def extract_candidate_info(self, resume_text: str, jd_text: str) -> Dict:
        """
        Extract candidate information using LLM.
        
        Args:
            resume_text: Full resume text
            jd_text: Job description text
            
        Returns:
            Dictionary with extracted information
        """
        prompt = f"""
Extract the following information from the resume and provide it as JSON:
- candidate_name: Full name of the candidate
- skills: List of technical and soft skills mentioned
- years_experience: Total years of experience (as integer)
- education: Highest degree and institution
- certifications: List of certifications if any

Resume:
{resume_text}

Job Description (for context):
{jd_text}

Return ONLY valid JSON with these exact keys.
"""
        
        if self.provider == "openai":
            return self._extract_openai(prompt)
        else:
            return self._extract_anthropic(prompt)
    
    def _extract_openai(self, prompt: str) -> Dict:
        """Extract using OpenAI API."""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts structured information from resumes."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        content = response.choices[0].message.content
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback: try to extract JSON from response
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end != -1:
                return json.loads(content[start:end])
            raise ValueError("Failed to parse LLM response as JSON")
    
    def _extract_anthropic(self, prompt: str) -> Dict:
        """Extract using Anthropic API."""
        response = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        content = response.content[0].text
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end != -1:
                return json.loads(content[start:end])
            raise ValueError("Failed to parse LLM response as JSON")
    
    def generate_match_explanation(self, resume_text: str, jd_text: str, score: float) -> str:
        """
        Generate a human-readable explanation for the match score.
        
        Args:
            resume_text: Resume text
            jd_text: Job description text
            score: Match score (0-1)
            
        Returns:
            Explanation string
        """
        prompt = f"""
Explain why this resume matches the job description with a score of {score:.1%}.
Provide a brief, professional explanation (2-3 sentences) highlighting key strengths and any gaps.

Resume:
{resume_text[:2000]}  # Truncate for token limits

Job Description:
{jd_text[:1000]}
"""
        
        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful HR assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5
            )
            return response.choices[0].message.content
        else:
            response = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
