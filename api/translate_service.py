"""Translation helpers with retries, caching, and provider fallbacks."""

from __future__ import annotations

import os
import random
import time
from functools import lru_cache
from typing import Callable

from deep_translator import GoogleTranslator, MyMemoryTranslator

LANG_MAP = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh-cn": "Chinese",
    "ja": "Japanese",
    "pt": "Portuguese",
}

# Google Translate expects zh-CN, not zh-cn.
GOOGLE_LANG = {
    "en": "en",
    "es": "es",
    "fr": "fr",
    "de": "de",
    "zh-cn": "zh-CN",
    "ja": "ja",
    "pt": "pt",
}

# MyMemory uses descriptive language names.
MYMEMORY_LANG = {
    "en": "english",
    "es": "spanish",
    "fr": "french",
    "de": "german",
    "zh-cn": "chinese simplified",
    "ja": "japanese",
    "pt": "portuguese",
}

RATE_LIMIT_HINTS = (
    "too many requests",
    "429",
    "rate limit",
    "quota",
    "temporarily unavailable",
)


class TranslationError(Exception):
    """Raised when all translation providers fail."""

    def __init__(self, message: str, *, rate_limited: bool = False):
        super().__init__(message)
        self.rate_limited = rate_limited


def is_supported_language(code: str) -> bool:
    return code in LANG_MAP


def _normalize_result(result: str | None) -> str:
    if result is None:
        raise TranslationError("Translation returned empty.")
    cleaned = result.strip()
    if not cleaned:
        raise TranslationError("Translation returned empty.")
    return cleaned


def _looks_rate_limited(error: Exception) -> bool:
    message = str(error).lower()
    return any(hint in message for hint in RATE_LIMIT_HINTS)


def _with_retries(action: Callable[[], str], *, attempts: int = 3) -> str:
    last_error: Exception | None = None

    for attempt in range(attempts):
        try:
            return _normalize_result(action())
        except TranslationError:
            raise
        except Exception as error:
            last_error = error
            if attempt < attempts - 1:
                delay = (0.4 * (2**attempt)) + random.uniform(0, 0.25)
                time.sleep(delay)

    assert last_error is not None
    raise last_error


def _translate_with_google(text: str, src: str, tgt: str) -> str:
    translator = GoogleTranslator(
        source=GOOGLE_LANG[src],
        target=GOOGLE_LANG[tgt],
    )
    return translator.translate(text)


def _translate_with_mymemory(text: str, src: str, tgt: str) -> str:
    translator = MyMemoryTranslator(
        source=MYMEMORY_LANG[src],
        target=MYMEMORY_LANG[tgt],
    )
    return translator.translate(text)


def _translate_with_google_cloud(text: str, src: str, tgt: str) -> str:
    api_key = os.getenv("GOOGLE_TRANSLATE_API_KEY")
    if not api_key:
        raise TranslationError("Google Cloud Translation API key is not configured.")

    import requests

    response = requests.post(
        "https://translation.googleapis.com/language/translate/v2",
        params={"key": api_key},
        data={
            "q": text,
            "source": GOOGLE_LANG[src],
            "target": GOOGLE_LANG[tgt],
            "format": "text",
        },
        timeout=12,
    )
    response.raise_for_status()
    payload = response.json()
    return payload["data"]["translations"][0]["translatedText"]


@lru_cache(maxsize=256)
def _cached_translate(text: str, src: str, tgt: str) -> str:
    return _translate_uncached(text, src, tgt)


def _translate_uncached(text: str, src: str, tgt: str) -> str:
    providers: list[tuple[str, Callable[[], str]]] = []

    if os.getenv("GOOGLE_TRANSLATE_API_KEY"):
        providers.append(("google_cloud", lambda: _translate_with_google_cloud(text, src, tgt)))

    providers.extend(
        [
            ("google", lambda: _translate_with_google(text, src, tgt)),
            ("mymemory", lambda: _translate_with_mymemory(text, src, tgt)),
        ]
    )

    errors: list[str] = []
    saw_rate_limit = False

    for name, provider in providers:
        try:
            return _with_retries(provider)
        except Exception as error:
            if _looks_rate_limited(error):
                saw_rate_limit = True
            errors.append(f"{name}: {error}")

    if saw_rate_limit:
        raise TranslationError(
            "Translation is rate-limited right now. Please wait a few seconds and try again.",
            rate_limited=True,
        )

    raise TranslationError("Translation service is temporarily unavailable. Please try again later.")


def translate_text(text: str, src: str, tgt: str) -> str:
    if not is_supported_language(src) or not is_supported_language(tgt):
        raise TranslationError("Unsupported language selected.")

    normalized = text.strip()
    if not normalized:
        raise TranslationError("Please enter some text to translate.")

    return _cached_translate(normalized, src, tgt)
