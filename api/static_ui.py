"""Shared embedded HTML for the reactive orb TTS experience."""

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Speeches</title>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #050510;
            --text: #f4f4ff;
            --muted: rgba(244, 244, 255, 0.55);
            --accent: #7c5cff;
            --accent-hot: #ff6bcb;
            --accent-warm: #ffb347;
            --panel: rgba(255, 255, 255, 0.04);
            --border: rgba(255, 255, 255, 0.1);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: 'DM Sans', sans-serif;
            min-height: 100vh;
            color: var(--text);
            background: radial-gradient(ellipse at 50% 0%, #1a1040 0%, var(--bg) 55%);
            overflow-x: hidden;
        }

        .stars {
            position: fixed;
            inset: 0;
            pointer-events: none;
            background-image:
                radial-gradient(1px 1px at 20% 30%, rgba(255,255,255,0.35), transparent),
                radial-gradient(1px 1px at 80% 20%, rgba(255,255,255,0.25), transparent),
                radial-gradient(1px 1px at 40% 70%, rgba(255,255,255,0.2), transparent),
                radial-gradient(1px 1px at 90% 80%, rgba(255,255,255,0.3), transparent),
                radial-gradient(1px 1px at 10% 90%, rgba(255,255,255,0.15), transparent);
            animation: drift 60s linear infinite;
        }

        @keyframes drift {
            from { transform: translateY(0); }
            to { transform: translateY(-40px); }
        }

        .app {
            position: relative;
            z-index: 1;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 32px 20px 40px;
            gap: 28px;
        }

        .header {
            text-align: center;
        }

        .header h1 {
            font-size: clamp(1.6rem, 4vw, 2.2rem);
            font-weight: 700;
            letter-spacing: -0.03em;
        }

        .header p {
            margin-top: 6px;
            color: var(--muted);
            font-size: 0.95rem;
        }

        .orb-stage {
            position: relative;
            width: min(320px, 72vw);
            height: min(320px, 72vw);
            display: grid;
            place-items: center;
            flex-shrink: 0;
        }

        .orb-ring {
            position: absolute;
            border-radius: 50%;
            border: 1px solid rgba(255, 255, 255, 0.08);
            animation: ringPulse 4s ease-in-out infinite;
        }

        .orb-ring:nth-child(1) { width: 100%; height: 100%; animation-delay: 0s; }
        .orb-ring:nth-child(2) { width: 78%; height: 78%; animation-delay: 0.6s; opacity: 0.6; }
        .orb-ring:nth-child(3) { width: 56%; height: 56%; animation-delay: 1.2s; opacity: 0.35; }

        @keyframes ringPulse {
            0%, 100% { transform: scale(1); opacity: 0.4; }
            50% { transform: scale(1.04); opacity: 0.9; }
        }

        .orb {
            position: relative;
            width: 58%;
            height: 58%;
            border-radius: 50%;
            background:
                radial-gradient(circle at 35% 30%, rgba(255,255,255,0.45), transparent 45%),
                radial-gradient(circle at 65% 70%, rgba(124, 92, 255, 0.9), transparent 50%),
                radial-gradient(circle at 50% 50%, #7c5cff, #3d1f8a 70%, #12082a 100%);
            box-shadow:
                0 0 60px rgba(124, 92, 255, 0.55),
                0 0 120px rgba(124, 92, 255, 0.25),
                inset 0 -20px 40px rgba(0, 0, 0, 0.35);
            transition: transform 0.4s ease, box-shadow 0.4s ease, filter 0.4s ease;
            animation: orbBreathe 5s ease-in-out infinite;
        }

        @keyframes orbBreathe {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.03); }
        }

        .orb-stage.processing .orb {
            animation: orbSpin 1.2s linear infinite, orbBreathe 2s ease-in-out infinite;
            box-shadow:
                0 0 80px rgba(255, 107, 203, 0.6),
                0 0 140px rgba(124, 92, 255, 0.35);
            filter: hue-rotate(20deg);
        }

        .orb-stage.speaking .orb {
            animation: orbSpeak 0.35s ease-in-out infinite alternate;
            box-shadow:
                0 0 90px rgba(255, 179, 71, 0.65),
                0 0 160px rgba(255, 107, 203, 0.3);
            filter: hue-rotate(-15deg);
        }

        @keyframes orbSpin {
            from { transform: rotate(0deg) scale(1.02); }
            to { transform: rotate(360deg) scale(1.02); }
        }

        @keyframes orbSpeak {
            from { transform: scale(1); }
            to { transform: scale(1.08); }
        }

        .orb-label {
            position: absolute;
            bottom: -8px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: var(--muted);
            white-space: nowrap;
            transition: color 0.3s ease;
        }

        .orb-stage.processing .orb-label { color: var(--accent-hot); }
        .orb-stage.speaking .orb-label { color: var(--accent-warm); }

        .panel {
            width: 100%;
            max-width: 560px;
            background: var(--panel);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 24px;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
        }

        .form-group { margin-bottom: 16px; }

        label {
            display: block;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--muted);
            margin-bottom: 8px;
        }

        textarea {
            width: 100%;
            min-height: 96px;
            padding: 14px 16px;
            border-radius: 12px;
            border: 1px solid var(--border);
            background: rgba(0, 0, 0, 0.25);
            color: var(--text);
            font-family: inherit;
            font-size: 1rem;
            resize: vertical;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }

        textarea::placeholder { color: rgba(244, 244, 255, 0.3); }

        textarea:focus {
            outline: none;
            border-color: rgba(124, 92, 255, 0.6);
            box-shadow: 0 0 0 3px rgba(124, 92, 255, 0.15);
        }

        .row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
        }

        select {
            width: 100%;
            padding: 12px 36px 12px 14px;
            border-radius: 10px;
            border: 1px solid var(--border);
            background: rgba(0, 0, 0, 0.25);
            color: var(--text);
            font-family: inherit;
            font-size: 0.95rem;
            cursor: pointer;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14' fill='%23aaa' viewBox='0 0 16 16'%3E%3Cpath d='M1.646 4.646a.5.5 0 0 1 .708 0L8 10.293l5.646-5.647a.5.5 0 0 1 .708.708l-6 6a.5.5 0 0 1-.708 0l-6-6a.5.5 0 0 1 0-.708z'/%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 12px center;
        }

        select:focus {
            outline: none;
            border-color: rgba(124, 92, 255, 0.6);
        }

        select option { background: #1a1040; color: var(--text); }

        .btn-row {
            display: flex;
            gap: 10px;
            margin-top: 4px;
        }

        .btn {
            flex: 1;
            padding: 14px 18px;
            border: none;
            border-radius: 12px;
            font-family: inherit;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s ease, opacity 0.2s ease, box-shadow 0.2s ease;
        }

        .btn:active:not(:disabled) { transform: scale(0.98); }

        .btn-primary {
            background: linear-gradient(135deg, var(--accent), var(--accent-hot));
            color: #fff;
            box-shadow: 0 8px 24px rgba(124, 92, 255, 0.35);
        }

        .btn-primary:hover:not(:disabled) {
            box-shadow: 0 12px 32px rgba(124, 92, 255, 0.45);
        }

        .btn-primary:disabled {
            opacity: 0.55;
            cursor: not-allowed;
        }

        .btn-ghost {
            background: rgba(255, 255, 255, 0.06);
            color: var(--text);
            border: 1px solid var(--border);
        }

        .btn-ghost:hover { background: rgba(255, 255, 255, 0.1); }

        .output {
            margin-top: 16px;
            padding: 16px;
            border-radius: 12px;
            background: rgba(124, 92, 255, 0.08);
            border: 1px solid rgba(124, 92, 255, 0.2);
            display: none;
        }

        .output.visible {
            display: block;
            animation: fadeUp 0.35s ease;
        }

        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .output-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: var(--muted);
            margin-bottom: 6px;
        }

        .output-text {
            font-size: 1.05rem;
            line-height: 1.55;
            word-wrap: break-word;
        }

        .error {
            margin-top: 12px;
            padding: 12px 14px;
            border-radius: 10px;
            background: rgba(255, 71, 87, 0.12);
            border: 1px solid rgba(255, 71, 87, 0.35);
            color: #ffb3b3;
            font-size: 0.9rem;
            display: none;
        }

        .error.visible { display: block; animation: fadeUp 0.3s ease; }

        @media (max-width: 480px) {
            .row { grid-template-columns: 1fr; }
            .btn-row { flex-direction: column; }
            .panel { padding: 20px 16px; }
        }
    </style>
</head>
<body>
    <div class="stars"></div>

    <div class="app">
        <header class="header">
            <h1>Speeches</h1>
            <p>Speak across languages — tap the orb to translate</p>
        </header>

        <div class="orb-stage" id="orbStage">
            <div class="orb-ring"></div>
            <div class="orb-ring"></div>
            <div class="orb-ring"></div>
            <div class="orb" id="orb"></div>
            <span class="orb-label" id="orbLabel">Ready</span>
        </div>

        <div class="panel">
            <div class="form-group">
                <label for="inputText">Your text</label>
                <textarea id="inputText" placeholder="Type something to translate and hear aloud..."></textarea>
            </div>

            <div class="row">
                <div class="form-group">
                    <label for="srcLang">From</label>
                    <select id="srcLang">
                        <option value="en">English</option>
                        <option value="es">Spanish</option>
                        <option value="fr">French</option>
                        <option value="de">German</option>
                        <option value="zh-cn">Chinese</option>
                        <option value="ja">Japanese</option>
                        <option value="pt">Portuguese</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="tgtLang">To</label>
                    <select id="tgtLang">
                        <option value="es">Spanish</option>
                        <option value="en">English</option>
                        <option value="fr">French</option>
                        <option value="de">German</option>
                        <option value="zh-cn">Chinese</option>
                        <option value="ja">Japanese</option>
                        <option value="pt">Portuguese</option>
                    </select>
                </div>
            </div>

            <div class="btn-row">
                <button id="translateBtn" class="btn btn-primary">Translate &amp; Speak</button>
                <button id="stopBtn" class="btn btn-ghost">Stop</button>
            </div>

            <div class="error" id="errorBox"></div>

            <div class="output" id="outputArea">
                <div class="output-label">Translation</div>
                <div class="output-text" id="outputText"></div>
            </div>
        </div>
    </div>

    <script>
        const orbStage = document.getElementById('orbStage');
        const orbLabel = document.getElementById('orbLabel');
        const inputText = document.getElementById('inputText');
        const srcLang = document.getElementById('srcLang');
        const tgtLang = document.getElementById('tgtLang');
        const translateBtn = document.getElementById('translateBtn');
        const stopBtn = document.getElementById('stopBtn');
        const errorBox = document.getElementById('errorBox');
        const outputArea = document.getElementById('outputArea');
        const outputText = document.getElementById('outputText');
        const synth = window.speechSynthesis;

        function setOrbState(state, label) {
            orbStage.classList.remove('processing', 'speaking');
            if (state) orbStage.classList.add(state);
            orbLabel.textContent = label;
        }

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

            utterance.onstart = () => setOrbState('speaking', 'Speaking');
            utterance.onend = () => setOrbState(null, 'Ready');
            utterance.onerror = () => setOrbState(null, 'Ready');

            synth.speak(utterance);
        }

        stopBtn.addEventListener('click', () => {
            if (synth.speaking) synth.cancel();
            setOrbState(null, 'Ready');
        });

        document.getElementById('orb').addEventListener('click', () => {
            if (!translateBtn.disabled) translateBtn.click();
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
            setOrbState('processing', 'Translating');

            try {
                const res = await fetch('/translate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: text,
                        src: srcLang.value,
                        tgt: tgtLang.value
                    })
                });

                const data = await res.json();

                if (!res.ok) {
                    throw new Error(data.detail || 'Translation failed.');
                }

                outputText.textContent = data.translated_text;
                outputArea.classList.add('visible');
                speak(data.translated_text, tgtLang.value);

            } catch (err) {
                setOrbState(null, 'Ready');
                showError(err.message || 'Something went wrong. Please try again.');
            } finally {
                translateBtn.disabled = false;
            }
        });

        inputText.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') translateBtn.click();
        });
    </script>
</body>
</html>
"""
