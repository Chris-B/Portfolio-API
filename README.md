# Portfolio API

A FastAPI backend powering an interactive AI avatar that answers questions about me in first-person. The avatar speaks with a cloned voice and animated lip movements.

## Features

- **RAG (Retrieval-Augmented Generation)** — pgvector-powered semantic search over personal documents
- **LLM Integration** — OpenAI GPT-4o-mini for natural, context-aware responses
- **Text-to-Speech** — ElevenLabs voice cloning for realistic audio
- **Lip Sync** — Rhubarb-generated viseme data for mouth animations
- **Video Proxy** — Stream remote MP4 files with proper headers

## Tech Stack
- **Framework:** FastAPI + Uvicorn + SlowAPI
- **Database:** PostgreSQL + pgvector (Supabase)
- **AI/ML:** OpenAI, ElevenLabs
- **Storage:** AWS S3
- **Lip Sync:** Rhubarb Lip Sync

## Performance
Optimized pipeline with <5s end-to-end response time:
- Parallel lipsync + S3 upload
- Connection pool caching
- Phonetic lip-sync mode

## API Endpoints
|         Endpoint      | Method |      Description         |
|-----------------------|--------|--------------------------|
| `/api/ask`            |  POST  | Ask the avatar a question|
| `/api/documents`      |  POST  | Ingest documents for RAG |
| `/api/video/stream`   |  GET   | Proxy video streams      |
| `/api/health`         |  GET   | Health check             |

## Architecture

```
app/
├── core/                   # Core configuration and dependencies
│   ├── config.py           # Pydantic settings
│   └── dependencies.py     # Dependency injection
├── features/               # Feature-based modules
│   ├── ask/                # Q&A feature
│   │   ├── router.py       # API endpoints
│   │   ├── service.py      # Business logic
│   │   └── schemas.py      # Pydantic models
│   ├── documents/          # Document ingestion feature for RAG
│   │   ├── router.py       # API endpoints
│   │   ├── service.py      # Business logic
│   │   └── schemas.py      # Pydantic models
│   ├── health/             # Health check feature
│   │   └── router.py
│   └── video/              # Video fetching feature
│       ├── router.py       # API endpoints
│       ├── schemas.py      # Pydantic models
│       └── service.py      # Business logic
└── services/               # Shared services
    ├── llm.py              # OpenAI/LLM integration
    ├── tts.py              # ElevenLabs TTS
    ├── lipsync.py          # Rhubarb lip sync
    └── rag.py              # Vector search (pgvector)
    └── s3.py               # S3 storage
```

## Setup

1. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Install Rhubarb Lip Sync**
   - Download from: https://github.com/DanielSWolf/rhubarb-lip-sync/releases
   - Add to PATH or update path in `app/services/lipsync.py`

5. **Run the server**
   ```bash
   uvicorn main:app --reload
   ```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs

## Lip Sync Format

The API returns lip sync data in Rhubarb format:
```json
{
  "mouthCues": [
    {"start": 0.00, "end": 0.05, "value": "X"},
    {"start": 0.05, "end": 0.27, "value": "D"}
  ]
}
```

Viseme mapping:
- A → viseme_PP
- B → viseme_kk
- C → viseme_I
- D → viseme_aa
- E → viseme_O
- F → viseme_U
- G → viseme_FF
- H → viseme_TH
- X → viseme_PP (silence)
