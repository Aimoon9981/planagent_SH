from typing import Any
import re


CHINESE_CHARACTER_PATTERN = re.compile(r"[\u4e00-\u9fff]")
FORBIDDEN_SCRIPT_PATTERN = re.compile(r"[\u4e00-\u9fff\u0600-\u06ff\u0400-\u04ff]")
PLACEHOLDER_PATTERN = re.compile(
    r"\[[^\]\n]*(?:작성하세요|작성|명칭|핵심 요인|요인|조치|상황|현상|수치|계획|방향|범위|근거|설명)[^\]\n]*\]"
)


def contains_chinese(text: str) -> bool:
    return bool(CHINESE_CHARACTER_PATTERN.search(text))


def contains_forbidden_script(text: str) -> bool:
    return bool(FORBIDDEN_SCRIPT_PATTERN.search(text))


def clean_generated_markdown(text: str) -> str:
    """모델이 문서 주위에 붙인 코드 펜스와 양식 안내문을 제거한다."""
    cleaned = str(text).strip().replace("\r\n", "\n")

    # 전체 문서를 코드 블록으로 감싼 경우에만 바깥 펜스를 벗긴다.
    fenced = re.fullmatch(r"```(?:markdown|md)?\s*\n?(.*?)\n?```", cleaned, re.IGNORECASE | re.DOTALL)
    if fenced:
        cleaned = fenced.group(1).strip()

    lines: list[str] = []
    for line in cleaned.splitlines():
        # 템플릿 안내문만 있는 줄은 결과에서 제외한다.
        if PLACEHOLDER_PATTERN.fullmatch(line.strip()):
            continue
        had_placeholder = bool(PLACEHOLDER_PATTERN.search(line))
        line = PLACEHOLDER_PATTERN.sub("", line)
        if had_placeholder and line.lstrip().startswith("#"):
            line = re.sub(r"\s*:\s*$", "", line)
        lines.append(line.rstrip())

    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _call_llm(llm: Any, text: str) -> str:
    response = llm.call(
        [
            {
                "role": "user",
                "content": (
                    "다음 문서에는 한국어가 아닌 문자나 깨진 외국어가 섞여 있습니다.\n"
                    "문서의 원래 의미와 구조(마크다운 형식)를 유지하면서 모든 중국어, 한자, "
                    "아랍 문자, 키릴 문자 및 의미 없는 외국어 표기를 자연스러운 한국어로 "
                    "자연스러운 한국어로 번역해 다시 작성하세요.\n"
                    "단 한 글자의 금지 문자도 남겨두지 마세요. 설명이나 인사말은 출력하지 마세요.\n\n"
                    f"[대상 문서]\n{text}"
                ),
            },
        ]
    )
    return str(getattr(response, "raw", response)).strip()


def translate_if_needed(text: str, llm: Any, max_attempts: int = 2) -> str:
    if max_attempts < 1:
        raise ValueError("max_attempts는 1 이상이어야 합니다.")
    if not contains_forbidden_script(text):
        return clean_generated_markdown(text)

    try:
        translated_text = _call_llm(llm, text)
        if max_attempts > 1 and contains_forbidden_script(translated_text):
            translated_text = _call_llm(llm, translated_text)
        return clean_generated_markdown(translated_text)
    except Exception as error:
        print(f"번역 중 오류 발생: {error}")
        return text
