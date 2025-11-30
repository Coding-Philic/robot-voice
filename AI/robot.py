import sounddevice as sd
import soundfile as sf
import numpy as np
import speech_recognition as sr
import requests
from gtts import gTTS
from playsound import playsound
import threading
import queue
import time
import sys
import uuid

# -----------------------------
# CUSTOM COMMANDS
# -----------------------------
CUSTOM_COMMANDS = {
    # Basic Commands
    "hello": "Hi boss, what should I do?",
    "what is your name": "My name is AD, your personal AI assistant.",
    "who made you": "Boss Adnan ne mujhe banaya hai.",
    "open music mode": "Music mode activated boss.",
    "how are you": "I am always good, boss. Always ready to serve!",

    # GCRG Chairman
    "who is the chairman of gcrg": "The Chairman of GCRG Group of Institutions is Dr. Abhishek Yadav.",
    "chairman of gcrg": "The Chairman of GCRG Group of Institutions is Dr. Abhishek Yadav.",
    "gcrg chairman": "The Chairman of GCRG Group of Institutions is Dr. Abhishek Yadav.",
    "chairman name gcrg": "The Chairman of GCRG Group of Institutions is Dr. Abhishek Yadav.",

    # GCRG Director General (DG)
    "who is the dg of gcrg": "The Director General (DG) of GCRG Group of Institutions is Dr. (Prof.) A. N. Singh.",
    "gcrg dg": "The Director General (DG) of GCRG is Dr. (Prof.) A. N. Singh.",
    "director general of gcrg": "The Director General (DG) of GCRG is Dr. (Prof.) A. N. Singh.",
    "dg name gcrg": "The Director General (DG) of GCRG is Dr. (Prof.) A. N. Singh.",

    # GCRG Deputy Director (DD)
    "who is the dd of gcrg": "The Deputy Director (DD) of GCRG Group of Institutions is Dr. Abhishek Kumar.",
    "gcrg dd": "The Deputy Director (DD) of GCRG is Dr. Abhishek Kumar.",
    "deputy director of gcrg": "The Deputy Director (DD) of GCRG is Dr. Abhishek Kumar.",
    "dd name gcrg": "The Deputy Director (DD) of GCRG is Dr. Abhishek Kumar.",

    # GCRG Dean
    "who is the dean of gcrg": "The Dean of GCRG Group of Institutions is Dr. Rajesh.",
    "gcrg dean": "The Dean of GCRG is Dr. Rajesh.",
    "dean name gcrg": "The Dean of GCRG is Dr. Rajesh.",
    "who is dean at gcrg": "The Dean of GCRG is Dr. Rajesh.",

    # GCRG Courses
    "what courses are available in gcrg": "GCRG Group of Institutions offers Engineering (B.Tech, M.Tech), Pharmacy, Management (BBA, MBA), Polytechnic, Nursing, Paramedical, and many other professional courses.",
    "gcrg courses": "GCRG offers Engineering, Polytechnic, Pharmacy, Nursing, Paramedical, BBA, MBA and many more programs.",
    "courses in gcrg": "GCRG provides B.Tech, M.Tech, Diploma, BBA, MBA, Pharmacy, Nursing & Paramedical programs.",

    # GCRG Fees
    "what is the fee structure of gcrg": "Fees depend on the course. For example: B.Tech ~₹60,000–₹85,000 per year, Polytechnic ~₹35,000–₹45,000, BBA/MBA ~₹45,000–₹70,000 per year.",
    "gcrg fees": "Fees vary by course. B.Tech approx ₹60k–85k per year, Diploma ₹35k–45k per year, Pharmacy & MBA differ as per specialization.",
    "fee structure gcrg": "Fees depend on the selected program. B.Tech starts around ₹60k per year.",

    # GCRG General Info
    "tell me about gcrg": "GCRG Group of Institutions, Lucknow, is a multi-disciplinary college offering Engineering, Management, Pharmacy, Paramedical and more. It has a large campus, modern labs, good placements, and industry-focused learning.",
    "about gcrg": "GCRG is one of Lucknow’s reputed institutions with Engineering, Management, Pharmacy and Paramedical programs.",
}



# -----------------------------
# GLOBALS
# -----------------------------
API_URL = "http://localhost:3000/api/chat"
IS_SPEAKING = False
MAX_TTS_CHARS = 300  # limit spoken text length
tts_queue = queue.Queue()

# -----------------------------
# SPEAK FUNCTION
# -----------------------------
def speak(text):
    global IS_SPEAKING
    IS_SPEAKING = True
    print("AD:", text)

    # Limit text length for TTS
    if len(text) > MAX_TTS_CHARS:
        text = text[:MAX_TTS_CHARS] + " ... boss, message too long."

    # Generate unique filename
    filename = f"response_{uuid.uuid4().hex}.mp3"

    # Generate TTS and save
    tts = gTTS(text=text, lang="en")
    tts.save(filename)

    # Play audio (blocking)
    playsound(filename)

    IS_SPEAKING = False

# -----------------------------
# TTS QUEUE WORKER
# -----------------------------
def speak_worker():
    while True:
        text = tts_queue.get()
        speak(text)
        tts_queue.task_done()

# Start TTS worker thread
threading.Thread(target=speak_worker, daemon=True).start()

# -----------------------------
# LISTEN FUNCTION
# -----------------------------
def listen(duration=4, fs=44100):
    global IS_SPEAKING

    # Wait if AD is speaking
    while IS_SPEAKING:
        time.sleep(0.1)

    print("🎤 Listening...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    sf.write("input.wav", audio, fs)

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile("input.wav") as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data).lower()
            print("📝 You:", text)
            return text
    except:
        print("❌ Could not understand audio")
        return ""

# -----------------------------
# ASK AI FUNCTION
# -----------------------------
def ask_ai(message):
    try:
        res = requests.post(API_URL, json={"message": message})
        data = res.json()
        return data.get("answer", "Backend did not return an answer.")
    except:
        return "Backend error aa gaya boss."

# -----------------------------
# MAIN LOOP
# -----------------------------
print("🚀 AD Assistant ready… Say 'Hey AD' or 'Hello'")

while True:
    # Wait until AD is not speaking
    while IS_SPEAKING:
        time.sleep(0.1)

    # Listen for user input
    text = listen()

    if not text:
        continue

    # STOP COMMAND
    if any(word in text for word in ["stop", "exit", "quit"]):
        speak("Okay boss, shutting down.")
        sys.exit()

    # CUSTOM COMMANDS
    handled = False
    for key in CUSTOM_COMMANDS:
        if key in text:
            speak(CUSTOM_COMMANDS[key])
            handled = True
            break

    # AI RESPONSE
    if not handled:
        reply = ask_ai(text)
        speak(reply)
