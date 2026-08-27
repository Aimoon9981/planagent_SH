"""Choose the first reachable LLM endpoint for the presentation app."""

from dataclasses import dataclass
from typing import Callable
from urllib.error import URLError
from urllib.request import Request, urlopen

class ProviderConfigurationError(ValueError):
    """Raised when neither the POD nor a configured cloud provider is usable."""


def _models_url(base_url: str) -> str:
    return f"{base_url.rstrip('/')}/models"


def endpoint_is_available(base_url: str, api_key: str, timeout: float = 3.0) -> bool:
    headers = {}
    if api_key and api_key.strip().lower() != "empty":
        headers["Authorization"] = f"Bearer {api_key.strip()}"
    try:
        with urlopen(Request(_models_url(base_url), headers=headers), timeout=timeout) as response:
            return response.status < 400
    except (URLError, TimeoutError, OSError):
        return False


@dataclass(frozen=True)
class LLMProvider:
    name: str
    model: str
    base_url: str
    api_key: str
    max_tokens: int

    @property
    def llm(self) -> object:
        return self.make_llm()

    def make_llm(self, max_tokens: int | None = None) -> object:
        from crewai import LLM

        return LLM(
            model=self.model,
            base_url=self.base_url,
            api_key=self.api_key,
            max_tokens=max_tokens or self.max_tokens,
        )


def _configured(api_key: str) -> bool:
    return bool(api_key and api_key.strip().lower() not in {"empty", "api key"})


def select_llm_provider(
    settings: object,
    *,
    is_available: Callable[[str, str], bool] = endpoint_is_available,
) -> LLMProvider:
    """Prefer POD, then Furiosa Cloud, then the OpenAI API."""
    if settings.furiosa_runtime not in {"api", "pod"}:
        raise ProviderConfigurationError("FURIOSA_RUNTIME은 api 또는 pod여야 합니다.")
    candidates: list[tuple[str, str, str, str]] = []
    if settings.furiosa_runtime == "pod":
        candidates.append(("Furiosa NPU POD", settings.planagent_model, settings.furiosa_base_url, settings.furiosa_api_key))
    else:
        candidates.append(("Furiosa Cloud", settings.planagent_model, settings.furiosa_base_url, settings.furiosa_api_key))
    furiosa_cloud_api_key = settings.furiosa_cloud_api_key or settings.furiosa_api_key
    candidates.append(("Furiosa Cloud", settings.furiosa_cloud_model, settings.furiosa_cloud_base_url, furiosa_cloud_api_key))
    candidates.append(("OpenAI Cloud", settings.openai_model, settings.openai_base_url, settings.openai_api_key))

    tried: set[tuple[str, str]] = set()
    for name, model, base_url, api_key in candidates:
        identity = (base_url, api_key)
        is_local_pod = name == "Furiosa NPU POD"
        if identity in tried or (not is_local_pod and not _configured(api_key)):
            continue
        tried.add(identity)
        if is_available(base_url, api_key):
            return LLMProvider(name, model, base_url, api_key, settings.max_tokens)

    raise ProviderConfigurationError(
        "연결 가능한 LLM이 없습니다. POD를 실행하거나 FURIOSA_CLOUD_API_KEY 또는 "
        "OPENAI_API_KEY를 .env에 설정하세요."
    )
