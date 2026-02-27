import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import os
from utils import (
    extract_text_from_pdf,
    extract_text_from_docx,
    GeminiClient,
    clean_json_text,
)
from prompts import SYSTEM_PROMPT, ANALYSIS_PROMPT_TEMPLATE

# Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for visual appeal
st.markdown(
    """
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .metric-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
    }
    h1, h2, h3 {
        color: #2c3e50;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def display_gauge_chart(score):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": "ATS Score"},
            gauge={
                "axis": {"range": [None, 100]},
                "bar": {"color": "#2c3e50"},
                "steps": [
                    {"range": [0, 50], "color": "#ffcdd2"},
                    {"range": [50, 75], "color": "#fff9c4"},
                    {"range": [75, 100], "color": "#c8e6c9"},
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "thickness": 0.75,
                    "value": score,
                },
            },
        )
    )

    fig.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def main():
    # Sidebar
    st.sidebar.title("Resume Analyzer 🚀")
    st.sidebar.markdown("Optimize your resume for ATS and get hired faster.")

    api_key = st.sidebar.text_input(
        "Enter Gemini API Key",
        type="password",
        help="Get your key from Google AI Studio",
    )

    uploaded_file = st.sidebar.file_uploader(
        "Upload Resume (PDF/DOCX)", type=["pdf", "docx"]
    )

    # Main Content
    st.title("AI Resume & Job Matcher")
    st.markdown(
        "Upload your resume and paste the job description to get a detailed analysis."
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        job_description = st.text_area(
            "Paste Job Description (Optional)",
            height=300,
            placeholder="Paste the job description here...",
        )

    with col2:
        if uploaded_file is not None:
            st.success(f"File Uploaded: {uploaded_file.name}")
            # Extract text based on file type
            if uploaded_file.type == "application/pdf":
                resume_text = extract_text_from_pdf(uploaded_file)
            else:
                resume_text = extract_text_from_docx(uploaded_file)

            if resume_text.startswith("Error"):
                st.error(resume_text)
                resume_text = ""  # Clear it so we don't analyze the error message
            else:
                st.info("Resume Text Extracted Successfully")
                with st.expander("Show Extracted Text"):
                    st.text(resume_text[:1000] + "...")
        else:
            st.info("Please upload a resume to proceed.")
            resume_text = ""

    if st.button("Analyze Resume"):
        if not api_key:
            st.error("Please enter your Gemini API Key in the sidebar.")
            return

        if not uploaded_file:
            st.error("Please upload a resume first.")
            return

        if not resume_text:
            st.error(
                "Could not extract text from the resume. Please ensure the file is not corrupted or password protected."
            )
            return

        with st.spinner("Analyzing resume against job description..."):
            client = GeminiClient(api_key)
            full_prompt = (
                SYSTEM_PROMPT
                + "\n"
                + ANALYSIS_PROMPT_TEMPLATE.format(
                    resume_text=resume_text,
                    job_description=job_description
                    if job_description
                    else "General Software Engineering Role",
                )
            )

            response_text = client.generate_content(full_prompt)

            # Check for API errors
            if response_text.startswith("API Error") or response_text.startswith(
                "Error"
            ):
                st.error(response_text)
                return

            try:
                # Parse JSON
                cleaned_json = clean_json_text(response_text)
                analysis = json.loads(cleaned_json)

                # Dashboard Layout
                st.markdown("---")
                st.header("Analysis Results")

                # Top Row: Score & Summary
                res_col1, res_col2 = st.columns([1, 2])

                with res_col1:
                    display_gauge_chart(analysis.get("score", 0))

                with res_col2:
                    st.subheader("Summary")
                    st.write(analysis.get("summary", "No summary available."))
                    st.subheader("Match Analysis")
                    st.write(
                        analysis.get(
                            "job_match_analysis", "No match analysis available."
                        )
                    )

                # Middle Row: Strengths & Weaknesses
                st.markdown("---")
                sw_col1, sw_col2 = st.columns(2)

                with sw_col1:
                    st.subheader("✅ Strengths")
                    for strength in analysis.get("strengths", []):
                        st.markdown(f"- {strength}")

                with sw_col2:
                    st.subheader("⚠️ Areas for Improvement")
                    for weakness in analysis.get("weaknesses", []):
                        st.markdown(f"- {weakness}")

                # Keywords Section
                st.markdown("---")
                st.subheader("🔑 Missing Keywords")
                keywords = analysis.get("missing_keywords", [])
                if keywords:
                    st.markdown(
                        f"Adding these keywords may improve your ATS score: **{', '.join(keywords)}**"
                    )
                else:
                    st.success("Great job! Your resume contains relevant keywords.")

                # Bullet Point Improvements
                st.markdown("---")
                st.subheader("📝 Bullet Point Suggestions")
                for item in analysis.get("bullet_point_improvements", []):
                    with st.expander(f"Improve: {item.get('original', '')[:50]}..."):
                        st.markdown(f"**Critique:** {item.get('critique')}")
                        st.markdown(f"**Suggestion:** `{item.get('suggestion')}`")

                # Job Search Link
                st.markdown("---")
                job_query = "Software Engineer"  # Default
                if job_description:
                    # Simple heuristic: take first 5 words or user input
                    job_query = " ".join(job_description.split()[:5])

                st.markdown(
                    f"### 🔎 [Search for matching jobs on Google](https://www.google.com/search?q={job_query.replace(' ', '+')}+jobs)"
                )

            except json.JSONDecodeError:
                st.error("Failed to parse AI response. Here is the raw output:")
                st.text(response_text)
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")


if __name__ == "__main__":
    main()
