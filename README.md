# AI-Powered Resume Screening & Ranking System

A full-stack application that automates resume screening by extracting candidate information and ranking resumes against job descriptions using AI-powered matching. Features both rule-based and LLM-enhanced extraction modes.

Built for the **AICTE | IBM SkillsBuild AI Automation & Intelligent Solutions Internship** (BharatCares / CSRBOX Group).

## Features

- **Multiple Input Methods**: Upload individual resume files or screen entire directories
- **File Format Support**: PDF, DOCX, and TXT files
- **Dual Extraction Modes**:
  - Rule-based extraction (no API key required)
  - LLM-enhanced extraction (OpenAI/Anthropic API integration)
- **Semantic Matching**: TF-IDF vectorization with cosine similarity for content matching
- **Explainable Scoring**: Detailed justifications for each candidate's match score
- **Modern Web Interface**: Streamlit frontend with intuitive UI
- **RESTful API**: FastAPI backend for programmatic access
- **Export Results**: Download ranked results as CSV

## Architecture

### Backend (FastAPI)
- **File Parsing**: Extract text from PDF, DOCX, and TXT files
- **Information Extraction**: Extract skills, experience, education, and certifications
- **Matching Engine**: Compute semantic similarity between resumes and job descriptions
- **LLM Integration**: Optional enhanced extraction using OpenAI or Anthropic APIs
- **REST API**: Endpoints for resume screening and directory processing
- **Static File Serving**: Serves the HTML/CSS/JS frontend

### Frontend (HTML/CSS/JavaScript)
- **File Upload**: Drag-and-drop resume upload interface
- **Job Description Input**: Text area or file upload for job descriptions
- **Configuration Panel**: Toggle LLM enhancement and API settings
- **Results Display**: Ranked candidate table with detailed analysis
- **Export Functionality**: Download results as CSV
- **Responsive Design**: Mobile-friendly interface

## Project Structure

```
resume_screener/
├── backend/                    # FastAPI backend
│   ├── __init__.py
│   ├── main.py               # FastAPI application & endpoints
│   ├── parsers.py            # File parsing utilities
│   ├── extraction.py         # Information extraction logic
│   ├── matching.py           # Similarity scoring engine
│   ├── llm_extractor.py      # LLM-based extraction
│   └── screening_service.py  # Main screening orchestration
├── frontend/                  # HTML/CSS/JS frontend
│   ├── index.html            # Main HTML page
│   ├── styles.css            # Styling
│   └── script.js             # JavaScript functionality
├── sample_resumes/            # Sample resume files
│   ├── candidate_ananya_rao.txt
│   ├── candidate_rahul_menon.txt
│   └── candidate_priya_shetty.txt
├── output/                    # Generated output files
├── uploads/                   # Temporary upload directory
├── job_description.txt        # Sample job description
├── resume_screener.py         # Original CLI script (backward compatibility)
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variables template
├── start_backend.bat          # Windows startup script
├── start_all.bat              # Windows startup script (recommended)
└── README.md                  # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download the project**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment (optional)**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env to add your API keys if using LLM enhancement
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
```

## Usage

### Option 1: Web Application (Recommended)

#### Start the Application
```bash
# Windows
start_all.bat

# Or manually:
py -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Access the Application
- Open your browser and navigate to: `http://localhost:8000`
- The backend serves both the API and the frontend
- Upload resumes and job description through the web interface
- View ranked results with detailed analysis
- API Documentation available at: `http://localhost:8000/docs`

### Option 2: Command Line Interface (Legacy)

```bash
python resume_screener.py --resumes ./sample_resumes --jd ./job_description.txt --out ./output/shortlist.csv
```

### Option 3: API Usage

The FastAPI backend provides REST endpoints:

**Screen uploaded resumes:**
```bash
curl -X POST "http://localhost:8000/screen" \
  -F "resumes=@resume1.pdf" \
  -F "resumes=@resume2.docx" \
  -F "job_description=Job description text here..." \
  -F "use_llm=false"
```

**Screen directory:**
```bash
curl -X POST "http://localhost:8000/screen-directory" \
  -F "directory_path=./sample_resumes" \
  -F "job_description=Job description text here..." \
  -F "use_llm=false"
```

**API Documentation:**
- Interactive API docs available at: `http://localhost:8000/docs`
- Swagger UI at: `http://localhost:8000/docs`
- ReDoc at: `http://localhost:8000/redoc`

## Configuration

### Rule-Based Mode (Default)
- No API key required
- Uses keyword matching for skills
- Regex-based experience extraction
- TF-IDF for semantic similarity

### LLM-Enhanced Mode
- Requires API key (OpenAI or Anthropic)
- More accurate information extraction
- Better skill recognition
- AI-generated justifications

**To enable LLM mode:**
1. Set your API key in `.env` file or enter it in the frontend
2. Toggle "Use LLM for Enhanced Extraction" in the sidebar
3. Select your preferred provider (OpenAI or Anthropic)

## Sample Output

### Web Interface Results
The web interface displays:
- **Summary Metrics**: Total candidates, average score, top score
- **Ranked Table**: Candidate rankings with match scores and skills
- **Detailed Analysis**: Expandable cards with full candidate information
- **Export**: Download results as CSV

### CSV Export Format
```csv
rank,candidate,file,match_score,matched_skills,missing_skills,years_experience,justification,education,certifications
1,Ananya Rao,candidate_ananya_rao.txt,44.8,python,scikit-learn,pandas,1 year,Overall content match: 44.8% | Matched skills: pandas, python, scikit-learn | Detected experience: ~1 years,Bachelor of Engineering,-
```

## API Endpoints

### `GET /`
Root endpoint with API information

### `GET /health`
Health check endpoint

### `POST /screen`
Screen uploaded resume files
- **Parameters**: 
  - `resumes`: List of resume files (multipart/form-data)
  - `job_description`: Job description text
  - `use_llm`: Boolean for LLM enhancement (optional)
  - `llm_provider`: 'openai' or 'anthropic' (optional)
  - `llm_api_key`: API key (optional)

### `POST /screen-directory`
Screen all resumes in a directory
- **Parameters**:
  - `directory_path`: Path to resume directory
  - `job_description`: Job description text
  - `use_llm`: Boolean for LLM enhancement (optional)
  - `llm_provider`: 'openai' or 'anthropic' (optional)
  - `llm_api_key`: API key (optional)

## Technical Details

### Information Extraction
- **Skills**: Matched against curated keyword list (extensible)
- **Experience**: Regex-based year detection
- **Education**: Heuristic extraction from resume text
- **Certifications**: Pattern matching for common certifications

### Matching Algorithm
- **TF-IDF Vectorization**: Convert text to numerical vectors
- **Cosine Similarity**: Compute semantic similarity between resumes and JD
- **Skill Overlap**: Calculate matched vs missing skills
- **Composite Scoring**: Combine similarity with skill matching

### LLM Integration
- **OpenAI GPT-3.5-turbo**: For extraction and justification
- **Anthropic Claude-3 Haiku**: Alternative LLM option
- **Fallback**: Automatic fallback to rule-based if LLM fails

## Troubleshooting

### Backend won't start
- Check if port 8000 is already in use
- Verify all dependencies are installed
- Check Python version (3.8+ required)

### Frontend can't connect to backend
- Ensure backend is running on `http://localhost:8000`
- The frontend is served by the backend, so both run on the same port
- Verify no firewall blocking the connection

### LLM enhancement not working
- Verify API key is correct
- Check API quota/credits
- Ensure internet connection for API calls
- Try rule-based mode as fallback

### File parsing errors
- Ensure files are valid PDF/DOCX/TXT
- Check file permissions
- Try converting problematic files to TXT

## Future Enhancements

- [ ] Add more LLM provider options (Google, Cohere, etc.)
- [ ] Implement batch processing for large resume volumes
- [ ] Add database integration for storing results
- [ ] Create user authentication and multi-tenant support
- [ ] Add resume template detection
- [ ] Implement advanced NER for skill extraction
- [ ] Add interview scheduling integration
- [ ] Create mobile-responsive design
- [ ] Add real-time progress tracking
- [ ] Implement resume anonymization for unbiased screening

## Contributing

Contributions are welcome! Areas for contribution:
- Expanding the skill keyword list
- Improving extraction accuracy
- Adding new file format support
- Enhancing the UI/UX
- Writing tests and documentation

## License

This project is built for educational purposes as part of the AICTE | IBM SkillsBuild AI Automation & Intelligent Solutions Internship.

## Author

Vaishal Dsouza — Final Year CSE, St. Joseph Engineering College (SJEC), Mangaluru

## Acknowledgments

- Built for AICTE | IBM SkillsBuild AI Automation & Intelligent Solutions Internship
- BharatCares / CSRBOX Group
- Uses open-source libraries: FastAPI, Streamlit, scikit-learn, pypdf, python-docx
