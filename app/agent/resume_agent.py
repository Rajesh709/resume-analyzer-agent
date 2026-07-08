from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from app.config import get_settings
from app.agent.prompts import SYSTEM_PROMPT
from app.tools.resume_parser import analyze_resume_content, check_ats_compatibility, match_job_roles
from app.memory.redis_memory import get_session_history
from app.utils.logger import get_logger

logger = get_logger(__name__)

_agent: Optional[object] = None


def get_agent():
    global _agent
    if _agent is None:
        s = get_settings()
        llm = ChatOpenAI(
            model=s.openai_model,
            api_key=s.openai_api_key,
            temperature=0.3,
            streaming=False,
        )
        tools = [analyze_resume_content, check_ats_compatibility, match_job_roles]
        checkpointer = MemorySaver()
        _agent = create_react_agent(
            model=llm,
            tools=tools,
            checkpointer=checkpointer,
            prompt=SYSTEM_PROMPT,
        )
        logger.info("resume_agent_initialized", model=s.openai_model)
    return _agent


async def analyze_resume(resume_text: str, session_id: str) -> str:
    agent = get_agent()

    # Load Redis history
    history = get_session_history(session_id)
    past_messages = history.messages

    messages = []
    for msg in past_messages[-10:]:
        if isinstance(msg, HumanMessage):
            messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({"role": "assistant", "content": msg.content})

    user_message = f"""Please analyze this resume and provide comprehensive feedback:

--- RESUME START ---
{resume_text}
--- RESUME END ---

Use your tools to:
1. analyze_resume_content — get structural analysis
2. check_ats_compatibility — check ATS score
3. match_job_roles — find best job matches

Then provide complete feedback in the structured format."""

    messages.append({"role": "user", "content": user_message})

    config = {"configurable": {"thread_id": session_id}}
    result = await agent.ainvoke({"messages": messages}, config=config)

    response = result["messages"][-1].content

    # Save to Redis
    history.add_user_message(user_message)
    history.add_ai_message(response)

    return response


async def chat_about_resume(message: str, session_id: str) -> str:
    agent = get_agent()

    history = get_session_history(session_id)
    past_messages = history.messages

    messages = []
    for msg in past_messages[-10:]:
        if isinstance(msg, HumanMessage):
            messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({"role": "assistant", "content": msg.content})

    messages.append({"role": "user", "content": message})

    config = {"configurable": {"thread_id": session_id}}
    result = await agent.ainvoke({"messages": messages}, config=config)

    response = result["messages"][-1].content

    history.add_user_message(message)
    history.add_ai_message(response)

    return response


async def close_agent():
    logger.info("resume_agent_shutdown")
