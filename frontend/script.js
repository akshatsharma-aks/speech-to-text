let mediaRecorder;
let audioChunks = [];
let stream;

const startBtn = document.getElementById("start");
const stopBtn = document.getElementById("stop");
const uploadBtn = document.getElementById("uploadBtn");
const audioFileInput = document.getElementById("audioFile");
const status = document.getElementById("status");
const output = document.getElementById("output");

/* ---------- MIC RECORD ---------- */

startBtn.onclick = async () => {
    try {
        audioChunks = [];
        output.innerText = "";

        stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true
            }
        });

        mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
        mediaRecorder.start(100);

        status.innerText = "🎤 Recording...";
        startBtn.disabled = true;
        stopBtn.disabled = false;

        mediaRecorder.ondataavailable = e => {
            if (e.data.size > 0) audioChunks.push(e.data);
        };

    } catch (err) {
        status.innerText = "❌ Microphone access denied";
    }
};

stopBtn.onclick = () => {
    stopBtn.disabled = true;
    status.innerText = "⏳ Processing...";
    mediaRecorder.stop();

    mediaRecorder.onstop = async () => {
        stream.getTracks().forEach(t => t.stop());

        const blob = new Blob(audioChunks, { type: "audio/webm" });
        if (blob.size < 1000) {
            status.innerText = "⚠️ No audio captured";
            startBtn.disabled = false;
            return;
        }

        sendAudio(blob, "speech.webm");
        startBtn.disabled = false;
    };
};

/* ---------- FILE UPLOAD ---------- */

uploadBtn.onclick = () => {
    const file = audioFileInput.files[0];
    if (!file) {
        status.innerText = "⚠️ Please select a file";
        return;
    }
    status.innerText = "⏳ Uploading...";
    output.innerText = "";
    sendAudio(file, file.name);
};

/* ---------- COMMON API ---------- */

async function sendAudio(audio, filename) {
    const formData = new FormData();
    formData.append("file", audio, filename);

    try {
        const res = await fetch("http://127.0.0.1:8000/speech-to-text", {
            method: "POST",
            body: formData
        });

        const data = await res.json();

        if (data.success) {
            output.innerText = data.text;
            status.innerText = "✅ Done";
        } else {
            status.innerText = "❌ Error: " + data.error;
        }

    } catch {
        status.innerText = "❌ Server not reachable";
    }
}
