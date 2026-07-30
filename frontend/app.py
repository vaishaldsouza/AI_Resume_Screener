"""
Streamlit frontend for AI-Powered Resume Screening System.
"""

import streamlit as st
import requests
from pathlib import Path
import pandas as pd
from typing import List


# Page configuration
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
</style>
""", unsafe_allow_html=True)


# API configuration
API_URL = "http://localhost:8000"


def screen_resumes_api(resume_files, job_description, use_llm, llm_provider, llm_api_key):
    """Call the backend API to screen resumes."""
    url = f"{API_URL}/screen"
    
    files = [("resumes", (f.name, f, f.type)) for f in resume_files]
    data = {
        "job_description": job_description,
        "use_llm": use_llm,
        "llm_provider": llm_provider,
        "llm_api_key": llm_api_key if llm_api_key else ""
    }
    
    try:
        response = requests.post(url, files=files, data=data, timeout=300)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error calling API: {str(e)}")
        return None


def screen_directory_api(directory_path, job_description, use_llm, llm_provider, llm_api_key):
    """Call the backend API to screen resumes from a directory."""
    url = f"{API_URL}/screen-directory"
    
    data = {
        "directory_path": directory_path,
        "job_description": job_description,
        "use_llm": use_llm,
        "llm_provider": llm_provider,
        "llm_api_key": llm_api_key if llm_api_key else ""
    }
    
    try:
        response = requests.post(url, data=data, timeout=300)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error calling API: {str(e)}")
        return None


def display_results(results):
    """Display screening results in a formatted way."""
    if not results:
        st.warning("No results to display")
        return
    
    # Summary metrics
    st.subheader("📊 Screening Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Candidates", len(results))
    avg_score = sum(r["match_score"] for r in results) / len(results)
    col2.metric("Average Match Score", f"{avg_score:.1f}%")
    top_score = results[0]["match_score"]
    col3.metric("Top Match Score", f"{top_score:.1f}%")
    
    st.markdown("---")
    
    # Detailed results table
    st.subheader("🏆 Ranked Candidates")
    
    # Create DataFrame for display
    df_data = []
    for r in results:
        df_data.append({
            "Rank": r["rank"],
            "Candidate": r["candidate"],
            "Match Score": f"{r['match_score']}%",
            "Experience": r["years_experience"],
            "Matched Skills": r["matched_skills"],
            "Missing Skills": r["missing_skills"]
        })
    
    df = pd.DataFrame(df_data)
    
    # Display table with styling
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn("Rank", width="small"),
            "Candidate": st.column_config.TextColumn("Candidate", width="medium"),
            "Match Score": st.column_config.TextColumn("Match Score", width="small"),
            "Experience": st.column_config.TextColumn("Experience", width="small"),
            "Matched Skills": st.column_config.TextColumn("Matched Skills", width="large"),
            "Missing Skills": st.column_config.TextColumn("Missing Skills", width="large")
        }
    )
    
    # Detailed candidate cards
    st.markdown("---")
    st.subheader("📋 Detailed Analysis")
    
    for r in results:
        with st.expander(f"#{r['rank']} {r['candidate']} - {r['match_score']}% Match"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**File:** {r['file']}")
                st.markdown(f"**Years of Experience:** {r['years_experience']}")
                st.markdown(f"**Education:** {r.get('education', 'N/A')}")
                st.markdown(f"**Certifications:** {r.get('certifications', 'N/A')}")
            
            with col2:
                st.markdown("**Matched Skills:**")
                st.markdown(f"{r['matched_skills']}")
                st.markdown("**Missing Skills:**")
                st.markdown(f"{r['missing_skills']}")
            
            st.markdown("**Justification:**")
            st.info(r['justification'])
    
    # Download CSV option
    st.markdown("---")
    st.subheader("📥 Export Results")
    csv_df = pd.DataFrame(results)
    csv = csv_df.to_csv(index=False)
    st.download_button(
        label="Download Results as CSV",
        data=csv,
        file_name="resume_screening_results.csv",
        mime="text/csv"
    )


def main():
    """Main Streamlit application."""
    global API_URL
    
    st.markdown('<div class="main-header">🤖 AI-Powered Resume Screening System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automate resume screening with AI-powered matching and ranking</div>', unsafe_allow_html=True)
    
    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")
    
    # API URL (editable for flexibility)
    api_url_input = st.sidebar.text_input("API URL", value=API_URL)
    API_URL = api_url_input
    
    # LLM Settings
    st.sidebar.subheader("🧠 AI Enhancement Settings")
    use_llm = st.sidebar.checkbox("Use LLM for Enhanced Extraction", value=False, help="Enable LLM-based extraction for more accurate results (requires API key)")
    
    if use_llm:
        llm_provider = st.sidebar.selectbox("LLM Provider", ["openai", "anthropic"])
        llm_api_key = st.sidebar.text_input("API Key", type="password", help=f"Enter your {llm_provider.upper()} API key")
        
        if llm_provider == "openai":
            st.sidebar.info("Using OpenAI GPT-3.5-turbo for extraction")
        else:
            st.sidebar.info("Using Anthropic Claude-3 Haiku for extraction")
    else:
        llm_provider = "openai"
        llm_api_key = None
        st.sidebar.info("Using rule-based extraction (no API key required)")
    
    # Main content area
    tab1, tab2 = st.tabs(["📤 Upload Resumes", "📁 Use Directory"])
    
    with tab1:
        st.header("Upload Resumes")
        st.markdown("Upload resume files (PDF, DOCX, or TXT) along with a job description to screen candidates.")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload Resume Files",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            help="Select one or more resume files to screen"
        )
        
        # Job description input
        st.subheader("Job Description")
        job_description = st.text_area(
            "Enter Job Description",
            height=200,
            placeholder="Paste the job description here...",
            help="Enter the complete job description including requirements, responsibilities, and qualifications"
        )
        
        # Alternative: Upload job description file
        jd_file = st.file_uploader(
            "Or upload job description file (optional)",
            type=["txt", "pdf", "docx"],
            key="jd_upload"
        )
        
        if jd_file:
            try:
                jd_text = jd_file.read().decode("utf-8")
                job_description = st.text_area(
                    "Job Description (from file)",
                    value=jd_text,
                    height=200
                )
            except Exception as e:
                st.error(f"Error reading job description file: {str(e)}")
        
        # Screen button
        if st.button("🚀 Screen Resumes", type="primary", disabled=not uploaded_files or not job_description):
            with st.spinner("Screening resumes... This may take a moment."):
                results = screen_resumes_api(
                    uploaded_files,
                    job_description,
                    use_llm,
                    llm_provider,
                    llm_api_key
                )
                
                if results and results.get("success"):
                    st.markdown('<div class="success-box">✅ Screening completed successfully!</div>', unsafe_allow_html=True)
                    display_results(results.get("results", []))
                else:
                    st.error("Screening failed. Please check your inputs and try again.")
    
    with tab2:
        st.header("Screen from Directory")
        st.markdown("Screen all resume files from a local directory.")
        
        directory_path = st.text_input(
            "Directory Path",
            placeholder="e.g., ./sample_resumes or C:/Users/YourName/Resumes",
            help="Enter the full path to the directory containing resume files"
        )
        
        # Job description input
        st.subheader("Job Description")
        job_description_dir = st.text_area(
            "Enter Job Description",
            height=200,
            placeholder="Paste the job description here...",
            key="jd_dir"
        )
        
        # Screen button
        if st.button("🚀 Screen Directory", type="primary", disabled=not directory_path or not job_description_dir):
            with st.spinner("Screening resumes from directory... This may take a moment."):
                results = screen_directory_api(
                    directory_path,
                    job_description_dir,
                    use_llm,
                    llm_provider,
                    llm_api_key
                )
                
                if results and results.get("success"):
                    st.markdown('<div class="success-box">✅ Screening completed successfully!</div>', unsafe_allow_html=True)
                    display_results(results.get("results", []))
                else:
                    st.error("Screening failed. Please check the directory path and try again.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; font-size: 0.9rem;'>
        AI-Powered Resume Screening System | Built with FastAPI & Streamlit
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
