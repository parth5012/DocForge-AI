# DocForge AI

> **AI-powered DOCX editor** — Generate professional resumes and college lab practical files, or edit any Word document using plain English instructions. Powered by Google Gemini 2.0 Flash.

![DocForge AI](https://img.shields.io/badge/Gemini-2.0%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![python-docx](https://img.shields.io/badge/python--docx-1.2-2D6DB5?style=for-the-badge)

---

## Features

| Feature | Description |
|---|---|
| **Resume Builder** | Fill in your details; AI generates ATS-friendly bullet points, professional summary, and skills |
| **Practical / Lab File Generator** | Enter an experiment name and AI writes Aim, Theory, Procedure, complete Code, Result, and 5 Viva Q&As |
| **Edit Any DOCX** | Upload any `.docx` file and describe changes in plain English — AI applies them |
| **Quick Edit Presets** | One-click prompts: Improve Bullets, Fix Grammar, Add Metrics, Formalize Tone, etc. |
| **Chat with Document** | Ask questions about an uploaded document or request targeted edits via chat |
| **Instant Download** | Download the generated `.docx` directly from the browser |

---

## Screenshots

The app runs at **http://localhost:5000** with a premium dark glassmorphism UI.

**Three tabs:**
- `Resume Builder` — dynamic form with Experience, Education, Skills, Projects
- `Practical File` — college lab record generator with 8 auto-filled sections
- `Edit DOCX` — drag-and-drop upload with natural language editing + chat

---

## Project Structure

```
docforge-ai/
├── backend/
│   ├── __init__.py
│   ├── app.py            # Flask API server
│   ├── ai_engine.py      # Gemini 2.0 Flash integration
│   ├── docx_engine.py    # python-docx formatting engine
│   └── uploads/          # Temp generated files (auto-created)
├── frontend/
│   ├── index.html         # Single-page app
│   ├── style.css          # Dark glassmorphism theme
│   └── app.js             # Frontend logic
├── .env                   # Your API key (not committed)
├── .env.example           # Template
├── requirements.txt
└── run.py                 # Entry point
```

---

## Getting Started

### 1. Prerequisites

- Python 3.9 or higher
- A free **Gemini API key** from [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### 2. Clone / Download

```bash
git clone https://github.com/yourname/docforge-ai.git
cd docforge-ai
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Copy the example env file and add your Gemini key:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Open `.env` and replace the placeholder:

```env
GEMINI_API_KEY=your_actual_gemini_key_here
FLASK_SECRET_KEY=change_me_to_random_string
```

### 5. Run

```bash
python run.py
```

Then open your browser at **http://localhost:5000**

---

## API Reference

All endpoints are served under `/api/`.

### `POST /api/generate/resume`

Generate a formatted resume DOCX.

**Request body (JSON):**
```json
{
  "userData": {
    "name": "Jane Doe",
    "email": "jane@example.com",
    "phone": "+91 98765 43210",
    "location": "Mumbai, India",
    "linkedin": "linkedin.com/in/janedoe",
    "github": "github.com/janedoe",
    "job_title": "Software Engineer",
    "technical_skills": "Python, React, Docker, AWS",
    "soft_skills": "Leadership, Communication",
    "experience": [
      {
        "title": "Backend Engineer",
        "company": "Acme Corp",
        "duration": "Jan 2022 – Present",
        "description": "Built REST APIs, led a team of 4"
      }
    ],
    "education": [
      {
        "degree": "B.Tech – Computer Science",
        "institution": "MIT Institute of Technology",
        "year": "2020–2024",
        "details": "CGPA: 8.9"
      }
    ],
    "projects": [
      {
        "name": "E-Commerce Platform",
        "tech": "React, Node.js, MongoDB",
        "description": "Full-stack platform with 10k+ users"
      }
    ]
  }
}
```

**Response:**
```json
{
  "success": true,
  "fileId": "uuid-here",
  "preview": { "summary": "...", "skills": {...}, ... },
  "message": "Resume generated successfully!"
}
```

---

### `POST /api/generate/practical`

Generate a college lab practical file DOCX.

**Request body (JSON):**
```json
{
  "userData": {
    "college": "ABC Institute of Technology",
    "department": "Computer Science & Engineering",
    "subject": "Data Structures Lab",
    "student_name": "Rahul Sharma",
    "roll_no": "CS2021045",
    "semester": "5th Semester",
    "academic_year": "2024–25",
    "exp_no": "3",
    "date": "2024-11-15",
    "experiment_name": "Implementation of Binary Search Tree",
    "language": "Python",
    "topic_area": "Data Structures & Algorithms"
  }
}
```

**Response:**
```json
{
  "success": true,
  "fileId": "uuid-here",
  "preview": { "aim": "...", "result": "...", "viva_questions": [...] },
  "message": "Practical file generated successfully!"
}
```

---

### `POST /api/extract`

Extract text content from an uploaded DOCX (multipart form).

**Form fields:** `file` (the `.docx` file)

**Response:**
```json
{
  "success": true,
  "data": {
    "full_text": "full document text...",
    "word_count": 542,
    "paragraphs": [...]
  }
}
```

---

### `POST /api/edit`

Edit an uploaded DOCX using AI (multipart form).

**Form fields:**
- `file` — the `.docx` file
- `instruction` — edit instructions in plain English

**Response:**
```json
{
  "success": true,
  "fileId": "uuid-here",
  "preview": { "edited_text": "first 600 chars..." },
  "message": "Document edited successfully!"
}
```

---

### `POST /api/improve`

Improve a specific section of text.

**Request body (JSON):**
```json
{
  "text": "Original section text...",
  "section": "summary",
  "context": "Software engineer with 5 years experience"
}
```

**Response:**
```json
{
  "success": true,
  "improved": "Improved text..."
}
```

---

### `POST /api/chat`

Chat with a loaded document.

**Request body (JSON):**
```json
{
  "documentText": "Full document content...",
  "message": "What skills does this candidate have?",
  "history": []
}
```

**Response:**
```json
{
  "success": true,
  "reply": "The candidate has the following skills: ..."
}
```

---

### `GET /api/download/<fileId>?name=filename.docx`

Download a generated DOCX file by its ID.

---

### `GET /api/health`

Health check — returns whether the Gemini API key is configured.

```json
{
  "status": "ok",
  "gemini_key_configured": true
}
```

---

## Practical File — Sections Generated

When you create a practical/lab file, the AI automatically generates all of the following:

| Section | Content |
|---|---|
| **Header** | College name, department, subject |
| **Student Info** | Name, roll no., semester, academic year (table) |
| **Experiment No.** | With experiment name and date |
| **Aim** | 1–2 sentence objective |
| **Theory** | 3–4 academic paragraphs |
| **Requirements / Apparatus** | Bulleted list of software/hardware |
| **Procedure** | Numbered step-by-step instructions |
| **Code** | Complete working program in chosen language (Courier New) |
| **Expected Output** | Description of program output |
| **Result** | Conclusion statement |
| **Viva Questions** | 5 Q&A pairs |
| **Signatures** | Student + Faculty signature section |

**Supported languages:** Python, C, C++, Java, JavaScript, SQL, R, MATLAB

---

## Resume — Formatting Details

| Element | Style |
|---|---|
| Name | Calibri 26pt, bold, centered |
| Contact line | `email • phone • location • LinkedIn • GitHub` |
| Section headings | Calibri 10.5pt, bold, UPPERCASE, blue underline rule |
| Experience | Job title + company + duration (right-aligned tab) |
| Bullets | Calibri 10pt, List Bullet style |
| Skills | Technical & Soft Skills on separate lines |
| Projects | Indented, blue project name + tech stack |

---

## Tech Stack

| Layer | Technology |
|---|---|
| AI Model | Google Gemini 2.0 Flash (`google-genai` SDK) |
| Backend | Python 3.9+ / Flask 3.x |
| DOCX Generation | `python-docx` 1.2 |
| Frontend | Vanilla HTML5 / CSS3 / JavaScript (no frameworks) |
| CORS | `flask-cors` |
| Config | `python-dotenv` |

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | **Yes** | Your Google Gemini API key |
| `FLASK_SECRET_KEY` | No | Flask session secret (change in production) |

---

## Limitations & Notes

- **Free tier**: Gemini 2.0 Flash free tier allows 15 requests/minute and 1M tokens/day — more than enough for personal use.
- **File cleanup**: Generated files are stored in `backend/uploads/` and are not automatically deleted. You can safely delete them manually.
- **Edit mode**: The DOCX edit feature rewrites paragraph text while preserving run-level formatting (font, size, bold, italic, color). Complex multi-column layouts may not be fully preserved.
- **Development server**: `python run.py` uses Flask's built-in development server. For production, use Gunicorn or uWSGI.

---

## License

MIT License — free to use and modify.

---

## Author

Built with **DocForge AI** — AI-powered document generation for students and professionals.
