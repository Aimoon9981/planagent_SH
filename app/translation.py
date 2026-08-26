import re
from typing import Any


CHINESE_CHARACTER_PATTERN = re.compile(r"[\u4e00-\u9fff]")


def contains_chinese(text: str) -> bool:
    return bool(CHINESE_CHARACTER_PATTERN.search(text))


def _call_llm(llm: Any, text: str) -> str:
    response = llm.call(
        [
            {
                "role": "system",
                "content": (
                    "당신은 중국어를 한국어로 번역하는 전문 번역가입니다. "
                    "반드시 자연스러운 한국어만 출력하세요. 중국어, 영어 설명, "
                    "번역 과정, 인사말을 출력하지 마세요. Markdown 구조와 목록 형식은 유지하세요."
                ),
            },
            {
                "role": "user",
                "content": (
                    "아래 기획서에서 중국어로 작성된 부분을 모두 자연스러운 한국어로 번역하세요. "
                    "이미 한국어인 부분과 고유명사, 코드, URL은 그대로 유지하세요.\n\n"
                    f"{text}"
                ),
            },
        ]
    )
    return str(response).strip()


def translate_if_needed(text: str, llm: Any) -> str:
    if not contains_chinese(text):
        return text

    translated_text = _call_llm(llm, text)
    if contains_chinese(translated_text):
        translated_text = _call_llm(llm, translated_text)
    return translated_text
