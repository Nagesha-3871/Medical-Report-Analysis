# 🩺 Report Explainer

> Apni lab report ka photo lo, simple language mein samjhate hain.

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![Gemini AI](https://img.shields.io/badge/Gemini-Flash--Lite-4285F4.svg)](https://aistudio.google.com)
[![Deployed on Render](https://img.shields.io/badge/Render-Free-46E3B7.svg)](https://render.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Live-brightgreen.svg)](https://your-app.onrender.com)

## 📌 What It Does

Upload a photo or paste text from your lab report → get a plain-language explanation in Hindi, English, Telugu, Tamil, or Bengali.

**No login. No signup. Free.**

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/report-explainer.git
cd report-explainer

# Setup
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux

pip install -r requirements.txt

# Add your Gemini API key
echo "GEMINI_API_KEY=your-key-here" > .env

# Run
uvicorn main:app --reload   
Open → http://localhost:8000

⚙️ Environment Variables
Variable	Where to get it
GEMINI_API_KEY	Google AI Studio → API Keys

🌐 Deploy
Push to GitHub
Render.com → New → Web Service
Build: pip install -r requirements.txt
Start: uvicorn main:app --host 0.0.0.0 --port $PORT
Add GEMINI_API_KEY in Render → Environment
📁 Structure
report-explainer/
├── main.py              # Entire app (FastAPI + HTML + AI)
├── requirements.txt     # Dependencies
├── .env                 # Your API key (NEVER commit this)
├── .gitignore
├── README.md
└── LICENSE

⚠️ Disclaimer
This is NOT a medical device. It does not diagnose or prescribe. Always consult a qualified doctor.

📄 License
MIT