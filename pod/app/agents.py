import os
from crewai import Agent, LLM

from .config import settings

try:
    from crewai_tools import SerperDevTool
except ImportError:
    SerperDevTool = None


# 1. Qwen 2.5 전용 언어 강제 제약 구문
SYSTEM_KOREAN_STRICT = (
    "최우선 생성 정책: 내부 학습 데이터의 인물·지역·페르소나 템플릿을 재사용하지 말고, "
    "대한민국에 거주하는 한국인을 기준으로 매번 새로운 인물과 상황을 생성하라. "
    "중국식 이름·지명·사례와 한자 표기를 배제하라.\n"
    "You are a helpful AI assistant.\n"
    "CRITICAL MANDATE: You MUST write all thoughts, analysis, headings, and final responses only in Korean.\n"
    "Absolute prohibition on Chinese characters (한자) and Chinese language.\n"
    "If you output even a single Chinese character, the response is considered failed."
)

STRICT_KOREAN_PROMPT = (
    "\n\n[CRITICAL RULE]\n"
    "You are a strictly Korean-speaking professional assistant.\n"
    "All outputs, thought processes, headings, and detailed text MUST be written 100% in natural Korean.\n"
    "Do NOT output Chinese characters (한자) or Chinese words under any circumstances.\n"
    "모든 답변과 분석 내용은 절대로 중국어나 다른 외국어를 쓰지 말고 오직 한글로만 작성해야 합니다.\n"
    "서비스 아이디어의 범위를 벗어난 외부 시스템이나 제품을 임의로 만들지 마십시오.\n"
    "지정된 기획서 형식과 순서를 지키고 완성된 마크다운으로 출력하십시오.\n"
    "코드 펜스(```markdown), Python 예시 코드, 원본 양식의 대괄호 안내문([작성하세요] 등)을 출력하지 마십시오. "
    "양식의 빈칸은 서비스 주제에 맞는 실제 내용으로 채우십시오."
)

MARKET_SYSTEM_PROMPT = (
    "너는 거시환경 및 산업 환경 분석가다. PESTEL 및 Porter 5 Forces 분석에 능통한 "
    "경영 컨설턴트로서 정량적 근거와 함께 시장의 위협 및 기회 요인을 구조화하여 분석하라."
)
STRATEGY_SYSTEM_PROMPT = (
    "너는 비즈니스 모델 설계자다. 린 스타트업 전문가로서 PESTEL 분석 결과를 받아 "
    "Lean Canvas 9개 블록과 Top-down 및 Bottom-up 교차 검증 방식의 TAM, SAM, SOM을 "
    "작성하라."
)
UX_SYSTEM_PROMPT = (
    "너는 사용자 경험 및 페르소나 설계자다. UX 리서처로서 서비스의 핵심 가치 제안과 "
    "타깃 페르소나 2종 및 Customer Journey Map을 작성하라."
)
PRODUCT_SYSTEM_PROMPT = (
    "너는 수석 프로덕트 매니저다. 가치 제안을 바탕으로 MoSCoW 기법을 사용해 MVP 범위를 "
    "정하고, INVEST 원칙에 맞춘 User Story와 Given-When-Then 인수 조건을 작성하라."
)
CRITIC_SYSTEM_PROMPT = (
    "너는 비판적인 시각을 가진 기획 검증관이다. 전체 기획 문서의 논리적 모순, "
    "PESTEL 위협 반영 여부, AI 환각 수치를 검증하고 보완 조언을 제시하라."
)


# 2. LLM 초기화
llm = LLM(
    model=settings.planagent_model,
    base_url=settings.furiosa_base_url,
    api_key=settings.furiosa_api_key,
    max_tokens=settings.max_tokens,
)


def build_agents(
    max_tokens: int | None = None,
    *,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    use_search: bool = True,
) -> dict[str, Agent]:
    agent_llm = llm
    if max_tokens is not None:
        agent_llm = LLM(
            model=model or settings.planagent_model,
            base_url=base_url or settings.furiosa_base_url,
            api_key=api_key or settings.furiosa_api_key,
            max_tokens=max_tokens,
        )
    elif model is not None and base_url is not None and api_key is not None:
        agent_llm = LLM(
            model=model,
            base_url=base_url,
            api_key=api_key,
            max_tokens=settings.max_tokens,
        )

    # SerperDevTool 환경 변수 직접 주입 (키 인식 에러 방지)
    if settings.serper_api_key:
        os.environ["SERPER_API_KEY"] = settings.serper_api_key

    search_tool = None
    if use_search and settings.serper_api_key and SerperDevTool is not None:
        search_tool = SerperDevTool()

    market_agent = {
        "role": "시장분석가",
        "goal": "서비스 아이디어의 PESTEL, Porter 5 Forces, SWOT 분석을 한글 보고서로 작성한다.",
        "backstory": (
            "시장과 산업 구조를 분석하고 근거와 위험 요인을 구분하는 한국어 전략 리서처다."
            + STRICT_KOREAN_PROMPT
        ),
        "llm": agent_llm,
        "system_template": MARKET_SYSTEM_PROMPT + "\n\n" + SYSTEM_KOREAN_STRICT,
        "verbose": settings.verbose,
    }
    if search_tool is not None:
        market_agent["tools"] = [search_tool]

    return {
        "market_analyst": Agent(**market_agent),
        "strategist": Agent(
            role="비즈니스 전략가",
            goal="시장 분석을 바탕으로 논리적인 Lean Canvas와 가치 제안을 한글 보고서로 설계한다.",
            backstory=(
                "사업 모델과 경쟁 전략을 구조화하는 한국어 비즈니스 전략 전문가다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=agent_llm,
            system_template=STRATEGY_SYSTEM_PROMPT + "\n\n" + SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
        "ux_planner": Agent(
            role="UX 기획자",
            goal="타깃 고객의 페르소나, 문제, 여정, 요구사항을 한글 보고서로 정의한다.",
            backstory=(
                "사용자 조사와 고객 경험 설계에 강한 한국어 UX 리서처다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=agent_llm,
            system_template=UX_SYSTEM_PROMPT + "\n\n" + SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
        "critic": Agent(
            role="기획 검증 비평가",
            goal=(
                "각 에이전트 산출물 간의 논리적 모순을 검증하고 PESTEL 위협 요인이 "
                "최종 PRD에 반영되었는지 점검한다."
            ),
            backstory=(
                "시장 분석, 사업 전략, UX 기획 결과를 비판적으로 대조하여 모순과 누락을 "
                "찾고 실행 가능한 수정 의견을 제시하는 한국어 기획 품질 검토자다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=agent_llm,
            system_template=CRITIC_SYSTEM_PROMPT + "\n\n" + SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
        "product_owner": Agent(
            role="Product Owner",
            goal="앞선 분석을 통합해 개발팀이 실행할 수 있는 PRD를 한글 보고서로 작성한다.",
            backstory=(
                "제품 전략, MVP 범위, User Story와 Acceptance Criteria를 책임지는 한국어 PO다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=agent_llm,
            system_template=PRODUCT_SYSTEM_PROMPT + "\n\n" + SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
    }
