import html
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from auth_pages import render_login_page, render_signup_page
from config.settings import Settings
from models.session_models import InterviewSession
from modules.answer_evaluator import AnswerEvaluator
from modules.interview_manager import InterviewManager
from modules.question_generator import QuestionGenerator
from modules.resume_analyzer import ResumeAnalyzer
from modules.resume_parser import ResumeParser
from modules.scorecard_generator import ScorecardGenerator
from services.beyond_presence_service import BeyondPresenceService
from services.auth_service import AuthenticationService
from services.groq_service import GroqService
from landing_page import render_landing_page


st.set_page_config(
    page_title="AI Interviewer",
    page_icon=str(Path(__file__).resolve().parent / "assets" / "brand-mark.svg"),
    layout="wide",
)

auth_service = AuthenticationService()
auth_route = st.query_params.get("auth")
if st.query_params.get("demo") == "1":
    pass
elif auth_route == "signup":
    render_signup_page(auth_service)
    st.stop()
elif auth_route == "login":
    render_login_page(auth_service)
    st.stop()
elif st.query_params.get("dashboard") == "1":
    if not st.session_state.get("authenticated_user"):
        render_login_page(auth_service)
        st.stop()
else:
    render_landing_page()
    st.stop()

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --blue: #2563eb;
        --blue-dark: #1d4ed8;
        --navy: #0f172a;
        --ink: #1e293b;
        --muted: #64748b;
        --line: #e2e8f0;
        --pale: #eff6ff;
    }
    html, body, [data-testid="stAppViewContainer"] {
        color: var(--ink);
        background: #fbfdff;
        font-family: Inter, "Segoe UI", ui-sans-serif, system-ui, -apple-system, sans-serif;
    }
    [data-testid="stAppViewContainer"] * { font-family: inherit; }
    [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"], [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"], footer { display: none !important; }
    [data-testid="stMainBlockContainer"] {
        max-width: 1160px !important;
        padding: 1rem 2rem 4rem !important;
    }
    .stApp, [data-testid="stMain"], [data-testid="stMainBlockContainer"] { color: var(--ink); }
    h1, h2, h3, [data-testid="stMarkdownContainer"] strong { color: var(--navy); }
    h1 { font-size: clamp(1.8rem, 3vw, 2.35rem) !important; letter-spacing: -.045em; }
    h2, h3 { letter-spacing: -.03em; }
    [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"] p { color: var(--ink); }
    [data-testid="stCaptionContainer"] { color: var(--muted) !important; }
    .st-key-dashboard_topbar {
        position: sticky;
        top: 0;
        z-index: 20;
        margin: -1rem -2rem 2rem;
        border-bottom: 1px solid rgba(226, 232, 240, .9);
        padding: .8rem 2rem;
        background: rgba(255, 255, 255, .96);
        box-shadow: 0 6px 20px rgba(15, 23, 42, .035);
        backdrop-filter: blur(16px);
    }
    .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] { align-items: center; }
    .dashboard-brand { display: flex; align-items: center; gap: 10px; color: var(--navy); font-size: 15px; letter-spacing: -.035em; }
    .dashboard-brand strong { font-weight: 750; }
    .dashboard-brand-mark { display: grid; width: 36px; height: 36px; place-items: center; border-radius: 11px; color: white; background: var(--blue); box-shadow: 0 5px 14px rgba(37, 99, 235, .2); }
    .dashboard-brand-mark svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
    .workspace-label { color: #64748b; font-size: 11px; font-weight: 700; letter-spacing: .11em; }
    .account-label { color: #64748b; font-size: 9px; font-weight: 750; letter-spacing: .12em; }
    .st-key-dashboard_topbar [data-testid="stCaptionContainer"] { padding-top: 1px; font-size: 12px; }
    div[data-testid="stButton"] > button {
        min-height: 40px;
        border: 1px solid #d7e0ed;
        border-radius: 8px;
        color: var(--ink);
        background: #fff;
        font-weight: 650;
        transition: border-color .18s ease, background .18s ease, transform .18s ease;
    }
    div[data-testid="stButton"] > button:hover { border-color: #b8c7dc; background: #f8fbff; color: var(--blue); }
    div[data-testid="stButton"] > button[kind="primary"] {
        border-color: var(--blue);
        color: #fff;
        background: var(--blue);
        box-shadow: 0 7px 16px rgba(37, 99, 235, .16);
    }
    div[data-testid="stButton"] > button[kind="primary"]:hover { border-color: var(--blue-dark); background: var(--blue-dark); color: #fff; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input, [data-testid="stSelectbox"] > div,
    [data-testid="stSlider"] [role="slider"] {
        border-color: #d7e0ed;
        border-radius: 8px;
        color: var(--ink);
        background-color: white;
    }
    [data-testid="stTextInput"] input::placeholder, [data-testid="stTextArea"] textarea::placeholder {
        color: #64748b;
        opacity: 1;
    }
    [data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
        border-color: #7da6f8;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, .12);
    }
    input[type="checkbox"], input[type="radio"], input[type="range"] { accent-color: var(--blue); }
    [data-testid="stFileUploader"] section {
        border: 1px dashed #cddcf2;
        border-radius: 11px;
        background: #f8fbff;
    }
    [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
        align-items: center;
        flex-wrap: wrap;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] {
        flex: 1 1 12rem;
        min-width: 0;
        max-width: 100%;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] > div {
        min-width: 0;
        max-width: 100%;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] span {
        white-space: normal !important;
        overflow-wrap: anywhere;
    }
    [data-testid="stFileUploaderDropzone"] > span {
        display: inline-flex;
        flex: 0 0 auto;
        max-width: 100%;
        white-space: normal !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        box-sizing: border-box;
        flex: 0 0 auto;
        max-width: 100%;
        white-space: nowrap;
    }
    @media (max-width: 480px) {
        [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
            flex-direction: column;
            align-items: stretch;
        }
        [data-testid="stFileUploaderDropzone"] > span,
        [data-testid="stFileUploaderDropzone"] button {
            width: 100%;
        }
    }
    [data-testid="stMetric"] {
        border: 1px solid #e5ebf3;
        border-radius: 11px;
        padding: 14px 16px;
        background: white;
        box-shadow: 0 5px 18px rgba(15, 23, 42, .035);
    }
    [data-testid="stProgress"] > div > div > div > div { background: var(--blue); }
    [data-testid="stProgress"] > div { background: #eaf0f8; }
    .workflow-step { display: flex; align-items: center; gap: 8px; color: #64748b; font-size: 12px; font-weight: 600; }
    .workflow-step .step-number { display: grid; width: 25px; height: 25px; place-items: center; border: 1px solid #dbe3ee; border-radius: 50%; color: #64748b; background: white; font-size: 11px; }
    .workflow-step.active { color: var(--blue); }
    .workflow-step.active .step-number { border-color: #cfe0ff; color: var(--blue); background: #eff6ff; font-weight: 750; }
    .workflow-step.complete { color: #4772bf; }
    .workflow-step.complete .step-number { border-color: #d6e4ff; color: var(--blue); background: #edf4ff; }
    .question-card { margin: 12px 0 20px; border: 1px solid #dfe7f1; border-left: 3px solid var(--blue); border-radius: 12px; padding: 20px 22px; color: var(--ink); background: #fff; box-shadow: 0 10px 35px rgba(15, 23, 42, .045); line-height: 1.7; }
    .warning-box { border: 1px solid #fed7aa; border-radius: 10px; padding: 14px 16px; color: #9a3412; background: #fff7ed; }
    .conversation-row { display: flex; align-items: flex-end; gap: 10px; margin: 14px 0; }
    .candidate-row { justify-content: flex-end; }
    [class*="st-key-text_liss_message_"] [data-testid="stHorizontalBlock"] > div:first-child,
    .st-key-liss_typing_row [data-testid="stHorizontalBlock"] > div:first-child {
        width: 50px !important;
        min-width: 50px !important;
        max-width: 50px !important;
        flex: 0 0 50px !important;
    }
    [class*="st-key-text_liss_message_"] [data-testid="stHorizontalBlock"] > div:nth-child(2),
    .st-key-liss_typing_row [data-testid="stHorizontalBlock"] > div:nth-child(2) {
        width: calc(100% - 50px) !important;
        flex: 1 1 auto !important;
    }
    [class*="st-key-text_liss_message_"], .st-key-liss_typing_row { margin: 8px 0; }
    [data-testid="stImage"] img { border: 2px solid white; border-radius: 50%; box-shadow: 0 2px 8px rgba(15, 23, 42, .13); object-fit: cover; }
    .conversation-content { max-width: 88%; }
    .candidate-content { display: flex; flex-direction: column; align-items: flex-end; max-width: 88%; }
    .conversation-byline { margin: 0 0 5px 2px; color: var(--navy); font-size: 11px; font-weight: 750; }
    .conversation-byline span { margin-left: 6px; color: #64748b; font-size: 10px; font-weight: 550; }
    .conversation-bubble { border: 1px solid #dfe7f1; border-radius: 4px 14px 14px; padding: 12px 15px; color: #1e293b; background: white; box-shadow: 0 5px 18px rgba(15, 23, 42, .045); font-size: 14px; line-height: 1.7; overflow-wrap: anywhere; }
    .candidate-bubble { border-color: #cfe0ff; border-radius: 14px 4px 14px 14px; color: #16366e; background: #eff6ff; }
    .candidate-avatar { display: grid; width: 38px; height: 38px; flex: 0 0 38px; place-items: center; border: 2px solid white; border-radius: 50%; color: white; background: var(--blue); box-shadow: 0 2px 8px rgba(37, 99, 235, .22); font-size: 15px; font-weight: 750; }
    .typing-indicator { display: flex; align-items: center; gap: 8px; min-height: 22px; color: #334155; font-size: 12px; }
    .typing-dots { display: inline-flex; gap: 3px; }
    .typing-dots i { width: 5px; height: 5px; border-radius: 50%; background: #7da6f8; animation: typing-bounce .9s infinite ease-in-out; }
    .typing-dots i:nth-child(2) { animation-delay: .15s; }
    .typing-dots i:nth-child(3) { animation-delay: .3s; }
    @keyframes typing-bounce { 0%, 60%, 100% { opacity: .45; transform: translateY(0); } 30% { opacity: 1; transform: translateY(-3px); } }
    @media (max-width: 720px) {
        [data-testid="stMainBlockContainer"] { padding: .75rem 1rem 3rem !important; }
        .st-key-dashboard_topbar { margin: -.75rem -1rem 1.5rem; padding: .7rem 1rem; }
        .workspace-label { display: none; }
        .dashboard-brand { gap: 7px; font-size: 12px; }
        .dashboard-brand-mark { width: 31px; height: 31px; }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] > div:nth-child(2) { display: none; }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] > div { width: auto !important; min-width: 0; }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] > div:nth-child(1) { flex: 1.4 1 0; }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] > div:nth-child(3) { flex: 1 1 0; }
        .st-key-dashboard_topbar [data-testid="stHorizontalBlock"] > div:nth-child(4) { flex: 0 0 88px; }
        .st-key-dashboard_topbar [data-testid="stButton"] > button { padding-inline: 6px; font-size: 10px; }
        [data-testid="stImage"] img { width: 34px !important; height: 34px !important; }
        .candidate-avatar { width: 32px; height: 32px; flex-basis: 32px; }
        .conversation-row { gap: 7px; }
        .conversation-content, .candidate-content { max-width: 90%; }
        .conversation-bubble { padding: 10px 12px; font-size: 13px; }
        .workflow-step { gap: 5px; font-size: 10px; }
        .workflow-step .step-number { width: 22px; height: 22px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

LISS_AVATAR = str(Path(__file__).resolve().parent / "assets" / "liss-avatar.svg")


def init_state() -> None:
    defaults = {
        "step": 1,
        "session": None,
        "resume_text": "",
        "resume_summary": None,
        "candidate_pdf_name": "",
        "groq_error": None,
        "follow_up_needed": False,
        "video_status": "idle",
        "video_url": "",
        "liss_typing": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session() -> None:
    authenticated_user = st.session_state.get("authenticated_user")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_state()
    if authenticated_user:
        st.session_state["authenticated_user"] = authenticated_user


def step_header(step: int) -> None:
    labels = ["Details", "Resume", "Review", "Interview", "Scorecard"]
    cols = st.columns(len(labels))
    for index, label in enumerate(labels, 1):
        state = "complete" if step > index else "active" if step == index else ""
        marker = "✓" if step > index else str(index)
        cols[index - 1].markdown(
            f'<div class="workflow-step {state}"><span class="step-number">{marker}</span>'
            f"<span>{label}</span></div>",
            unsafe_allow_html=True,
        )
    st.progress((step - 1) / 4)


def render_liss_message(message: str, context: str = "") -> None:
    safe_message = html.escape(message).replace("\n", "<br>")
    safe_context = html.escape(context)
    context_html = f"<span>{safe_context}</span>" if context else ""
    row_index = st.session_state.get("_liss_message_index", 0)
    st.session_state["_liss_message_index"] = row_index + 1
    with st.container(key=f"text_liss_message_{row_index}"):
        avatar_column, message_column = st.columns([0.6, 9.4])
        avatar_column.image(LISS_AVATAR, width=42)
        message_column.markdown(
            f'<div class="conversation-content"><div class="conversation-byline">'
            f'Liss <span>AI interviewer</span>{context_html}</div>'
            f'<div class="conversation-bubble">{safe_message}</div></div>',
            unsafe_allow_html=True,
        )


def render_candidate_message(message: str) -> None:
    candidate_name = str(st.session_state.get("candidate_name") or "You")
    safe_name = html.escape(candidate_name)
    initial = html.escape(candidate_name[:1].upper() or "Y")
    safe_message = html.escape(message).replace("\n", "<br>")
    st.markdown(
        f'<div class="conversation-row candidate-row">'
        f'<div class="candidate-content"><div class="conversation-byline">{safe_name}</div>'
        f'<div class="conversation-bubble candidate-bubble">{safe_message}</div></div>'
        f'<div class="candidate-avatar" aria-label="{initial}">{initial}</div></div>',
        unsafe_allow_html=True,
    )


def show_liss_typing() -> None:
    typing_row = st.empty()
    with typing_row.container():
        with st.container(key="liss_typing_row"):
            avatar_column, message_column = st.columns([0.6, 9.4])
            avatar_column.image(LISS_AVATAR, width=42)
            message_column.markdown(
                f'<div class="conversation-content"><div class="conversation-byline">'
                f'Liss <span>AI interviewer</span></div>'
                f'<div class="conversation-bubble typing-indicator">Liss is typing'
                f'<span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
                "</div></div>",
                unsafe_allow_html=True,
            )
    time.sleep(1.4)
    typing_row.empty()


def render_dashboard_topbar() -> None:
    with st.container(key="dashboard_topbar"):
        brand, workspace, account, action = st.columns(
            [2.2, 2.2, 2.5, 1.2]
        )
        brand.markdown(
            '<div class="dashboard-brand"><span class="dashboard-brand-mark">'
            '<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M12 15.5a3.5 3.5 0 0 0 3.5-3.5V6a3.5 3.5 0 0 0-7 0v6a3.5 3.5 0 0 0 3.5 3.5Z"/>'
            '<path d="M19 10.5V12a7 7 0 0 1-14 0v-1.5M12 19v3m-4 0h8"/>'
            '</svg></span><span>AI <strong>Interviewer</strong></span></div>',
            unsafe_allow_html=True,
        )
        workspace.markdown(
            '<div class="workspace-label">INTERVIEW WORKSPACE</div>',
            unsafe_allow_html=True,
        )
        account.markdown('<div class="account-label">ACCOUNT</div>', unsafe_allow_html=True)
        user = st.session_state.get("authenticated_user")
        account.caption(str(user) if user else "Demo session")
        action_label = "Log out" if user else "Exit demo"
        if action.button(action_label, use_container_width=True):
            reset_session()
            st.session_state.pop("authenticated_user", None)
            st.query_params.clear()
            st.rerun()


init_state()
settings = Settings.from_env()
groq = GroqService(
    api_key=settings.groq_api_key,
    model=settings.groq_model,
    timeout=settings.request_timeout_seconds,
)
resume_parser = ResumeParser(settings.max_upload_bytes)
resume_analyzer = ResumeAnalyzer(groq)
question_generator = QuestionGenerator(groq)
answer_evaluator = AnswerEvaluator(groq)
scorecard_generator = ScorecardGenerator()
interview_manager = InterviewManager()
beyond_presence = BeyondPresenceService(
    agent_id=settings.beyond_presence_agent_id,
    api_key=settings.beyond_presence_api_key,
    api_url=settings.beyond_presence_api_url,
    timeout=settings.request_timeout_seconds,
)


def sync_beyond_presence_transcript(session: InterviewSession) -> None:
    if not session.transcript_started_at:
        raise RuntimeError("Open the Beyond Presence avatar before importing its transcript.")

    started_after = datetime.fromisoformat(session.transcript_started_at)
    conversation, messages = beyond_presence.fetch_latest_transcript(started_after)
    turns = beyond_presence.transcript_turns(messages)
    if not turns:
        raise RuntimeError(
            "The completed Beyond Presence conversation did not contain any "
            "question-and-answer turns."
        )

    for turn in turns:
        turn["category"] = "Beyond Presence interview"
        turn["evaluation"] = answer_evaluator.evaluate(
            question=turn["question"],
            answer=turn["answer"],
            role=session.job_role,
            resume_summary=session.resume,
            category=turn["category"],
        )
    session.transcript_turns = turns
    session.transcript_session_id = conversation["id"]

render_dashboard_topbar()
st.title("Interview practice")
step_header(st.session_state["step"])

if st.session_state["step"] == 1:
    st.subheader("Start a practice interview")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Candidate name", max_chars=100)
        role = st.text_input("Target job role", placeholder="e.g. Python Developer")
    with col2:
        difficulty = st.select_slider(
            "Interview difficulty",
            options=["Beginner", "Intermediate", "Advanced"],
            value="Intermediate",
        )
        question_count = st.slider(
            "Number of questions",
            3,
            10,
            settings.interview_question_count,
        )

    consent = st.checkbox(
        "I consent to sending my resume text, typed answers, and video transcript to Groq "
        "for resume analysis and AI evaluation."
    )
    if st.button("Continue", type="primary", use_container_width=True):
        if not name.strip():
            st.error("Please enter your name.")
        elif not role.strip():
            st.error("Please enter a target job role.")
        elif not consent:
            st.error("Please provide consent before sending data to the AI provider.")
        else:
            st.session_state["candidate_name"] = name.strip()
            st.session_state["job_role"] = role.strip()
            st.session_state["difficulty"] = difficulty
            st.session_state["question_count"] = question_count
            st.session_state["step"] = 2
            st.rerun()

elif st.session_state["step"] == 2:
    st.subheader("Upload resume")
    uploaded = st.file_uploader("Choose your resume (PDF)", type=["pdf"])
    if uploaded:
        try:
            extracted = resume_parser.parse(uploaded.name, uploaded.getvalue())
            st.session_state["resume_text"] = extracted
            st.session_state["candidate_pdf_name"] = uploaded.name
            st.success(f"PDF read successfully: {len(extracted)} characters extracted.")
        except Exception as exc:
            st.error(str(exc))

    if st.session_state["resume_text"]:
        st.info("The resume text will be used to tailor questions. It is not stored permanently.")
        if st.button("Analyse resume", type="primary"):
            with st.spinner("Analysing resume with AI..."):
                try:
                    summary = resume_analyzer.analyze(
                        st.session_state["resume_text"],
                        st.session_state["job_role"],
                    )
                    st.session_state["resume_summary"] = summary
                    st.session_state["step"] = 3
                    st.rerun()
                except Exception as exc:
                    st.error(f"Resume analysis failed: {exc}")

elif st.session_state["step"] == 3:
    st.subheader("Review resume summary")
    summary = st.session_state["resume_summary"]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Skills**")
        st.write(", ".join(summary.get("skills", [])) or "Not identified")
        st.markdown("**Education**")
        for item in summary.get("education", []):
            st.write(f"- {item}")
        st.markdown("**Experience**")
        for item in summary.get("experience", []):
            st.write(f"- {item}")
    with c2:
        st.markdown("**Projects**")
        for item in summary.get("projects", []):
            st.write(f"- {item}")
        st.markdown("**Certifications**")
        st.write(", ".join(summary.get("certifications", [])) or "None identified")
        st.markdown("**Tools and technologies**")
        st.write(", ".join(summary.get("tools", [])) or "Not identified")

    st.markdown("### Choose interview mode")
    mode = st.radio(
        "Mode",
        ["Text interview", "Video interview (Beyond Presence)"],
        horizontal=True,
    )
    if mode.startswith("Video"):
        status = beyond_presence.status()
        if not status["available"]:
            st.markdown(
                f'<div class="warning-box">{html.escape(str(status["message"]))} '
                "You can continue with the text interview.</div>",
                unsafe_allow_html=True,
            )

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("Back"):
            st.session_state["step"] = 2
            st.rerun()
    with col2:
        if st.button("Start interview", type="primary", use_container_width=True):
            selected_mode = "video" if mode.startswith("Video") else "text"
            if selected_mode == "video" and not beyond_presence.status()["available"]:
                st.error(str(beyond_presence.status()["message"]))
            else:
                session = InterviewSession.create(
                    candidate_name=st.session_state["candidate_name"],
                    job_role=st.session_state["job_role"],
                    interview_mode=selected_mode,
                    resume=st.session_state["resume_summary"],
                    resume_file_name=st.session_state["candidate_pdf_name"],
                )
                with st.spinner("Preparing interview questions..."):
                    try:
                        session.questions = question_generator.generate(
                            role=session.job_role,
                            resume_summary=session.resume,
                            difficulty=st.session_state["difficulty"],
                            count=st.session_state["question_count"],
                        )
                    except Exception as exc:
                        st.error(f"Question generation failed: {exc}")
                        st.stop()
                st.session_state["session"] = session
                st.session_state["liss_typing"] = selected_mode == "text"
                st.session_state["step"] = 4
                st.rerun()

elif st.session_state["step"] == 4:
    session = st.session_state["session"]
    st.subheader(f"Interview with {session.candidate_name}")
    st.caption(
        f"{session.job_role} · {session.interview_mode.title()} mode · "
        f"{len(session.questions)} questions"
    )

    if session.status == "completed":
        st.session_state["step"] = 5
        st.rerun()

    if session.interview_mode == "video":
        st.info(
            "The avatar conversation runs through Beyond Presence. Your video/audio "
            "is processed by Beyond Presence. Start and end the call in the player; "
            "then finish here to import the transcript into your scorecard."
        )
        if st.session_state["video_status"] == "idle":
            video_consent = st.checkbox(
                "I consent to sharing my video/audio with Beyond Presence for this "
                "avatar interview."
            )
            if st.button("Open Beyond Presence avatar", disabled=not video_consent):
                result = beyond_presence.start_session()
                if result["ok"]:
                    st.session_state["video_status"] = "active"
                    st.session_state["video_url"] = str(result["embed_url"])
                    session.transcript_started_at = datetime.now(
                        timezone.utc
                    ).isoformat()
                    session.transcript_session_id = ""
                    st.rerun()
                else:
                    st.error(result["message"])
        elif st.session_state["video_url"]:
            components.iframe(
                src=st.session_state["video_url"],
                height=620,
                scrolling=False,
            )
            st.caption(
                "End the call in the Beyond Presence player before importing its "
                "transcript."
            )
            if st.button(
                "Finish video interview and generate scorecard",
                type="primary",
                use_container_width=True,
            ):
                with st.spinner(
                    "Importing and evaluating the Beyond Presence transcript..."
                ):
                    try:
                        sync_beyond_presence_transcript(session)
                    except RuntimeError as exc:
                        st.error(str(exc))
                    else:
                        session.status = "completed"
                        st.session_state["step"] = 5
                        st.rerun()

    current_index = interview_manager.current_index(session)
    if current_index >= len(session.questions):
        session.status = "completed"
        st.session_state["step"] = 5
        st.rerun()

    question = session.questions[current_index]

    if session.interview_mode == "text":
        _, conversation_column, _ = st.columns([0.4, 2.4, 0.4])
        with conversation_column:
            st.session_state["_liss_message_index"] = 0
            render_liss_message(
                "Hi, I’m Liss. I’m here to take your interview. Let’s get started.",
                "YOUR INTERVIEWER",
            )
            for exchange_index, exchange in enumerate(
                session.questions[:current_index], 1
            ):
                if exchange.get("answer"):
                    render_liss_message(
                        exchange["question"],
                        f"Question {exchange_index} of {len(session.questions)}",
                    )
                    render_candidate_message(exchange["answer"])
                for follow_up in exchange.get("follow_ups", []):
                    render_liss_message(follow_up["question"])
                    if follow_up.get("answer"):
                        render_candidate_message(follow_up["answer"])

            if st.session_state.pop("liss_typing", False):
                show_liss_typing()

            render_liss_message(
                question["question"],
                f"Question {current_index + 1} of {len(session.questions)}",
            )
            answer = st.text_area(
                "Your answer",
                height=170,
                placeholder="Type your answer here...",
                key=f"answer_{current_index}",
            )
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("End interview"):
                    session.status = "incomplete"
                    st.session_state["step"] = 5
                    st.rerun()
            with col2:
                submit = st.button(
                    "Submit answer", type="primary", use_container_width=True
                )
    else:
        for exchange in session.questions[:current_index]:
            if exchange.get("answer"):
                st.chat_message("assistant").write(exchange["question"])
                st.chat_message("user").write(exchange["answer"])
            for follow_up in exchange.get("follow_ups", []):
                st.chat_message("assistant").write(follow_up["question"])
                if follow_up.get("answer"):
                    st.chat_message("user").write(follow_up["answer"])
        st.markdown(
            f'<div class="question-card"><strong>Question {current_index + 1} of '
            f'{len(session.questions)}</strong><br><br>{question["question"]}</div>',
            unsafe_allow_html=True,
        )
        answer = st.text_area(
            "Your answer",
            height=170,
            placeholder="Describe your answer with relevant details...",
            key=f"answer_{current_index}",
        )
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("End interview"):
                session.status = "incomplete"
                st.session_state["step"] = 5
                st.rerun()
        with col2:
            submit = st.button(
                "Submit answer", type="primary", use_container_width=True
            )

    if submit:
        if not answer.strip():
            if session.interview_mode == "text":
                with conversation_column:
                    st.error("Please enter an answer.")
            else:
                st.error("Please enter an answer.")
        else:
            evaluation = answer_evaluator.evaluate(
                question=question["question"],
                answer=answer.strip(),
                role=session.job_role,
                resume_summary=session.resume,
                category=question.get("category", "Technical"),
            )
            interview_manager.record_answer(session, answer.strip(), evaluation)
            if interview_manager.current_index(session) < len(session.questions):
                st.session_state["liss_typing"] = session.interview_mode == "text"
            if session.interview_mode == "text":
                with conversation_column:
                    st.success("Answer recorded.")
            else:
                st.success("Answer recorded.")
            st.rerun()

elif st.session_state["step"] == 5:
    session = st.session_state["session"]
    st.subheader("Interview scorecard")
    if session.interview_mode == "video" and not session.transcript_turns:
        st.warning(
            "The Beyond Presence transcript has not been imported yet. "
            "Import it before relying on this scorecard."
        )
        if st.button(
            "Import Beyond Presence transcript",
            disabled=not session.transcript_started_at,
        ):
            with st.spinner(
                "Importing and evaluating the Beyond Presence transcript..."
            ):
                try:
                    sync_beyond_presence_transcript(session)
                except RuntimeError as exc:
                    st.error(str(exc))
                else:
                    st.rerun()

    scorecard = scorecard_generator.generate(session)
    session.scorecard = scorecard

    score = scorecard["overall_score"]
    c1, c2, c3 = st.columns(3)
    c1.metric("AI Practice Score", f"{score}/100")
    c2.metric("Questions answered", scorecard["questions_answered"])
    c3.metric("Status", "Complete" if session.status == "completed" else "Incomplete")

    st.caption(scorecard["disclaimer"])
    st.markdown(f"**Overall feedback:** {scorecard['overall_summary']}")

    if scorecard["transcript"]:
        st.markdown("### Beyond Presence conversation")
        for turn in scorecard["transcript"]:
            st.markdown(f"**Avatar:** {turn['question']}")
            st.markdown(f"**You:** {turn['answer']}")

    st.markdown("### Category scores")
    for category in scorecard["category_scores"]:
        st.markdown(f"**{category['category']} — {category['score']}/100**")
        st.write(category["explanation"])
        if category["improvement_suggestions"]:
            st.write("Improve: " + "; ".join(category["improvement_suggestions"]))

    st.markdown("### Strengths")
    for strength in scorecard["strengths"]:
        st.write(f"- {strength}")
    st.markdown("### Areas to improve")
    for area in scorecard["areas_to_improve"]:
        st.write(f"- {area}")
    st.markdown("### Suggested revision topics")
    for topic in scorecard["suggested_topics"]:
        st.write(f"- {topic}")

    report_json = json.dumps(scorecard, indent=2)
    st.download_button(
        "Download scorecard (JSON)",
        report_json,
        file_name=f"scorecard_{session.session_id[:8]}.json",
        mime="application/json",
    )
    if st.button("Start another interview", type="primary"):
        reset_session()
        st.rerun()
