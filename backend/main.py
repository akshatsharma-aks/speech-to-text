from fastapi import FastAPI, UploadFile, File
import whisper
import uuid
import os

app = FastAPI(title="Speech to Text API")

model = whisper.load_model("base")

@app.post("/speech-to-text")
async def speech_to_text(file: UploadFile = File(...)):
    temp_filename = f"temp_{uuid.uuid4()}.wav"

    with open(temp_filename, "wb") as f:
        f.write(await file.read())

    result = model.transcribe(temp_filename)

    os.remove(temp_filename)

    return {
        "success": True,
        "text": result["text"]
    }
