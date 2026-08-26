"""Connection checks for a local Furiosa-LLM OpenAI-compatible server."""

from urllib.error import URLError
from urllib.request import Request, urlopen


def pod_models_url(base_url: str) -> str:
    return f"{base_url.rstrip('/')}/models"


def ensure_pod_server(base_url: str, timeout: float = 3.0) -> None:
    """Raise a beginner-friendly error when the local POD server is unavailable."""
    request = Request(pod_models_url(base_url), method="GET")
    try:
        with urlopen(request, timeout=timeout) as response:
            if response.status >= 400:
                raise RuntimeError(f"POD 서버가 오류를 반환했습니다: HTTP {response.status}")
    except (URLError, TimeoutError, OSError) as error:
        raise RuntimeError(
            "Furiosa NPU POD 서버에 연결할 수 없습니다. "
            "먼저 'furiosa-llm serve' 명령으로 8000번 포트 서버를 실행했는지 확인하세요."
        ) from error
