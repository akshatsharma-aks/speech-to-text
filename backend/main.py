from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import whisper
import uuid
import os
import subprocess

# -----------------------------
# App Initialization
# -----------------------------
app = FastAPI(title="Speech to Text API")

# -----------------------------
# CORS (allow file://, localhost, everything for dev)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Load Whisper Model
# -----------------------------
model = whisper.load_model("base")

# -----------------------------
# Normalize spoken symbols
# -----------------------------
def normalize_spoken_symbols(text: str) -> str:
    replacements = {
        " at the rate ": "@",
        " at rate ": "@",
        " at ": "@",
        " dot ": ".",
        " underscore ": "_",
        " dash ": "-",
        " hyphen ": "-",
        " slash ": "/",
        " colon ": ":",
        " plus ": "+",

        " zero ": "0",
        " one ": "1",
        " two ": "2",
        " three ": "3",
        " four ": "4",
        " five ": "5",
        " six ": "6",
        " seven ": "7",
        " eight ": "8",
        " nine ": "9",
    }

    text = f" {text.lower()} "
    for k, v in replacements.items():
        text = text.replace(k, v)

    return text.strip()

# -----------------------------
# Speech-to-Text Endpoint
# -----------------------------
@app.post("/speech-to-text")
async def speech_to_text(file: UploadFile = File(...)):
    webm_path = None
    wav_path = None

    try:
        uid = str(uuid.uuid4())
        webm_path = f"{uid}.input"
        wav_path = f"{uid}.wav"

        # Save uploaded file
        with open(webm_path, "wb") as f:
            f.write(await file.read())

        # Convert to WAV
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", webm_path,
                "-ar", "16000",
                "-ac", "1",
                wav_path
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Transcribe
        result = model.transcribe(
            wav_path,
            language="en",
            fp16=False,
            temperature=0.2,
            condition_on_previous_text=False
        )

        # Remove repeated sentences
        raw_text = result["text"].strip()
        sentences = []
        for s in raw_text.split("."):
            s = s.strip()
            if s and (not sentences or s != sentences[-1]):
                sentences.append(s)
        cleaned_text = ". ".join(sentences)

        normalized_text = normalize_spoken_symbols(cleaned_text)

        # ✅ BACKWARD COMPATIBLE RESPONSE
        return {
            "success": True,
            "text": normalized_text,          # frontend-safe
            "raw_text": cleaned_text,
            "normalized_text": normalized_text
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

    finally:
        if webm_path and os.path.exists(webm_path):
            os.remove(webm_path)
        if wav_path and os.path.exists(wav_path):
            os.remove(wav_path)
