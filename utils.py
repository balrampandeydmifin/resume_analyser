import pdfminer.high_level
import docx
import requests
import json
import re
import tempfile
import os


def extract_text_from_pdf(uploaded_file):
    """Extracts text from a PDF file using pdfminer.six."""
    temp_path = None
    try:
        # Create a temporary file to save the uploaded content
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(uploaded_file.read())
            temp_path = temp_file.name

        # Extract text from the temporary file
        text = pdfminer.high_level.extract_text(temp_path)

        # Clean up temp file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        return text
    except Exception as e:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_docx(uploaded_file):
    """Extracts text from a DOCX file."""
    try:
        doc = docx.Document(uploaded_file)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        return "\n".join(full_text)
    except Exception as e:
        return f"Error extracting DOCX: {str(e)}"


class GeminiClient:
    def __init__(self, api_key):
        self.api_key = api_key
        # Using Gemini 1.5 Flash for speed/cost effectiveness, can switch to Pro
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    def generate_content(self, prompt):
        headers = {"Content-Type": "application/json"}
        # Wrap prompt in content structure
        data = {"contents": [{"parts": [{"text": prompt}]}]}

        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}", headers=headers, json=data
            )
            response.raise_for_status()
            result = response.json()

            # Extract text from response
            try:
                text = result["candidates"][0]["content"]["parts"][0]["text"]
                return text
            except (KeyError, IndexError):
                return "Error: Unexpected response format from Gemini API."

        except requests.exceptions.HTTPError as e:
            return f"API Error: {e.response.text if e.response else str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"


def clean_json_text(text):
    """Cleans JSON text returned by LLM (removes markdown code blocks)."""
    # Remove markdown code blocks
    text = re.sub(r"```json\n", "", text)
    text = re.sub(r"```", "", text)
    # Remove any leading/trailing whitespace
    return text.strip()
