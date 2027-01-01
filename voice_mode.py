"""Voice mode: agent tumhari awaz sunta hai, jawab bol kar deta hai, kaam bhi karta hai.
Chalao: python agent.py --voice   (ya chat mein 'voice mode' likho)
Zaroori: pip install SpeechRecognition pyaudio   |   Internet chahiye (Google speech).
Wake word config.json mein "wake_word" se badlo, khaali rakho to har baat sunega."""
import features

def listen_once():
    try:
        import speech_recognition as sr
    except ImportError:
        print("Voice ke liye pehle chalao: pip install SpeechRecognition pyaudio")
        return None
    r = sr.Recognizer()
    r.pause_threshold = 1.0
    try:
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src, duration=0.5)
            print("[Sun raha hoon... bolo]")
            audio = r.listen(src, timeout=15, phrase_time_limit=30)
    except Exception as e:
        print(f"[Mic error: {e}]")
        return None
    try:
        text = r.recognize_google(audio, language="hi-IN")
        print(f"Tum: {text}")
        return text
    except Exception:
        print("[Samajh nahi aaya, dobara bolo]")
        return None

def run_voice_mode(config, handle_message):
    """handle_message(text) -> jawab text. Jawab bol kar bhi sunaya jata hai."""
    wake = (config.get("wake_word") or "").strip().lower()
    name = config.get("agent_name", "Agent")
    print(f"=== {name} Voice Mode ===")
    if wake:
        print(f"Pehle '{wake}' bolo, phir apni baat. Band karne ke liye bolo: band karo")
    else:
        print("Seedha bolo, main sun raha hoon. Band karne ke liye bolo: band karo")
    features.speak(f"Haan, main {name} sun raha hoon. Bolo, kya kaam hai?")
    while True:
        text = listen_once()
        if not text:
            continue
        low = text.lower()
        if any(w in low for w in ("band karo", "ruk jao", "bye", "alvida")):
            features.speak("Theek hai, phir milenge!")
            print("Voice mode band.")
            break
        if wake:
            if wake not in low:
                continue  # wake word nahi suna, chup raho
            text = low.split(wake, 1)[1].strip(" ,")
            if not text:
                features.speak("Haan bolo?")
                text = listen_once()
                if not text:
                    continue
        reply = handle_message(text)
        if reply:
            print(f"{name}: {reply}")
            # Lamba jawab pura mat bolo, pehle 500 akshar
            features.speak(reply[:500])
