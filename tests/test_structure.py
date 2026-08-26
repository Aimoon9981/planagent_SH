from pathlib import Path
from datetime import datetime, timedelta
import json

from main import compose_final_document
from app.translation import contains_chinese, contains_forbidden_script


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


def test_korean_policy_rejects_reused_foreign_persona_templates() -> None:
    agents_source = (PROJECT_ROOT / "app/agents.py").read_text(encoding="utf-8")

    assert "내부 학습 데이터" in agents_source
    assert "템플릿" in agents_source
    assert "대한민국" in agents_source


def test_log_retention_removes_oldest_files(tmp_path: Path) -> None:
    from app.logging_utils import save_execution_log

    log_dir = tmp_path / "logs"
    old_log = log_dir / "execution_log_20200101_000000.json"
    log_dir.mkdir()
    old_log.write_text("{}", encoding="utf-8")
    old_time = (datetime.now() - timedelta(days=45)).timestamp()
    old_log.touch()
    import os

    os.utime(old_log, (old_time, old_time))

    saved = save_execution_log("주제", "프롬프트", "결과", log_dir=log_dir, retention_days=30, max_files=100)

    assert saved.exists()
    assert not old_log.exists()
    payload = json.loads(saved.read_text(encoding="utf-8"))
    assert payload["topic"] == "주제"
