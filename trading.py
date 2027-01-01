"""Advanced trading features — analysis, signals, backtest, paper trading, alerts.
Data: Yahoo Finance (free). Ye salah nahi hai; asli paisa lagana tumhara faisla hai.
Asli order ke liye broker API (Zerodha/Upstox) alag se jodna hoga — agent bina
tumhari permission ke kabhi asli trade nahi karega."""
import json, math, urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
PORTFOLIO_FILE = BASE / "portfolio.json"
WATCHLIST_FILE = BASE / "watchlist.json"

def _load(p, d):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return d
def _save(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

# Symbol madad: RELIANCE -> RELIANCE.NS, BTC -> BTC-USD, GOLD -> GC=F
def normalize(symbol):
    s = symbol.strip().upper()
    if s in ("BTC", "ETH", "SOL", "DOGE", "XRP"): return s + "-USD"
    if s in ("GOLD", "XAUUSD"): return "GC=F"
    if s in ("SILVER",): return "SI=F"
    if s in ("NIFTY", "NIFTY50"): return "^NSEI"
    if s in ("SENSEX",): return "^BSESN"
    if s in ("BANKNIFTY",): return "^NSEBANK"
    if "." not in s and "-" not in s and not s.startswith("^"): return s + ".NS"
    return s

def fetch_history(symbol, range_="6mo", interval="1d"):
    sym = normalize(symbol)
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}"
           f"?range={range_}&interval={interval}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=30).read())
    result = data["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    rows = []
    for t, o, h, l, c, v in zip(result["timestamp"], quote["open"], quote["high"],
                                quote["low"], quote["close"], quote["volume"]):
        if None in (o, h, l, c): continue
        rows.append({"time": datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M"),
                     "open": o, "high": h, "low": l, "close": c, "volume": v or 0})
    return sym, rows

def price(symbol):
    sym, rows = fetch_history(symbol, "5d", "1d")
    last, prev = rows[-1], rows[-2] if len(rows) > 1 else rows[-1]
    change = (last["close"] - prev["close"]) / prev["close"] * 100
    return (f"{sym}: {last['close']:.2f} ({change:+.2f}% aaj) | "
            f"High {last['high']:.2f} Low {last['low']:.2f} | {last['time']}")

# ---------- Indicators ----------
def sma(values, n):
    return sum(values[-n:]) / n if len(values) >= n else None

def ema_series(values, n):
    k = 2 / (n + 1); out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out

def rsi(closes, n=14):
    if len(closes) <= n: return None
    gains = losses = 0
    for i in range(-n, 0):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0); losses += max(-d, 0)
    if losses == 0: return 100.0
    rs = (gains / n) / (losses / n)
    return 100 - 100 / (1 + rs)

def macd(closes):
    if len(closes) < 35: return None, None
    fast, slow = ema_series(closes, 12), ema_series(closes, 26)
    line = [f - s for f, s in zip(fast, slow)]
    signal = ema_series(line, 9)
    return line[-1], signal[-1]

def bollinger(closes, n=20):
    if len(closes) < n: return None, None, None
    window = closes[-n:]; mid = sum(window) / n
    sd = math.sqrt(sum((x - mid) ** 2 for x in window) / n)
    return mid + 2 * sd, mid, mid - 2 * sd

def atr(rows, n=14):
    if len(rows) <= n: return None
    trs = []
    for i in range(-n, 0):
        h, l, pc = rows[i]["high"], rows[i]["low"], rows[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    return sum(trs) / n

def support_resistance(rows, n=60):
    recent = rows[-n:]
    return min(r["low"] for r in recent), max(r["high"] for r in recent)

# ---------- Analysis + Signal ----------
def analyze(symbol):
    sym, rows = fetch_history(symbol, "1y", "1d")
    closes = [r["close"] for r in rows]
    last = closes[-1]
    r = rsi(closes); m, ms = macd(closes)
    up, mid, low = bollinger(closes)
    sup, res = support_resistance(rows)
    a = atr(rows)
    score, reasons = 0, []
    if sma(closes, 50) and last > sma(closes, 50):
        score += 1; reasons.append("Price 50-day average ke upar (uptrend)")
    else:
        score -= 1; reasons.append("Price 50-day average ke neeche (downtrend)")
    if sma(closes, 20) and sma(closes, 50) and sma(closes, 20) > sma(closes, 50):
        score += 1; reasons.append("20-day > 50-day (momentum positive)")
    if r is not None:
        if r < 30: score += 1; reasons.append(f"RSI {r:.0f} — oversold, bounce mumkin")
        elif r > 70: score -= 1; reasons.append(f"RSI {r:.0f} — overbought, savdhaan")
        else: reasons.append(f"RSI {r:.0f} — neutral")
    if m is not None and ms is not None:
        if m > ms: score += 1; reasons.append("MACD signal ke upar (bullish)")
        else: score -= 1; reasons.append("MACD signal ke neeche (bearish)")
    signal = "BUY ki taraf" if score >= 2 else "SELL ki taraf" if score <= -2 else "WAIT / Neutral"
    sl = last - 1.5 * a if a else None
    target = last + 3 * a if a else None
    lines = [f"=== {sym} Analysis ===", f"Price: {last:.2f}",
             f"Signal: {signal} (score {score})",
             "Wajah:"] + [f"  - {x}" for x in reasons] + [
             f"Support: {sup:.2f} | Resistance: {res:.2f}",
             f"Bollinger: {low:.2f} — {mid:.2f} — {up:.2f}" if up else "",
             f"Risk plan (ATR par): Stop-loss {sl:.2f} | Target {target:.2f} (1:2)" if a else "",
             "Note: Ye analysis hai, financial salah nahi. Apna research zaroor karo."]
    return "\n".join(x for x in lines if x)

def scan(symbols):
    out = []
    for s in symbols:
        try:
            sym, rows = fetch_history(s, "1y", "1d")
            closes = [r["close"] for r in rows]
            r = rsi(closes)
            trend = "UP" if closes[-1] > (sma(closes, 50) or 0) else "DOWN"
            out.append(f"{sym}: {closes[-1]:.2f} | Trend {trend} | RSI {r:.0f}" if r else f"{sym}: {closes[-1]:.2f}")
        except Exception as e:
            out.append(f"{s}: data nahi mila ({e})")
    return "\n".join(out)

# ---------- Backtest ----------
def backtest(symbol, strategy="ema_cross"):
    """EMA 20/50 crossover strategy ka pichhle 2 saal ka test."""
    sym, rows = fetch_history(symbol, "2y", "1d")
    closes = [r["close"] for r in rows]
    fast, slow = ema_series(closes, 20), ema_series(closes, 50)
    cash, shares, trades = 100000.0, 0.0, 0
    for i in range(51, len(closes)):
        if fast[i-1] <= slow[i-1] and fast[i] > slow[i] and shares == 0:
            shares = cash / closes[i]; cash = 0; trades += 1
        elif fast[i-1] >= slow[i-1] and fast[i] < slow[i] and shares > 0:
            cash = shares * closes[i]; shares = 0; trades += 1
    final = cash + shares * closes[-1]
    buy_hold = 100000 / closes[51] * closes[-1]
    return (f"=== {sym} Backtest (EMA 20/50, 2 saal) ===\n"
            f"Strategy: 100000 -> {final:.0f} ({(final/100000-1)*100:+.1f}%), {trades} trades\n"
            f"Buy & Hold: 100000 -> {buy_hold:.0f} ({(buy_hold/100000-1)*100:+.1f}%)\n"
            "Note: Pichhla result aage ki guarantee nahi hai.")

# ---------- Paper trading / Portfolio ----------
def paper_trade(action, symbol, qty):
    sym = normalize(symbol)
    _, rows = fetch_history(symbol, "5d", "1d")
    p = rows[-1]["close"]
    pf = _load(PORTFOLIO_FILE, {"cash": 100000.0, "holdings": {}})
    qty = float(qty)
    if action == "buy":
        cost = p * qty
        if cost > pf["cash"]:
            return f"Paper cash kam hai: chahiye {cost:.0f}, hai {pf['cash']:.0f}"
        pf["cash"] -= cost
        h = pf["holdings"].get(sym, {"qty": 0, "avg": 0})
        h["avg"] = (h["avg"] * h["qty"] + cost) / (h["qty"] + qty)
        h["qty"] += qty; pf["holdings"][sym] = h
        msg = f"PAPER BUY {qty} x {sym} @ {p:.2f} = {cost:.0f}"
    else:
        h = pf["holdings"].get(sym)
        if not h or h["qty"] < qty:
            return "Itni holding nahi hai paper portfolio mein."
        pf["cash"] += p * qty; h["qty"] -= qty
        if h["qty"] == 0: del pf["holdings"][sym]
        msg = f"PAPER SELL {qty} x {sym} @ {p:.2f} = {p*qty:.0f}"
    _save(PORTFOLIO_FILE, pf)
    return msg + f"\nBacha paper cash: {pf['cash']:.0f}"

def portfolio():
    pf = _load(PORTFOLIO_FILE, {"cash": 100000.0, "holdings": {}})
    lines = [f"Paper cash: {pf['cash']:.0f}"]
    total = pf["cash"]
    for sym, h in pf["holdings"].items():
        try:
            _, rows = fetch_history(sym, "5d", "1d")
            p = rows[-1]["close"]; val = p * h["qty"]; total += val
            pnl = (p - h["avg"]) * h["qty"]
            lines.append(f"{sym}: {h['qty']} @ avg {h['avg']:.2f}, ab {p:.2f}, P/L {pnl:+.0f}")
        except Exception:
            lines.append(f"{sym}: {h['qty']} @ avg {h['avg']:.2f} (price nahi mila)")
    lines.append(f"Kul value: {total:.0f} (shuruaat 100000, P/L {total-100000:+.0f})")
    return "\n".join(lines)

# ---------- Watchlist + Alerts ----------
def watchlist_add(symbol):
    wl = _load(WATCHLIST_FILE, [])
    sym = normalize(symbol)
    if sym not in wl: wl.append(sym); _save(WATCHLIST_FILE, wl)
    return f"Watchlist: {', '.join(wl)}"

def watchlist_scan():
    wl = _load(WATCHLIST_FILE, [])
    return scan(wl) if wl else "Watchlist khaali hai. Bolo: watchlist mein RELIANCE jodo"

def price_alert(symbol, target):
    """Reminder system ke saath use karo; abhi check karke batata hai."""
    sym, rows = fetch_history(symbol, "5d", "1d")
    p = rows[-1]["close"]; target = float(target)
    hit = p >= target
    return f"{sym} ab {p:.2f} hai, target {target:.2f} — {'PAHUNCH GAYA!' if hit else 'abhi nahi'}"

def position_size(capital, risk_percent, entry, stop_loss):
    risk_amt = float(capital) * float(risk_percent) / 100
    per_share = abs(float(entry) - float(stop_loss))
    if per_share == 0: return "Entry aur stop-loss alag hone chahiye."
    qty = int(risk_amt / per_share)
    return (f"Capital {capital}, risk {risk_percent}% = {risk_amt:.0f}\n"
            f"Entry {entry}, SL {stop_loss}, per-share risk {per_share:.2f}\n"
            f"Sahi quantity: {qty} (kul lagbhag {qty*float(entry):.0f})")
