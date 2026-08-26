from crewai import Crew, Process

from .agents import build_agents
from .config import settings
from .tasks import build_tasks


def build_crew(topic: str | None = None, fast_mode: bool = False) -> Crew:
    selected_topic = topic or settings.topic
    agents = build_agents(max_tokens=1500 if fast_mode else None)
    tasks = build_tasks(selected_topic, agents, fast_mode=fast_mode)
    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=settings.verbose,
    )
