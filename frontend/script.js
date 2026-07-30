// API Configuration
let API_URL = 'http://localhost:8000';

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('resume-files');
const fileList = document.getElementById('file-list');
const jobDescription = document.getElementById('job-description');
const jobDescriptionDir = document.getElementById('job-description-dir');
const screenBtn = document.getElementById('screen-btn');
const screenDirBtn = document.getElementById('screen-dir-btn');
const directoryPath = document.getElementById('directory-path');
const resultsSection = document.getElementById('results-section');
const resultsBody = document.getElementById('results-body');
const loadingOverlay = document.getElementById('loading-overlay');
const useLlmCheckbox = document.getElementById('use-llm');
const llmSettings = document.getElementById('llm-settings');
const apiUrlInput = document.getElementById('api-url');
const exportBtn = document.getElementById('export-btn');
const candidateModal = document.getElementById('candidate-modal');
const closeModalBtn = document.getElementById('close-modal');
const modalBody = document.getElementById('modal-body');

// State
let uploadedFiles = [];
let screeningResults = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
});

function setupEventListeners() {
    // API URL change
    apiUrlInput.addEventListener('change', (e) => {
        API_URL = e.target.value;
    });

    // LLM settings toggle
    useLlmCheckbox.addEventListener('change', (e) => {
        llmSettings.style.display = e.target.checked ? 'block' : 'none';
    });

    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(`${btn.dataset.tab}-tab`).classList.add('active');
        });
    });

    // File upload
    dropZone.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.background = '#e9ecef';
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.style.background = '#f8f9fa';
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.background = '#f8f9fa';
        handleFiles(e.dataTransfer.files);
    });

    // Job description file upload
    document.getElementById('jd-file').addEventListener('change', handleJdFileUpload);

    // Screen buttons
    screenBtn.addEventListener('click', screenResumes);
    screenDirBtn.addEventListener('click', screenDirectory);

    // Export button
    exportBtn.addEventListener('click', exportToCSV);

    // Modal
    closeModalBtn.addEventListener('click', () => {
        candidateModal.style.display = 'none';
    });

    window.addEventListener('click', (e) => {
        if (e.target === candidateModal) {
            candidateModal.style.display = 'none';
        }
    });
}

function handleFileSelect(e) {
    handleFiles(e.target.files);
}

function handleFiles(files) {
    for (let file of files) {
        const ext = file.name.split('.').pop().toLowerCase();
        if (['pdf', 'docx', 'txt'].includes(ext)) {
            uploadedFiles.push(file);
            addFileToList(file);
        }
    }
}

function addFileToList(file) {
    const fileItem = document.createElement('div');
    fileItem.className = 'file-item';
    fileItem.innerHTML = `
        <span><i class="fas fa-file"></i> ${file.name}</span>
        <button onclick="removeFile('${file.name}', this)"><i class="fas fa-times"></i></button>
    `;
    fileList.appendChild(fileItem);
}

function removeFile(fileName, btn) {
    uploadedFiles = uploadedFiles.filter(f => f.name !== fileName);
    btn.parentElement.remove();
}

function handleJdFileUpload(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (event) => {
            jobDescription.value = event.target.result;
        };
        reader.readAsText(file);
    }
}

async function screenResumes() {
    if (uploadedFiles.length === 0) {
        alert('Please upload at least one resume file');
        return;
    }

    if (!jobDescription.value.trim()) {
        alert('Please enter a job description');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        uploadedFiles.forEach(file => {
            formData.append('resumes', file);
        });
        formData.append('job_description', jobDescription.value);
        formData.append('use_llm', useLlmCheckbox.checked);
        
        if (useLlmCheckbox.checked) {
            formData.append('llm_provider', document.getElementById('llm-provider').value);
            formData.append('llm_api_key', document.getElementById('api-key').value);
        }

        const response = await fetch(`${API_URL}/screen`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data.results);
        } else {
            alert('Screening failed: ' + data.message);
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function screenDirectory() {
    const dirPath = directoryPath.value.trim();
    
    if (!dirPath) {
        alert('Please enter a directory path');
        return;
    }

    if (!jobDescriptionDir.value.trim()) {
        alert('Please enter a job description');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('directory_path', dirPath);
        formData.append('job_description', jobDescriptionDir.value);
        formData.append('use_llm', useLlmCheckbox.checked);
        
        if (useLlmCheckbox.checked) {
            formData.append('llm_provider', document.getElementById('llm-provider').value);
            formData.append('llm_api_key', document.getElementById('api-key').value);
        }

        const response = await fetch(`${API_URL}/screen-directory`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data.results);
        } else {
            alert('Screening failed: ' + data.message);
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayResults(results) {
    screeningResults = results;
    
    // Update metrics
    document.getElementById('total-candidates').textContent = results.length;
    
    const avgScore = results.reduce((sum, r) => sum + r.match_score, 0) / results.length;
    document.getElementById('avg-score').textContent = avgScore.toFixed(1) + '%';
    
    const topScore = results.length > 0 ? results[0].match_score : 0;
    document.getElementById('top-score').textContent = topScore.toFixed(1) + '%';

    // Populate table
    resultsBody.innerHTML = '';
    results.forEach((result, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${result.rank}</td>
            <td>${result.candidate}</td>
            <td><strong>${result.match_score}%</strong></td>
            <td>${result.years_experience}</td>
            <td>${result.matched_skills}</td>
            <td>${result.missing_skills}</td>
            <td>
                <button class="view-btn" onclick="showCandidateDetail(${index})">
                    <i class="fas fa-eye"></i> View
                </button>
            </td>
        `;
        resultsBody.appendChild(row);
    });

    // Show results section
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function showCandidateDetail(index) {
    const result = screeningResults[index];
    
    modalBody.innerHTML = `
        <h3><i class="fas fa-user"></i> ${result.candidate} - ${result.match_score}% Match</h3>
        
        <div class="detail-row">
            <span class="detail-label">File:</span>
            <span class="detail-value">${result.file}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Rank:</span>
            <span class="detail-value">#${result.rank}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Years of Experience:</span>
            <span class="detail-value">${result.years_experience}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Education:</span>
            <span class="detail-value">${result.education || 'N/A'}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Certifications:</span>
            <span class="detail-value">${result.certifications || 'N/A'}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Matched Skills:</span>
            <span class="detail-value">${result.matched_skills}</span>
        </div>
        
        <div class="detail-row">
            <span class="detail-label">Missing Skills:</span>
            <span class="detail-value">${result.missing_skills}</span>
        </div>
        
        <div class="justification-box">
            <strong><i class="fas fa-info-circle"></i> Justification:</strong><br>
            ${result.justification}
        </div>
    `;
    
    candidateModal.style.display = 'block';
}

function exportToCSV() {
    if (screeningResults.length === 0) {
        alert('No results to export');
        return;
    }

    const headers = ['Rank', 'Candidate', 'File', 'Match Score', 'Matched Skills', 'Missing Skills', 'Years Experience', 'Justification', 'Education', 'Certifications'];
    
    const csvContent = [
        headers.join(','),
        ...screeningResults.map(r => [
            r.rank,
            `"${r.candidate}"`,
            `"${r.file}"`,
            r.match_score,
            `"${r.matched_skills}"`,
            `"${r.missing_skills}"`,
            `"${r.years_experience}"`,
            `"${r.justification.replace(/"/g, '""')}"`,
            `"${r.education || 'N/A'}"`,
            `"${r.certifications || 'N/A'}"`
        ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'resume_screening_results.csv';
    a.click();
    window.URL.revokeObjectURL(url);
}

function showLoading() {
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}
