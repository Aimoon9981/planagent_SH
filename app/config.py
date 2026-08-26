import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    planagent_model: str = os.getenv(
        "PLANAGENT_MODEL", "openai/furiosa-ai/Qwen3-32B-FP8"
    )
    furiosa_base_url: str = os.getenv(
        "FURIOSA_BASE_URL", "https://endpoint.access.furiosa.dev/v1"
    )
    furiosa_api_key: str = os.getenv("FURIOSA_API_KEY", "")
    max_tokens: int = int(os.getenv("PLANAGENT_MAX_TOKENS", "4096"))
    serper_api_key: str = os.getenv("SERPER_API_KEY", "")
    topic: str = os.getenv("PLANAGENT_TOPIC", "AI 기반 쇼핑 추천 앱")
    output_file: Path = Path(os.getenv("PLANAGENT_OUTPUT", "outputs/최종기획서.md"))
    log_retention_days: int = int(os.getenv("PLANAGENT_LOG_RETENTION_DAYS", "30"))
    log_max_files: int = int(os.getenv("PLANAGENT_LOG_MAX_FILES", "100"))
    verbose: bool = os.getenv("PLANAGENT_VERBOSE", "false").lower() == "true"

    def validate_furiosa_credentials(self) -> None:
        if not self.furiosa_api_key or self.furiosa_api_key.strip().lower() in {
            "empty",
            "api key",
            "발급받은_api_키_입력",
            "발급받은_furiosa_api_키_입력",
        }:
            raise ValueError(
                "FURIOSA_API_KEY가 비어 있거나 placeholder입니다. "
                ".env에 발급받은 실제 Furiosa API 키를 입력하세요."
            )


settings = Settings()
