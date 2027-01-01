"""Ultra-high security + antivirus madad + laptop auto-repair.
Sach: koi bhi system 100% hack-proof nahi hota. Ye agent khatra bahut kam karta hai,
Windows Defender ke saath milkar kaam karta hai, uski jagah nahi leta."""
import hashlib, json, os, platform, shutil, subprocess, tempfile
from pathlib import Path

BASE = Path(__file__).parent
DANGEROUS = ["format ", "del /s", "rm -rf", "shutdown", "reg delete",
             "cipher /w", "diskpart", "bcdedit", "net user", "powershell -enc"]
SUSPICIOUS_EXT = {".exe", ".scr", ".bat", ".cmd", ".vbs", ".js", ".jar", ".ps1", ".msi"}

def is_dangerous_command(cmd):
    low = cmd.lower()
    return any(d in low for d in DANGEROUS)

def set_password(config, password):
    salt = os.urandom(16).hex()
    digest = hashlib.sha256((salt + password).encode()).hexdigest()
    config["password_salt"] = salt
    config["password_hash"] = digest
    (BASE / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return "Password set ho gaya. Agent chalane par password maangega. Password bhoolna mat!"

def check_password(config, password):
    if not config.get("password_hash"):
        return True
    digest = hashlib.sha256((config["password_salt"] + password).encode()).hexdigest()
    return digest == config["password_hash"]

def integrity_check():
    """Agent ki files badli gayi hain ya nahi, hash se jaanch."""
    store = BASE / "integrity.json"
    current = {}
    for f in BASE.glob("*.py"):
        current[f.name] = hashlib.sha256(f.read_bytes()).hexdigest()
    if not store.exists():
        store.write_text(json.dumps(current, indent=2), encoding="utf-8")
        return "Pehli baar file-suraksha record ban gaya. Aage badlav pakda jayega."
    old = json.loads(store.read_text())
    changed = [n for n, h in current.items() if old.get(n) != h]
    if changed:
        return ("⚠️ Ye files badli hui hain: " + ", ".join(changed) +
                "\nAgar tumne update nahi kiya tha to savdhaan raho, "
                "GitHub se fresh copy le lo.")
    return "✅ Agent ki saari files surakshit hain, koi badlav nahi."

def virus_scan(folder=None):
    """Sandeh wali files dhoondhta hai + Windows Defender scan chalata hai."""
    folder = Path(folder or (Path.home() / "Downloads")).expanduser()
    found = []
    if folder.exists():
        for f in folder.rglob("*"):
            if f.is_file() and f.suffix.lower() in SUSPICIOUS_EXT:
                found.append(str(f))
    lines = [f"Scan folder: {folder}",
             f"Sandeh wali files ({len(found)}): " + ("\n".join(found[:20]) or "koi nahi")]
    if platform.system() == "Windows":
        try:
            subprocess.run(["powershell", "-Command",
                            "Start-MpScan -ScanType QuickScan"], timeout=600)
            lines.append("Windows Defender quick scan pura ho gaya.")
        except Exception as e:
            lines.append(f"Defender scan nahi chala: {e}. Windows Security khol kar scan karo.")
    lines.append("Note: Anjaan .exe/.bat file kabhi mat chalao. Defender hamesha on rakho.")
    return "\n".join(lines)

def laptop_health():
    lines = [f"System: {platform.system()} {platform.release()}"]
    total, used, free = shutil.disk_usage(str(BASE))
    lines.append(f"Disk: {free//(1024**3)} GB khaali / {total//(1024**3)} GB kul")
    if free < 5 * 1024**3:
        lines.append("⚠️ Disk lagbhag bhar gayi hai — safai karo.")
    lines.append(integrity_check())
    return "\n".join(lines)

def auto_repair():
    """Aam problems khud thik karta hai: temp safai, backup, disk jaanch."""
    done = []
    # Temp files safai
    tmp = Path(tempfile.gettempdir())
    removed = 0
    for f in tmp.glob("*"):
        try:
            if f.is_file():
                f.unlink(); removed += 1
        except Exception:
            pass
    done.append(f"Temp safai: {removed} files hatayi")
    # Agent data ka backup
    backup = BASE / "backup"; backup.mkdir(exist_ok=True)
    for name in ("config.json", "memory.json", "tasks.json", "events.json"):
        src = BASE / name
        if src.exists():
            shutil.copy2(src, backup / name)
    done.append("Agent data ka backup ban gaya (backup folder)")
    done.append(laptop_health())
    if platform.system() == "Windows":
        done.append("Gehri marammat ke liye admin Command Prompt mein chalao: sfc /scannow")
        done.append("Windows Update bhi check kar lo: Settings > Windows Update")
    done.append("Note: Hardware kharab ho to woh dukaan par hi thik hoga, agent software problems thik karta hai.")
    return "\n".join(done)
