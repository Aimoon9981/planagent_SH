"""Execution profiles for the planning pipeline."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PipelineMode:
    name: str
    token_limits: tuple[int, int, int, int]
    agent_max_tokens: int | None
    include_critic: bool
    use_search: bool
    max_translation_attempts: int
    output_kind: str
    expected_outputs: int


def choose_pipeline_mode(
    *, fast_mode: bool, presentation_mode: bool, compact_mode: str | None = None
) -> PipelineMode:
    if compact_mode == "market":
        return PipelineMode(
            name="시장 초고속",
            token_limits=(700, 0, 0, 0),
            agent_max_tokens=850,
            include_critic=False,
            use_search=False,
            max_translation_attempts=1,
            output_kind="market",
            expected_outputs=1,
        )
    if compact_mode == "prd":
        return PipelineMode(
            name="PRD 초고속",
            token_limits=(0, 0, 0, 1000),
            agent_max_tokens=1200,
            include_critic=False,
            use_search=False,
            max_translation_attempts=1,
            output_kind="prd",
            expected_outputs=1,
        )
    if presentation_mode:
        return PipelineMode(
            name="발표 초고속",
            token_limits=(400, 350, 350, 800),
            agent_max_tokens=900,
            include_critic=False,
            use_search=False,
            max_translation_attempts=1,
            output_kind="full",
            expected_outputs=4,
        )
    if fast_mode:
        return PipelineMode(
            name="FAST",
            token_limits=(700, 600, 600, 1400),
            agent_max_tokens=1500,
            include_critic=False,
            use_search=True,
            max_translation_attempts=2,
            output_kind="full",
            expected_outputs=4,
        )
    return PipelineMode(
        name="정밀",
        token_limits=(1200, 1000, 1000, 2600),
        agent_max_tokens=None,
        include_critic=True,
        use_search=True,
        max_translation_attempts=2,
        output_kind="full",
        expected_outputs=5,
    )
