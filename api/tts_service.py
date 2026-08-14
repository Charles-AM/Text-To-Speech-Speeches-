"""Cloud neural voice synthesis via Microsoft Edge TTS (no API key required).

Sits alongside the free, zero-latency browser Web Speech voice: this is the
opt-in "Studio Cloud" path that gives every visitor the same neural voice
quality regardless of their OS/browser voice pack.
"""

from __future__ import annotations

import asyncio

import edge_tts

VOICE_MAP: dict[str, dict[str, str]] = {
    "en": {"female": "en-US-AriaNeural", "male": "en-US-GuyNeural"},
    "es": {"female": "es-ES-ElviraNeural", "male": "es-ES-AlvaroNeural"},
    "fr": {"female": "fr-FR-DeniseNeural", "male": "fr-FR-HenriNeural"},
    "de": {"female": "de-DE-KatjaNeural", "male": "de-DE-ConradNeural"},
    "zh-cn": {"female": "zh-CN-XiaoxiaoNeural", "male": "zh-CN-YunxiNeural"},
    "ja": {"female": "ja-JP-NanamiNeural", "male": "ja-JP-KeitaNeural"},
    "pt": {"female": "pt-PT-RaquelNeural", "male": "pt-PT-DuarteNeural"},
}


class TTSError(Exception):
    """Raised when cloud voice synthesis is unavailable."""


def is_cloud_voice_supported(lang: str, voice: str) -> bool:
    return lang in VOICE_MAP and voice in VOICE_MAP[lang]


def _resolve_voice_name(lang: str, voice: str) -> str:
    try:
        return VOICE_MAP[lang][voice]
    except KeyError as error:
        raise TTSError("Unsupported language or voice for cloud synthesis.") from error


async def synthesize_speech(text: str, lang: str, voice: str = "female", *, attempts: int = 2) -> bytes:
    """Return MP3 bytes for `text` spoken in the requested language/voice."""
    voice_name = _resolve_voice_name(lang, voice)
    normalized = text.strip()
    if not normalized:
        raise TTSError("Please provide text to synthesize.")

    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            chunks = bytearray()
            communicate = edge_tts.Communicate(normalized, voice_name)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    chunks.extend(chunk["data"])
            if not chunks:
                raise TTSError("Cloud voice returned no audio.")
            return bytes(chunks)
        except TTSError:
            raise
        except Exception as error:  # noqa: BLE001 - surfaced as TTSError below
            last_error = error
            if attempt < attempts - 1:
                await asyncio.sleep(0.4)

    raise TTSError("Cloud voice is temporarily unavailable. Please try again.") from last_error
