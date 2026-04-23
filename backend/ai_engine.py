"""
AI Engine — Google Gemini Integration (google-genai SDK)
Handles content generation for resumes and practical lab files.
"""
from google import genai
from google.genai import types
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))
MODEL = "gemini-2.0-flash"


def _clean_json_response(text: str) -> str:
    """Strip markdown code fences from Gemini response."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()


def _generate(prompt: str) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=4096,
        ),
    )
    return response.text


def generate_resume_content(data: dict) -> dict:
    """Generate polished resume content using Gemini."""
    prompt = f"""
You are an expert professional resume writer and career coach.
Based on the following user information, generate compelling, ATS-friendly resume content.
Use strong action verbs, quantify achievements where possible.

Return ONLY valid JSON (no markdown, no explanation) with this exact structure:
{{
  "summary": "Compelling 2-3 sentence professional summary",
  "experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "duration": "Month Year - Month Year",
      "bullets": [
        "Achievement/responsibility starting with action verb",
        "Another achievement with impact/metrics",
        "Third achievement"
      ]
    }}
  ],
  "education": [
    {{
      "degree": "Degree Name",
      "institution": "Institution Name",
      "year": "Year",
      "details": "GPA or relevant coursework (optional)"
    }}
  ],
  "skills": {{
    "technical": ["skill1", "skill2", "skill3"],
    "soft": ["skill1", "skill2", "skill3"]
  }},
  "projects": [
    {{
      "name": "Project Name",
      "description": "What it does and impact",
      "tech": "Technologies used"
    }}
  ]
}}

User Information:
{json.dumps(data, indent=2)}

Rules:
- If experience entries have descriptions, expand them into 3 impactful bullet points.
- If minimal info is provided, generate plausible professional content.
- Make the summary highlight the candidate's strongest value proposition.
- Return ONLY JSON. No markdown fences.
"""
    text = _clean_json_response(_generate(prompt))
    return json.loads(text)


def generate_practical_content(data: dict) -> dict:
    """Generate complete lab practical file content using Gemini."""
    language = data.get("language", "Python")
    prompt = f"""
You are an expert computer science/engineering professor writing a college lab practical file.
Generate complete, academically accurate content for this experiment.

Return ONLY valid JSON (no markdown, no explanation) with this exact structure:
{{
  "aim": "Clear, specific 1-2 sentence aim of the experiment",
  "theory": "Detailed theory explanation in 3-4 paragraphs covering concepts, background, and relevance",
  "apparatus": ["Software/Hardware item 1", "Software/Hardware item 2", "item 3"],
  "procedure": [
    "Step 1: Open the IDE / development environment",
    "Step 2: Detailed step",
    "Step 3: Detailed step",
    "Step 4: Run the program and observe output",
    "Step 5: Record the results"
  ],
  "code": "Complete working {language} code for this experiment (properly formatted, with comments)",
  "expected_output": "Description of what the output should look like when the program runs",
  "result": "Thus the program was successfully written and executed. [Describe what was demonstrated/achieved]",
  "viva_questions": [
    {{"question": "Conceptual question about the experiment?", "answer": "Clear, accurate answer"}},
    {{"question": "Another question?", "answer": "Answer"}},
    {{"question": "Third question?", "answer": "Answer"}},
    {{"question": "Fourth question?", "answer": "Answer"}},
    {{"question": "Fifth question?", "answer": "Answer"}}
  ]
}}

Experiment Details:
{json.dumps(data, indent=2)}

Rules:
- Code must be complete and runnable in {language}
- Theory should be academically precise
- Procedure should have at least 5 steps
- Viva must have exactly 5 questions
- Return ONLY JSON. No markdown fences.
"""
    text = _clean_json_response(_generate(prompt))
    return json.loads(text)


def edit_document_content(original_text: str, instruction: str) -> str:
    """Edit existing document content based on user instruction using Gemini."""
    prompt = f"""
You are a professional document editor. The user wants to edit their document.

USER INSTRUCTION:
{instruction}

ORIGINAL DOCUMENT TEXT:
{original_text}

Apply the requested changes accurately. Preserve the overall structure (sections, headings).
Return ONLY the complete edited document text - no explanation, no markdown fences, no comments.
The output should be the full document text after applying the edits.
"""
    return _generate(prompt).strip()


def improve_section(section_text: str, section_name: str, context: str = "") -> str:
    """Improve a specific document section using Gemini."""
    prompt = f"""
You are a professional document editor. Improve the following {section_name} section.
Make it more impactful, clear, and professional.
{f"Context about the document: {context}" if context else ""}

ORIGINAL {section_name.upper()}:
{section_text}

Return ONLY the improved text. No explanation, no markdown.
"""
    return _generate(prompt).strip()


def chat_with_document(document_text: str, user_message: str, history: list) -> str:
    """Chat with a document - answer questions or make targeted changes."""
    history_text = ""
    for msg in history[-6:]:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    prompt = f"""
You are an intelligent document assistant. The user has a document and wants to interact with it.

DOCUMENT CONTENT:
{document_text[:3000]}{"..." if len(document_text) > 3000 else ""}

CONVERSATION HISTORY:
{history_text}

USER MESSAGE:
{user_message}

Respond helpfully. If the user wants edits, describe what you changed.
If they ask questions about the document, answer from its content.
Keep responses concise and actionable.
"""
    return _generate(prompt).strip()
