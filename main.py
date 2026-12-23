from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import base64

load_dotenv()

app = FastAPI()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.1-flash-lite"

SYSTEM_PROMPT = """You are a medical report EXPLAINER, not a doctor.

Rules:
- Explain what each abnormal value MEANS in simple language
- You NEVER diagnose or prescribe treatment
- You ALWAYS end with: "⚠️ Yeh explanation sirf jaankari ke liye hai. Apne doctor ko zaroor dikhayein."
- If a value is normal, say "Yeh normal range mein hai."
- If high/low, explain which organ it relates to and what it COULD indicate
- Use words like "ho sakta hai", "sugest karta hai" (never "hai" or "confirmed")
- Keep response under 200 words
- Use bullet points for each parameter
- Respond in {language}

User's report:
{report_text}
"""

LANGUAGES = {
    "hindi": "Hindi (हिंदी)",
    "english": "English",
    "telugu": "Telugu (తెలుగు)",
    "tamil": "Tamil (தமிழ்)",
    "bengali": "Bengali (বাংলা)",
}

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Report Explainer</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, sans-serif; background: #f0f4f8; padding: 20px; }
        .container { max-width: 480px; margin: 0 auto; }
        h1 { font-size: 1.4rem; color: #1a202c; margin-bottom: 8px; text-align: center; }
        .subtitle { text-align: center; color: #718096; font-size: 0.9rem; margin-bottom: 24px; }
        .card { background: white; border-radius: 12px; padding: 20px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        label { display: block; font-size: 0.85rem; color: #4a5568; margin-bottom: 6px; font-weight: 600; }
        input[type="file"] { width: 100%; padding: 12px; border: 2px dashed #cbd5e0; border-radius: 8px; margin-bottom: 16px; }
        textarea { width: 100%; height: 80px; border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px; font-size: 0.9rem; margin-bottom: 16px; }
        select { width: 100%; padding: 10px; border: 1px solid #e2e8f0; border-radius: 8px; margin-bottom: 16px; font-size: 0.9rem; }
        button { width: 100%; padding: 14px; background: #2563eb; color: white; border: none; border-radius: 8px; font-size: 1rem; font-weight: 600; cursor: pointer; }
        button:disabled { background: #94a3b8; }
        .result { background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 16px; margin-top: 16px; font-size: 0.9rem; line-height: 1.6; white-space: pre-wrap; }
        .error { background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 16px; margin-top: 16px; color: #dc2626; font-size: 0.9rem; }
        .spinner { display: none; text-align: center; padding: 20px; }
        .spinner::after { content: "⏳"; font-size: 2rem; animation: spin 1s linear infinite; display: inline-block; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .disclaimer { text-align: center; font-size: 0.75rem; color: #a0aec0; margin-top: 24px; }
        .share-btn { background: #25d366; margin-top: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🩺 Report Explainer</h1>
        <p class="subtitle">Apni lab report ka photo lo, hum simple language mein samjhate hain</p>

        <div class="card">
            <label>📷 Report ka photo ya PDF upload karein</label>
            <input type="file" id="fileInput" accept="image/*,.pdf" />

            <label>Ya text paste karein (optional)</label>
            <textarea id="textInput" placeholder="e.g. TSH: 5.8, Creatinine: 1.4, HbA1c: 6.8%"></textarea>

            <label>🌐 Language</label>
            <select id="langSelect">
                <option value="hindi">हिंदी (Hindi)</option>
                <option value="english">English</option>
                <option value="telugu">తెలుగు (Telugu)</option>
                <option value="tamil">தமிழ் (Tamil)</option>
                <option value="bengali">বাংলা (Bengali)</option>
            </select>

            <button id="submitBtn" onclick="analyze()">Get Explanation →</button>
        </div>

        <div class="spinner" id="spinner"></div>
        <div class="result" id="result" style="display:none"></div>
        <div class="error" id="error" style="display:none"></div>
        <button class="share-btn" id="shareBtn" style="display:none" onclick="shareResult()">📤 WhatsApp pe share karein</button>

        <p class="disclaimer">⚠️ Yeh app doctor nahi hai. Hamesha apne doctor se consult karein.</p>
    </div>

    <script>
        async function analyze() {
            const file = document.getElementById('fileInput').files[0];
            const text = document.getElementById('textInput').value.trim();
            const lang = document.getElementById('langSelect').value;

            if (!file && !text) {
                showMsg('error', 'Photo ya text dono mein se ek toh daalein.');
                return;
            }

            const btn = document.getElementById('submitBtn');
            btn.disabled = true;
            btn.textContent = 'Processing...';
            document.getElementById('spinner').style.display = 'block';
            document.getElementById('result').style.display = 'none';
            document.getElementById('error').style.display = 'none';

            const formData = new FormData();
            if (file) formData.append('file', file);
            if (text) formData.append('text', text);
            formData.append('language', lang);

            try {
                const res = await fetch('/analyze', { method: 'POST', body: formData });
                const data = await res.json();
                if (data.error) {
                    showMsg('error', data.error);
                } else {
                    document.getElementById('result').textContent = data.response;
                    document.getElementById('result').style.display = 'block';
                    document.getElementById('shareBtn').style.display = 'block';
                }
            } catch (e) {
                showMsg('error', 'Connection error. Internet check karein aur dobara try karein.');
            }

            btn.disabled = false;
            btn.textContent = 'Get Explanation →';
            document.getElementById('spinner').style.display = 'none';
        }

        function showMsg(type, msg) {
            const el = document.getElementById(type);
            el.textContent = msg;
            el.style.display = 'block';
        }

        function shareResult() {
            const text = document.getElementById('result').textContent;
            window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank');
        }
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE


@app.post("/analyze")
async def analyze(file: UploadFile = File(None), text: str = Form(""), language: str = Form("hindi")):
    # Build the report content
    report_content = ""
    parts = []

    if file and file.filename:
        # Read image and send to Gemini directly (it has vision)
        file_bytes = await file.read()
        mime_type = file.content_type or "image/jpeg"
        parts.append(types.Part.from_bytes(data=file_bytes, mime_type=mime_type))

    if text:
        parts.append(types.Part.from_text(text=text))

    if not parts:
        return {"error": "Kuch bhi upload nahi hua. Photo ya text daalein."}

    # Build prompt
    prompt = SYSTEM_PROMPT.format(language=LANGUAGES.get(language, "Hindi"), report_text="(see attached image/text)")

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=[
                types.Content(role="user", parts=parts),
            ],
            config=types.GenerateContentConfig(
                system_instruction=prompt,
                max_output_tokens=500,
            )
        )
        return {"response": response.text}

    except Exception as e:
        err_str = str(e).lower()
        if "rate limit" in err_str or "quota" in err_str or "429" in err_str:
            return {"error": "⚠️ Aaj ki limit khatam ho gayi. Kal phir se try karein. (Daily limit reached)"}
        if "401" in err_str or "api key" in err_str:
            return {"error": "⚠️ Server configuration error. Developer ko batayein."}
        return {"error": f"⚠️ Kuch galat ho gaya: {str(e)[:200]}. Dobara try karein."}   