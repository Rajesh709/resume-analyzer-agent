# 📄 Resume Analyzer AI Agent

> Upload your resume → Get instant AI feedback, ATS score & job role matches

Built with **LangGraph + GPT-4o-mini + FastAPI + Streamlit**

---

## ✨ Features

- 📤 Upload PDF, DOCX, or TXT resume
- 📊 Overall resume score (0–100)
- ✅ Strengths & ⚠️ Weaknesses with actionable fixes
- 🤖 ATS Compatibility Score — will your resume pass automated screening?
- 🎯 Job Role Matches — top roles with % match score
- 📝 Section-by-section feedback (Summary, Skills, Experience, Education)
- 🚀 Top 5 improvements in priority order
- 💡 Quick wins you can fix today
- 💬 Follow-up Q&A — ask anything about your resume

---

## 🏗️ Architecture

```
Upload Resume (PDF/DOCX)
        ↓
Extract Text (pdfplumber / python-docx)
        ↓
LangGraph Agent calls 3 tools:
  ├── analyze_resume_content   → structure, sections, action verbs
  ├── check_ats_compatibility  → ATS score, issues
  └── match_job_roles          → keyword-based role matching
        ↓
GPT-4o-mini generates complete structured feedback
        ↓
Display in Streamlit UI
        ↓
Ask follow-up questions (Redis remembers context)
```

---

## 📁 Project Structure

```
Chatbot_Agent/
├── app/
│   ├── agent/
│   │   ├── resume_agent.py    # LangGraph ReAct agent
│   │   └── prompts.py         # Expert career coach prompt
│   ├── tools/
│   │   └── resume_parser.py   # 3 analysis tools
│   ├── api/
│   │   ├── routes.py          # FastAPI endpoints
│   │   └── schemas.py         # Pydantic models
│   ├── memory/
│   │   └── redis_memory.py    # Redis chat history
│   └── main.py                # App entry point
├── streamlit_app.py           # Chat UI
├── docker/Dockerfile.api
└── requirements.txt
```

---

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/Rajesh709/resume-analyzer-agent.git
cd resume-analyzer-agent
python3.11 -m venv myenv
source myenv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 3. Start Redis
```bash
brew services start redis   # macOS
# or: docker run -d -p 6379:6379 redis
```

### 4. Run Backend
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

### 5. Run Frontend
```bash
streamlit run streamlit_app.py --server.port 8502
```

### 6. Open Browser
- **Chat UI:** http://localhost:8502
- **API Docs:** http://localhost:8002/docs

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/analyze` | Upload & analyze resume |
| POST | `/api/v1/chat` | Ask follow-up questions |
| DELETE | `/api/v1/session/{id}` | Clear chat history |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| AI Agent | LangGraph + GPT-4o-mini |
| Resume Parsing | pdfplumber, python-docx |
| Backend | FastAPI |
| Frontend | Streamlit |
| Memory | Redis |
| Language | Python 3.11 |

---

## 📊 What the Analysis Covers

| Section | Details |
|---------|---------|
| Overall Score | 0–100 based on completeness & quality |
| ATS Score | 0–100 — will it pass automated screening? |
| Job Matches | Top 10 roles with keyword match % |
| Sections | Summary, Experience, Education, Skills, Projects |
| Action Verbs | Count of strong action verbs used |
| Quantification | Whether achievements have numbers/metrics |
