# Internova

An AI-powered virtual career counselor that helps students and job seekers understand their market readiness, improve their resumes, prepare for interviews, and discover relevant internship opportunities.

## Overview

Internova is designed around a simple problem: having a resume does not necessarily mean being ready for the job market.

The platform analyzes a user's resume and provides actionable feedback about skills, career readiness, potential weaknesses, and interview preparation.

Instead of presenting generic career advice, Internova attempts to provide direct, practical feedback through multiple AI-powered workflows.

## Core Features

### Resume Analysis

Users can upload their resumes and receive AI-generated analysis of their skills, experience, and overall career readiness.

### Market Readiness Score

Generates a structured assessment of the user's current skills and readiness relative to expected market requirements.

### Why Not Hired

Provides direct feedback identifying potential weaknesses or gaps that may prevent a candidate from getting shortlisted.

### AI Roadmap

Generates a personalized improvement roadmap based on the candidate's current profile and identified skill gaps.

### Mock Interviews

Provides interactive interview preparation through AI-generated questions and conversational interview sessions.

The platform includes a virtual manager named **Alex** for interactive interview practice.

### Internship Finder

Helps users discover internship opportunities relevant to their profile and career direction.

### Resume Versioning

Tracks different versions and improvements of a user's resume over time.

## System Architecture

```text
                    User
                     |
                     v
              Flask Application
                     |
        +------------+------------+
        |            |            |
        v            v            v
 Resume Parser   AI Services   User System
        |            |            |
        |       +----+----+       |
        |       |         |       |
        |       v         v       |
        |    Gemini      Groq     |
        |       |         |       |
        +-------+---------+-------+
                |
                v
             SQLite
```

## Dual-LLM Architecture

Internova uses multiple LLM providers rather than relying on a single AI service.

### Primary

**Google Gemini**

```text
gemini-3.1-flash-lite
```

### Secondary / Fallback

**Groq**

```text
llama-3.1-8b-instant
llama-3.3-70b-versatile
```

The application can route specific tasks or fall back to another provider when the primary model is unavailable.

This approach improves resilience and allows different AI services to be used for different workloads.

## Resume Processing

Resume files are processed using:

* PyPDF2
* python-docx

A security-conscious approach is used for uploaded resumes: files are parsed in memory and the extracted text is processed without permanently storing the raw uploaded document on the server filesystem.

## Authentication

Internova supports:

* Google Sign-In through Firebase Admin SDK
* Email/password authentication

## Database

The application uses:

* SQLite
* SQLAlchemy ORM
* Flask-Migrate
* Alembic

Database migrations allow the schema to evolve without manually rebuilding the database.

## Credit System

AI generation can be computationally and financially expensive.

Internova therefore includes a built-in credit mechanism to limit generation requests and reduce API abuse.

This provides a basic application-level control over expensive AI operations.

## Tech Stack

### Backend

* Python 3
* Flask
* Jinja2
* SQLAlchemy
* Flask-Migrate
* Alembic

### Frontend

* HTML5
* CSS3
* Vanilla JavaScript
* Material Design 3

### AI

* Google Gemini API
* Groq API

### Document Processing

* PyPDF2
* python-docx

### Authentication

* Firebase Admin SDK

### Database

* SQLite

## Project Structure

```text
Internova/
├── app/
│   ├── routes/
│   ├── services/
│   ├── models/
│   ├── templates/
│   └── static/
├── migrations/
├── database/
├── tests/
├── requirements.txt
├── run.py
└── README.md
```

Update the structure to match the actual repository.

## Application Workflow

```text
Resume Upload
      |
      v
Document Parsing
      |
      v
Candidate Information
      |
      v
AI Analysis
      |
      +------------------+
      |                  |
      v                  v
Career Analysis     Interview Prep
      |                  |
      v                  v
Roadmap / Feedback   Mock Interview
      |
      v
Internship Discovery
```

## Security & Reliability

The project includes several practical safeguards:

* In-memory resume processing
* No permanent storage of raw uploaded resumes
* Input handling and validation
* Database-backed user management
* LLM fallback architecture
* API request credit limits

## Screenshots

Recommended screenshots:

### Dashboard

```text
![Internova Dashboard](screenshots/dashboard.png)
```

### Resume Analysis

```text
![Resume Analysis](screenshots/resume-analysis.png)
```

### Why Not Hired

```text
![Why Not Hired](screenshots/why-not-hired.png)
```

### Mock Interview

```text
![Mock Interview](screenshots/mock-interview.png)
```

You don't need all four. Use the strongest 2–4 screenshots.

## What I Learned

Building Internova provided practical experience with:

* Flask backend development
* REST/API integration
* LLM application architecture
* Multi-provider AI systems
* Document parsing
* Database design and migrations
* Authentication
* Session and user management
* API reliability and fallback strategies
* Secure handling of uploaded documents
* Building AI features around real application workflows

## Future Roadmap

Planned improvements include:

* Virtual Office simulation
* In-app partner internship opportunities
* Expanded career analytics
* More advanced resume comparison
* Additional AI providers
* More comprehensive automated testing

## Status

**Functional MVP — Active Development**

The core Internova workflow is functional, with additional career simulation and internship features planned for future development.

## Author

**Mantra Bareda**

B.Tech — Computer Science & Engineering (Artificial Intelligence)
Mandsaur University

[GitHub](YOUR_GITHUB_URL) · [LinkedIn](YOUR_LINKEDIN_URL)

