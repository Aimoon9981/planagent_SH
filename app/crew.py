from crewai import Crew, Process

from .agents import build_agents
from .config import settings
from .tasks import build_tasks


def build_crew(topic: str | None = None) -> Crew:
    selected_topic = topic or settings.topic
    agents = build_agents()
    tasks = build_tasks(selected_topic, agents)
    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,
        verbose=settings.verbose,
    )
