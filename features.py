"""Extra features: web, browser, schedule, voice, email, calendar.
Har feature optional hai — library na ho to saaf error deta hai, agent rukta nahi."""
import json, re, smtplib, subprocess, sys, threading, time, urllib.parse, urllib.request, webbrowser
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

BASE = Path(__file__).parent
TASKS_FILE = BASE / "tasks.json"
EVENTS_FILE = BASE / "events.json"

def _load(p, d):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return d
def _save(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

def web_search(query):
    url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    out, seen = [], set()
    for link, title in re.findall(r'href="([^"]+)"[^>]*>([^<]{5,120})</a>', html):
        m = re.search(r"uddg=([^&]+)", link)
        if m:
            link = urllib.parse.unquote(m.group(1))
        title = re.sub("<.*?>", "", title).strip()
        if link.startswith("http") and link not in seen and "duckduckgo.com" not in link:
            seen.add(link)
            out.append(f"- {title}\n  {link}")
        if len(out) >= 8:
            break
    return "\n".join(out) or "Koi result nahi mila."

def fetch_url(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()[:8000]

def open_browser(url):
    webbrowser.open(url)
    return f"Browser mein khola: {url}"

def browser_task(url, instruction=""):
    """Playwright se page khol kar text laata hai. Install: pip install playwright && playwright install chromium"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return "Playwright install nahi hai. Chalao: pip install playwright && playwright install chromium"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(url, timeout=60000)
        page.wait_for_timeout(3000)
        text = page.inner_text("body")[:8000]
        title = page.title()
        browser.close()
    return f"Page: {title}\n{text}"

def schedule_task(when, what):
    """when: 'HH:MM' roz, ya 'YYYY-MM-DD HH:MM' ek baar. what: yaad dilane wala text."""
    tasks = _load(TASKS_FILE, [])
    tasks.append({"when": when, "what": what, "done": False})
    _save(TASKS_FILE, tasks)
    return f"Schedule ho gaya: {when} par '{what}'"

def _scheduler_loop(notify):
    while True:
        now = datetime.now()
        tasks = _load(TASKS_FILE, [])
        changed = False
        for t in tasks:
            if t.get("done"): continue
            when = t["when"]
            due = (when == now.strftime("%H:%M")) or \
                  (when == now.strftime("%Y-%m-%d %H:%M"))
            if due and t.get("last_fired") != now.strftime("%Y-%m-%d %H:%M"):
                t["last_fired"] = now.strftime("%Y-%m-%d %H:%M")
                notify(t["what"])
                if len(when) > 5: t["done"] = True
                changed = True
        if changed: _save(TASKS_FILE, tasks)
        time.sleep(30)

def start_scheduler(notify):
    threading.Thread(target=_scheduler_loop, args=(notify,), daemon=True).start()

def speak(text):
    if sys.platform.startswith("win"):
        ps = ("Add-Type -AssemblyName System.Speech; "
              "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              f"$s.Speak('{text.replace(chr(39), '')}')")
        subprocess.run(["powershell", "-Command", ps], timeout=120)
        return "Bol diya."
    try:
        import pyttsx3
        e = pyttsx3.init(); e.say(text); e.runAndWait(); return "Bol diya."
    except ImportError:
        return "Voice ke liye: pip install pyttsx3"

def listen():
    try:
        import speech_recognition as sr
    except ImportError:
        print("[Voice setup nahi hai: pip install SpeechRecognition pyaudio]")
        return None
    r = sr.Recognizer()
    with sr.Microphone() as src:
        print("[Sun raha hoon... bolo]")
        audio = r.listen(src, timeout=10)
    try:
        return r.recognize_google(audio, language="hi-IN")
    except Exception as e:
        print(f"[Samajh nahi aaya: {e}]")
        return None

def send_email(config, to, subject, body):
    """config.json mein email: {smtp_host, smtp_port, username, password} chahiye.
    Gmail ke liye App Password use karo, asli password kabhi mat dalo."""
    cfg = config.get("email") or {}
    if not cfg.get("username"):
        return "Email setup nahi hai. config.json mein email settings dalo (README dekho)."
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = cfg["username"], to, subject
    msg.set_content(body)
    with smtplib.SMTP(cfg.get("smtp_host", "smtp.gmail.com"), cfg.get("smtp_port", 587)) as s:
        s.starttls(); s.login(cfg["username"], cfg["password"]); s.send_message(msg)
    return f"Email bhej diya: {to}"

def add_event(when, title):
    events = _load(EVENTS_FILE, [])
    events.append({"when": when, "title": title})
    _save(EVENTS_FILE, events)
    return f"Calendar mein joda: {when} — {title}"

def list_events():
    events = _load(EVENTS_FILE, [])
    return "\n".join(f"- {e['when']}: {e['title']}" for e in events) or "Koi event nahi."
