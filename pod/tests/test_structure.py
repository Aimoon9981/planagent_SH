from pathlib import Path
from datetime import datetime, timedelta
import json

from main import compose_final_document
from app.translation import contains_chinese, contains_forbidden_script, clean_generated_markdown


PROJECT_ROOT = Path(__file__).parents[1]


def test_required_project_files_exist() -> None:
    required_files = [
        "main.py",
        "requirements.txt",
        ".env.example",
        "app/agents.py",
        "app/tasks.py",
        "app/crew.py",
        "app/translation.py",
        "outputs/.gitkeep",
    ]
    assert all((PROJECT_ROOT / path).exists() for path in required_files)


def test_chinese_detection() -> None:
    assert contains_chinese("한국어 문장") is False
    assert contains_chinese("这是中文") is True


def test_forbidden_script_detection() -> None:
    assert contains_forbidden_script("한국어 문장") is False
    assert contains_forbidden_script("문장 кирилл") is True
    assert contains_forbidden_script("문장 العربية") is True


def test_final_document_keeps_product_before_critic() -> None:
    outputs = [
        type("TaskOutput", (), {"raw": value})()
        for value in ["시장 결과", "전략 결과", "UX 결과", "PRD 결과", "검증 결과"]
    ]

    document = compose_final_document("테스트 서비스", outputs)

    assert "## 4. 최종 PRD 및 User Story" in document
    assert "## 5. 기획 검증 로그" in document
    assert document.index("PRD 결과") < document.index("검증 결과")


def test_generated_markdown_unwraps_code_fence() -> None:
    generated = "```markdown\n# 제목\n\n본문입니다.\n```"

    assert clean_generated_markdown(generated) == "# 제목\n\n본문입니다."


def test_generated_markdown_removes_instruction_placeholders() -> None:
    generated = (
        "# 보고서\n\n"
        "## 해결책 1: 속도 개선\n"
        "- 설명: 실제 내용을 작성합니다.\n\n"
        "## 해결책 2: [조치 2의 핵심 명칭]\n"
        "- [조치 2를 적용한 목적 및 축소/최적화 범위를 설명하세요]\n"
    )

    cleaned = clean_generated_markdown(generated)

    assert "[조치 2의 핵심 명칭]" not in cleaned
    assert "[조치 2를 적용한 목적" not in cleaned
    assert "해결책 1" in cleaned


def test_pod_runtime_uses_local_server_without_api_key(monkeypatch) -> None:
    import importlib
    import app.config as config

    monkeypatch.setenv("FURIOSA_RUNTIME", "pod")
    monkeypatch.delenv("FURIOSA_BASE_URL", raising=False)
    monkeypatch.delenv("PLANAGENT_MODEL", raising=False)
    monkeypatch.delenv("FURIOSA_API_KEY", raising=False)
    pod_config = importlib.reload(config)

    assert pod_config.settings.furiosa_runtime == "pod"
    assert pod_config.settings.furiosa_base_url == "http://127.0.0.1:8000/v1"
    assert pod_config.settings.planagent_model == "EMPTY"
    pod_config.settings.validate_furiosa_credentials()


def test_api_runtime_still_requires_api_key(monkeypatch) -> None:
    import importlib
    import app.config as config

    monkeypatch.setenv("FURIOSA_RUNTIME", "api")
    monkeypatch.delenv("FURIOSA_API_KEY", raising=False)
    api_config = importlib.reload(config)

    try:
        api_config.settings.validate_furiosa_credentials()
    except ValueError as error:
        assert "FURIOSA_API_KEY" in str(error)
    else:
        raise AssertionError("API 모드에서 API 키가 없으면 검증 오류가 발생해야 합니다.")


def test_pod_models_url_uses_openai_v1_path() -> None:
    from app.furiosa_pod import pod_models_url

    assert pod_models_url("http://127.0.0.1:8000/v1") == "http://127.0.0.1:8000/v1/models"


def test_streamlit_result_uses_plain_document_layout_without_empty_cards() -> None:
    streamlit_source = (PROJECT_ROOT / "streamlit_app.py").read_text(encoding="utf-8")

    assert "with st.container(border=True):" not in streamlit_source
    assert "min-height: 420px" not in streamlit_source
    assert "st.markdown(content)" in streamlit_source


def test_llm_configuration_does_not_use_unsupported_context_window_parameter() -> None:
    agents_source = (PROJECT_ROOT / "app/agents.py").read_text(encoding="utf-8")
    config_source = (PROJECT_ROOT / "app/config.py").read_text(encoding="utf-8")

    assert "context_window_size" not in agents_source
    assert "context_window_size" not in config_source
    assert "max_tokens=settings.max_tokens" in agents_source


def test_product_task_requires_traceability_mapping() -> None:
    tasks_source = (PROJECT_ROOT / "app/tasks.py").read_text(encoding="utf-8")

    assert "1:1" in tasks_source
    assert "PESTEL" in tasks_source
    assert "페르소나" in tasks_source
    assert "인수 조건" in tasks_source


def test_task_pipeline_runs_strategy_and_ux_in_parallel_and_skips_critic_in_fast_mode() -> None:
    tasks_source = (PROJECT_ROOT / "app/tasks.py").read_text(encoding="utf-8")
    crew_source = (PROJECT_ROOT / "app/crew.py").read_text(encoding="utf-8")

    assert "fast_mode: bool = False" in tasks_source
    assert tasks_source.count("async_execution=True") == 2
    assert "return tasks[:-1] if fast_mode else tasks" in tasks_source
    assert tasks_source.count("{600 if fast_mode else 1000}") == 2
    assert "fast_mode: bool = False" in crew_source
    assert "max_tokens=1500 if fast_mode else None" in crew_source


def test_streamlit_exposes_fast_mode_and_accepts_four_fast_outputs() -> None:
    streamlit_source = (PROJECT_ROOT / "streamlit_app.py").read_text(encoding="utf-8")

    assert 'st.toggle("FAST 모드"' in streamlit_source
    assert "build_crew(prompt, fast_mode=fast_mode)" in streamlit_source
    assert "minimum_outputs = 4" in streamlit_source


def test_korean_policy_rejects_reused_foreign_persona_templates() -> None:
    agents_source = (PROJECT_ROOT / "app/agents.py").read_text(encoding="utf-8")

    assert "내부 학습 데이터" in agents_source
    assert "템플릿" in agents_source
    assert "대한민국" in agents_source


def test_log_retention_removes_oldest_files(tmp_path: Path) -> None:
    from app.logging_utils import collect_task_elapsed_seconds, save_execution_log

    log_dir = tmp_path / "logs"
    old_log = log_dir / "execution_log_20200101_000000.json"
    log_dir.mkdir()
    old_log.write_text("{}", encoding="utf-8")
    old_time = (datetime.now() - timedelta(days=45)).timestamp()
    old_log.touch()
    import os

    os.utime(old_log, (old_time, old_time))

    started_at = datetime(2026, 8, 26, 17, 20, 10)
    finished_at = datetime(2026, 8, 26, 17, 21, 5)
    saved = save_execution_log(
        "주제",
        "프롬프트",
        "결과",
        log_dir=log_dir,
        retention_days=30,
        max_files=100,
        started_at=started_at,
        finished_at=finished_at,
        mode="FAST",
        task_elapsed_seconds={"시장 분석": 18.4, "전략 분석": 21.1},
    )

    assert saved.exists()
    assert not old_log.exists()
    payload = json.loads(saved.read_text(encoding="utf-8"))
    assert payload["topic"] == "주제"
    assert payload["elapsed_seconds"] == 55.0
    assert payload["mode"] == "FAST"
    assert payload["task_elapsed_seconds"]["전략 분석"] == 21.1

    tasks = [
        type("Task", (), {"execution_duration": 18.4})(),
        type("Task", (), {"execution_duration": 21.1})(),
        type("Task", (), {"execution_duration": None})(),
    ]
    assert collect_task_elapsed_seconds(tasks, ["시장 분석", "전략 분석", "Critic 검증"]) == {
        "시장 분석": 18.4,
        "전략 분석": 21.1,
    }


def test_streamlit_records_and_displays_elapsed_time() -> None:
    streamlit_source = (PROJECT_ROOT / "streamlit_app.py").read_text(encoding="utf-8")

    assert "task_elapsed_seconds" in streamlit_source
    assert 'st.session_state["elapsed_seconds"]' in streamlit_source
    assert "생성 시간:" in streamlit_source
