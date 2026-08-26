from crewai import Agent, Task


def build_tasks(topic: str, agents: dict[str, Agent]) -> list[Task]:
    korea_context_rule = (
        "\n\n[필수 적용 배경 지침]\n"
        "1. 대상 시장: 대한민국(한국) 시장 전용 서비스\n"
        "2. 페르소나와 타깃 고객: 반드시 대한민국에 거주하는 한국인으로 설정하라. "
        "지역은 서울, 경기 등 국내 지역으로 설정하고 이름도 한국식 이름을 사용하라.\n"
        "3. 중국, 베이징 등 해외 지역이나 한자 또는 한문 이름을 절대로 생성하지 마라.\n"
        "4. 모든 지표, 통계, 문장과 고유명사는 100% 한글로만 출력하라. "
        "확인되지 않은 수치는 검증 필요 항목으로 표시하라."
    )

    market_task = Task(
        description=(
            f"'{topic}' 서비스를 대상으로 PESTEL, Porter 5 Forces, SWOT를 분석하라. "
            + korea_context_rule
        ),
        expected_output="대한민국 시장 기준의 100% 한글 PESTEL, Porter 5 Forces, SWOT 분석과 핵심 리스크",
        agent=agents["market_analyst"],
    )
    strategy_task = Task(
        description=(
            "시장 분석 결과를 근거로 Lean Canvas 9개 블록, 핵심 가치 제안, "
            "경쟁 우위와 핵심 성공 요인을 작성하라."
            + korea_context_rule
        ),
        expected_output="대한민국 시장 기준의 100% 한글 Lean Canvas 및 전략 요약",
        agent=agents["strategist"],
        context=[market_task],
    )
    ux_task = Task(
        description=(
            "시장 분석과 Lean Canvas를 바탕으로 타깃 페르소나, Pain Point, Goal, "
            "Customer Journey와 주요 사용자 요구사항을 정의하라."
            + korea_context_rule
        ),
        expected_output="대한민국 거주 한국인 페르소나를 포함한 100% 한글 UX 요구사항",
        agent=agents["ux_planner"],
        context=[market_task, strategy_task],
    )
    product_task = Task(
        description=(
            "모든 앞선 결과를 통합해 개발용 PRD를 작성하라. "
            "문제, 솔루션, MVP 범위, 기능 우선순위, User Story, "
            "Given-When-Then Acceptance Criteria, 리스크와 검증 계획을 포함하라. "
            "분석 결과 사이의 논리적 연결을 명시하라."
            + korea_context_rule
        ),
        expected_output="대한민국 시장 기준의 100% 한글 실행 가능한 PRD 문서",
        agent=agents["product_owner"],
        context=[market_task, strategy_task, ux_task],
    )
    return [market_task, strategy_task, ux_task, product_task]
