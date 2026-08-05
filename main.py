# pip install fastapi uvicorn googletrans==4.0.0-rc1
# Run with: python main.py

import html
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from deep_translator import GoogleTranslator
import uvicorn

from api.static_ui import HTML_PAGE

# ─── Security Hardening ──────────────────────────────────────────────────────
app = FastAPI(title="Speeches")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

# ─── Pydantic Validation ───────────────────────────────────────────────────────
class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000, description="Text to translate")
    src: str = Field(..., min_length=2, max_length=10, description="Source language code")
    tgt: str = Field(..., min_length=2, max_length=10, description="Target language code")

# ─── Language Mapping for UI ↔ googletrans ───────────────────────────────────
LANG_MAP = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh-cn": "Chinese",
    "ja": "Japanese",
    "pt": "Portuguese",
}

@app.post("/translate")
async def translate(req: TranslateRequest):
    safe_text = html.escape(req.text)
    if req.src not in LANG_MAP or req.tgt not in LANG_MAP:
        raise HTTPException(status_code=400, detail="Unsupported language selected.")
    try:
        translator = GoogleTranslator(source=req.src, target=req.tgt)
        result = translator.translate(safe_text)
        return {"translated_text": result}
    except Exception:
        raise HTTPException(status_code=500, detail="Translation service is temporarily unavailable. Please try again later.")
# ─── Endpoints ───────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE


# ─── Entry Point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
