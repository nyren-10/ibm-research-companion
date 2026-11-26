"""FastAPI Backend Application for Research Agent Dashboard."""

import os
import json
import uuid
import asyncio
import logging
from typing import Optional, Dict, Any, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel

from backend.session_store import session_store, ResearchSession
from backend.models.dashboard import DashboardPayload
from backend.models.paper import Paper
from backend.pipeline import execute_research_pipeline
from tools.parser_pdf import parse_pdf
from tools.chart_reader import read_chart, verify_chart_against_literature
from tools.claim_extractor import extract_claims_heuristic
from backend.auth.iam import get_iam_bearer_token

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
logger = logging.getLogger("BackendAPI")

app = FastAPI(
    title="IBM Research Companion API",
    description="Agentic AI Research Companion for IBM Problem Statement #7",
    version="1.0.0"
)

# Enable CORS for React frontend (Vite default port 5173, 3000, 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResearchRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class NoteUploadRequest(BaseModel):
    session_id: str
    note_text: str
    title: Optional[str] = "Pasted Note"


# Documented Conflicting Research Demo Topics
DEMO_TOPICS = [
    {
        "id": "demo_dpo_rlhf",
        "title": "Direct Preference Optimization vs RLHF Generalization",
        "query": "direct preference optimization vs rlhf out-of-distribution reasoning",
        "conflict_summary": "DPO improves in-domain alignment but demonstrates degradation on out-of-distribution multi-step reasoning compared to PPO."
    },
    {
        "id": "demo_rag_longctx",
        "title": "Retrieval Augmented Generation vs 1M+ Context Windows",
        "query": "retrieval augmented generation vs long context window latency needle in haystack",
        "conflict_summary": "Long-context models claim perfect 1M recall on synthetic needles, but empirical multi-hop benchmarks show 4x latency regression and lost-in-the-middle degradation vs RAG."
    },
    {
        "id": "demo_quant_reasoning",
        "title": "Post-Training Quantization vs QAT on Complex Reasoning",
        "query": "4-bit quantization reasoning degradation gsm8k post-training vs qat",
        "conflict_summary": "PTQ reports near-lossless perplexity on WikiText, yet causes severe 24% accuracy degradation on complex mathematical reasoning benchmarks."
    },
    {
        "id": "demo_flash_sparse",
        "title": "FlashAttention IO-Bound Efficiency vs Sparse Linear Attention",
        "query": "flashattention exact attention vs sparse attention memory wall",
        "conflict_summary": "Sparse linear attention asymptotically scales as O(N) but degrades retrieval fidelity, while IO-aware exact FlashAttention maintains 100% precision with hardware speedup."
    }
]


@app.get("/api/health")
async def health_check():
    """Health status and Orchestrate connection state."""
    token = get_iam_bearer_token()
    orchestrate_url = os.getenv("ORCHESTRATE_URL")
    return {
        "status": "healthy",
        "mode": "orchestrate" if (token and orchestrate_url) else "direct_fallback",
        "orchestrate_configured": bool(token and orchestrate_url),
        "granite_model": "watsonx/ibm/granite-4-h-small",
        "active_sessions_count": len(session_store.list_sessions())
    }


@app.get("/api/demo-topics")
async def get_demo_topics():
    """Return pre-warmed topics with documented conflicting results."""
    return DEMO_TOPICS


@app.post("/api/research")
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """
    Initiate research analysis for a query.
    Launches pipeline asynchronously and returns session ID for live SSE stream.
    """
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    session_id = request.session_id or f"sess_{uuid.uuid4().hex[:10]}"
    session = session_store.get_or_create(session_id=session_id, query=query)

    # Launch pipeline in background task
    background_tasks.add_task(execute_research_pipeline, session, query)

    return {
        "session_id": session_id,
        "query": query,
        "status": "started",
        "stream_url": f"/api/stream/{session_id}"
    }


@app.get("/api/stream/{session_id}")
async def stream_session_events(session_id: str):
    """
    Server-Sent Events (SSE) live event stream.
    Emits pipeline progress steps, firewall verification audits, and completion events.
    """
    session = session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    async def event_generator():
        while True:
            try:
                # Wait for next event with a timeout for keepalive
                event = await asyncio.wait_for(session.events_queue.get(), timeout=25.0)
                event_type = event.get("type", "message")
                data_json = json.dumps(event)
                yield f"event: {event_type}\ndata: {data_json}\n\n"

                if event_type == "complete":
                    break
            except asyncio.TimeoutError:
                # Keep-alive heartbeat ping
                yield ": ping\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/api/session/{session_id}")
async def get_session_payload(session_id: str):
    """Retrieve verified dashboard payload."""
    session = session_store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.payload:
        return {
            "session_id": session_id,
            "status": session.status,
            "status_message": session.status_message,
            "payload": None
        }

    return session.payload.model_dump()


@app.get("/api/session/{session_id}/graph")
async def get_session_graph(session_id: str):
    """Retrieve Cytoscape graph payload for session."""
    session = session_store.get(session_id)
    if not session or not session.payload:
        raise HTTPException(status_code=404, detail="Session graph not ready")
    return session.payload.graph.model_dump()


@app.get("/api/paper/{paper_id:path}")
async def get_paper_details(paper_id: str, session_id: Optional[str] = None):
    """
    Retrieve single verified paper details for the Source Drawer.
    Includes paper metadata, extracted claims, and findings citing this paper.
    """
    target_paper: Optional[Paper] = None
    target_session: Optional[ResearchSession] = None

    if session_id:
        s = session_store.get(session_id)
        if s:
            target_paper = s.registry.get_paper(paper_id)
            target_session = s

    if not target_paper:
        for sid in session_store.list_sessions():
            s = session_store.get(sid)
            if s:
                p = s.registry.get_paper(paper_id)
                if p:
                    target_paper = p
                    target_session = s
                    break

    if not target_paper:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found in registry")

    # Collect claims and findings associated with this paper
    claims = []
    contradictions = []
    gaps = []

    if target_session and target_session.payload:
        claims = [c.model_dump() for c in target_session.payload.claims if c.paper_id == target_paper.id]
        contradictions = [
            c.model_dump() for c in target_session.payload.contradictions
            if target_paper.id in c.supporting_paper_ids
        ]
        gaps = [
            g.model_dump() for g in target_session.payload.gaps
            if target_paper.id in g.supporting_paper_ids
        ]

    return {
        "paper": target_paper.model_dump(),
        "claims": claims,
        "contradictions": contradictions,
        "gaps": gaps
    }


@app.post("/api/upload")
async def upload_document(
    session_id: str = Form(...),
    file_type: str = Form("pdf"),  # pdf | image | note
    file: Optional[UploadFile] = File(None),
    note_text: Optional[str] = Form(None)
):
    """
    Multimodal upload endpoint.
    Accepts research PDFs, notes, or benchmark charts, parses claims,
    and incorporates them into the active research session.
    """
    session = session_store.get(session_id)
    if not session:
        session = session_store.get_or_create(session_id=session_id)

    if file_type == "pdf" and file:
        content = await file.read()
        parsed_pdf = parse_pdf(content, filename=file.filename or "uploaded.pdf")
        claims = extract_claims_heuristic(parsed_pdf["full_text"], paper_id=f"user_pdf:{file.filename}", origin="user_pdf")
        
        # Register user PDF as synthetic local paper record in registry
        user_paper = Paper(
            id=f"user_pdf:{file.filename}",
            title=parsed_pdf.get("title") or file.filename or "User Uploaded PDF",
            authors=[parsed_pdf.get("author") or "User"],
            year=2024,
            venue="Uploaded Document",
            abstract=parsed_pdf.get("abstract") or parsed_pdf["full_text"][:400],
            source_apis=["user_pdf"]
        )
        session.registry.register_paper(user_paper)

        return {
            "status": "success",
            "file_type": "pdf",
            "filename": file.filename,
            "pages": parsed_pdf["num_pages"],
            "extracted_claims_count": len(claims),
            "claims": [c.model_dump() for c in claims]
        }

    elif file_type == "note" and note_text:
        claims = extract_claims_heuristic(note_text, paper_id="user_note:pasted", origin="user_note")
        user_paper = Paper(
            id="user_note:pasted",
            title="User Research Notes",
            authors=["User"],
            year=2024,
            venue="Pasted Notes",
            abstract=note_text[:300],
            source_apis=["user_note"]
        )
        session.registry.register_paper(user_paper)
        return {
            "status": "success",
            "file_type": "note",
            "extracted_claims_count": len(claims),
            "claims": [c.model_dump() for c in claims]
        }

    elif file_type == "image" and file:
        content = await file.read()
        chart_rows = read_chart(content, filename=file.filename or "chart.png")
        return {
            "status": "success",
            "file_type": "image",
            "filename": file.filename,
            "chart_rows": chart_rows
        }

    raise HTTPException(status_code=400, detail="Invalid upload parameters")


@app.post("/api/check-chart")
async def check_chart_endpoint(
    session_id: str = Form(...),
    file: Optional[UploadFile] = File(None),
    rows_json: Optional[str] = Form(None)
):
    """
    Multimodal 'Check My Chart' verification flow.
    Takes benchmark screenshot (or parsed rows), extracts data rows,
    and cross-checks against retrieved literature claims.
    """
    session = session_store.get(session_id)
    if not session or not session.payload:
        raise HTTPException(status_code=400, detail="Active session with literature required for comparison")

    chart_rows: List[Dict[str, Any]] = []
    if file:
        content = await file.read()
        chart_rows = read_chart(content, filename=file.filename or "chart.png")
    elif rows_json:
        try:
            chart_rows = json.loads(rows_json)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid rows_json format")

    if not chart_rows:
        raise HTTPException(status_code=400, detail="No benchmark rows extracted")

    verification_results = verify_chart_against_literature(
        chart_rows=chart_rows,
        claims=session.payload.claims,
        papers=session.payload.papers
    )

    return {
        "session_id": session_id,
        "rows_count": len(chart_rows),
        "verified_results": verification_results
    }


# Mount production frontend build (HTML5 SPA Routing)
frontend_dist = (Path(__file__).resolve().parent.parent / "frontend" / "dist").resolve()

if (frontend_dist / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    if full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="Not Found")

    target_file = frontend_dist / full_path
    if full_path and target_file.exists() and target_file.is_file():
        return FileResponse(target_file)

    index_file = frontend_dist / "index.html"
    if index_file.exists():
        return FileResponse(index_file)

    raise HTTPException(status_code=404, detail="Frontend dist not found. Run 'npm run build' in /frontend.")


