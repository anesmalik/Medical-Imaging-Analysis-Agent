# Medical Imaging Analysis Agent

A full-stack, multi-agent AI system for medical image analysis. Combines GPT-4o vision, automated literature search, and a self-review quality loop to produce structured, confidence-scored interpretations with PubMed references — delivered in real time via a Next.js frontend.

> ⚠️ **For educational and informational purposes only.** Not a substitute for professional medical diagnosis or clinical judgment.

---

## Features

- **GPT-4o Vision Analysis** — Deep interpretation of medical images with optional clinical context
- **Multi-Agent QA Loop** — A secondary reviewer agent scores quality (threshold: 0.7) and triggers re-analysis if needed (up to 2 iterations)
- **PubMed Literature Search** — Automatically retrieves up to 5 relevant references per analysis
- **Confidence Scoring** — Three-tier transparency: Low (<0.5), Medium (0.5–0.79), High (≥0.8)
- **Structured Output** — Consistent Pydantic-enforced schema for all responses
- **Real-Time Streaming** — Server-Sent Events (SSE) push live progress updates to the UI
- **Optional Tracing** — Langfuse integration for observability and debugging

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js 14)                     │
│  ┌──────────┐    ┌──────────────┐    ┌──────────────────────┐   │
│  │  Upload  │ →  │   Progress   │ →  │       Results        │   │
│  │   Page   │    │   Tracker    │    │  Findings / Refs     │   │
│  └──────────┘    └──────────────┘    └──────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           │  SSE stream / REST API
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Backend (FastAPI)                          │
│  ┌────────────────────────────────────────────────────────┐     │
│  │                   LangGraph Workflow                    │     │
│  │                                                         │     │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐             │     │
│  │  │ Analyzer │→ │  PubMed  │→ │ Reviewer │             │     │
│  │  │ (GPT-4o) │  │  Search  │  │(GPT-4o-  │             │     │
│  │  └──────────┘  └──────────┘  │  mini)   │             │     │
│  │                               └────┬─────┘             │     │
│  │                          ┌─────────┴──────────┐        │     │
│  │                     score≥0.7             score<0.7     │     │
│  │                          ↓                    ↓         │     │
│  │                      Finalize            Re-analyze     │     │
│  │                                         (max 2 iters)   │     │
│  └────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────┘
```

### Agent Workflow

| Step | Agent | Model | Role |
|------|-------|-------|------|
| 1 | Analyzer | GPT-4o | Vision-based image interpretation |
| 2 | Literature Search | PubMed API | Retrieve relevant references |
| 3 | Reviewer | GPT-4o-mini | Quality scoring & feedback |
| 4 | Finalize / Re-analyze | — | Route based on review score |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend framework | FastAPI + Uvicorn |
| Agent orchestration | LangChain + LangGraph |
| AI models | GPT-4o (analyzer), GPT-4o-mini (reviewer) |
| Data validation | Pydantic v2 |
| HTTP client | httpx |
| Frontend framework | Next.js 14 (App Router) |
| Language | TypeScript 5.3 |
| Styling | Tailwind CSS 3.4 |
| Icons | Lucide React |
| PDF export | html2pdf.js |
| Observability | Langfuse (optional) |

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- OpenAI API key

### Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Start server
uvicorn main:app --reload
```

API available at http://localhost:8000
Swagger docs at http://localhost:8000/docs

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Configure environment (optional)
cp .env.example .env.local
# Set NEXT_PUBLIC_API_URL if backend is not on localhost:8000

# Start dev server
npm run dev
```

UI available at http://localhost:3000

---

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | API info & disclaimer |
| GET | `/health` | Health check |
| POST | `/api/analyze` | Start analysis (multipart: image + optional clinical context) |
| GET | `/api/analyze/{id}/stream` | SSE live progress stream |
| GET | `/api/analyze/{id}/status` | Current status & progress |
| GET | `/api/analyze/{id}` | Final result |

---

## Environment Variables

### Backend (`backend/.env`)

```bash
# Required
OPENAI_API_KEY=sk-your-key-here

# Optional — model overrides
ANALYZER_MODEL=gpt-4o
REVIEWER_MODEL=gpt-4o-mini

# Optional — Langfuse tracing
LANGFUSE_ENABLED=false
LANGFUSE_PUBLIC_KEY=pk-...
LANGFUSE_SECRET_KEY=sk-...
LANGFUSE_HOST=https://cloud.langfuse.com
```

### Frontend (`frontend/.env.local`)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Project Structure

```
medical-imaging-agent/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Environment & model config
│   ├── requirements.txt
│   ├── agent/
│   │   ├── graph.py             # LangGraph workflow builder
│   │   ├── state.py             # AgentState dataclass
│   │   ├── nodes.py             # Workflow node implementations
│   │   ├── analyzer.py          # GPT-4o vision analyzer
│   │   ├── reviewer.py          # GPT-4o-mini quality reviewer
│   │   └── prompts.py           # System & user prompts
│   ├── routers/
│   │   └── analysis.py          # REST + SSE endpoints
│   ├── schemas/
│   │   └── models.py            # Pydantic output schemas
│   └── tools/
│       └── pubmed.py            # PubMed literature search
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx             # Image upload page
│   │   ├── layout.tsx           # Root layout
│   │   └── analysis/[id]/       # Results page
│   ├── components/              # ImageUpload, ProgressTracker, AnalysisResult, etc.
│   ├── hooks/
│   │   └── useAnalysisStream.ts # SSE streaming hook
│   ├── lib/
│   │   └── api.ts               # Backend API client
│   └── types/                   # TypeScript interfaces
│
└── README.md
```

---

## Analysis Output Schema

Each completed analysis returns a structured result:

```json
{
  "id": "uuid",
  "status": "completed",
  "result": {
    "image_type": "Chest X-Ray",
    "findings": ["..."],
    "impression": "...",
    "confidence": 0.85,
    "confidence_level": "High",
    "differential_diagnosis": ["..."],
    "recommendations": ["..."],
    "references": [
      {
        "title": "...",
        "authors": ["..."],
        "journal": "...",
        "year": 2024,
        "pmid": "..."
      }
    ]
  }
}
```

---

## Disclaimer

**This system is for educational and informational purposes only.**

Analysis is generated by an AI system and is **NOT** a substitute for professional medical diagnosis, advice, or treatment. Always consult qualified healthcare professionals for medical decisions. AI-assisted analysis must be reviewed and validated by licensed medical practitioners before any clinical use.

---

## License

MIT
