"""Digital chat interface: browser mein khulta hai, Muse jaisa.
Chalao: python agent.py --web   phir browser mein http://localhost:8765"""
import json, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGE = """<!DOCTYPE html><html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#0f1220;color:#eef}
header{padding:14px 18px;background:#171b31;display:flex;align-items:center;gap:12px}
.avatar{width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,#6a5cff,#00c2ff);
display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px}
#chat{height:calc(100vh - 150px);overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:75%;padding:11px 15px;border-radius:18px;white-space:pre-wrap;line-height:1.45}
.me{align-self:flex-end;background:#6a5cff;color:#fff;border-bottom-right-radius:4px}
.agent{align-self:flex-start;background:#1e2442;border-bottom-left-radius:4px}
.quick{display:flex;gap:8px;padding:0 18px 8px;flex-wrap:wrap}
.quick button{background:#1e2442;color:#cdd6ff;border:1px solid #333a66;border-radius:20px;padding:7px 14px;cursor:pointer}
footer{display:flex;gap:10px;padding:12px 18px;background:#171b31}
#box{flex:1;padding:13px 16px;border-radius:24px;border:1px solid #333a66;background:#0f1220;color:#eef;font-size:16px}
footer button{border:0;border-radius:50%;width:48px;height:48px;font-size:20px;cursor:pointer}
#send{background:#6a5cff;color:#fff}#mic{background:#1e2442;color:#fff}
</style></head><body>
<header><div class="avatar">47</div><div><b>__NAME__</b><br><small style="color:#9aa3c7">Tumhara personal AI agent</small></div></header>
<div id="chat"><div class="msg agent">Haan bolo, kya kaam hai? Likh kar ya mic dabakar bol kar batao.</div></div>
<div class="quick">
<button onclick="quick('Market report do')">📈 Market report</button>
<button onclick="quick('NIFTY ka analysis karo')">📊 NIFTY analysis</button>
<button onclick="quick('Channel analytics batao')">▶️ Channel report</button>
<button onclick="quick('Ek cartoon bandar ki photo banao')">🎨 Photo banao</button>
</div>
<footer><input id="box" placeholder="Yahan likho..." onkeydown="if(event.key==='Enter')send()">
<button id="mic" onclick="listen()" title="Bol kar batao">🎙️</button>
<button id="send" onclick="send()">➤</button></footer>
<script>
const chat=document.getElementById('chat'),box=document.getElementById('box');
function add(text,who){const d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d}
function quick(t){box.value=t;send()}
async function send(){const t=box.value.trim();if(!t)return;box.value='';add(t,'me');
 const wait=add('Soch raha hoon...','agent');
 try{const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});
 const j=await r.json();wait.textContent=j.reply;speak(j.reply);}
 catch(e){wait.textContent='Agent se connect nahi hua.'}}
function speak(t){try{const u=new SpeechSynthesisUtterance(t.slice(0,300));u.lang='hi-IN';speechSynthesis.speak(u)}catch(e){}}
function listen(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){alert('Is browser mein mic nahi chalega, Chrome use karo.');return}
 const r=new SR();r.lang='hi-IN';r.onresult=e=>{box.value=e.results[0][0].transcript;send()};r.start()}
</script></body></html>"""

def run_web(config, handle_message, port=8765):
    name = config.get("agent_name", "Agent 47")
    page = PAGE.replace("__NAME__", name)
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(page.encode())
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            text = json.loads(self.rfile.read(n)).get("text", "")
            reply = handle_message(text) or "Ho gaya."
            body = json.dumps({"reply": reply}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(body)
    print(f"{name} ka digital interface: http://localhost:{port}")
    print("Band karne ke liye Ctrl+C")
    webbrowser.open(f"http://localhost:{port}")
    HTTPServer(("127.0.0.1", port), H).serve_forever()
