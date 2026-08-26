import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    model: str = os.getenv("PLANAGENT_MODEL", "ollama/qwen2.5")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    serper_api_key: str = os.getenv("SERPER_API_KEY", "")
    topic: str = os.getenv("PLANAGENT_TOPIC", "AI 기반 쇼핑 추천 앱")
    output_file: Path = Path(os.getenv("PLANAGENT_OUTPUT", "outputs/최종기획서.md"))
    verbose: bool = os.getenv("PLANAGENT_VERBOSE", "false").lower() == "true"


settings = Settings()
