# api/index.py — Vercel Serverless Entry Point

import html
import sys
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Try to import deep_translator; if it fails we can still show the UI
try:
    from deep_translator import GoogleTranslator
    TRANSLATOR_AVAILABLE = True
except Exception as import_err:
    print("DEEP_TRANSLATOR IMPORT FAILED:", import_err, file=sys.stderr)
    TRANSLATOR_AVAILABLE = False
    GoogleTranslator = None

from pathlib import Path

from mangum import Mangum

HTML_PAGE = (Path(__file__).resolve().parent / "static_ui.html").read_text(encoding="utf-8")

# ─── FastAPI App ─────────────────────────────────────────────────────────────
app = FastAPI(title="Speeches")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Pydantic Validation ───────────────────────────────────────────────────────
class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    src: str = Field(..., min_length=2, max_length=10)
    tgt: str = Field(..., min_length=2, max_length=10)

# ─── Language Mapping ─────────────────────────────────────────────────────────
LANG_MAP = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh-cn": "Chinese",
    "ja": "Japanese",
    "pt": "Portuguese",
}


# ─── Endpoints ───────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE

@app.get("/health")
async def health():
    """Use this to verify the app boots correctly without calling translate."""
    return {
        "status": "ok",
        "translator_available": TRANSLATOR_AVAILABLE,
        "python_version": sys.version,
    }

@app.post("/translate")
async def translate(req: TranslateRequest):
    if not TRANSLATOR_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Translation engine failed to load. Check server logs."
        )

    safe_text = html.escape(req.text)

    if req.src not in LANG_MAP or req.tgt not in LANG_MAP:
        raise HTTPException(status_code=400, detail="Unsupported language selected.")

    try:
        translator = GoogleTranslator(source=req.src, target=req.tgt)
        result = translator.translate(safe_text)

        if result is None:
            raise HTTPException(status_code=500, detail="Translation returned empty. Please try again.")

        return {"translated_text": result}
    except HTTPException:
        raise
    except Exception as e:
        traceback_str = traceback.format_exc()
        print("[TRANSLATION ERROR]", e, file=sys.stderr)
        print(traceback_str, file=sys.stderr)
        raise HTTPException(
            status_code=500,
            detail="Translation service is temporarily unavailable. Please try again later."
        )

# ─── Vercel Serverless Handler ────────────────────────────────────────────────
handler = Mangum(app)