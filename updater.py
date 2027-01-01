"""Auto-update: GitHub par rakhe naye version se agent khud update ho jata hai.
config.json mein "update_url" dalo — GitHub repo ke raw version.json ka link, jaise:
https://raw.githubusercontent.com/TUMHARA-USERNAME/personal-ai-agent/main/version.json
version.json mein {"version": "1.1", "zip_url": "https://.../personal-ai-agent.zip"} hona chahiye.
Update se pehle purani files ka backup banta hai, config/memory nahi badalte."""
import json, shutil, urllib.request, zipfile
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
KEEP = {"config.json", "memory.json", "tasks.json", "events.json", "output"}

def current_version():
    try:
        return json.loads((BASE / "version.json").read_text(encoding="utf-8"))["version"]
    except Exception:
        return "0"

def _fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "PersonalAIAgent"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())

def check_update(config):
    url = config.get("update_url", "")
    if not url:
        return None, "Update URL set nahi hai (config.json mein update_url dalo, README dekho)."
    try:
        info = _fetch_json(url)
    except Exception as e:
        return None, f"Update check nahi hua: {e}"
    if str(info.get("version")) == current_version():
        return None, f"Agent pehle se latest hai (version {current_version()})."
    return info, f"Naya version {info.get('version')} available hai (abhi {current_version()})."

def apply_update(config):
    info, msg = check_update(config)
    if not info:
        return msg
    zip_url = info.get("zip_url")
    if not zip_url:
        return "version.json mein zip_url nahi hai."
    # Backup
    backup = BASE / f"backup-{datetime.now():%Y%m%d-%H%M%S}"
    backup.mkdir(exist_ok=True)
    for f in BASE.iterdir():
        if f.is_file() and f.name not in KEEP:
            shutil.copy2(f, backup / f.name)
    # Download + extract temp mein
    tmp_zip = BASE / "_update.zip"
    req = urllib.request.Request(zip_url, headers={"User-Agent": "PersonalAIAgent"})
    tmp_zip.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    tmp_dir = BASE / "_update_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    with zipfile.ZipFile(tmp_zip) as z:
        z.extractall(tmp_dir)
    # Zip ke andar ek folder ho sakta hai — asli files wali jagah dhoondo
    src = tmp_dir
    subs = [p for p in tmp_dir.iterdir() if p.is_dir()]
    if len(subs) == 1 and not (tmp_dir / "agent.py").exists():
        src = subs[0]
    updated = []
    for f in src.iterdir():
        if f.is_file() and f.name not in KEEP:
            shutil.copy2(f, BASE / f.name)
            updated.append(f.name)
    tmp_zip.unlink(missing_ok=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return (f"Update ho gaya: version {info.get('version')}. "
            f"Files: {', '.join(updated)}. Backup: {backup.name}. "
            "Agent band karke dobara chalao taaki naya version lage.")
