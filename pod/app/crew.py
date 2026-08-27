from crewai import Crew, Process

from .agents import build_agents
from .config import settings
from .pipeline_mode import choose_pipeline_mode
from .tasks import build_tasks


def build_crew(
    topic: str | None = None,
    fast_mode: bool = False,
    presentation_mode: bool = False,
    compact_mode: str | None = None,
    provider: object | None = None,
) -> Crew:
    selected_topic = topic or settings.topic
    mode = choose_pipeline_mode(
        fast_mode=fast_mode,
        presentation_mode=presentation_mode,
        compact_mode=compact_mode,
    )
    agents = build_agents(
        max_tokens=mode.agent_max_tokens,
        model=getattr(provider, "model", None),
        base_url=getattr(provider, "base_url", None),
        api_key=getattr(provider, "api_key", None),
        use_search=mode.use_search,
    )
    tasks = build_tasks(
        selected_topic,
        agents,
        fast_mode=fast_mode,
        presentation_mode=presentation_mode,
        compact_mode=compact_mode,
    )
    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=settings.verbose,
    )
