import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.agent.resume_agent import get_agent, close_agent
from app.utils.logger import setup_logging, get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("resume_agent_starting", port=os.getenv("PORT", "8002"))

    missing = []
    for key in ["OPENAI_API_KEY"]:
        if not os.getenv(key):
            missing.append(key)
    if missing:
        raise RuntimeError(f"Missing required env vars: {missing}")

    get_agent()
    yield
    await close_agent()
    logger.info("resume_agent_shutdown")


app = FastAPI(
    title="Resume Analyzer AI Agent",
    description="Upload your resume → Get AI-powered feedback, ATS score & job matches",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Resume Analyzer AI Agent is running 📄",
        "docs": "/docs",
        "health": "/api/v1/health",
        "analyze": "POST /api/v1/analyze (upload resume file)",
    }
