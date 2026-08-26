import os
from crewai import Agent, LLM

from .config import settings

try:
    from crewai_tools import SerperDevTool
except ImportError:
    SerperDevTool = None


# 1. Qwen 2.5 전용 언어 강제 제약 구문
SYSTEM_KOREAN_STRICT = (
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
    "모든 답변과 분석 내용은 절대로 중국어나 다른 외국어를 쓰지 말고 오직 한글로만 작성해야 합니다."
)


# 2. LLM 초기화
llm = LLM(
    model=settings.model,
    base_url=settings.ollama_base_url,
)


def build_agents() -> dict[str, Agent]:
    # SerperDevTool 환경 변수 직접 주입 (키 인식 에러 방지)
    if settings.serper_api_key:
        os.environ["SERPER_API_KEY"] = settings.serper_api_key

    search_tool = None
    if settings.serper_api_key and SerperDevTool is not None:
        search_tool = SerperDevTool()

    market_agent = {
        "role": "시장분석가",
        "goal": "서비스 아이디어의 PESTEL, Porter 5 Forces, SWOT 분석을 한글 보고서로 작성한다.",
        "backstory": (
            "시장과 산업 구조를 분석하고 근거와 위험 요인을 구분하는 한국어 전략 리서처다."
            + STRICT_KOREAN_PROMPT
        ),
        "llm": llm,
        "system_template": SYSTEM_KOREAN_STRICT,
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
            llm=llm,
            system_template=SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
        "ux_planner": Agent(
            role="UX 기획자",
            goal="타깃 고객의 페르소나, 문제, 여정, 요구사항을 한글 보고서로 정의한다.",
            backstory=(
                "사용자 조사와 고객 경험 설계에 강한 한국어 UX 리서처다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=llm,
            system_template=SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
        "product_owner": Agent(
            role="Product Owner",
            goal="앞선 분석을 통합해 개발팀이 실행할 수 있는 PRD를 한글 보고서로 작성한다.",
            backstory=(
                "제품 전략, MVP 범위, User Story와 Acceptance Criteria를 책임지는 한국어 PO다."
                + STRICT_KOREAN_PROMPT
            ),
            llm=llm,
            system_template=SYSTEM_KOREAN_STRICT,
            verbose=settings.verbose,
        ),
    }