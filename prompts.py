SYSTEM_PROMPT = """
You are an expert Technical Recruiter and Application Tracking System (ATS) specialist. 
Your goal is to analyze resumes against specific job descriptions to maximize the candidate's interview chances.
Provide honest, constructive, and actionable feedback.
"""

ANALYSIS_PROMPT_TEMPLATE = """
Analyze the following resume text against the provided job description.
If no job description is provided, analyze the resume for general best practices and strength.

Return the response in strictly valid JSON format with the following structure:
{{
  "score": <0-100 integer>,
  "summary": "<1-2 sentence overview of the candidate's fit>",
  "missing_keywords": ["<keyword1>", "<keyword2>"],
  "formatting_issues": ["<issue1>", "<issue2>"],
  "profile_summary": "<A professional summary suitable for the resume>",
  "strengths": ["<strength1>", "<strength2>"],
  "weaknesses": ["<weakness1>", "<weakness2>"],
  "bullet_point_improvements": [
    {{
      "original": "<original bullet text>",
      "critique": "<why it is weak>",
      "suggestion": "<rewrite with metrics/action verbs>"
    }}
  ],
  "job_match_analysis": "<Brief analysis of how well the candidate matches the specific job>"
}}

RESUME TEXT:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""
