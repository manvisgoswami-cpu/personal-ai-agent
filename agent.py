#!/usr/bin/env python3
"""
Personal AI Agent — tumhare laptop ke liye, Muse jaisa personal agent.
- Chat brain: Ollama (free, local) ya koi bhi OpenAI-compatible API
- Memory: memory.json mein baatein yaad rakhta hai
- Tools: file padhna/likhna, folder list, shell command (tumhari permission se)
Chalao: python agent.py
"""
import json, os, subprocess, sys, urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
MEMORY_FILE = BASE / "memory.json"
CONFIG_FILE = BASE / "config.json"

DEFAULT_CONFIG = {
    "agent_name": "Agent 47",
    "owner_name": "",
    # Ollama local (free): pehle ollama.com se install karo, phir: ollama pull llama3.1
    "api_base": "http://localhost:11434/v1",
    "api_key": "ollama",
    "model": "llama3.1",
    "language": "Roman Hindi mein jawab do, dost ki tarah, chhota aur saaf.",
}

def load_json(path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default

def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

config = {**DEFAULT_CONFIG, **load_json(CONFIG_FILE, {})}
memory = load_json(MEMORY_FILE, {"facts": [], "history": []})

TOOLS = """
Tumhare paas ye tools hain. Tool use karna ho to SIRF ek line mein aise likho:
TOOL: read_file | path
TOOL: write_file | path | content
TOOL: list_dir | path
TOOL: run_command | command
TOOL: remember | yaad rakhne wali baat
TOOL: web_search | khojne wali baat
TOOL: fetch_url | https://...
TOOL: open_browser | https://...
TOOL: browser_task | https://... | kya dekhna hai
TOOL: schedule | HH:MM ya YYYY-MM-DD HH:MM | yaad dilana hai
TOOL: speak | bolne wala text
TOOL: send_email | email | subject | body
TOOL: add_event | YYYY-MM-DD HH:MM | event ka naam
TOOL: list_events
TOOL: check_video_tools
TOOL: voice_over | bolne wala text | file-naam.mp3
TOOL: make_3d_scene | file-naam.mp4 | seconds
TOOL: trim_video | video | start-second | end-second
TOOL: merge_videos | video1,video2,video3
TOOL: add_voice | video | audio
TOOL: add_music | video | music-file
TOOL: add_captions | video | captions.srt
TOOL: make_vertical | video
TOOL: make_thumbnail | video | bada text
TOOL: make_long_video | kahani ka pura text | title | minutes
TOOL: check_update
TOOL: update_agent
TOOL: price | RELIANCE ya BTC ya NIFTY
TOOL: analyze_stock | symbol
TOOL: scan_stocks | RELIANCE,TCS,INFY
TOOL: backtest | symbol
TOOL: paper_buy | symbol | quantity
TOOL: paper_sell | symbol | quantity
TOOL: portfolio
TOOL: watchlist_add | symbol
TOOL: watchlist_scan
TOOL: price_alert | symbol | target-price
TOOL: position_size | capital | risk-percent | entry | stop-loss
TOOL: make_image | photo ka description | file-naam.jpg
TOOL: make_ai_thumbnail | bada title text | scene description
TOOL: youtube_upload | video-path | title | description | private ya public
TOOL: screenshot
TOOL: screen_text
TOOL: click_at | x | y
TOOL: type_text | likhne wala text
TOOL: make_video_package | kahani ka pura text | Hindi title | Roman title
TOOL: channel_analytics
TOOL: market_report
TOOL: read_document | file-path
TOOL: read_image_text | photo-path
TOOL: list_free_models
TOOL: switch_model | model-naam
TOOL: free_text_ai | sawal ya kaam
TOOL: translate | text | kis bhasha mein (en/hi)
TOOL: summarize | lamba text
TOOL: write_story | kahani ka vishay
TOOL: write_script | video ka vishay
TOOL: notify_done | kaam ki khabar
TOOL: gpu_check
TOOL: ai_video | video ka description
TOOL: facebook_reel | video-path | caption
TOOL: understand_screen
TOOL: daily_auto_video
TOOL: virus_scan
TOOL: laptop_health
TOOL: auto_repair
TOOL: integrity_check
Tool ka result milne ke baad aage jawab do. Bina zaroorat tool mat chalao.
Shell command owner ki permission ke bina nahi chalegi.
"""

def system_prompt():
    facts = "\n".join(f"- {f}" for f in memory["facts"]) or "- (abhi kuch yaad nahi)"
    return f"""Tum {config['agent_name']} ho, owner ke personal AI agent.
Owner ka naam: {config['owner_name'] or 'pata nahi, poochh sakte ho'}
{config['language']}
Aaj ki tareekh: {datetime.now():%Y-%m-%d %H:%M}
Owner ke baare mein yaad baatein:
{facts}
{TOOLS}
Kaam khud karke do, sirf salah mat do. Jo nahi ho sakta, imaandaari se batao."""

def chat(messages):
    body = json.dumps({"model": config["model"], "messages": messages}).encode()
    req = urllib.request.Request(
        config["api_base"].rstrip("/") + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {config['api_key']}"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    return data["choices"][0]["message"]["content"].strip()

def run_tool(line):
    parts = [p.strip() for p in line[5:].split("|")]
    name, args = parts[0], parts[1:]
    try:
        if name == "read_file":
            return Path(args[0]).expanduser().read_text(encoding="utf-8")[:8000]
        if name == "write_file":
            p = Path(args[0]).expanduser(); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("|".join(args[1:]), encoding="utf-8"); return f"Likha gaya: {p}"
        if name == "list_dir":
            p = Path(args[0] if args else ".").expanduser()
            return "\n".join(sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir()))
        if name == "run_command":
            import security
            if security.is_dangerous_command(args[0]):
                return "Ye command khatarnak hai, suraksha ke liye band hai."
            print(f"\n[Permission] Command chalau? {args[0]}")
            if input("Haan ke liye y dabao: ").strip().lower() != "y":
                return "Owner ne permission nahi di."
            out = subprocess.run(args[0], shell=True, capture_output=True, text=True, timeout=120)
            return (out.stdout + out.stderr)[:8000] or "(koi output nahi)"
        if name == "remember":
            memory["facts"].append(args[0]); save_json(MEMORY_FILE, memory)
            return "Yaad kar liya."
        import features
        if name == "web_search": return features.web_search(args[0])
        if name == "fetch_url": return features.fetch_url(args[0])
        if name == "open_browser": return features.open_browser(args[0])
        if name == "browser_task":
            return features.browser_task(args[0], args[1] if len(args) > 1 else "")
        if name == "schedule": return features.schedule_task(args[0], args[1])
        if name == "speak": return features.speak(args[0])
        if name == "send_email":
            print(f"\n[Permission] Email bheju {args[0]} ko?")
            if input("Haan ke liye y dabao: ").strip().lower() != "y":
                return "Owner ne permission nahi di."
            return features.send_email(config, args[0], args[1], args[2])
        if name == "add_event": return features.add_event(args[0], args[1])
        if name == "list_events": return features.list_events()
        import video_features as vf
        if name == "check_video_tools": return vf.check_tools()
        if name == "voice_over":
            return vf.voice_over(args[0], args[1] if len(args) > 1 else "voice.mp3")
        if name == "make_3d_scene":
            return vf.make_3d_scene(args[0], float(args[1]) if len(args) > 1 else 10)
        if name == "trim_video": return vf.trim_video(args[0], args[1], args[2])
        if name == "merge_videos":
            return vf.merge_videos([f.strip() for f in args[0].split(",")])
        if name == "add_voice": return vf.add_voice(args[0], args[1])
        if name == "add_music": return vf.add_music(args[0], args[1])
        if name == "add_captions": return vf.add_captions(args[0], args[1])
        if name == "make_vertical": return vf.make_vertical(args[0])
        if name == "make_thumbnail": return vf.make_thumbnail(args[0], args[1])
        if name == "check_update":
            import updater; return updater.check_update(config)[1]
        if name == "update_agent":
            import updater; return updater.apply_update(config)
        import trading
        if name == "price": return trading.price(args[0])
        if name == "analyze_stock": return trading.analyze(args[0])
        if name == "scan_stocks": return trading.scan([x.strip() for x in args[0].split(",")])
        if name == "backtest": return trading.backtest(args[0])
        if name == "paper_buy": return trading.paper_trade("buy", args[0], args[1])
        if name == "paper_sell": return trading.paper_trade("sell", args[0], args[1])
        if name == "portfolio": return trading.portfolio()
        if name == "watchlist_add": return trading.watchlist_add(args[0])
        if name == "watchlist_scan": return trading.watchlist_scan()
        if name == "price_alert": return trading.price_alert(args[0], args[1])
        if name == "position_size": return trading.position_size(args[0], args[1], args[2], args[3])
        import extras
        if name == "make_image":
            return extras.make_image(args[0], args[1] if len(args) > 1 else "image.jpg")
        if name == "make_ai_thumbnail": return extras.make_ai_thumbnail(args[0], args[1])
        if name == "youtube_upload":
            print(f"\n[Permission] YouTube par upload karu? {args[1]}")
            if input("Haan ke liye y dabao: ").strip().lower() != "y":
                return "Owner ne permission nahi di."
            return extras.youtube_upload(args[0], args[1],
                                         args[2] if len(args) > 2 else "",
                                         "", args[3] if len(args) > 3 else "private")
        if name == "screenshot": return extras.screenshot()
        if name == "screen_text": return extras.screen_text()
        if name == "click_at":
            print(f"\n[Permission] Screen par click karu {args[0]},{args[1]} par?")
            if input("Haan ke liye y dabao: ").strip().lower() != "y":
                return "Owner ne permission nahi di."
            return extras.click_at(args[0], args[1])
        if name == "type_text": return extras.type_text(args[0])
        import pipeline
        if name == "make_video_package":
            return pipeline.make_video_package(args[0], args[1], args[2])
        if name == "channel_analytics": return pipeline.channel_analytics(config)
        if name == "market_report": return pipeline.market_report()
        if name == "read_document": return pipeline.read_document(args[0])
        if name == "read_image_text": return pipeline.read_image_text(args[0])
        import free_models
        if name == "list_free_models": return free_models.list_free_models()
        if name == "switch_model": return free_models.switch_model(config, args[0])
        if name == "free_text_ai": return free_models.free_text_ai(args[0])
        if name == "translate":
            tgt = args[1] if len(args) > 1 else "en"
            return free_models.translate(args[0], tgt, "hi" if tgt == "en" else "en")
        if name == "summarize": return free_models.summarize(args[0])
        if name == "write_story": return free_models.write_story(args[0])
        if name == "write_script": return free_models.write_script(args[0])
        import big_features
        if name == "notify_done": return big_features.notify_done(config, args[0])
        if name == "gpu_check": return big_features.gpu_check()
        if name == "ai_video": return big_features.ai_video(args[0])
        if name == "facebook_reel":
            print(f"\n[Permission] Facebook Page par Reel dalu? {args[1]}")
            if input("Haan ke liye y dabao: ").strip().lower() != "y":
                return "Owner ne permission nahi di."
            return big_features.facebook_reel(config, args[0], args[1])
        if name == "understand_screen": return big_features.understand_screen()
        if name == "daily_auto_video": return big_features.daily_auto_video(config)
        import security
        if name == "virus_scan": return security.virus_scan(args[0] if args else None)
        if name == "laptop_health": return security.laptop_health()
        if name == "auto_repair": return security.auto_repair()
        if name == "integrity_check": return security.integrity_check()
        if name == "make_long_video":
            return vf.make_long_video(args[0], args[1] if len(args) > 1 else "kahani",
                                      float(args[2]) if len(args) > 2 else 10)
        return f"Unknown tool: {name}"
    except Exception as e:
        return f"Tool error: {e}"

def handle_message(user, messages):
    """Ek message ka pura jawab (tools ke saath). Voice mode bhi yahi use karta hai."""
    messages.append({"role": "user", "content": user})
    for _ in range(6):
        try:
            reply = chat(messages)
        except Exception as e:
            messages.pop()
            return f"Brain se connect nahi hua: {e}. Ollama chal raha hai? config.json check karo."
        tool_lines = [l for l in reply.splitlines() if l.strip().startswith("TOOL:")]
        if not tool_lines:
            messages.append({"role": "assistant", "content": reply})
            memory["history"].append({"user": user, "agent": reply,
                                       "time": datetime.now().isoformat()})
            save_json(MEMORY_FILE, memory)
            return reply
        messages.append({"role": "assistant", "content": reply})
        for line in tool_lines:
            result = run_tool(line.strip())
            print(f"[Tool] {line.strip()} -> {result[:200]}")
            messages.append({"role": "user", "content": f"Tool result:\n{result}"})
        messages[0] = {"role": "system", "content": system_prompt()}
    return "Kaam bahut lamba ho gaya, dobara bolo."

def password_gate():
    if config.get("password_hash"):
        import getpass, security
        for _ in range(3):
            if security.check_password(config, getpass.getpass("Agent password: ")):
                return True
            print("Galat password.")
        print("3 baar galat. Agent band.")
        return False
    return True

def main():
    if not password_gate():
        return
    print(f"=== {config['agent_name']} — Personal AI Agent ===")
    print(f"Model: {config['model']} @ {config['api_base']}")
    print("Band: exit | Ek baat bolne ke liye: voice | Pura voice mode: voice mode\n")
    if config.get("auto_update"):
        try:
            import updater
            info, msg = updater.check_update(config)
            if info:
                print(f"[Update] {msg}")
                print(updater.apply_update(config))
        except Exception:
            pass
    try:
        import features
        def _notify(what):
            print(f"\n[Reminder] {what}\nTum: ", end="", flush=True)
            try: features.speak(f"Reminder: {what}")
            except Exception: pass
        features.start_scheduler(_notify)
        for job in config.get("daily_jobs", []):
            features.schedule_task(job["time"], f"Roz ka kaam: {job['task']} (agent se bolo: {job['task'].replace('_',' ')})")
    except Exception:
        pass
    messages = [{"role": "system", "content": system_prompt()}]
    while True:
        try:
            user = input("Tum: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user:
            continue
        if user.lower() == "voice":
            import features
            user = features.listen()
            if not user:
                continue
            print(f"Tum (voice): {user}")
        if user.lower() in ("exit", "quit", "band karo"):
            print("Theek hai, phir milenge!"); break
        if user.lower() in ("voice mode", "voice-mode"):
            import voice_mode
            voice_mode.run_voice_mode(config, lambda t: handle_message(t, messages))
            continue
        reply = handle_message(user, messages)
        print(f"\n{config['agent_name']}: {reply}\n")

def check():
    """Setup sahi hai ya nahi: python agent.py --check"""
    print(f"=== {config['agent_name']} setup check ===")
    print("[OK] Python chal raha hai")
    try:
        req = urllib.request.Request(config["api_base"].rstrip("/") + "/models",
                                     headers={"Authorization": f"Bearer {config['api_key']}"})
        models = [m["id"] for m in json.loads(urllib.request.urlopen(req, timeout=10).read()).get("data", [])]
        print(f"[OK] Brain connect ho gaya. Models: {', '.join(models) or 'koi nahi'}")
        if config["model"] not in models and not any(m.startswith(config["model"]) for m in models):
            print(f"[!] Model '{config['model']}' nahi mila. Chalao: ollama pull {config['model']}")
    except Exception as e:
        print(f"[X] Brain connect nahi hua ({e}). Ollama chalu karo, phir: ollama pull {config['model']}")
    import shutil
    for tool in ("ffmpeg", "blender"):
        print(f"[{'OK' if shutil.which(tool) else '-'}] {tool} {'hai' if shutil.which(tool) else 'nahi hai (video ke liye chahiye)'}")
    try:
        import edge_tts; print("[OK] edge-tts hai (voice-over)")
    except ImportError:
        print("[-] edge-tts nahi hai (voice-over ke liye: pip install edge-tts)")

if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    elif "--web" in sys.argv:
        import web_ui
        _msgs = [{"role": "system", "content": system_prompt()}]
        web_ui.run_web(config, lambda t: handle_message(t, _msgs))
    elif "--telegram" in sys.argv:
        import extras
        _msgs = [{"role": "system", "content": system_prompt()}]
        extras.telegram_bot(config, lambda t: handle_message(t, _msgs))
    elif "--voice" in sys.argv:
        import voice_mode
        _msgs = [{"role": "system", "content": system_prompt()}]
        voice_mode.run_voice_mode(config, lambda t: handle_message(t, _msgs))
    else:
        main()
