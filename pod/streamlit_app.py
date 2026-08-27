from pathlib import Path
from datetime import datetime

import streamlit as st

from app.config import settings
from app.crew import build_crew
from app.translation import clean_generated_markdown, contains_forbidden_script, translate_if_needed
from app.logging_utils import (
    collect_task_elapsed_seconds,
    save_execution_log as persist_execution_log,
)
from app.llm_provider import select_llm_provider
from app.pipeline_mode import choose_pipeline_mode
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
    .waiting-guide {
        margin: 1.2rem 0 1.6rem;
        padding: 1.25rem 1.35rem;
        background: rgba(255, 255, 255, .06);
        border: 1px solid var(--line);
        border-radius: 16px;
    }
    .waiting-guide h3 { color: #ffffff; margin: 0 0 .75rem; }
    .waiting-guide p, .waiting-guide li { color: var(--muted); }
    .waiting-guide strong { color: #ffffff; }
    .mode-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .7rem; margin: .8rem 0 1rem; }
    .mode-card { padding: .75rem; border: 1px solid var(--line); border-radius: 10px; }
    .mode-card span { color: #ffffff; font-weight: 800; display: block; }
    @media (max-width: 700px) { .mode-grid { grid-template-columns: 1fr; } }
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


def compose_mode_document(topic: str, outputs: list[str], output_kind: str) -> str:
    if output_kind == "market":
        return f"# PlanAgent 시장 분석 기획서\n\n> 기획 주제: {topic}\n\n## PESTEL · SWOT\n\n{outputs[0]}\n"
    if output_kind == "prd":
        return f"# PlanAgent 초고속 PRD\n\n> 기획 주제: {topic}\n\n## 최종 PRD 및 User Story\n\n{outputs[0]}\n"
    return compose_final_document(topic, outputs)


def run_pipeline(
    topic: str,
    fast_mode: bool = False,
    presentation_mode: bool = False,
    compact_mode: str | None = None,
) -> tuple[list[str], str, Path, float, str]:
    provider = select_llm_provider(settings)
    mode = choose_pipeline_mode(
        fast_mode=fast_mode,
        presentation_mode=presentation_mode,
        compact_mode=compact_mode,
    )
    prompt = (
        f"{topic}\n\n[제약 조건 - 매우 중요]\n"
        "1. 모든 작업 및 보고서는 반드시 100% 한국어로만 작성해야 합니다.\n"
        "2. 중국어, 한자, 아랍 문자, 키릴 문자 또는 깨진 특수문자를 출력하지 마십시오.\n"
        "3. 서비스 아이디어 범위를 벗어난 외부 시스템이나 사실을 임의로 만들지 마십시오."
    )
    started_at = datetime.now()
    crew = build_crew(
        prompt,
        fast_mode=fast_mode,
        presentation_mode=presentation_mode,
        compact_mode=compact_mode,
        provider=provider,
    )
    result = crew.kickoff()
    raw_outputs = list(getattr(result, "tasks_output", []))
    if len(raw_outputs) < mode.expected_outputs:
        raise ValueError("필수 Agent 결과가 모두 반환되지 않았습니다.")

    raw_texts = [get_task_output(item) for item in raw_outputs]
    if presentation_mode:
        outputs = [clean_generated_markdown(item) for item in raw_texts]
    else:
        outputs = [
            translate_if_needed(item, provider.llm, mode.max_translation_attempts)
            for item in raw_texts
        ]
    final_document = compose_mode_document(topic, outputs, mode.output_kind)
    if presentation_mode and contains_forbidden_script(final_document):
        final_document = translate_if_needed(
            final_document, provider.llm, mode.max_translation_attempts
        )
    finished_at = datetime.now()
    task_labels = ["시장 분석"] if mode.output_kind == "market" else (["PRD"] if mode.output_kind == "prd" else ["시장 분석", "전략 분석", "UX 분석", "PRD", "Critic 검증"])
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
        mode=mode.name,
        task_elapsed_seconds=task_elapsed_seconds,
    )
    return outputs, final_document, log_file, elapsed_seconds, provider.name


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
    selected_mode = st.radio(
        "생성 모드",
        ["시장분석 초고속", "PRD 초고속", "FAST 전체", "정밀"],
        horizontal=True,
        help="초고속 모드는 한 종류의 문서를 끝까지 완성합니다.",
    )
    submitted = st.form_submit_button("기획서 생성")

st.markdown(
    """
    <div class="waiting-guide">
        <h3>생성 모드와 예상 시간</h3>
        <div class="mode-grid">
            <div class="mode-card"><span>시장분석 초고속 · 약 1분</span>시장성 확인이 필요할 때 사용합니다. PESTEL로 외부 환경을, SWOT으로 강점·약점·기회·위협을 한 문서로 정리합니다.</div>
            <div class="mode-card"><span>PRD 초고속 · 약 1분</span>개발 논의가 급할 때 사용합니다. 문제·해결책·MVP·User Story·Given-When-Then 인수 조건·리스크를 갖춘 간결 PRD를 완성합니다.</div>
            <div class="mode-card"><span>FAST 전체 · 약 2~3분</span>시장 분석 다음에 Lean Canvas와 페르소나·UX를 병렬 생성하고, 이를 근거로 PRD까지 연결하는 전체 기획 모드입니다.</div>
            <div class="mode-card"><span>정밀 · 약 4~6분</span>FAST 전체 결과에 Critic 검증을 더합니다. 산출물 사이의 모순, 누락, 확인이 필요한 수치를 점검할 때 사용합니다.</div>
        </div>
        <p><strong>PlanAgent는 무엇을 해주나요?</strong> <br>한 줄 아이디어를 입력하면, 먼저 시장의 기회와 위험을 PESTEL·SWOT로 정리하고, Lean Canvas로 고객·가치·수익 가설을 구조화합니다. 이어 한국 시장 기준 페르소나와 사용자 여정을 정의한 뒤, 개발팀이 바로 논의할 수 있도록 MVP 기능, User Story, Given-When-Then 인수 조건이 담긴 PRD로 연결합니다.</p>
        <p><strong>왜 시간이 오래 걸리나요?</strong> <br>전체 모드는 한 번의 답변이 아니라 시장 분석 → 전략·UX 병렬 분석 → PRD 통합 → Critic 검증의 여러 추론 단계를 거칩니다. 각 단계의 결과가 다음 단계의 근거가 되므로, 단순 요약보다 시간이 들지만 아이디어와 개발 명세 사이의 연결성이 높아집니다.</p>
        <p><strong>PlanAgent를 이용하면 좋은 이유</strong> <br>막연한 아이디어를 시장성, 사업성, 사용자 문제, 개발 범위로 나누어 한 흐름으로 정리합니다. 발표에서는 기획의 논리를 빠르게 설명할 수 있고, 개발 논의에서는 우선순위와 완료 기준을 더 명확하게 합의할 수 있습니다.</p>
        <p>표시 시간은 최근 실행 기록 기준의 예상치이며, 네트워크와 선택된 Cloud LLM 상태에 따라 달라질 수 있습니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if submitted:
    if not topic.strip():
        st.warning("서비스 아이디어를 한 줄 입력해 주세요.")
    else:
        with st.status("에이전트들이 기획서를 작성하고 있습니다...", expanded=True) as status:
            try:
                compact_mode = {"시장 초고속": "market", "PRD 초고속": "prd"}.get(selected_mode)
                fast_mode = selected_mode == "FAST 전체"
                st.write(f"선택 모드: {selected_mode} · 필요한 문서를 끝까지 완성합니다.")
                st.write("기다리는 동안 위 안내에서 각 단계가 만드는 기획 산출물을 확인해 보세요.")
                outputs, final_document, log_file, elapsed_seconds, provider_name = run_pipeline(topic.strip(), fast_mode=fast_mode, compact_mode=compact_mode)
                st.session_state["outputs"] = outputs
                st.session_state["final_document"] = final_document
                st.session_state["log_file"] = str(log_file)
                st.session_state["elapsed_seconds"] = elapsed_seconds
                st.session_state["provider_name"] = provider_name
                st.session_state["output_kind"] = compact_mode or "full"
                status.update(label="기획서 생성 완료", state="complete", expanded=False)
            except Exception as error:
                status.update(label="생성 실패", state="error", expanded=True)
                st.error(str(error))

outputs = st.session_state.get("outputs")
if outputs:
    st.caption(f"주제: {topic.strip() or settings.topic}")
    st.caption(f"LLM 연결: {st.session_state.get('provider_name', '확인 중')}")
    output_kind = st.session_state.get("output_kind", "full")
    if output_kind == "market":
        tab_names = ["PESTEL · SWOT"]
    elif output_kind == "prd":
        tab_names = ["PRD"]
    else:
        tab_names = ["PESTEL · SWOT", "Lean Canvas", "PRD"]
    if output_kind == "full" and len(outputs) >= 5:
        tab_names.append("Critic 검증")
    tabs = st.tabs(tab_names)

    if output_kind == "market":
        with tabs[0]:
            render_result("시장 및 거시환경 분석", outputs[0])
    elif output_kind == "prd":
        with tabs[0]:
            render_result("최종 PRD 및 User Story", outputs[0])
    else:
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
