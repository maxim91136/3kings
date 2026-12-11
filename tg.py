"""Telegram: schickt neue News (site/news.json) und neue Berichte (site/reports.json) an den Bot.
Modus 'setup': zeigt die Chat-ID(s) aus getUpdates. Braucht TELEGRAM_BOT_TOKEN (und TELEGRAM_CHAT_ID zum Senden).
Zustand (was schon gesendet wurde): data/tg_sent.json."""
import json, os, sys, urllib.parse, urllib.request
import netz
tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
LANG = os.environ.get("TG_LANG", "de")  # de, en oder both (Deutsch + Englisch in einer Nachricht)
SITE = "https://3kings.dev"
if not tok: sys.exit("TELEGRAM_BOT_TOKEN fehlt (GitHub Secret anlegen)")
def api(method, **kw):
    data = urllib.parse.urlencode(kw).encode() if kw else None
    return json.load(netz.oeffne(f"https://api.telegram.org/bot{tok}/{method}", data, timeout=20))
if len(sys.argv) > 1 and sys.argv[1] == "setup":
    ups = api("getUpdates").get("result", [])
    ids = {f'{c.get("id")} ({c.get("type")}{": " + c["title"] if c.get("title") else ""})' for u in ups for c in [(u.get("message") or u.get("channel_post") or u.get("my_chat_member") or {}).get("chat", {})] if c.get("id")}
    print("Chat-IDs:", ", ".join(map(str, ids)) if ids else "keine - erst dem Bot eine Nachricht schreiben (z. B. /start)")
    sys.exit()
if not chat: sys.exit("TELEGRAM_CHAT_ID fehlt (GitHub Secret anlegen)")
def esc(s):
    s = str(s).replace("€/oz", " € je Unze" if LANG == "de" else " € per oz").replace("$/oz", " $ je Unze" if LANG == "de" else " $ per oz").replace("/oz", " je Unze" if LANG == "de" else " per oz")
    s = s.replace("  ", " ").replace("€ € ", "€ ")
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def public(l):  # Schattenbücher, Kronjuwelen (keine Einzelnamen) und Sparplan-Zeilen nicht in Telegram
    return not any(w in l for w in ("Schattenbuch", "Schattenbücher", "shadow book", "Shadow book", "Chronik", "Chroniken", "chronicle", "Chronicle", "Elite 6", "Kronjuwelen", "Crown Jewels", "Sparplan", "savings plan", "Savings plan", "Kaufen, sobald", "buy as soon as", "Kauftag", "(Kronjuwelen)"))
st_path = "data/tg_sent.json"
TEST = len(sys.argv) > 1 and sys.argv[1] == "test"
st = {} if TEST else (json.load(open(st_path)) if os.path.exists(st_path) else {})
SEP = "\n\n━━━━━━━━━━\n🇬🇧 English\n\n"
def _feld(x, name, en):
    """Englisches Feld, wenn gewünscht und vorhanden, sonst das deutsche."""
    return x.get(name + "_en") if en and x.get(name + "_en") else x.get(name, "" if name != "lines" else [])
def _kopf(x, en):
    from datetime import date as _d
    y_, m_, d_ = map(int, str(x.get("date", "2000-01-01")).split("-"))
    dt = _d(y_, m_, d_)
    wd = (["Mo.", "Di.", "Mi.", "Do.", "Fr.", "Sa.", "So."] if not en else ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])[dt.weekday()]
    weekend = str(x.get("headline", "")).startswith("Wochenende")
    if en: return f"📜 Court Report · {'Bitcoin weekend' if weekend else 'Trading day'} {wd}, {dt.strftime('%b')} {dt.day}, {dt.year}"
    return f"📜 Hofbericht · {'Bitcoin am Wochenende' if weekend else 'Börsentag'} {wd}, {dt:%d.%m.%Y}"
def _zeilen(l):
    """Marktzeile mit mehreren Werten (a · b · c) wird untereinander gesetzt, damit sie in Telegram lesbar bleibt."""
    teile = str(l).split(" · ")
    return "\n".join(esc(t) for t in teile) if len(teile) >= 3 else esc(l)
def _news(en, res):
    if not os.path.exists("site/news.json"): return
    it = json.load(open("site/news.json")).get("items", [])
    if not it: return
    x = it[0]; key = f"{x.get('date')}|{str(x.get('headline','')).startswith('Wochenende')}"
    if st.get("news") == key or (en and not (x.get("headline_en") and x.get("lines_en"))): return
    hl, ln = _feld(x, "headline", en), _feld(x, "lines", en)
    icon = "🔶" if x.get("move") else "🃏"
    src = "\n".join(f'<a href="{esc(s["url"])}">{esc(s["title"])}</a>' for s in x.get("sources", [])[:3])
    res[("news", key)] = f"<i>{_kopf(x, en)}</i>\n{icon} <b>{esc(hl)}</b>\n\n" + "\n\n".join(_zeilen(l) for l in ln if public(l)), src
def _art(x, en):
    if en: return "Annual report" if x.get("type") == "year" else "Monthly report"
    return "Jahresbericht" if x.get("type") == "year" else "Monatsbericht"
def _reports(en, res):
    if not os.path.exists("site/reports.json"): return
    for x in ([] if TEST else reversed(json.load(open("site/reports.json")).get("items", [])[:2])):
        key = f"{x.get('type')}|{x.get('period')}|{x.get('published')}"
        if key in st.get("reports", []): continue
        if en and not x.get("lines_en"): continue
        ti, ln = _feld(x, "title", en), _feld(x, "lines", en)
        body = "\n".join(f"\n<b>{esc(l[2:])}</b>" if l.startswith("# ") else esc(l) for l in ln if public(l) and not l.startswith(("# Elite", "# Schattenb", "# Shadow", "# Chronik", "# Chronicle")))
        res[("report", key)] = f"📊 <b>{_art(x, en)} {esc(ti)}</b>\n{body}", ""
def build(lang):
    """Baut die Nachrichten in einer Sprache. Gibt {kind-key: (kind, key, text, sources)} zurück."""
    global LANG
    LANG = lang
    en = lang == "en"
    res = {}
    _news(en, res)
    _reports(en, res)
    return res
out = []
if LANG in ("de", "en"):  # einzelne Sprache erzwungen
    out = [(k, key, t + (f"\n\n{src}" if src else "")) for (k, key), (t, src) in build(LANG).items()]
else:  # Standard: Deutsch, darunter Englisch in derselben Nachricht
    de_, en_ = build("de"), build("en")
    for (k, key), (t, src) in de_.items():
        if (k, key) in en_:
            t = t + SEP + en_[(k, key)][0]
        out.append((k, key, t + (f"\n\n{src}" if src else "")))
for kind, key, text in out:
    for i in range(0, len(text), 3900):
        for c in [c.strip() for c in chat.split(",") if c.strip()]:
            try: api("sendMessage", chat_id=c, text=text[i:i + 3900], parse_mode="HTML", disable_web_page_preview="true")
            except Exception as e: print("Fehler bei", c, e)
    if kind == "news": st["news"] = key
    else: st.setdefault("reports", []).append(key); st["reports"] = st["reports"][-50:]
    print("gesendet:", kind, key)
if not TEST: json.dump(st, open(st_path, "w"), indent=1)
if not out: print("nichts Neues")
