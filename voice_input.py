
import json
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
from pathlib import Path


# Load model
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "model" / "vosk-model-small-en-in-0.4"

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Vosk model not found: {MODEL_PATH}")

model = Model(str(MODEL_PATH))

audio_queue = queue.Queue()


def audio_callback(indata, frames, time, status):
    audio_queue.put(bytes(indata))


def listen():
    audio_queue.queue.clear()

    recognizer = KaldiRecognizer(model, 16000)

    print("\nSenorita: Listening...")

    try:
        with sd.RawInputStream(
            samplerate=16000,
            blocksize=4000,
            dtype="int16",
            channels=1,
            callback=audio_callback
        ):

            while True:
                try:
                    data = audio_queue.get(timeout=10)

                except queue.Empty:
                    result = json.loads(recognizer.FinalResult())
                    return result.get("text", "").strip()

                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    recognized_text = result.get("text", "").strip()

                    if recognized_text:
                        print("YOU:", recognized_text)
                        return recognized_text

    except Exception as e:
        print(f"Voice Input Error: {e}")
        return ""
