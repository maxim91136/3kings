"""Baut site/feed.xml (Atom) aus site/neu.json. Kein Netz, keine Zeitstempel von heute:
Das Feld <updated> ist das Datum des neuesten Eintrags, damit der Lauf wiederholbar ist.
Neuer Eintrag: oben in site/neu.json einfügen, dann `python3 feed.py`."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

SITE = Path(__file__).resolve().parent / "site"
BASE = "https://3kings.dev/"


def baue(items):
    items = sorted(items, key=lambda i: i["date"], reverse=True)
    neu = items[0]["date"] if items else "1970-01-01"
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="de">',
           '<title>3Kings: Was ist neu</title>',
           f'<id>{BASE}</id>',
           f'<link rel="self" href="{BASE}feed.xml"/>',
           f'<link rel="alternate" href="{BASE}"/>',
           f'<updated>{neu}T00:00:00Z</updated>']
    for i in items:
        out += ['<entry>',
                f'<title>{escape(i["title"])}</title>',
                f'<id>{escape(i["link"])}#{i["date"]}</id>',
                f'<link href="{escape(i["link"])}"/>',
                f'<updated>{i["date"]}T00:00:00Z</updated>',
                f'<summary>{escape(i["text"])}</summary>',
                '</entry>']
    out.append('</feed>')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    data = json.loads((SITE / "neu.json").read_text(encoding="utf-8"))
    (SITE / "feed.xml").write_text(baue(data["items"]), encoding="utf-8")
