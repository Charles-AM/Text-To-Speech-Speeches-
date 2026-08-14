# api/index.py — Vercel Serverless Entry Point

import importlib.util
import sys
import traceback
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from pydantic import BaseModel, Field

_API_DIR = Path(__file__).resolve().parent


def _load_local_module(module_name: str, filename: str):
    """Load a Python file bundled next to this handler on Vercel."""
    module_path = _API_DIR / filename
    if not module_path.exists():
        raise RuntimeError(f"Missing bundled file: {filename}")

    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load bundled module: {filename}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_translate = _load_local_module("translate_service", "translate_service.py")
TranslationError = _translate.TranslationError
translate_text = _translate.translate_text

_tts = _load_local_module("tts_service", "tts_service.py")
TTSError = _tts.TTSError
synthesize_speech = _tts.synthesize_speech
is_cloud_voice_supported = _tts.is_cloud_voice_supported

HTML_PAGE = (_API_DIR / "static_ui.html").read_text(encoding="utf-8")

TRANSLATOR_AVAILABLE = True
try:
    from deep_translator import GoogleTranslator  # noqa: F401
except Exception as import_err:
    print("DEEP_TRANSLATOR IMPORT FAILED:", import_err, file=sys.stderr)
    TRANSLATOR_AVAILABLE = False

CLOUD_VOICE_AVAILABLE = True
try:
    import edge_tts  # noqa: F401
except Exception as import_err:
    print("EDGE_TTS IMPORT FAILED:", import_err, file=sys.stderr)
    CLOUD_VOICE_AVAILABLE = False

app = FastAPI(title="Speeches")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    src: str = Field(..., min_length=2, max_length=10)
    tgt: str = Field(..., min_length=2, max_length=10)


class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    lang: str = Field(..., min_length=2, max_length=10)
    voice: str = Field("female", pattern="^(female|male)$")


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "translator_available": TRANSLATOR_AVAILABLE,
        "cloud_voice_available": CLOUD_VOICE_AVAILABLE,
        "python_version": sys.version,
    }


@app.post("/translate")
async def translate(req: TranslateRequest):
    if not TRANSLATOR_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Translation engine failed to load. Check server logs.",
        )

    try:
        translated_text = translate_text(req.text, req.src, req.tgt)
        return {"translated_text": translated_text}
    except TranslationError as error:
        status_code = 429 if error.rate_limited else 400
        raise HTTPException(status_code=status_code, detail=str(error)) from error
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail="Translation service is temporarily unavailable. Please try again later.",
        ) from error


@app.post("/speak")
async def speak(req: SpeakRequest):
    if not CLOUD_VOICE_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Cloud voice engine failed to load. Check server logs.",
        )
    if not is_cloud_voice_supported(req.lang, req.voice):
        raise HTTPException(status_code=400, detail="Unsupported language or voice for cloud synthesis.")

    try:
        audio = await synthesize_speech(req.text, req.lang, req.voice)
        return Response(content=audio, media_type="audio/mpeg")
    except TTSError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail="Cloud voice is temporarily unavailable. Please try again.",
        ) from error


handler = Mangum(app)
