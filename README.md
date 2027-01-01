# Personal AI Agent — Tumhare Laptop Ke Liye

Muse jaisa personal AI agent, tumhare apne laptop par. Bilkul free (Ollama local model se).

## Kya kar sakta hai
- Roman Hindi mein chat, dost ki tarah
- Tumhari baatein yaad rakhta hai (`memory.json`)
- File padhna / likhna, folder dekhna
- Shell command chalana — lekin sirf tumhari permission (y) ke baad
- Naam, model, bhasha `config.json` se badal sakte ho

## Setup (Windows laptop)
1. **Python install karo** — python.org se (install ke time "Add to PATH" tick karna)
2. **Ollama install karo** — ollama.com se (free, local AI brain)
3. Command Prompt mein model download karo:
   ```
   ollama pull llama3.1
   ```
   (Lagbhag 5GB hai. Laptop kamzor hai to chhota model: `ollama pull llama3.2:3b` aur config.json mein model badal do.)
4. Is folder mein `start.bat` double-click karo, ya:
   ```
   python agent.py
   ```

## Doosra brain use karna hai?
`config.json` mein `api_base`, `api_key`, `model` badal do — koi bhi
OpenAI-compatible API chalegi (jaise OpenRouter, Groq, OpenAI).
API key kabhi kisi ke saath share mat karna.

## Dhyaan do
- Ye pehla version hai — chat + memory + basic tools.
- Browser chalana, email/calendar, voice — ye sab aage jod sakte hain.
- Agent ko command chalane ki permission soch kar do.

## Features (v2 — saare jod diye)
- **Web search** — internet par khoj sakta hai (free, bina key)
- **Web page padhna** — kisi bhi link ka text la sakta hai
- **Browser** — `open_browser` se site kholta hai; Playwright install karne par
  khud page khol kar padh sakta hai:
  ```
  pip install playwright
  playwright install chromium
  ```
- **Reminder/Schedule** — "kal subah 6 baje yaad dilana" jaisi baat schedule
  kar sakta hai (agent chalu rehne par reminder aayega)
- **Voice** — bol sakta hai (Windows par seedha), `voice` type karke bol kar
  baat kar sakte ho (pip install SpeechRecognition pyaudio)
- **Email** — config.json mein ye jodo (Gmail App Password use karo):
  ```json
  "email": {"smtp_host": "smtp.gmail.com", "smtp_port": 587,
            "username": "tumhara@gmail.com", "password": "app-password"}
  ```
  Email bhejne se pehle agent tumse permission maangega.
- **Calendar** — event jodna aur dekhna

## Ab bhi nahi hai (imaandaari se)
- YouTube/Facebook account khud chalana (login/security ki wajah se —
  browser khul sakta hai, login tumhe khud karna hoga)
- Video/photo generation (uske liye alag model/platform lagega)
- Laptop band ho to kaam karna (ye tumhare laptop par hi chalta hai)

## Video features (v3 — tumhare kaam ke)
Pehle ye free tools install karo:
1. **Blender** (3D ke liye) — blender.org
2. **FFmpeg** (editing ke liye) — ffmpeg.org
3. **Voice-over** ke liye: `pip install edge-tts`

Agent se aise bolo:
- "Meri kahani ka voice-over banao" → free Hindi awaz (mahila/purush)
- "10 second ka 3D cinematic scene banao" → Blender se asli 3D render
- "Is kahani ki 10 minute ki long video banao" → voice + 3D scene + editing, pura pipeline
- Editing: video kaatna (trim), jodna (merge), voice/music/captions lagana,
  Reels ke liye vertical karna, thumbnail banana
- "Video tools check karo" → kya install hai, kya nahi

### Imaandaar baat
- Blender wala 3D asli 3D hai, lekin Pixar/AI-video jaisi quality nahi —
  simple 3D cartoon environment + character + cinematic camera.
- Render time laptop ki taakat par hai; 30 second ka scene bhi kuch minute le sakta hai.
- Long video mein 3D scene loop hota hai; har scene alag chahiye to alag-alag
  scene bana kar merge karo (agent ko bolo, woh karega).

## Auto-update (v3.1)
Agent har baar chalne par khud check karega ki naya version aaya hai ya nahi,
aur aaya ho to khud download karke update ho jayega (purani files ka backup
banega, tumhari config/memory nahi badlegi).

Ek baar ye setup karna hoga:
1. GitHub par ek repository banao, jaise `personal-ai-agent`
2. Is folder ki files wahan upload karo, aur zip bhi (Releases mein ya repo mein)
3. Repo ke `version.json` mein naya version number aur zip ka link rakho:
   ```json
   {"version": "3.2", "zip_url": "https://github.com/USERNAME/personal-ai-agent/releases/download/v3.2/personal-ai-agent.zip"}
   ```
4. Laptop ke `config.json` mein ye link dalo:
   ```
   "update_url": "https://raw.githubusercontent.com/USERNAME/personal-ai-agent/main/version.json"
   ```
Uske baad jab bhi main naya version dunga aur tum GitHub par daloge,
laptop wala agent khud update ho jayega. Agent se "update check karo" bhi bol sakte ho.

## Trading features (v3.2 — advanced)
Agent se aise bolo:
- "RELIANCE ka price batao" / "BTC ka price" / "NIFTY kahan hai"
- "RELIANCE ka analysis karo" → trend, RSI, MACD, Bollinger, support/resistance,
  signal aur stop-loss/target ke saath pura analysis
- "RELIANCE, TCS, INFY scan karo" → ek saath kai stocks ki haalat
- "NIFTY par backtest karo" → strategy pichhle 2 saal mein kaisi chali
- "Paper trading mein 10 RELIANCE khareedo" → nakli 1 lakh se practice, asli paisa nahi
- "Mera portfolio dikhao" → holdings aur profit/loss
- "Watchlist mein TCS jodo" / "watchlist scan karo"
- "RELIANCE 1500 par alert" → price target check
- "Mere paas 50000 hai, 2% risk, entry 1200 SL 1150, kitni quantity lun?" → position size

Symbols: Indian stock seedha naam (RELIANCE, TCS), crypto (BTC, ETH),
NIFTY, SENSEX, BANKNIFTY, GOLD.
Data Yahoo Finance se free aata hai (thoda delay ho sakta hai).

### Imaandaar baat
- Ye analysis hai, financial salah nahi. Signal galat bhi ho sakta hai.
- Asli order agent nahi lagata — uske liye broker (Zerodha/Upstox) API jodna hoga,
  aur woh bhi tumhari permission ke bina kabhi nahi chalega.
- Pehle paper trading mein practice karo, phir asli paisa sochna.

## Voice mode (v3.3 — awaz sun kar jawab aur kaam)
Agent ab tumhari awaz sun kar har baat ka jawab bol kar dega aur kaam bhi karega.
1. Pehle install karo: `pip install SpeechRecognition pyaudio`
2. Chalao: `python agent.py --voice` — ya chat mein `voice mode` likho
3. Seedha bolo: "RELIANCE ka price batao", "kal 6 baje reminder lagao",
   "ek kahani ka voice-over banao" — agent sunega, kaam karega, bol kar jawab dega
4. Band karne ke liye bolo: "band karo"

Wake word chahiye to config.json mein `"wake_word": "hey agent"` dal do —
phir agent sirf "hey agent" sunne par jaagega. Khaali rakho to har baat sunega.
Note: saaf bolo, internet chahiye, shor mein galti ho sakti hai.

## Baaki features (v3.4)
- **AI photo/thumbnail** — "ek cartoon bandar ki photo banao" (free, bina key)
- **YouTube upload** — "ye video YouTube par dalo" (permission maangega).
  Ek baar ka setup: console.cloud.google.com par project banao, YouTube Data API v3
  on karo, OAuth Desktop client bana kar `client_secret.json` is folder mein rakho,
  phir `pip install google-api-python-client google-auth-oauthlib`.
  Pehli baar Google login tumhe khud karna hoga.
- **Telegram** — phone se agent ko bolo: Telegram mein @BotFather se bot banao,
  token config.json ke `telegram_token` mein dalo, chalao `python agent.py --telegram`
- **Screen dekhna** — screenshot, screen ka text padhna, click/type (permission se).
  `pip install pyautogui pillow pytesseract`
- **Asli trading** — jaan-boojh kar band hai. Broker API jodna ho to pehle
  achhe se samjho; agent bina tumhari permission ke asli order kabhi nahi lagayega.
- **Laptop band ho to kaam** — ye ab bhi nahi hoga; agent tumhare laptop par chalta hai.
  Laptop chalu rakho to reminder/schedule kaam karenge.

Saare features auto-update se aate rahenge — naya version GitHub par aate hi
agent khud update ho jayega.

## Channel + roz ke feature (v3.5)
- **Pura video package ek command mein** — kahani do, agent voice-over + 3D scene +
  long video + AI thumbnail + title/description/tags (SEO) taiyaar kar dega.
  Bolo: "is kahani ka video package banao"
- **Channel analytics** — subscribers/views aur monetisation tak kitna bacha.
  Setup: console.cloud.google.com se API key bana kar config.json ke
  `youtube_api_key` mein dalo (channel ID pehle se dala hai).
- **Roz subah market report** — NIFTY/SENSEX/BANKNIFTY/GOLD/BTC + watchlist.
  Bolo "market report do", ya config ke daily_jobs mein time set hai (subah 8 baje reminder).
- **Price alert Telegram par** — Telegram bot chalu rakho, alert wahi aayega.
- **Document/photo padhna** — PDF ke liye `pip install pypdf`, photo ke text ke liye
  `pip install pytesseract pillow`.
- **WhatsApp** — WhatsApp ka official bot free mein nahi milta (Meta Business API
  lagega, paisa lag sakta hai), isliye Telegram hi rakha hai — woh free hai.
- **Hindi awaz** — voice-over Hindi awaz mein hai; agent ke bolne ki awaz laptop ki
  Windows voice par hai, Settings > Speech mein Hindi voice jod sakte ho.

Saare feature auto-update se aate rahenge.

## Digital interface (v3.6)
Kaali screen ki jagah sundar chat wala interface:
1. Chalao: `python agent.py --web`
2. Browser khud khul jayega: http://localhost:8765
3. Likh kar ya mic button dabakar bol kar baat karo; agent bol kar jawab bhi dega
4. Upar quick button hain: Market report, NIFTY analysis, Channel report, Photo
Naam badalna ho to config.json mein agent_name badlo, interface par wahi dikhega.

## Free AI models (v3.7)
- **8 free local models** (Ollama): llama3.1, llama3.2:3b, mistral, phi3,
  qwen2.5:7b, gemma2:9b, deepseek-r1:7b, codellama.
  Bolo "free models batao", badalna ho to "model badlo mistral"
  (pehle `ollama pull mistral` se download karna hoga).
- **Free internet AI** (bina key): kahani likhna, video script, sawal-jawab,
  summary, Hindi-English translation.
  Bolo: "ek kahani likho barish par", "is video ki script likho",
  "ye English mein translate karo".
Sab free hai, koi API key nahi chahiye.

## Bade feature (v4.0)
- **Kaam pura = khabar** — bada kaam (video package/upload) hote hi Telegram
  message + laptop par bol kar khabar. config mein telegram_token aur
  telegram_chat_id dalo (chat id ke liye bot ko ek message bhejo).
- **Asli AI video** — bolo "gpu check karo". NVIDIA RTX card (8GB+ VRAM) ho to
  free LTX AI video model chalega; na ho to Blender 3D hi chalega.
- **Facebook Reels** — Page ID dala hai, token developers.facebook.com se
  laakar config mein facebook_page_token dalo. Upload permission se hoga.
- **Screen samajhna** — "screen par kya hai batao", phir click/type permission se.
- **Telegram voice note** — phone se voice note bhejo, agent samajh kar kaam karega.
- **Roz khud video** — "roz video set karo" bolne par subah 5 baje ka kaam set.
- **Asli trading** — ab bhi jaan-boojh kar band hai, permission ke bina kabhi nahi.

## Security + Antivirus + Auto-repair (v4.1)
- **Password lock** — agent chalane par password (set karne ke liye agent ko bolo,
  ya config mein hash dalo). Galat password 3 baar = band.
- **Khatarnak command band** — format/delete jaisi command agent kabhi nahi chalayega.
- **File suraksha jaanch** — "integrity check karo" bolne par pata chalega
  agent ki files kisi ne badli to nahi.
- **Virus scan** — "virus scan karo" bolne par Downloads ki sandeh wali files
  aur Windows Defender quick scan chalega.
- **Laptop auto-repair** — "laptop thik karo" bolne par temp safai, data backup,
  disk aur system jaanch khud hogi.
- Interface sirf tumhare laptop par khulta hai (localhost), bahar se koi nahi ghus sakta.

Sach baat: koi system 100% hack-proof nahi hota. Windows Defender on rakho,
anjaan file/link mat kholo, password kisi ko mat do — tab suraksha sabse mazboot rahegi.
