from pathlib import Path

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
