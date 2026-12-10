"""
Miniature AI-enabled robot with cognitive capabilities (Raspberry Pi 3 Model B+).

Voice loop:  mic -> speech-to-text -> Perplexity API -> text-to-speech -> speaker
Voice commands:
    "capture image"  take a photo with the Pi camera
    "analyze"        describe the last captured photo using the Perplexity API
    anything else    asked as a question to the Perplexity API
Button (GPIO 17): hold for 3 seconds to capture a burst of 5 photos.

Set the API key in the environment first:
    export PERPLEXITY_API_KEY="pplx-..."
"""
import base64
import os
import threading
import time

import pyttsx3
import requests
import speech_recognition as sr

try:
    import RPi.GPIO as GPIO
except ImportError:  # lets the voice loop run on a PC for testing
    GPIO = None

# ---------------- Configuration ----------------
BUTTON_PIN = 17
LONG_PRESS_SECONDS = 3
BURST_COUNT = 5
IMG_FOLDER = "images"

PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY")
PERPLEXITY_ENDPOINT = "https://api.perplexity.ai/v1/agent"
PERPLEXITY_MODEL = os.environ.get("PERPLEXITY_MODEL")  # optional; API default if unset

SYSTEM_PROMPT = ("You are a small desk robot that speaks its answers aloud. "
                 "Answer in two or three short, plain sentences with no markdown.")

last_image_path = None
speak_lock = threading.Lock()


# ---------------- Speech ----------------
def tts_speak(text):
    print(f"Robot: {text}")
    with speak_lock:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()


def listen_voice_command(recognizer, mic):
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        audio = recognizer.listen(source, phrase_time_limit=8)
    try:
        command = recognizer.recognize_google(audio)
        print(f"Recognized command: {command}")
        return command.lower()
    except sr.UnknownValueError:
        tts_speak("Sorry, I did not understand.")
    except sr.RequestError:
        tts_speak("Speech service is not reachable.")
    return None


# ---------------- Perplexity API ----------------
def _call_perplexity(content):
    if not PERPLEXITY_API_KEY:
        return "My API key is not set."
    content = [{"type": "input_text", "text": SYSTEM_PROMPT}] + content
    body = {"input": [{"role": "user", "content": content}]}
    if PERPLEXITY_MODEL:
        body["model"] = PERPLEXITY_MODEL
    headers = {"Authorization": f"Bearer {PERPLEXITY_API_KEY}",
               "Content-Type": "application/json"}
    try:
        r = requests.post(PERPLEXITY_ENDPOINT, json=body, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        print("API error:", e)
        return "I could not reach my brain right now."

    texts = [c.get("text", "")
             for item in data.get("output", []) if item.get("type") == "message"
             for c in item.get("content", []) if c.get("type") == "output_text"]
    return " ".join(t for t in texts if t) or "No answer received."


def ask_perplexity(query):
    return _call_perplexity([{"type": "input_text", "text": query}])


def analyze_image(image_path):
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return _call_perplexity([
        {"type": "input_text", "text": "Briefly describe what you see in this photo."},
        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{b64}"},
    ])


# ---------------- Camera ----------------
def capture_images_n(n, img_folder=IMG_FOLDER):
    """Capture n photos; returns the path of the last one."""
    global last_image_path
    os.makedirs(img_folder, exist_ok=True)
    paths = [f"{img_folder}/image_{int(time.time())}_{i}.jpg" for i in range(n)]
    try:
        from picamera2 import Picamera2          # Raspberry Pi OS Bookworm
        cam = Picamera2()
        cam.start()
        time.sleep(1)                             # let exposure settle
        for p in paths:
            cam.capture_file(p)
        cam.stop()
        cam.close()
    except ImportError:
        import picamera                           # legacy Raspberry Pi OS
        with picamera.PiCamera() as cam:
            time.sleep(1)
            for p in paths:
                cam.capture(p)
    for p in paths:
        print(f"Captured {p}")
    last_image_path = paths[-1]
    return last_image_path


# ---------------- Button ----------------
def button_long_press_loop():
    press_start = None
    while True:
        if GPIO.input(BUTTON_PIN) == GPIO.LOW:
            if press_start is None:
                press_start = time.time()
            elif time.time() - press_start > LONG_PRESS_SECONDS:
                tts_speak("Capturing images now.")
                capture_images_n(BURST_COUNT)
                press_start = None
                time.sleep(1)
        else:
            press_start = None
        time.sleep(0.05)


# ---------------- Main ----------------
def main():
    if GPIO is not None:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        threading.Thread(target=button_long_press_loop, daemon=True).start()

    recognizer, mic = sr.Recognizer(), sr.Microphone()
    tts_speak("Hello, I am ready.")
    try:
        while True:
            print("Say a command.")
            command = listen_voice_command(recognizer, mic)
            if not command:
                continue
            if "capture image" in command:
                capture_images_n(1)
                tts_speak("Image captured.")
            elif "analyze" in command or "analyse" in command:
                if last_image_path is None:
                    tts_speak("Please ask me to capture an image first.")
                else:
                    tts_speak(analyze_image(last_image_path))
            elif command in ("stop", "exit", "goodbye"):
                tts_speak("Goodbye.")
                break
            else:
                tts_speak(ask_perplexity(command))
    finally:
        if GPIO is not None:
            GPIO.cleanup()


if __name__ == "__main__":
    main()
