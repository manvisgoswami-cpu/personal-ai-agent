"""Baaki features: YouTube upload, AI photo, Telegram, screen dekhna, broker order.
Jo login/permission maangta hai, woh tumhare bina nahi chalega — ye jaan-boojh kar hai."""
import json, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"; OUT.mkdir(exist_ok=True)

# ---------- AI photo (free) ----------
def make_image(prompt, out_name="image.jpg", width=1280, height=720):
    """Pollinations free AI image. Thumbnail/poster ke liye."""
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
           f"?width={width}&height={height}&nologo=true")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=180).read()
    out = OUT / out_name
    out.write_bytes(data)
    return f"Photo taiyaar: {out} ({len(data)//1024} KB)"

def make_ai_thumbnail(title_text, scene_prompt, out_name="ai-thumbnail.jpg"):
    return make_image(f"YouTube thumbnail, {scene_prompt}, big bold text '{title_text}', "
                      "bright colors, emotional cartoon face, 3D animation style", out_name)

# ---------- YouTube upload ----------
def youtube_upload(video_path, title, description="", tags="", privacy="private"):
    """YouTube Data API se upload. Setup (ek baar):
    1. console.cloud.google.com par project banao, YouTube Data API v3 on karo
    2. OAuth client (Desktop) bana kar client_secret.json is folder mein rakho
    3. pip install google-api-python-client google-auth-oauthlib
    Pehli baar browser mein apne Google account se login tumhe khud karna hoga."""
    secret = BASE / "client_secret.json"
    if not secret.exists():
        return ("YouTube setup baki hai: client_secret.json is folder mein nahi hai. "
                "README mein 'YouTube upload setup' dekho — 5 minute lagega, login tumhe khud karna hoga.")
    try:
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        return "Pehle chalao: pip install google-api-python-client google-auth-oauthlib"
    token_file = BASE / "youtube_token.json"
    creds = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file))
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(secret), ["https://www.googleapis.com/auth/youtube.upload"])
            creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json(), encoding="utf-8")
    youtube = build("youtube", "v3", credentials=creds)
    body = {"snippet": {"title": title[:100], "description": description,
                        "tags": [t.strip() for t in tags.split(",") if t.strip()],
                        "categoryId": "24"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": True}}
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()
    return f"Upload ho gaya ({privacy}): https://youtube.com/watch?v={response['id']}"

# ---------- Telegram (phone se agent ko bolo) ----------
def telegram_bot(config, handle_message):
    """config.json mein "telegram_token" dalo (BotFather se free milta hai).
    Phir phone se Telegram par agent ko message karo, woh jawab dega aur kaam karega.
    Chalao: python agent.py --telegram"""
    token = config.get("telegram_token", "")
    if not token:
        print("Telegram token nahi hai. Telegram mein @BotFather se bot banao, "
              "token config.json mein 'telegram_token' mein dalo.")
        return
    api = f"https://api.telegram.org/bot{token}"
    offset = 0
    print("Telegram bot chalu hai. Phone se message karo. Band: Ctrl+C")
    while True:
        try:
            req = urllib.request.Request(f"{api}/getUpdates?offset={offset}&timeout=30")
            data = json.loads(urllib.request.urlopen(req, timeout=40).read())
        except Exception as e:
            print(f"[Telegram error: {e}]"); continue
        for update in data.get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message") or {}
            text = msg.get("text", "")
            if not text and msg.get("voice"):
                text = _telegram_voice_text(token, msg["voice"]["file_id"])
            chat_id = (msg.get("chat") or {}).get("id")
            if not text or not chat_id:
                continue
            print(f"Telegram: {text}")
            reply = handle_message(text) or "Ho gaya."
            body = json.dumps({"chat_id": chat_id, "text": reply[:4000]}).encode()
            req = urllib.request.Request(f"{api}/sendMessage", data=body,
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=30)

# ---------- Screen dekhna ----------
def screenshot(out_name="screen.png"):
    try:
        import pyautogui
    except ImportError:
        return "Screen ke liye: pip install pyautogui pillow"
    out = OUT / out_name
    pyautogui.screenshot(str(out))
    return f"Screenshot liya: {out}"

def screen_text():
    """Screen par likha text padhta hai (OCR). pip install pyautogui pillow pytesseract
    + Tesseract OCR install karna hoga."""
    shot = screenshot()
    if "pip install" in shot:
        return shot
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return f"{shot}\nText padhne ke liye: pip install pytesseract pillow (+ Tesseract OCR)"
    text = pytesseract.image_to_string(Image.open(OUT / "screen.png"), lang="hin+eng")
    return text.strip()[:4000] or "Screen par text nahi mila."

def click_at(x, y):
    try:
        import pyautogui
    except ImportError:
        return "Click ke liye: pip install pyautogui"
    pyautogui.click(int(x), int(y))
    return f"Click kiya: {x}, {y}"

def type_text(text):
    try:
        import pyautogui
    except ImportError:
        return "Type karne ke liye: pip install pyautogui"
    pyautogui.typewrite(text, interval=0.02)
    return "Type kar diya."

# ---------- Asli trading order (broker) ----------
def broker_order(config, action, symbol, qty):
    """Asli order — sirf tab jab broker API setup ho AUR tum permission do.
    Zerodha/Upstox API key config.json mein 'broker' mein dalni hogi.
    Bina setup ke ye kuch nahi karega, paper trading hi chalegi."""
    broker = config.get("broker") or {}
    if not broker.get("api_key"):
        return ("Asli trading setup nahi hai — ye jaan-boojh kar band rakha hai. "
                "Broker (Zerodha/Upstox) API jodna ho to pehle mujhse baat karo; "
                "tab tak paper trading se practice karo.")
    return ("Broker API mili, lekin asli order ke liye agent pehle tumse chat mein "
            "spasht permission maangega. Ye safety kabhi band nahi hogi.")


def _telegram_voice_text(token, file_id):
    """Telegram voice note ko text banata hai."""
    try:
        api = f"https://api.telegram.org/bot{token}"
        data = json.loads(urllib.request.urlopen(f"{api}/getFile?file_id={file_id}", timeout=30).read())
        path = data["result"]["file_path"]
        audio = urllib.request.urlopen(f"https://api.telegram.org/file/bot{token}/{path}", timeout=60).read()
        f = OUT / "voice-note.ogg"; f.write_bytes(audio)
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.AudioFile(str(f)) as src:
            return r.recognize_google(r.record(src), language="hi-IN")
    except Exception:
        return "Voice note samajh nahi aaya, likh kar bhejo."
