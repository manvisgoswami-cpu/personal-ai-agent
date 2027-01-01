"""Channel pipeline: ek command mein kahani -> voice -> 3D -> thumbnail -> SEO package.
Aur channel analytics (monetisation tak kitna bacha)."""
import json, urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "output"; OUT.mkdir(exist_ok=True)

def seo_package(title_hi, title_roman, story_summary):
    title = f"{title_hi} | {title_roman} | Hindi Kahani | Hindi Story"[:100]
    description = f"""{story_summary}

Is kahani se seekh milti hai ki mushkil samay mein himmat aur imaandaari hi sabse badi taakat hai.

Roz nayi Hindi kahani ke liye channel ko subscribe karo aur bell icon dabao!

#HindiKahani #MoralStory #GaribKiKahani #CartoonStory #HindiStory #EmotionalStory"""
    tags = "hindi kahani, moral story, garib ki kahani, cartoon story, hindi story, emotional kahani"
    return title, description, tags

def make_video_package(story_text, title_hi, title_roman, minutes=10):
    """Kahani se pura package: voice-over + 3D scene + long video + thumbnail + SEO file.
    Upload alag se permission ke saath hoga."""
    import video_features as vf, extras
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    slug = f"video-{stamp}"
    steps = []
    steps.append(vf.make_long_video(story_text, slug, minutes))
    title, description, tags = seo_package(title_hi, title_roman, story_text[:200])
    steps.append(extras.make_ai_thumbnail(title_hi, "poor Indian family, emotional scene, village, weather hardship",
                                          f"{slug}-thumbnail.jpg"))
    pkg = {"title": title, "description": description, "tags": tags,
           "video": str(OUT / f"{slug}-final.mp4"),
           "thumbnail": str(OUT / f"{slug}-thumbnail.jpg"),
           "made_for_kids": True, "ai_disclosure": True}
    (OUT / f"{slug}-package.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=2), encoding="utf-8")
    steps.append(f"SEO package taiyaar: {OUT / (slug + '-package.json')}")
    steps.append(f"Title: {title}")
    steps.append("Upload ke liye bolo: ye video YouTube par dalo (permission maangunga)")
    return "\n".join(steps)

def channel_analytics(config):
    """YouTube API key (config mein youtube_api_key) + channel_id se subscribers/views.
    Watch hours ke liye OAuth wala Analytics API chahiye — woh setup README mein hai."""
    key = config.get("youtube_api_key", "")
    channel_id = config.get("youtube_channel_id", "")
    if not key or not channel_id:
        return ("Analytics setup baki hai: config.json mein youtube_api_key aur "
                "youtube_channel_id dalo (README dekho). Channel ID: UCV85BVUPjwydAuXJviNfL6w")
    url = (f"https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet"
           f"&id={channel_id}&key={key}")
    data = json.loads(urllib.request.urlopen(url, timeout=30).read())
    item = data["items"][0]
    stats = item["statistics"]
    subs = int(stats.get("subscriberCount", 0))
    views = int(stats.get("viewCount", 0))
    videos = int(stats.get("videoCount", 0))
    return (f"=== {item['snippet']['title']} ===\n"
            f"Subscribers: {subs} (monetisation ke liye 1000 chahiye, {max(0,1000-subs)} bache)\n"
            f"Kul views: {views} | Videos: {videos}\n"
            "Watch hours ke liye YouTube Studio dekho ya Analytics API setup karo (README).")

def market_report():
    import trading
    lines = ["=== Subah ki Market Report ==="]
    for sym in ("NIFTY", "SENSEX", "BANKNIFTY", "GOLD", "BTC"):
        try: lines.append(trading.price(sym))
        except Exception: lines.append(f"{sym}: data nahi mila")
    wl = trading.watchlist_scan()
    if "khaali" not in wl:
        lines.append("Watchlist:\n" + wl)
    lines.append("Note: Ye jaankari hai, financial salah nahi.")
    return "\n".join(lines)

def read_document(path):
    """PDF ya text file padh kar text deta hai."""
    p = Path(path).expanduser()
    if p.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            return "PDF ke liye: pip install pypdf"
        text = "\n".join((page.extract_text() or "") for page in PdfReader(str(p)).pages)
        return text[:8000] or "PDF mein text nahi mila (scan ki hui ho sakti hai)."
    return p.read_text(encoding="utf-8", errors="ignore")[:8000]

def read_image_text(path):
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return "Photo padhne ke liye: pip install pytesseract pillow (+ Tesseract OCR)"
    text = pytesseract.image_to_string(Image.open(path), lang="hin+eng")
    return text.strip()[:4000] or "Photo mein text nahi mila."
