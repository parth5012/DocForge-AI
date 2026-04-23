# AI-Powered DOCX Editor — Resume & Practical File Generator

A full-stack web application that uses **Google Gemini API (free tier)** to generate and edit `.docx` files for resumes and practical/lab record files, with rich formatting control and support for uploading & modifying existing DOCX files.

---

## User Review Required

> [!IMPORTANT]
> **Free API Choice**: The plan uses **Gemini 1.5 Flash** (generous free tier, 15 RPM, 1M TPM) via `google-generativeai`. If you prefer **Groq** (Llama 3 / Mixtral, free tier), let me know — both are easy to swap.

> [!IMPORTANT]
> **Practical Files**: I'm interpreting "practical files" as lab/practical record books (experiment name, aim, theory, procedure, code, output, result sections). If you mean something else (e.g., invoice, report, form), please clarify.

> [!WARNING]
> You will need to provide your own **Gemini API key** (free at [aistudio.google.com](https://aistudio.google.com)). It will be stored in a `.env` file during setup.

---

## Architecture

```
docx-editor/
├── backend/              # Python Flask API
│   ├── app.py            # Flask server & routes
│   ├── docx_engine.py    # python-docx formatting engine
│   ├── ai_engine.py      # Gemini API integration
│   ├── templates/        # DOCX template definitions
│   └── uploads/          # Temp uploaded files
├── frontend/             # Vanilla HTML/CSS/JS
│   ├── index.html        # Main SPA
│   ├── style.css         # Premium dark UI
│   └── app.js            # Frontend logic
├── requirements.txt
├── .env.example
└── run.py                # Entry point
```

---

## Proposed Changes

### Backend — Flask + python-docx + Gemini

#### [NEW] `backend/app.py`
Main Flask server with routes:
- `POST /api/generate` — AI-generates content and builds DOCX
- `POST /api/edit` — Accepts uploaded DOCX, edits with AI + user instructions
- `GET /api/download/<id>` — Downloads generated DOCX
- `POST /api/preview` — Returns HTML preview of document structure
- `GET /api/templates` — Lists available templates

#### [NEW] `backend/ai_engine.py`
Gemini integration:
- Takes user prompt + document type → returns structured JSON (sections, content, formatting hints)
- Supports "edit mode" where existing DOCX text is sent as context
- Retry logic and error handling

#### [NEW] `backend/docx_engine.py`
python-docx formatting engine:
- **Resume builder**: Name/contact header, Summary, Experience, Education, Skills, Projects sections with proper fonts, spacing, bullets
- **Practical file builder**: College header, Experiment No., Aim, Theory, Procedure (numbered), Code (Courier New), Output, Result, Signature sections
- **Edit mode**: Merge AI-generated content into existing DOCX structure
- Styling: custom fonts, colors, borders, tables, page margins

#### [NEW] `backend/templates/`
Predefined style configs (JSON):
- `resume_modern.json` — Clean single-column
- `resume_classic.json` — Two-column with sidebar
- `practical_standard.json` — College lab format

---

### Frontend — Premium SPA

#### [NEW] `frontend/index.html`
Single-page app with three modes:
1. **Create Resume** — Form-driven (name, contact, experience entries, skills, etc.)
2. **Create Practical File** — Form for experiment details + AI-fill
3. **Edit Existing DOCX** — Upload area + free-text instruction prompt

#### [NEW] `frontend/style.css`
- Dark glassmorphism theme (deep navy/purple gradient)
- Animated gradient hero section
- Card-based layout for sections
- Tab navigation with smooth transitions
- Drag-and-drop upload zone with animation
- Premium button styles with hover effects
- Google Fonts: Inter + JetBrains Mono (for code preview)

#### [NEW] `frontend/app.js`
- Tab switching, form validation
- Drag-and-drop file upload
- Live "AI thinking..." animation during generation
- Download trigger after generation
- Toast notifications for errors/success
- Dynamic form fields (add/remove experience entries)

---

### Configuration

#### [NEW] `.env.example`
```
GEMINI_API_KEY=your_key_here
FLASK_SECRET_KEY=change_me
```

#### [NEW] `requirements.txt`
```
flask
flask-cors
python-docx
google-generativeai
python-dotenv
```

#### [NEW] `run.py`
Single command startup: `python run.py`

---

## Key Features

| Feature | Detail |
|---|---|
| Resume generation | AI writes content from bullet points you provide |
| Practical file | AI fills Aim, Theory, Result from experiment name + topic |
| Upload & edit | Upload any DOCX, give instructions in plain English |
| Formatting control | Choose template, font, color scheme, page size |
| Section control | Add/remove/reorder sections via UI |
| Download | Instant `.docx` download |
| Preview | In-browser text preview before download |

---

## Verification Plan

### Automated
- Run `python run.py` → server starts on `http://localhost:5000`
- Test all three modes via browser subagent

### Manual Verification
- Open the app in browser, generate a resume, download and open in MS Word
- Upload an existing DOCX, edit it, verify changes are reflected
- Generate a practical file and verify section formatting

## Open Questions

1. **Groq vs Gemini?** Gemini Flash is the plan — say if you want Groq (Llama 3.3 70B).
2. **Practical file format**: Standard college lab record format (Aim, Theory, Procedure, Code, Output, Result) — is this correct?
3. **Resume templates**: Will generate 2 styles (modern + classic). Need more?
4. **Language for practical code sections**: Should the code in practical files default to Python, or let user choose?
