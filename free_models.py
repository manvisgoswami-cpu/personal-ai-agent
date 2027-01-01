"""Free AI models aur features — bina API key, bina paisa.
- Pollinations: free text + image AI
- Ollama: laptop par free local models (llama, mistral, phi, qwen, gemma)
- MyMemory: free translation
- edge-tts: free Hindi/English awazein"""
import json, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).parent

FREE_LOCAL_MODELS = {
    "llama3.1": "8B, sabse achha all-rounder (5 GB)",
    "llama3.2:3b": "3B, halke laptop ke liye (2 GB)",
    "mistral": "7B, tez aur samajhdar (4 GB)",
    "phi3": "3.8B, chhota lekin tez (2 GB)",
    "qwen2.5:7b": "7B, Hindi/English dono achha (5 GB)",
    "gemma2:9b": "9B, Google ka model (6 GB)",
    "deepseek-r1:7b": "7B, soch kar jawab dene wala (5 GB)",
    "codellama": "7B, coding ke liye (4 GB)",
}

def list_free_models():
    lines = ["=== Free AI Models ===", "\nLaptop par (Ollama, offline, free):"]
    for name, desc in FREE_LOCAL_MODELS.items():
        lines.append(f"- {name}: {desc}  [download: ollama pull {name}]")
    lines += ["\nInternet par (bina key, free):",
              "- Pollinations text AI: sawal ka jawab, kahani, script",
              "- Pollinations image AI: photo/thumbnail (pehle se hai)",
              "- MyMemory translation: Hindi <-> English aur 100+ bhasha",
              "- edge-tts: Hindi mahila/purush awaz (pehle se hai)",
              "\nModel badalna ho to bolo: 'model badlo mistral'"]
    return "\n".join(lines)

def switch_model(config, model):
    if model not in FREE_LOCAL_MODELS:
        return f"Ye model list mein nahi hai. Free models: {', '.join(FREE_LOCAL_MODELS)}"
    config["model"] = model
    (BASE / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return (f"Model badal diya: {model}. Pehle ek baar download karo: ollama pull {model}\n"
            "Phir agent band karke dobara chalao.")

def free_text_ai(prompt):
    """Free internet AI try karta hai; na mile to laptop ke local model se karne ko kehta hai."""
    import json as _json
    try:
        body = _json.dumps({"model": "default",
                            "messages": [{"role": "user", "content": prompt[:3000]}]}).encode()
        req = urllib.request.Request("https://api.llm7.io/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
        data = _json.loads(urllib.request.urlopen(req, timeout=90).read())
        return data["choices"][0]["message"]["content"][:6000]
    except Exception:
        return ("Free internet AI abhi busy hai. Ye kaam laptop ke local model se "
                "bhi ho jayega — agent ko seedha bolo, woh khud kar dega.")

def translate(text, target="en", source="hi"):
    """MyMemory free translation."""
    q = urllib.parse.quote(text[:450])
    url = f"https://api.mymemory.translated.net/get?q={q}&langpair={source}|{target}"
    try:
        data = json.loads(urllib.request.urlopen(url, timeout=30).read())
        return data["responseData"]["translatedText"]
    except Exception:
        return free_text_ai(f"Translate to {target}, only translation: {text}")

def summarize(text):
    return free_text_ai(f"Is text ko Hindi mein 5 line mein samjhao:\n{text[:3000]}")

def write_story(topic):
    return free_text_ai(f"Ek emotional Hindi moral kahani likho is vishay par: {topic}. "
                        "Garib parivar, mushkil samay, ant mein seekh. 600 shabd, saral Hindi.")

def write_script(topic, minutes=10):
    return free_text_ai(f"YouTube Hindi kahani video ki script likho, {minutes} minute ki, "
                        f"vishay: {topic}. Hook se shuru, beech mein twist, ant mein moral. Saral Hindi.")
