# pip install fastapi uvicorn deep-translator
# Run with: python main.py

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from api.static_ui import HTML_PAGE
from api.translate_service import TranslationError, translate_text

app = FastAPI(title="Speeches")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000, description="Text to translate")
    src: str = Field(..., min_length=2, max_length=10, description="Source language code")
    tgt: str = Field(..., min_length=2, max_length=10, description="Target language code")


@app.post("/translate")
async def translate(req: TranslateRequest):
    try:
        translated_text = translate_text(req.text, req.src, req.tgt)
        return {"translated_text": translated_text}
    except TranslationError as error:
        status_code = 429 if error.rate_limited else 400
        raise HTTPException(status_code=status_code, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Translation service is temporarily unavailable. Please try again later.",
        ) from error


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
