import uuid
import redis as redis_lib
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.api.schemas import ChatRequest, ChatResponse, AnalyzeResponse, HealthResponse, ClearSessionResponse
from app.agent.resume_agent import analyze_resume, chat_about_resume
from app.tools.resume_parser import extract_resume_text
from app.memory.redis_memory import clear_session, get_redis_url
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


def _check_redis() -> bool:
    try:
        r = redis_lib.from_url(get_redis_url())
        r.ping()
        return True
    except Exception:
        return False


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy", redis=_check_redis(), version="1.0.0")


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    file: UploadFile = File(...),
    session_id: str = Form(default=""),
):
    if not session_id:
        session_id = str(uuid.uuid4())

    allowed = {"pdf", "docx", "doc", "txt"}
    ext = file.filename.lower().split(".")[-1]
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: .{ext}. Use PDF, DOCX, or TXT.")

    file_bytes = await file.read()
    if len(file_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Max size is 10MB.")

    resume_text = extract_resume_text(file_bytes, file.filename)
    if len(resume_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Could not extract text from resume. Please use a text-based PDF or DOCX.")

    word_count = len(resume_text.split())
    logger.info("resume_received", filename=file.filename, words=word_count, session=session_id)

    analysis = await analyze_resume(resume_text, session_id)

    return AnalyzeResponse(
        analysis=analysis,
        session_id=session_id,
        filename=file.filename,
        word_count=word_count,
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    response = await chat_about_resume(request.message, request.session_id)
    return ChatResponse(response=response, session_id=request.session_id)


@router.delete("/session/{session_id}", response_model=ClearSessionResponse)
async def clear(session_id: str):
    clear_session(session_id)
    return ClearSessionResponse(message="Session cleared successfully", session_id=session_id)
