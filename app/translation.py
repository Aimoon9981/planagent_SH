from typing import Any
import re


CHINESE_CHARACTER_PATTERN = re.compile(r"[\u4e00-\u9fff]")
FORBIDDEN_SCRIPT_PATTERN = re.compile(r"[\u4e00-\u9fff\u0600-\u06ff\u0400-\u04ff]")


def contains_chinese(text: str) -> bool:
    return bool(CHINESE_CHARACTER_PATTERN.search(text))


def contains_forbidden_script(text: str) -> bool:
    return bool(FORBIDDEN_SCRIPT_PATTERN.search(text))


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


def translate_if_needed(text: str, llm: Any) -> str:
    if not contains_forbidden_script(text):
        return text

    try:
        translated_text = _call_llm(llm, text)
        if contains_forbidden_script(translated_text):
            translated_text = _call_llm(llm, translated_text)
        return translated_text
    except Exception as error:
        print(f"번역 중 오류 발생: {error}")
        return text
