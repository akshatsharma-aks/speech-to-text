# 🎙 Speech to Text API (Whisper + FastAPI)

A full-stack Speech-to-Text application using:
- Whisper (OpenAI)
- FastAPI
- FFmpeg
- HTML, CSS, JavaScript

Supports:
- 🎤 Live microphone recording
- 📁 Audio file upload (wav, mp3, ogg, webm, m4a)
- 🔤 Symbol normalization (emails, URLs)

---

## 🚀 Features
- Speech to text transcription
- WebM → WAV conversion
- Noise-handling
- Symbol normalization (`at`, `dot`, numbers → symbols)
- Clean frontend UI

---

## 🛠 Tech Stack
- Backend: Python, FastAPI, Whisper
- Frontend: HTML, CSS, JavaScript
- Audio Processing: FFmpeg

---

## ▶ How to Run Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
uvicorn main:app --reload
