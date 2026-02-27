# AI Resume Analyzer

A robust Resume Analyzer powered by Google Gemini AI.

## Features
- Upload PDF or DOCX resumes.
- Paste Job Descriptions for tailored analysis.
- Get a Match Score (ATS score).
- Detailed feedback on missing keywords, formatting, and bullet points.
- "Search for matching jobs" link.

## Setup

1. **Install Python 3.8+**
2. **Create a Virtual Environment (Recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Get a Gemini API Key:**
   - Go to [Google AI Studio](https://aistudio.google.com/app/apikey).
   - Create a free API key.

## Usage

Run the application:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.
