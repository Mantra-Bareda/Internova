# Internova — Project Details

Last Updated: 2026-12-26

## 1. Overview

**Internova** is a Flask-based career readiness and internship preparation web application. It extracts text from uploaded PDF or DOCX resumes, evaluates candidate readiness using Gemini and Groq LLM pipelines, tracks iterative resume versions, and provides personalized career roadmaps, internship discovery, career alignment analysis, and mock interview practice.

- **Problem it solves:** Students and early-career applicants often submit resumes without knowing why they are rejected or which concrete technical gaps to close first. Internova turns a raw resume into a structured 0–100 Skill Score, a candid "Why Not Hired" gap analysis, a step-by-step roadmap, and role-specific interview preparation.
- **Target users / roles:**
  - **Students / Candidates (Standard User):** Upload and version resumes, run AI analyses, generate roadmaps, find internships, and practice mock interviews using account credits.
  - **Administrator (`ADMIN_EMAIL`):** Accesses `/admin` to view user accounts and update user credit balances.

---

## 2. Deployment & Live Links

| Component | Hosting Platform | Live URL / Endpoint | Branch / Auto-Deploy | Notes / Keep-Alive |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend (Jinja2 Templates + Static CSS/JS)** | Render (Web Service) | https://internova-6l75.onrender.com/ | `main` (Public Git repo; manual deploy via Render dashboard) | Served directly by Flask/Gunicorn; Free tier spins down on inactivity. |
| **Backend (Flask + Gunicorn)** | Render (Python 3.11.9) | https://internova-6l75.onrender.com/ | `main` (`gunicorn internova_app:app`) | Port bound automatically by Render (`0.0.0.0:$PORT`). |
| **Database (SQLite)** | Render (Local container disk) | `sqlite:///internova.db` (`instance/internova.db`) | Initialized on app startup via `db.create_all()` | Ephemeral on Render Free tier unless a persistent disk or external DB is attached. |
| **Auth (Firebase Google Sign-In)** | Firebase Authentication | Client SDK -> `/api/auth/google` | Managed via Firebase project & Render Secret File | Requires `FIREBASE_KEY_PATH=/etc/secrets/firebase-auth.json` on Render. |
| **Storage (Uploaded Resume Text)** | SQLite (`Resume` table) | Stored as extracted text in DB | N/A | `.pdf` and `.docx` files are parsed in memory (`PyPDF2`, `python-docx`); raw binaries are not persisted. |

---

## 3. Key Features (Verified from Codebase)

- **Public Landing Page (`/`):** Art Deco dark-gold landing page with an interactive 3-tab diagnostic preview (`01. Skill Score`, `02. Roadmap`, `03. Interview`), a 3-stage workflow overview, a sample version diff table, and direct Google Sign-In / Registration entry points; authenticated sessions redirect to `/dashboard/<user_id>`.
- **Firebase Google Authentication (`/login`, `/register`, `/api/auth/google`, `/logout`):** Verifies Firebase ID tokens server-side with `firebase-admin`, automatically provisions new `User` records with 10 starting credits, and manages Flask `session['user_id']`.
- **Resume Upload & Version Tracking (`/upload_resume`, `/upload_version/<parent_resume_id>`, `/resume/<resume_id>`, `/api/delete_resume/<resume_id>`):** Parses `.pdf` and `.docx` resumes, stores versioned `Resume` records linked via `parent_resume_id`, and supports AI-assisted version comparison (`generate_version_comparison`).
- **Resume Analysis & Skill Score (`/api/analyze_profile/<resume_id>`):** Generates and caches JSON diagnostics containing a 0–100 `skill_score`, a 3-step `roadmap`, `skills_to_improve` with learning links, `internship_recommended`, `portfolio_design_rating`, `portfolio_suggestions`, and a `"why_not_hired"` gap report.
- **On-Demand Credit-Gated Analysis Generation (`/api/generate_advanced_content/<resume_id>`):** Generates and caches additional resume modules (`internships`, `interview_questions`, `career_alignment`, `roadmap_options`) on demand.
- **Internship Finder (`/internship_finder/<resume_id>`, `/api/find_internships/<resume_id>`):** Matches candidate resume text and cached analysis to relevant internship roles.
- **Mock Interview Questions & Simulator (`/mock_interview_questions/<resume_id>`, `/api/generate_interview_questions/<resume_id>`, `/api/mock_interview`):** Generates role-specific interview questions and runs conversational mock interview sessions (`InterviewSession`).
- **Career Roadmap & Interactive Chat (`/roadmap/<resume_id>`, `/api/roadmap_options/<resume_id>`, `/api/roadmap_generate/<resume_id>`, `/api/roadmap_chat/<resume_id>`):** Generates target career options, builds a tailored roadmap for the selected path, and provides a contextual Roadmap Chat assistant.
- **Career Alignment (`/career_alignment/<resume_id>`, `/api/career_alignment/<resume_id>`):** Evaluates alignment between candidate strengths/profile and long-term career directions.
- **User Account & Profile (`/account`):** Allows authenticated users to view credits and save profile metadata (`first_name`, `middle_name`, `last_name`, `headline`, `bio`, `skills`, `education_details`, `experience_details`, `linkedin_url`, `github_url`, `portfolio_url`).
- **Admin Credit Management (`/admin`, `/api/admin/update_credits`):** Restricts access to the configured `ADMIN_EMAIL` user and enables updating any user's credit balance.

### Planned / Roadmap
- **Virtual Office (`/virtual_office/<resume_id>`):** Currently renders a "Coming soon" template (`templates/virtual_office.html`) for simulated workplace tasks.
- **In-App Partner Internships (`/in_app_internships/<resume_id>`):** Currently renders a "Coming soon" template (`templates/in_app_internships.html`) for partner internship tracks.

---

## 4. How It Works (Architecture & Flow)

### Core User & Backend Flow
1. **Authentication:** An unauthenticated visitor lands on `/` (`templates/index.html`) and clicks **Sign in with Google** (`/login`) or **Create an account** (`/register`). Firebase client SDK completes Google Sign-In and `POST`s the `id_token` to `/api/auth/google`. Flask verifies the token via `firebase_admin.auth.verify_id_token`, creates or loads the `User` row in SQLite, sets `session['user_id']`, and redirects to `/dashboard/<user_id>`.
2. **Resume Ingestion:** On `/dashboard/<user_id>`, the user uploads a `.pdf` or `.docx` file to `/upload_resume` (or `/upload_version/<parent_resume_id>` for revisions). `extract_text_from_file()` extracts plain text using `PyPDF2` or `python-docx` and stores it in the `Resume` table.
3. **AI Processing & Caching:** Opening `/resume/<resume_id>` or invoking `/api/analyze_profile/<resume_id>` and `/api/generate_advanced_content/<resume_id>` checks cached JSON columns on `Resume`. When uncached, `gemini_service.py` calls Google Gemini (`gemini-3.1-flash-lite`) or Groq fallback models (`llama-3.1-8b-instant`, `llama-3.3-70b-versatile`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3-32b`, `qwen/qwen3.6-27b`), deducts credits as configured, and caches the JSON response in SQLite.
4. **Interactive Modules:** Subsequent requests to `/roadmap/<id>`, `/internship_finder/<id>`, `/mock_interview_questions/<id>`, and `/career_alignment/<id>` read cached results or stream new AI responses (`api_roadmap_chat`, `mock_interview`).

### Architecture Diagram
```text
Browser (Jinja2 HTML/CSS/JS + Firebase Auth SDK)
   |
   | HTTPS (Session Cookie / JSON POST)
   v
Flask App (internova_app.py via Gunicorn)
   |---> Firebase Admin SDK (verify_id_token)
   |---> PyPDF2 / python-docx (in-memory resume text extraction)
   |---> SQLAlchemy / SQLite (User, UserProfile, Resume, Task, InterviewSession)
   |---> gemini_service.py
           |---> Google Gemini API (gemini-3.1-flash-lite)
           |---> Groq API (multi-model JSON fallback)
```

---

## 5. Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | HTML5, Jinja2 Templates, Vanilla JS | Server-rendered pages, interactive tabs, Firebase client auth |
| **Styling / UI** | Custom CSS (`style.css`, `material-design-3.css`), `Marcellus` + `Josefin Sans` fonts | Art Deco dark-gold theme (`#0A0A0A`, `#141414`, `#D4AF37`, `#F2F0E4`) |
| **Backend** | Python 3.11.9, Flask 3.0.0, Flask-SQLAlchemy 3.1.1, Flask-Migrate 4.1.0 | Routing, session management, ORM, schema migrations |
| **Database** | SQLite (`instance/internova.db`), Alembic 1.18.4 | Relational storage for users, profiles, versioned resumes, cached AI JSON |
| **Authentication** | Firebase Auth (Client SDK v10.12.2) + `firebase-admin` 7.4.0 | Google OAuth popup sign-in & server-side ID token verification |
| **AI / Parsing** | `google-generativeai` 0.3.1, Groq REST API (`requests`), `PyPDF2`, `python-docx` | Resume text extraction, career diagnostics, roadmaps, mock interviews |
| **Deployment / Tooling** | Gunicorn 23.0.0, `python-dotenv`, Render, GitHub | WSGI production server, env loading, hosting |

---

## 6. Project Structure

```text
Internova/
├── internova_app.py           # Main Flask app, routes, auth verification, and API endpoints
├── databases.py               # SQLAlchemy models (User, Resume, Task, InterviewSession, UserProfile)
├── gemini_service.py          # Gemini & Groq LLM integration functions
├── run_migrations.py          # Helper script for database migrations
├── requirements.txt           # Pinned Python dependencies including gunicorn
├── .python-version            # Pins Python 3.11.9 for Render compatibility
├── .env.example               # Template of required environment variable names
├── .gitignore                 # Excludes .env, firebase-auth.json, instance/, .venv/
├── AGENTS.md                  # Persistent repository maintenance rules for AI agents
├── PROJECT_DETAILS.md         # Canonical project documentation (this file)
├── README.md                  # Project overview and usage guide
├── migrations/                # Alembic migration configuration and version scripts
├── static/
│   ├── css/
│   │   ├── style.css          # Core Art Deco theme tokens and layout styles
│   │   └── material-design-3.css # Material You CSS variables and utility classes
│   └── js/main.js             # Client-side helper scripts
└── templates/
    ├── base.html              # Shared HTML shell, sticky navbar, and footer
    ├── index.html             # Public landing page with interactive diagnostic preview
    ├── login.html             # Google Sign-In page
    ├── register.html          # Google Sign-Up page
    ├── dashboard.html         # Authenticated user workspace & resume upload/list
    ├── resume.html            # Resume diagnostic report, version history, and actions
    ├── roadmap.html           # Target career roadmap & AI chat interface
    ├── internship_finder.html # Matched internship recommendations view
    ├── mock_interview_questions.html # Role-specific interview question practice
    ├── career_alignment.html  # Long-term career alignment report
    ├── account.html           # User profile and credit balance page
    ├── admin.html             # Admin credit management panel
    ├── virtual_office.html    # Planned / Coming Soon page
    └── in_app_internships.html # Planned / Coming Soon page
```

---

## 7. Authentication & Roles

- **Auth Provider:** Firebase Authentication with **Google Sign-In** (`GoogleAuthProvider` + `signInWithPopup` on the client; `firebase_admin.auth.verify_id_token` on the server at `/api/auth/google`). No local email/password login form is active.
- **Self-Registration:** **Enabled.** First-time Google sign-in automatically creates a `User` row (with `username=email` and `credits=10`) via `/login` or `/register`.
- **Roles & Access Control:**
  - **Authenticated User:** Routes (`/dashboard/<user_id>`, `/account`, `/resume/<id>`, `/roadmap/<id>`, `/internship_finder/<id>`, `/mock_interview_questions/<id>`, `/career_alignment/<id>`) check `'user_id' in session` and verify ownership (`resume.user_id == session['user_id']`).
  - **Admin:** `/admin` and `/api/admin/update_credits` check that the logged-in user's `username` matches the `ADMIN_EMAIL` environment variable.

---

## 8. Environment Variables & Secrets Required

| Variable / Secret File | Required On | Purpose |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | Local & Render | API key for Google Gemini (`gemini-3.1-flash-lite`) |
| `GROQ_API_KEY` | Local & Render | API key for Groq fallback models (`call_groq_with_fallback`) |
| `ADMIN_EMAIL` | Local & Render | Email address granted access to `/admin` credit controls |
| `SECRET_KEY` | Render (optional locally) | Flask session signing key (falls back to dev default if unset) |
| `FIREBASE_KEY_PATH` | Render (optional locally) | Path to Firebase service account JSON (e.g. `/etc/secrets/firebase-auth.json`) |
| `firebase-auth.json` | Local root & Render Secret File | Firebase Admin SDK service account credentials (never committed to Git) |

---

## 9. Local Setup & Run Commands

```bash
# 1. Clone the repository and enter the directory
git clone https://github.com/Mantra-Bareda/Internova.git
cd Internova

# 2. Create and activate a virtual environment (Python 3.11.9)
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables & Firebase credentials
cp .env.example .env
# Edit .env with your GEMINI_API_KEY, GROQ_API_KEY, and ADMIN_EMAIL
# Place your Firebase service account file as firebase-auth.json in the repo root

# 5. Run development server
python internova_app.py

# 6. Run production WSGI server (Linux / Render)
gunicorn internova_app:app
```

---

## 10. Changelog / Last Updated

| Date | Change Summary | Files Touched |
| :--- | :--- | :--- |
| 2026-12-26 | Created `PROJECT_DETAILS.md` and `AGENTS.md` with auto-update documentation rule | `PROJECT_DETAILS.md`, `AGENTS.md` |
| 2026-12-25 | Redesigned public landing page (`/`) with Art Deco anti-slop hierarchy, interactive 3-tab diagnostic preview, and authenticated `/` redirect | `templates/index.html`, `templates/base.html`, `static/css/style.css`, `internova_app.py` |
| 2026-12-25 | Prepared Render deployment (`gunicorn`, `FIREBASE_KEY_PATH` env support, pinned Python `3.11.9`) | `requirements.txt`, `internova_app.py`, `.python-version` |
