from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    session_id: str


class AnalyzeResponse(BaseModel):
    analysis: str
    session_id: str
    filename: str
    word_count: int


class HealthResponse(BaseModel):
    status: str
    redis: bool
    version: str


class ClearSessionResponse(BaseModel):
    message: str
    session_id: str
