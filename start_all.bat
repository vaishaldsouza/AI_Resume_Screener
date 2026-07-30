@echo off
echo Starting AI Resume Screener...
echo.

REM Check if virtual environment exists, if not create one
if not exist "venv" (
    echo Creating virtual environment...
    py -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies if needed
echo Checking dependencies...
pip install -r requirements.txt >nul 2>&1

echo.
echo ========================================
echo Starting Application...
echo ========================================
echo.
echo The application will run on: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the application (backend serves the frontend)
py -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

pause
