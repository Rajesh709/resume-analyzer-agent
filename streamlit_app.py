import streamlit as st
import httpx
import uuid
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8002")

st.set_page_config(
    page_title="ResumeAI Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        font-size: 2rem;
        font-weight: bold;
    }
    .strength-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    .weakness-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    .chat-message-user {
        background: #667eea;
        color: white;
        padding: 0.8rem 1rem;
        border-radius: 10px 10px 2px 10px;
        margin: 0.5rem 0;
        text-align: right;
    }
    .chat-message-ai {
        background: #f0f2f6;
        padding: 0.8rem 1rem;
        border-radius: 10px 10px 10px 2px;
        margin: 0.5rem 0;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: bold;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Session init
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "resume_analyzed" not in st.session_state:
    st.session_state.resume_analyzed = False
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = ""

# Header
st.markdown("""
<div class="main-header">
    <h1>📄 ResumeAI Analyzer</h1>
    <p>Upload your resume → Get instant AI feedback, ATS score & job matches</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Session Info")
    st.code(f"Session: {st.session_state.session_id[:8]}...")

    if st.button("🔄 New Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.chat_history = []
        st.session_state.resume_analyzed = False
        st.session_state.analysis_result = ""
        st.rerun()

    st.markdown("---")
    st.markdown("### 📋 What I Analyze")
    st.markdown("""
- ✅ Overall Resume Score
- ✅ Strengths & Weaknesses
- ✅ ATS Compatibility Score
- ✅ Job Role Matches
- ✅ Section-by-Section Feedback
- ✅ Top 5 Improvements
- ✅ Quick Wins
    """)

    st.markdown("---")
    st.markdown("### 📁 Supported Formats")
    st.markdown("PDF · DOCX · TXT (max 10MB)")

    st.markdown("---")
    # Health check
    try:
        r = httpx.get(f"{BACKEND_URL}/api/v1/health", timeout=3)
        if r.status_code == 200:
            st.success("✅ API Connected")
        else:
            st.error("❌ API Error")
    except Exception:
        st.error("❌ API Offline")

# Main tabs
tab1, tab2 = st.tabs(["📤 Upload & Analyze", "💬 Ask Follow-up Questions"])

with tab1:
    st.markdown("### Upload Your Resume")

    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Drop your resume here",
            type=["pdf", "docx", "doc", "txt"],
            help="Supports PDF, DOCX, and TXT files up to 10MB",
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if uploaded_file:
            st.info(f"📎 **{uploaded_file.name}**\n\nSize: {uploaded_file.size / 1024:.1f} KB")

    if uploaded_file:
        if st.button("🚀 Analyze My Resume", use_container_width=True):
            with st.spinner("🤖 AI is analyzing your resume... This may take 15-30 seconds..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data = {"session_id": st.session_state.session_id}

                    response = httpx.post(
                        f"{BACKEND_URL}/api/v1/analyze",
                        files=files,
                        data=data,
                        timeout=90,
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.analysis_result = result["analysis"]
                        st.session_state.resume_analyzed = True
                        st.session_state.chat_history = []

                        st.success(f"✅ Analysis complete! ({result['word_count']} words found in resume)")
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")

                except httpx.TimeoutException:
                    st.error("⏰ Request timed out. Please try again.")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

    if st.session_state.resume_analyzed and st.session_state.analysis_result:
        st.markdown("---")
        st.markdown("## 📊 Analysis Results")
        st.markdown(st.session_state.analysis_result)

        st.markdown("---")
        st.info("💬 Go to the **'Ask Follow-up Questions'** tab to ask specific questions about your resume!")

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                label="📥 Download Analysis",
                data=st.session_state.analysis_result,
                file_name="resume_analysis.txt",
                mime="text/plain",
            )

with tab2:
    if not st.session_state.resume_analyzed:
        st.warning("⚠️ Please upload and analyze your resume first in the **'Upload & Analyze'** tab.")
    else:
        st.markdown("### 💬 Ask Anything About Your Resume")
        st.caption("Ask follow-up questions like: 'How do I improve my skills section?' or 'What salary should I expect?'")

        # Chat history display
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f'<div class="chat-message-user">👤 {msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-message-ai">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

        # Suggested questions
        st.markdown("**💡 Quick Questions:**")
        quick_cols = st.columns(3)
        quick_questions = [
            "How can I improve my skills section?",
            "What salary range can I expect?",
            "Which companies should I target?",
            "How to fix my ATS score?",
            "Should I add a summary section?",
            "How to quantify my achievements?",
        ]
        for i, q in enumerate(quick_questions):
            with quick_cols[i % 3]:
                if st.button(q, key=f"quick_{i}"):
                    st.session_state.pending_message = q

        st.markdown("---")
        user_input = st.chat_input("Ask a question about your resume...")

        if user_input or st.session_state.get("pending_message"):
            message = user_input or st.session_state.pop("pending_message", "")
            if message:
                st.session_state.chat_history.append({"role": "user", "content": message})

                with st.spinner("🤖 Thinking..."):
                    try:
                        resp = httpx.post(
                            f"{BACKEND_URL}/api/v1/chat",
                            json={"message": message, "session_id": st.session_state.session_id},
                            timeout=60,
                        )
                        if resp.status_code == 200:
                            ai_reply = resp.json()["response"]
                            st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})
                        else:
                            st.error("Failed to get response.")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                st.rerun()
