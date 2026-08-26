from crewai import Agent, Task


def build_tasks(
    topic: str, agents: dict[str, Agent], fast_mode: bool = False
) -> list[Task]:
    korea_context_rule = (
        "\n\n[필수 적용 배경 지침]\n"
        "1. 대상 시장: 대한민국(한국) 시장 전용 서비스\n"
        "2. 페르소나와 타깃 고객: 반드시 대한민국에 거주하는 한국인으로 설정하라. "
        "지역은 서울, 경기 등 국내 지역으로 설정하고 이름도 한국식 이름을 사용하라.\n"
        "3. 중국, 베이징 등 해외 지역이나 한자 또는 한문 이름을 절대로 생성하지 마라.\n"
        "4. 모든 지표, 통계, 문장과 고유명사는 100% 한글로만 출력하라. "
        "확인되지 않은 수치는 검증 필요 항목으로 표시하라.\n"
        "5. 완성된 마크다운 본문만 출력하라. 전체 결과를 ```markdown 코드 펜스로 감싸지 말고, "
        "Python 코드 예시나 [작성하세요]처럼 원본 양식의 안내용 대괄호 문구를 남기지 마라."
    )

    market_task = Task(
        description=(
            f"'{topic}' 서비스를 대상으로 PESTEL 6개 영역과 Porter 5 Forces를 분석하라. "
            "정량적 근거를 제시하고 핵심 성공 요인 5가지를 도출하라. "
            "표와 설명은 핵심만 간결하게 작성하고 전체 분량은 "
            f"{700 if fast_mode else 1200}토큰 이내로 제한하라. "
            "Porter 점수는 '위협 수준(0~100점)'으로 정의하고, 점수가 높을수록 위협이 "
            "크다는 동일한 기준으로 모든 항목을 평가하라. 각 점수에는 한 줄 근거를 붙여라. "
            + korea_context_rule
        ),
        expected_output="대한민국 시장 기준의 PESTEL 6개 영역 분석 표와 Porter 5 Forces, 핵심 성공 요인 5가지",
        agent=agents["market_analyst"],
    )
    strategy_task = Task(
        description=(
            "시장 분석 결과를 근거로 Lean Canvas 9개 블록, 핵심 가치 제안, "
            "경쟁 우위와 핵심 성공 요인을 작성하라. TAM, SAM, SOM은 Top-down과 "
            "Bottom-up 방식으로 각각 추정하고 교차 검증 근거를 제시하라."
            f" 전체 분량은 {600 if fast_mode else 1000}토큰 이내로 제한하라."
            + korea_context_rule
        ),
        expected_output="Lean Canvas 9개 블록과 TAM, SAM, SOM 추정 및 교차 검증 근거",
        agent=agents["strategist"],
        context=[market_task],
        async_execution=True,
    )
    ux_task = Task(
        description=(
            "시장 분석 결과를 바탕으로 타깃 페르소나, Pain Point, Goal, "
            "Customer Journey와 주요 사용자 요구사항을 정의하라. 핵심 가치 제안을 설정하고 "
            "서로 다른 타깃 페르소나 2종과 VPC Fit 구조를 작성하라. 전체 분량은 "
            f"{600 if fast_mode else 1000}토큰 이내로 제한하라."
            + korea_context_rule
        ),
        expected_output="한국인 타깃 페르소나 2종, Pain Point와 Gain, VPC Fit 및 Customer Journey Map",
        agent=agents["ux_planner"],
        context=[market_task],
        async_execution=True,
    )
    product_task = Task(
        description=(
            "모든 앞선 결과를 통합해 개발용 PRD를 작성하라. "
            "문제, 솔루션, MoSCoW 기준 MVP 범위, 기능 우선순위, INVEST 원칙의 "
            "User Story, Given-When-Then Acceptance Criteria, 리스크와 검증 계획을 "
            "포함하라. 분석 결과 사이의 논리적 연결을 명시하라. 반드시 다음 순서를 지켜라: "
            "1) 문제와 목표 2) 해결책 3) MoSCoW MVP 4) Epic별 User Story 5) "
            "Given-When-Then 인수 조건 6) 리스크와 검증 계획. 설명은 간결하게 작성하되 "
            "User Story와 인수 조건을 생략하지 마라. "
            "마지막에 추적성 매핑표를 추가하여 Market Agent의 PESTEL 기회·위협과 "
            "UX Agent의 각 페르소나 Pain Point를 최종 PRD의 기능, User Story, "
            "Given-When-Then 인수 조건에 1:1로 매핑하라. 매핑되지 않은 분석 항목은 "
            "누락 사유와 보완 계획을 명시하라. 전체 분량은 "
            f"{1400 if fast_mode else 2600}토큰 이내로 제한하라."
            + korea_context_rule
        ),
        expected_output="MoSCoW MVP 기능 목록, Epic 및 INVEST User Story, Given-When-Then 인수 조건, PESTEL·페르소나·기능 1:1 추적성 매핑표를 포함한 PRD",
        agent=agents["product_owner"],
        context=[market_task, strategy_task, ux_task],
    )
    critic_task = Task(
        description=(
            "시장 분석, 사업 전략, UX 기획, Product PRD의 전체 산출물을 대조하여 검토하라. "
            "각 산출물 간 논리적 모순, PESTEL 위협 요인의 PRD 반영 여부, AI가 생성한 "
            "환각 수치와 검증되지 않은 주장을 찾아라. 문제가 있는 항목별로 근거와 "
            "논리 오류 수정본 또는 구체적인 보완 조언을 제시하고, 검증이 필요한 수치를 "
            "별도 로그로 정리하라."
            + korea_context_rule
        ),
        expected_output=(
            "전체 기획 문서의 논리 오류 수정본, PESTEL 위협 반영 점검표, AI 활용 검증 로그를 "
            "포함한 100% 한글 검토 보고서"
        ),
        agent=agents["critic"],
        context=[market_task, strategy_task, ux_task, product_task],
    )
    tasks = [market_task, strategy_task, ux_task, product_task, critic_task]
    return tasks[:-1] if fast_mode else tasks
