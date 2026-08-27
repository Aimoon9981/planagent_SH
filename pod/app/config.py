import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

FURIOSA_API_BASE_URL = "https://endpoint.access.furiosa.dev/v1"
FURIOSA_POD_BASE_URL = "http://127.0.0.1:8000/v1"


@dataclass(frozen=True)
class Settings:
    furiosa_runtime: str = os.getenv("FURIOSA_RUNTIME", "api").strip().lower()
    planagent_model: str = os.getenv(
        "PLANAGENT_MODEL",
        "EMPTY" if os.getenv("FURIOSA_RUNTIME", "api").strip().lower() == "pod" else "openai/furiosa-ai/Qwen3-32B-FP8",
    )
    furiosa_base_url: str = os.getenv(
        "FURIOSA_BASE_URL",
        FURIOSA_POD_BASE_URL if os.getenv("FURIOSA_RUNTIME", "api").strip().lower() == "pod" else FURIOSA_API_BASE_URL,
    )
    furiosa_api_key: str = os.getenv(
        "FURIOSA_API_KEY",
        "EMPTY" if os.getenv("FURIOSA_RUNTIME", "api").strip().lower() == "pod" else "",
    )
    furiosa_cloud_base_url: str = os.getenv("FURIOSA_CLOUD_BASE_URL", FURIOSA_API_BASE_URL)
    furiosa_cloud_model: str = os.getenv(
        "FURIOSA_CLOUD_MODEL", "openai/furiosa-ai/Qwen3-32B-FP8"
    )
    furiosa_cloud_api_key: str = os.getenv("FURIOSA_CLOUD_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    openai_model: str = os.getenv("OPENAI_MODEL", "openai/gpt-5.6-luna")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    max_tokens: int = int(os.getenv("PLANAGENT_MAX_TOKENS", "4096"))
    serper_api_key: str = os.getenv("SERPER_API_KEY", "")
    topic: str = os.getenv("PLANAGENT_TOPIC", "AI 기반 쇼핑 추천 앱")
    output_file: Path = Path(os.getenv("PLANAGENT_OUTPUT", "outputs/최종기획서.md"))
    log_retention_days: int = int(os.getenv("PLANAGENT_LOG_RETENTION_DAYS", "30"))
    log_max_files: int = int(os.getenv("PLANAGENT_LOG_MAX_FILES", "100"))
    verbose: bool = os.getenv("PLANAGENT_VERBOSE", "false").lower() == "true"

    def validate_furiosa_credentials(self) -> None:
        if self.furiosa_runtime not in {"api", "pod"}:
            raise ValueError("FURIOSA_RUNTIME은 api 또는 pod여야 합니다.")
        if self.furiosa_runtime == "pod":
            return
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
