import argparse
from pathlib import Path

from app.config import settings
from app.agents import llm
from app.crew import build_crew
from app.translation import translate_if_needed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PlanAgent 기획서 생성기")
    parser.add_argument("--topic", help="분석할 서비스 아이디어 (생략하면 실행 후 입력)")
    return parser.parse_args()


def get_topic(topic: str | None) -> str:
    if topic:
        return topic.strip()

    while True:
        entered_topic = input("기획할 서비스 아이디어를 입력하세요: ").strip()
        if entered_topic:
            return entered_topic
        print("아이디어를 한 줄 이상 입력해야 합니다.")


def main() -> None:
    args = parse_args()
    user_topic = get_topic(args.topic)
    
    # 1. 프롬프트 단에서 한국어 출력을 3중으로 강제하는 규칙 주입
    korean_strictly_prompt = (
        f"{user_topic}\n\n"
        f"[제약 조건 - 매우 중요]\n"
        f"1. 모든 작업 및 보고서는 반드시 100% 한국어로만 작성해야 합니다.\n"
        f"2. 단 한 문장이나 단 한 단어도 중국어(한자) 또는 기타 외국어로 작성하지 마십시오.\n"
        f"3. 전문 용어는 필요 시 한국어(영문) 형태로만 표기하십시오."
    )

    output_path: Path = settings.output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("PlanAgent 기획서 생성")
    print(f"현재 기획 주제: {user_topic}")
    print("=" * 60)
    print("기획서를 생성하는 중입니다...")

    # 2. 강력해진 주제 프롬프트 전달
    result = build_crew(korean_strictly_prompt).kickoff()
    result_text = str(getattr(result, "raw", result))

    # 3. 중국어 포함 여부 검사 및 자동 한국어 재번역 후처리
    translated_text = translate_if_needed(result_text, llm)
    if translated_text != result_text:
        print("\n[알림] 결과물에 중국어/타 언어가 감지되어 한국어로 보정 완료했습니다.")
    
    result_text = translated_text
    output_path.write_text(result_text, encoding="utf-8")
    
    print("=" * 60)
    print(f"작성 완료: {output_path}")
    print("=" * 60)
    print(result_text)


if __name__ == "__main__":
    main()