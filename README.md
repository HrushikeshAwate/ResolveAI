# ResolveAI

ResolveAI is an engineering knowledge assistant. Upload a PDF, TXT, DOCX, or
PPTX file, then ask questions with filename-aware source citations.

## Local demo

The demo defaults to SQLite and persisted lexical retrieval, so it runs without
PostgreSQL, ChromaDB, or a Gemini key. Its answers are visibly labeled as local
retrieval results; it does not present this fallback as AI generation.

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
& 'C:\Program Files\nodejs\npm.cmd' run dev
```

Open http://localhost:5173. Optionally copy `.env.example` to `.env` and set
`GEMINI_API_KEY` for generated grounded answers. For production services, set
`DEMO_MODE=false` and supply PostgreSQL/Chroma settings.

## Checks

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest tests -q
cd ..\frontend
& 'C:\Program Files\nodejs\npm.cmd' run build
```
PS3
