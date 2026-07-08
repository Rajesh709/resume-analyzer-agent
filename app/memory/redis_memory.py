import os
from typing import Optional
from langchain_community.chat_message_histories import RedisChatMessageHistory
from app.config import get_settings


def get_redis_url() -> str:
    redis_url = os.getenv("REDIS_URL") or os.getenv("REDIS_PRIVATE_URL")
    if redis_url:
        return redis_url
    s = get_settings()
    if s.redis_password:
        return f"redis://:{s.redis_password}@{s.redis_host}:{s.redis_port}/{s.redis_db}"
    return f"redis://{s.redis_host}:{s.redis_port}/{s.redis_db}"


def get_session_history(session_id: str) -> RedisChatMessageHistory:
    return RedisChatMessageHistory(
        session_id=session_id,
        url=get_redis_url(),
        key_prefix="resume_agent:chat:",
        ttl=get_settings().redis_ttl,
    )


def clear_session(session_id: str) -> None:
    history = get_session_history(session_id)
    history.clear()
