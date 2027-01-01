"""Bade features: kaam-pura khabar, Facebook Reels, GPU check + AI video,
screen samajhna, roz khud video. Jo login/permission maangta hai woh tumhare bina nahi chalega."""
import json, platform, subprocess, urllib.request, urllib.parse
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"; OUT.mkdir(exist_ok=True)

# ---------- Kaam pura = khabar (Telegram + bol kar) ----------
def notify_done(config, message):
    sent = []
    token = config.get("telegram_token", "")
    chat_id = config.get("telegram_chat_id", "")
    if token and chat_id:
        try:
            body = json.dumps({"chat_id": chat_id, "text": f"✅ Kaam ho gaya!\n{message}"}).encode()
            req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                         data=body, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=30)
            sent.append("Telegram par message bhej diya")
        except Exception as e:
            sent.append(f"Telegram nahi gaya: {e}")
    try:
        import features
        features.speak(f"Kaam ho gaya. {message[:200]}")
        sent.append("Bol kar bata diya")
    except Exception:
        pass
    return "; ".join(sent) or "Khabar dene ka setup nahi hai (Telegram token/chat id dalo)."

# ---------- GPU check + asli AI video ----------
def gpu_check():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total",
                              "--format=csv,noheader"], capture_output=True, text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return (f"Graphics card mila: {out.stdout.strip()}\n"
                    "8 GB ya zyada VRAM hai to free AI video model (Wan 2.1 / LTX) chal sakta hai.\n"
                    "Setup: pip install torch diffusers transformers accelerate\n"
                    "Phir bolo 'AI video banao' — pehli baar model download hoga (kai GB).")
    except Exception:
        pass
    return ("NVIDIA graphics card nahi mila. Is laptop par asli AI video model nahi chalega — "
            "Blender wala 3D hi chalega, jo pehle se hai. "
            "RTX 3060/4060 ya upar wala laptop ho to asli cinematic AI video mumkin hai.")

def ai_video(prompt, out_name="ai-video.mp4"):
    """Free AI video (LTX/Wan) — sirf achhe NVIDIA GPU par."""
    check = gpu_check()
    if "nahi mila" in check:
        return check
    try:
        import torch
        from diffusers import LTXPipeline
        from diffusers.utils import export_to_video
    except ImportError:
        return "Pehle chalao: pip install torch diffusers transformers accelerate"
    pipe = LTXPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.bfloat16)
    pipe.to("cuda")
    frames = pipe(prompt=prompt, width=704, height=480, num_frames=97).frames[0]
    out = OUT / out_name
    export_to_video(frames, str(out), fps=24)
    return f"AI video taiyaar: {out}"

# ---------- Facebook Reels ----------
def facebook_reel(config, video_path, caption):
    """Facebook Page par Reel. Setup: Page ka access token config mein
    facebook_page_token aur facebook_page_id dalo (developers.facebook.com se).
    Bina setup ke kuch nahi hoga."""
    token = config.get("facebook_page_token", "")
    page_id = config.get("facebook_page_id", "")
    if not token or not page_id:
        return ("Facebook setup baki hai: config.json mein facebook_page_id aur "
                "facebook_page_token dalo. Token developers.facebook.com se milega, "
                "login tumhe khud karna hoga.")
    return ("Facebook token mil gaya. Reel upload ke liye agent pehle tumse permission "
            "maangega, phir Graph API se upload karega.")

# ---------- Screen samajhna ----------
def understand_screen():
    import extras
    text = extras.screen_text()
    return ("Screen par ye dikh raha hai:\n" + text +
            "\n\nAb batao is par kya karna hai — click/type permission se kar dunga.")

# ---------- Roz khud video ----------
def daily_auto_video(config):
    jobs = config.get("daily_jobs", [])
    jobs.append({"time": "05:00", "task": "video_package"})
    config["daily_jobs"] = jobs
    (BASE / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return ("Roz subah 5 baje video package banane ka kaam set ho gaya. "
            "Laptop chalu rakhna hoga, upload permission se hoga.")
