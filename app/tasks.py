from crewai import Agent, Task


def build_tasks(topic: str, agents: dict[str, Agent]) -> list[Task]:
    market_task = Task(
        description=(
            f"'{topic}' 서비스를 대상으로 PESTEL, Porter 5 Forces, SWOT를 분석하라. "
            "확인되지 않은 수치는 사실처럼 쓰지 말고 검증 필요 항목으로 표시하라. "
            "모든 결과와 설명은 반드시 한국어로만 작성하라. 중국어와 다른 언어가 섞이지 않도록 하라."
        ),
        expected_output="100% 한국어로 작성된 PESTEL, Porter 5 Forces, SWOT 분석과 핵심 리스크",
        agent=agents["market_analyst"],
    )
    strategy_task = Task(
        description=(
            "시장 분석 결과를 근거로 Lean Canvas 9개 블록, 핵심 가치 제안, "
            "경쟁 우위와 핵심 성공 요인을 작성하라. 모든 결과와 설명은 반드시 한국어로만 작성하라. 중국어와 다른 언어가 섞이지 않도록 하라."
        ),
        expected_output="100% 한국어로 작성된 시장 분석과 연결된 Lean Canvas 및 전략 요약",
        agent=agents["strategist"],
        context=[market_task],
    )
    ux_task = Task(
        description=(
            "시장 분석과 Lean Canvas를 바탕으로 타깃 페르소나, Pain Point, Goal, "
            "Customer Journey와 주요 사용자 요구사항을 정의하라. 모든 결과와 설명은 반드시 한국어로만 작성하라. 중국어와 다른 언어가 섞이지 않도록 하라."
        ),
        expected_output="100% 한국어로 작성된 검증 가능한 가정을 구분한 타깃 페르소나와 UX 요구사항",
        agent=agents["ux_planner"],
        context=[market_task, strategy_task],
    )
    product_task = Task(
        description=(
            "모든 앞선 결과를 통합해 개발용 PRD를 작성하라. "
            "문제, 솔루션, MVP 범위, 기능 우선순위, User Story, "
            "Given-When-Then Acceptance Criteria, 리스크와 검증 계획을 포함하라. "
            "분석 결과 사이의 논리적 연결을 명시하라. 모든 결과와 설명은 반드시 한국어로만 작성하라. 중국어와 다른 언어가 섞이지 않도록 하라."
        ),
        expected_output="100% 한국어로 작성된 실행 가능한 PRD 문서",
        agent=agents["product_owner"],
        context=[market_task, strategy_task, ux_task],
    )
    return [market_task, strategy_task, ux_task, product_task]
