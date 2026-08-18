# VisionAttend AI
## AI-Based Smart Attendance Monitoring System

VisionAttend AI is an intelligent attendance management system with **face recognition**, **ML analytics**, and a **multi-provider AI assistant**.

---

## Quick Start

```bash
cd VisionAttend-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Configure `.env`:

```env
AI_PROVIDER=gemini
GOOGLE_API_KEY=your_key_here
```

Supported providers: `gemini`, `openai`, `anthropic`, `groq`, `openrouter`

---

## Demo Login

| Role | Email | Password |
|------|-------|----------|
| Student | student@gmail.com | 1234 |
| Teacher | teacher@gmail.com | 1234 |
| Manager | manager@gmail.com | 1234 |

---

## Project Structure

```
VisionAttend-AI/
├── app.py                      # Login
├── ai/                         # AI layer (providers, services, prompts, tools)
├── ai_analytics.py             # ML analytics
├── components/                 # Premium UI components
├── pages/                      # Role dashboards + AI Assistant
├── streamlit_attendance.py     # Live face recognition
└── attendance.db               # SQLite database
```

---

## AI Features

- Natural language attendance queries
- AI-generated summaries and reports
- At-risk analysis with LLM recommendations
- Streaming AI assistant with conversation memory
- Provider abstraction (swap via `.env`)
