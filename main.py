import argparse
import json
from datetime import datetime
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


def save_execution_log(user_topic: str, prompt: str, result_text: str) -> Path:
    """실행 프롬프트 및 응답 이력을 .json 로그 파일로 자동 저장"""
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"execution_log_{timestamp}.json"

    log_data = {
        "timestamp": datetime.now().isoformat(),
        "topic": user_topic,
        "input_prompt": prompt,
        "output_result": result_text,
    }

    log_file.write_text(json.dumps(log_data, ensure_ascii=False, indent=2), encoding="utf-8")
    return log_file


def get_task_output(task_output: object) -> str:
    return str(getattr(task_output, "raw", task_output)).strip()


def compose_final_document(topic: str, task_outputs: list[object]) -> str:
    if len(task_outputs) < 4:
        raise ValueError("Market, Strategy, UX, Product Task 결과가 모두 필요합니다.")

    sections = [
        ("1. 시장 및 거시환경 분석", task_outputs[0]),
        ("2. 비즈니스 모델 및 전략", task_outputs[1]),
        ("3. 타깃 페르소나 및 UX", task_outputs[2]),
        ("4. 최종 PRD 및 User Story", task_outputs[3]),
    ]
    document = [
        "# PlanAgent 최종 서비스 기획서",
        f"\n> 기획 주제: {topic}",
    ]
    for heading, output in sections:
        document.extend([f"\n## {heading}", get_task_output(output)])

    if len(task_outputs) >= 5:
        document.extend([
            "\n## 5. 기획 검증 로그",
            get_task_output(task_outputs[4]),
        ])
    return "\n\n".join(document).strip() + "\n"


def main() -> None:
    args = parse_args()
    user_topic = get_topic(args.topic)

    try:
        settings.validate_furiosa_credentials()
    except ValueError as error:
        raise SystemExit(f"설정 오류: {error}") from error

    # 1. 프롬프트 제약 조건 설정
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

    # 2. Crew 실행
    crew = build_crew(korean_strictly_prompt)
    result = crew.kickoff()
    task_outputs = list(getattr(result, "tasks_output", []))
    task_outputs = [
        translate_if_needed(get_task_output(task_output), llm)
        for task_output in task_outputs
    ]
    result_text = compose_final_document(user_topic, task_outputs)

    # 3. 최종 기획서 Markdown 파일 저장
    output_path.write_text(result_text, encoding="utf-8")

    # 4. 실행 로그 JSON 파일 자동 저장
    log_file_path = save_execution_log(user_topic, korean_strictly_prompt, result_text)

    print("=" * 60)
    print(f"작성 완료: {output_path}")
    print(f"실행 로그 저장 완료: {log_file_path}")
    print("=" * 60)
    print(result_text)


if __name__ == "__main__":
    main()