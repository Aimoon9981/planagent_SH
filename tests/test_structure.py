from pathlib import Path

from app.translation import contains_chinese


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
