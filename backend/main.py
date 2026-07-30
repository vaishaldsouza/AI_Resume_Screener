"""
FastAPI backend for AI-Powered Resume Screening System.
"""

import os
import shutil
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn

from .screening_service import ScreeningService


# Pydantic models for request/response
class ScreeningRequest(BaseModel):
    job_description: str
    use_llm: bool = False
    llm_provider: str = "openai"
    llm_api_key: Optional[str] = None


class CandidateResult(BaseModel):
    rank: int
    candidate: str
    file: str
    match_score: float
    matched_skills: str
    missing_skills: str
    years_experience: str
    justification: str
    education: str
    certifications: str


class ScreeningResponse(BaseModel):
    success: bool
    message: str
    results: List[CandidateResult]
    total_candidates: int


# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Resume Screening API",
    description="API for screening and ranking resumes against job descriptions",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Get the frontend directory path
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

# Mount static files
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def root():
    """Serve the frontend index.html."""
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {
        "message": "AI-Powered Resume Screening API",
        "version": "1.0.0",
        "endpoints": {
            "POST /screen": "Upload resumes and job description for screening",
            "GET /health": "Health check endpoint"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "resume-screening-api"}


@app.post("/screen", response_model=ScreeningResponse)
async def screen_resumes(
    resumes: List[UploadFile] = File(..., description="Resume files (PDF, DOCX, TXT)"),
    job_description: str = Form(..., description="Job description text"),
    use_llm: bool = Form(False, description="Use LLM for enhanced extraction"),
    llm_provider: str = Form("openai", description="LLM provider (openai or anthropic)"),
    llm_api_key: Optional[str] = Form(None, description="API key for LLM provider")
):
    """
    Screen and rank uploaded resumes against the job description.
    
    Args:
        resumes: List of resume files (PDF, DOCX, or TXT)
        job_description: Job description text
        use_llm: Whether to use LLM for enhanced extraction
        llm_provider: LLM provider ('openai' or 'anthropic')
        llm_api_key: API key for LLM provider (if not provided, will use environment variable)
    
    Returns:
        ScreeningResponse with ranked candidate results
    """
    # Validate file types
    allowed_extensions = {'.pdf', '.docx', '.txt'}
    for resume in resumes:
        ext = Path(resume.filename).suffix.lower()
        if ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {ext}. Allowed types: PDF, DOCX, TXT"
            )
    
    # Create temporary upload directory for this request
    session_dir = UPLOAD_DIR / f"session_{id(resumes)}"
    session_dir.mkdir(exist_ok=True)
    
    try:
        # Save uploaded files
        saved_files = []
        for resume in resumes:
            file_path = session_dir / resume.filename
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(resume.file, buffer)
            saved_files.append(file_path)
        
        # Initialize screening service
        screening_service = ScreeningService(
            use_llm=use_llm,
            llm_provider=llm_provider,
            llm_api_key=llm_api_key
        )
        
        # Screen resumes
        results = screening_service.screen_resumes(saved_files, job_description)
        
        # Convert to response model
        candidate_results = [
            CandidateResult(**result) for result in results
        ]
        
        return ScreeningResponse(
            success=True,
            message=f"Successfully screened {len(results)} candidates",
            results=candidate_results,
            total_candidates=len(results)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Screening failed: {str(e)}")
    
    finally:
        # Clean up temporary files
        if session_dir.exists():
            shutil.rmtree(session_dir)


@app.post("/screen-directory")
async def screen_directory(
    directory_path: str = Form(..., description="Path to directory containing resumes"),
    job_description: str = Form(..., description="Job description text"),
    use_llm: bool = Form(False, description="Use LLM for enhanced extraction"),
    llm_provider: str = Form("openai", description="LLM provider (openai or anthropic)"),
    llm_api_key: Optional[str] = Form(None, description="API key for LLM provider")
):
    """
    Screen all resumes in a directory against the job description.
    
    Args:
        directory_path: Path to directory containing resume files
        job_description: Job description text
        use_llm: Whether to use LLM for enhanced extraction
        llm_provider: LLM provider ('openai' or 'anthropic')
        llm_api_key: API key for LLM provider
    
    Returns:
        ScreeningResponse with ranked candidate results
    """
    dir_path = Path(directory_path)
    
    if not dir_path.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {directory_path}")
    
    if not dir_path.is_dir():
        raise HTTPException(status_code=400, detail=f"Path is not a directory: {directory_path}")
    
    # Get all resume files
    resume_files = [
        f for f in dir_path.iterdir()
        if f.suffix.lower() in ('.pdf', '.docx', '.txt')
    ]
    
    if not resume_files:
        raise HTTPException(
            status_code=404,
            detail=f"No resume files found in {directory_path}"
        )
    
    try:
        # Initialize screening service
        screening_service = ScreeningService(
            use_llm=use_llm,
            llm_provider=llm_provider,
            llm_api_key=llm_api_key
        )
        
        # Screen resumes
        results = screening_service.screen_resumes(resume_files, job_description)
        
        # Convert to response model
        candidate_results = [
            CandidateResult(**result) for result in results
        ]
        
        return ScreeningResponse(
            success=True,
            message=f"Successfully screened {len(results)} candidates from directory",
            results=candidate_results,
            total_candidates=len(results)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Screening failed: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
