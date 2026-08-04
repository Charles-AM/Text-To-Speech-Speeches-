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

from mangum import Mangum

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
    "zh-CN": "Chinese",
    "ja": "Japanese",
    "pt": "Portuguese",
}

# ─── HTML Frontend (Embedded) ────────────────────────────────────────────────
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Speeches</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', sans-serif;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            background-size: 400% 400%;
            animation: gradientShift 15s ease infinite;
            padding: 20px;
        }
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .card {
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 24px;
            padding: 48px 40px;
            width: 100%;
            max-width: 600px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
        }
        h1 {
            font-family: 'Playfair Display', serif;
            font-size: 3rem;
            font-weight: 700;
            color: #ffffff;
            text-align: center;
            margin-bottom: 8px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.15);
            letter-spacing: -0.5px;
        }
        .subtitle {
            text-align: center;
            color: rgba(255,255,255,0.85);
            font-size: 0.95rem;
            margin-bottom: 32px;
        }
        .form-group { margin-bottom: 20px; }
        label {
            display: block;
            color: rgba(255,255,255,0.9);
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        textarea {
            width: 100%;
            min-height: 120px;
            padding: 16px;
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 14px;
            background: rgba(255,255,255,0.1);
            color: #ffffff;
            font-size: 1rem;
            font-family: 'Inter', sans-serif;
            resize: vertical;
            transition: all 0.3s ease;
        }
        textarea::placeholder { color: rgba(255,255,255,0.5); }
        textarea:focus {
            outline: none;
            border-color: rgba(255,255,255,0.6);
            background: rgba(255,255,255,0.2);
            box-shadow: 0 0 0 3px rgba(255,255,255,0.1);
        }
        .row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
        }
        select {
            width: 100%;
            padding: 14px 16px;
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 12px;
            background: rgba(255,255,255,0.1);
            color: #ffffff;
            font-size: 0.95rem;
            font-family: 'Inter', sans-serif;
            cursor: pointer;
            transition: all 0.3s ease;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='white' viewBox='0 0 16 16'%3E%3Cpath d='M1.646 4.646a.5.5 0 0 1 .708 0L8 10.293l5.646-5.647a.5.5 0 0 1 .708.708l-6 6a.5.5 0 0 1-.708 0l-6-6a.5.5 0 0 1 0-.708z'/%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 14px center;
            padding-right: 40px;
        }
        select:focus {
            outline: none;
            border-color: rgba(255,255,255,0.6);
            background: rgba(255,255,255,0.2);
        }
        select option { background: #4a5568; color: #ffffff; }
        .btn-group {
            display: flex;
            gap: 12px;
            margin-top: 24px;
        }
        .btn {
            flex: 1;
            padding: 16px 24px;
            border: none;
            border-radius: 14px;
            font-size: 1rem;
            font-weight: 600;
            font-family: 'Inter', sans-serif;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .btn-primary {
            background: linear-gradient(135deg, #ff6b6b, #feca57);
            color: #1a1a2e;
            box-shadow: 0 8px 25px rgba(255, 107, 107, 0.35);
        }
        .btn-primary:hover:not(:disabled) {
            transform: translateY(-3px);
            box-shadow: 0 12px 35px rgba(255, 107, 107, 0.45);
        }
        .btn-primary:active:not(:disabled) { transform: translateY(0); }
        .btn-primary:disabled {
            opacity: 0.7;
            cursor: not-allowed;
        }
        .btn-secondary {
            background: rgba(255,255,255,0.15);
            color: #ffffff;
            border: 1px solid rgba(255,255,255,0.3);
        }
        .btn-secondary:hover {
            background: rgba(255,255,255,0.25);
            transform: translateY(-2px);
        }
        .output-area {
            margin-top: 28px;
            padding: 20px;
            border-radius: 14px;
            background: rgba(255,255,255,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            min-height: 80px;
            display: none;
        }
        .output-area.visible { display: block; animation: fadeIn 0.4s ease; }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .output-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: rgba(255,255,255,0.7);
            margin-bottom: 8px;
            font-weight: 600;
        }
        .output-text {
            color: #ffffff;
            font-size: 1.1rem;
            line-height: 1.6;
            word-wrap: break-word;
        }
        .spinner {
            display: none;
            align-items: center;
            justify-content: center;
            gap: 10px;
            margin-top: 20px;
            color: rgba(255,255,255,0.9);
            font-size: 0.95rem;
        }
        .spinner.visible { display: flex; }
        .spinner-ring {
            width: 20px;
            height: 20px;
            border: 2px solid rgba(255,255,255,0.3);
            border-top-color: #ffffff;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .error {
            margin-top: 16px;
            padding: 12px 16px;
            background: rgba(255, 71, 87, 0.2);
            border: 1px solid rgba(255, 71, 87, 0.4);
            border-radius: 10px;
            color: #ffcccc;
            font-size: 0.9rem;
            display: none;
        }
        .error.visible { display: block; animation: fadeIn 0.3s ease; }
        @media (max-width: 480px) {
            .card { padding: 32px 24px; }
            h1 { font-size: 2.2rem; }
            .row { grid-template-columns: 1fr; }
            .btn-group { flex-direction: column; }
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>Speeches</h1>
        <p class="subtitle">Translate and speak aloud in any language</p>

        <div class="form-group">
            <label for="inputText">Your Text</label>
            <textarea id="inputText" placeholder="Type something to translate..."></textarea>
        </div>

        <div class="row">
            <div class="form-group">
                <label for="srcLang">Source Language</label>
                <select id="srcLang">
                    <option value="en">English</option>
                    <option value="es">Spanish</option>
                    <option value="fr">French</option>
                    <option value="de">German</option>
                    <option value="zh-CN">Chinese</option>
                    <option value="ja">Japanese</option>
                    <option value="pt">Portuguese</option>
                </select>
            </div>
            <div class="form-group">
                <label for="tgtLang">Target Language</label>
                <select id="tgtLang">
                    <option value="es">Spanish</option>
                    <option value="en">English</option>
                    <option value="fr">French</option>
                    <option value="de">German</option>
                    <option value="zh-CN">Chinese</option>
                    <option value="ja">Japanese</option>
                    <option value="pt">Portuguese</option>
                </select>
            </div>
        </div>

        <div class="btn-group">
            <button id="translateBtn" class="btn btn-primary">Translate & Speak</button>
            <button id="stopBtn" class="btn btn-secondary">Stop</button>
        </div>

        <div class="spinner" id="spinner">
            <div class="spinner-ring"></div>
            <span>Translating...</span>
        </div>

        <div class="error" id="errorBox"></div>

        <div class="output-area" id="outputArea">
            <div class="output-label">Translated Text</div>
            <div class="output-text" id="outputText"></div>
        </div>
    </div>

    <script>
        const inputText = document.getElementById('inputText');
        const srcLang = document.getElementById('srcLang');
        const tgtLang = document.getElementById('tgtLang');
        const translateBtn = document.getElementById('translateBtn');
        const stopBtn = document.getElementById('stopBtn');
        const spinner = document.getElementById('spinner');
        const errorBox = document.getElementById('errorBox');
        const outputArea = document.getElementById('outputArea');
        const outputText = document.getElementById('outputText');
        const synth = window.speechSynthesis;

        function showError(msg) {
            errorBox.textContent = msg;
            errorBox.classList.add('visible');
        }
        function hideError() {
            errorBox.classList.remove('visible');
        }
        function speak(text, lang) {
            if (synth.speaking) synth.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = lang;
            utterance.rate = 1;
            utterance.pitch = 1;
            synth.speak(utterance);
        }
        stopBtn.addEventListener('click', () => {
            if (synth.speaking) synth.cancel();
        });
        translateBtn.addEventListener('click', async () => {
            const text = inputText.value.trim();
            if (!text) {
                showError('Please enter some text to translate.');
                return;
            }
            hideError();
            outputArea.classList.remove('visible');
            translateBtn.disabled = true;
            spinner.classList.add('visible');
            try {
                const res = await fetch('/translate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text, src: srcLang.value, tgt: tgtLang.value })
                });
                const data = await res.json();
                if (!res.ok) {
                    throw new Error(data.detail || 'Translation failed.');
                }
                outputText.textContent = data.translated_text;
                outputArea.classList.add('visible');
                speak(data.translated_text, tgtLang.value);
            } catch (err) {
                showError(err.message || 'Something went wrong. Please try again.');
            } finally {
                translateBtn.disabled = false;
                spinner.classList.remove('visible');
            }
        });
        inputText.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') translateBtn.click();
        });
    </script>
</body>
</html>
"""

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