from pathlib import Path
from datetime import datetime

import streamlit as st

from app.agents import llm
from app.config import settings
from app.crew import build_crew
from app.translation import translate_if_needed
from app.logging_utils import (
    collect_task_elapsed_seconds,
    save_execution_log as persist_execution_log,
)
from app.furiosa_pod import ensure_pod_server
from main import compose_final_document, get_task_output


st.set_page_config(
    page_title="PlanAgent",
    page_icon="P",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #f5f5f5;
        --muted: #a7a7a7;
        --line: rgba(255, 255, 255, .18);
        --paper: rgba(255, 255, 255, .08);
    }
    .stApp {
        background: radial-gradient(circle at 85% 8%, rgba(255, 255, 255, .10), transparent 28%), #101010;
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    .hero {
        padding: 3.5rem 0 2rem;
        max-width: 980px;
    }
    .eyebrow {
        color: #ffffff;
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .12em;
        text-transform: uppercase;
    }
    .hero h1 {
        color: #ffffff;
        font-family: Georgia, serif;
        font-size: clamp(2.5rem, 6vw, 5.5rem);
        line-height: .98;
        margin: .5rem 0 1rem;
    }
    .hero p { color: var(--muted); font-size: 1.05rem; max-width: 650px; }
    [data-testid="stTextInput"] {
        height: 3.2rem;
    }
    [data-testid="stTextInput"] > div {
        height: 100%;
    }
    [data-testid="stTextInput"] input,
    .stTextInput input {
        background: var(--paper);
        border: 1px solid var(--line);
        border-radius: 12px;
        color: #ffffff;
        box-sizing: border-box;
        height: 100%;
        line-height: 1.4;
        padding: 0 1rem;
        transform: none;
    }
    [data-testid="stTextInput"] input::placeholder,
    .stTextInput input::placeholder {
        color: #53655e !important;
        opacity: 1 !important;
    }
    .stButton button,
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #f5f5f5 !important;
        background-image: none !important;
        border: 1px solid #f5f5f5 !important;
        border-radius: 12px;
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
        font-weight: 700;
        min-height: 3.2rem;
        width: 100%;
    }
    .stButton button p,
    .stButton button span,
    [data-testid="stFormSubmitButton"] button p,
    [data-testid="stFormSubmitButton"] button span,
    [data-testid="stBaseButton-secondaryFormSubmit"] p,
    [data-testid="stBaseButton-secondaryFormSubmit"] span {
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
    }
    .stButton button:hover,
    .stButton button:focus,
    .stButton button:active,
    [data-testid="stFormSubmitButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:focus,
    [data-testid="stFormSubmitButton"] button:active {
        background-color: #d9d9d9 !important;
        background-image: none !important;
        border-color: #d9d9d9 !important;
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
    }
    [data-testid="stBaseButton-secondaryFormSubmit"]:hover,
    [data-testid="stBaseButton-secondaryFormSubmit"]:focus,
    [data-testid="stBaseButton-secondaryFormSubmit"]:active {
        background-color: #08271f !important;
        background-image: none !important;
        border-color: #08271f !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    [data-testid="stAlert"] {
        background: rgba(255, 255, 255, .08);
        border: 1px solid rgba(255, 255, 255, .35);
        color: #ffffff;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #ffffff;
    }
    [data-testid="stForm"] { border: 0; padding: 0; margin-bottom: 0; }
    [data-testid="stForm"] + div { margin-top: 0; }
    [data-baseweb="tab-list"] { gap: .5rem; }
    [data-baseweb="tab"] { color: var(--muted); font-weight: 700; }
    [aria-selected="true"] { color: #ffffff !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


def save_execution_log(
    topic: str,
    prompt: str,
    result_text: str,
    *,
    started_at: datetime,
    finished_at: datetime,
    mode: str,
    task_elapsed_seconds: dict[str, float],
) -> Path:
    return persist_execution_log(
        topic,
        prompt,
        result_text,
        retention_days=settings.log_retention_days,
        max_files=settings.log_max_files,
        started_at=started_at,
        finished_at=finished_at,
        mode=mode,
        task_elapsed_seconds=task_elapsed_seconds,
    )


def run_pipeline(
    topic: str, fast_mode: bool = False
) -> tuple[list[str], str, Path, float]:
    settings.validate_furiosa_credentials()
    if settings.furiosa_runtime == "pod":
        ensure_pod_server(settings.furiosa_base_url)
    prompt = (
        f"{topic}\n\n[제약 조건 - 매우 중요]\n"
        "1. 모든 작업 및 보고서는 반드시 100% 한국어로만 작성해야 합니다.\n"
        "2. 중국어, 한자, 아랍 문자, 키릴 문자 또는 깨진 특수문자를 출력하지 마십시오.\n"
        "3. 서비스 아이디어 범위를 벗어난 외부 시스템이나 사실을 임의로 만들지 마십시오."
    )
    started_at = datetime.now()
    crew = build_crew(prompt, fast_mode=fast_mode)
    result = crew.kickoff()
    raw_outputs = list(getattr(result, "tasks_output", []))
    minimum_outputs = 4
    if len(raw_outputs) < minimum_outputs:
        raise ValueError("필수 Agent 결과가 모두 반환되지 않았습니다.")

    outputs = [translate_if_needed(get_task_output(item), llm) for item in raw_outputs]
    final_document = compose_final_document(topic, outputs)
    finished_at = datetime.now()
    task_labels = ["시장 분석", "전략 분석", "UX 분석", "PRD", "Critic 검증"]
    task_elapsed_seconds = collect_task_elapsed_seconds(crew.tasks, task_labels)
    elapsed_seconds = round((finished_at - started_at).total_seconds(), 2)
    output_path = settings.output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_document, encoding="utf-8")
    log_file = save_execution_log(
        topic,
        prompt,
        final_document,
        started_at=started_at,
        finished_at=finished_at,
        mode="FAST" if fast_mode else "정밀",
        task_elapsed_seconds=task_elapsed_seconds,
    )
    return outputs, final_document, log_file, elapsed_seconds


def render_result(title: str, content: str) -> None:
    st.markdown(f"### {title}")
    st.markdown(content)


st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">Made by Andrew</div>
        <h1>아이디어를<br>기획서로.</h1>
        <p>시장 분석부터 사용자 경험, 실행 가능한 PRD까지 한 번에 정리합니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("planning_form"):
    topic = st.text_input(
        "서비스 아이디어",
        value=settings.topic,
        placeholder="예: 바쁜 직장인을 위한 개인 맞춤형 식단 추천 서비스",
        label_visibility="collapsed",
    )
    fast_mode = st.toggle("FAST 모드", value=True, help="Critic 검증을 생략하고 결과 분량을 줄여 더 빠르게 생성합니다.")
    submitted = st.form_submit_button("기획서 생성")

if submitted:
    if not topic.strip():
        st.warning("서비스 아이디어를 한 줄 입력해 주세요.")
    else:
        with st.status("에이전트들이 기획서를 작성하고 있습니다...", expanded=True) as status:
            try:
                outputs, final_document, log_file, elapsed_seconds = run_pipeline(topic.strip(), fast_mode=fast_mode)
                st.session_state["outputs"] = outputs
                st.session_state["final_document"] = final_document
                st.session_state["log_file"] = str(log_file)
                st.session_state["elapsed_seconds"] = elapsed_seconds
                status.update(label="기획서 생성 완료", state="complete", expanded=False)
            except Exception as error:
                status.update(label="생성 실패", state="error", expanded=True)
                st.error(str(error))

outputs = st.session_state.get("outputs")
if outputs:
    st.caption(f"주제: {topic.strip() or settings.topic}")
    tab_names = ["PESTEL", "Lean Canvas", "PRD"]
    if len(outputs) >= 5:
        tab_names.append("Critic 검증")
    tabs = st.tabs(tab_names)

    with tabs[0]:
        render_result("시장 및 거시환경 분석", outputs[0])

    with tabs[1]:
        render_result("비즈니스 모델 및 전략", outputs[1])

    with tabs[2]:
        render_result("타깃 페르소나 및 UX", outputs[2])
        render_result("최종 PRD 및 User Story", outputs[3])

    if len(outputs) >= 5:
        with tabs[3]:
            render_result("Critic 검증 로그", outputs[4])

    st.download_button(
        "최종 Markdown 다운로드",
        data=st.session_state["final_document"],
        file_name="최종기획서.md",
        mime="text/markdown",
    )
    st.caption(
        f"생성 시간: {st.session_state['elapsed_seconds']:.1f}초 · "
        f"저장 위치: {settings.output_file} · 로그: {st.session_state['log_file']}"
    )
