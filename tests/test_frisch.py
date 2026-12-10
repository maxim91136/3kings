"""Herunterziehen zum Aktualisieren (site/frisch.js): nur in der Home-Bildschirm-App.

Das Skript läuft hier in Node mit Attrappen für Fenster und Seite, ohne Netz.
"""
import json
import re
import subprocess
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"

RUNNER = r"""
const vm = require('vm'), fs = require('fs');
const [file, standalone, ypfade] = [process.argv[1], process.argv[2] === '1', JSON.parse(process.argv[3])];
const ls = {}; let reloads = 0, fetches = 0;
const el = () => ({ style: { setProperty() {} }, classList: { add() {}, remove() {}, toggle() {} },
  setAttribute() {}, querySelector: () => el(), appendChild() {}, set innerHTML(v) {} });
const doc = { documentElement: { lang: 'de' }, hidden: false, head: el(), body: el(), createElement: el,
  addEventListener: (n, f) => { (ls[n] = ls[n] || []).push(f); } };
const win = { navigator: { standalone }, matchMedia: () => ({ matches: false }), scrollY: 0,
  location: { pathname: '/', reload() { reloads++; } }, document: doc,
  fetch: () => { fetches++; return Promise.resolve({ ok: true, headers: { get: () => 'x' } }); } };
win.window = win;
vm.runInNewContext(fs.readFileSync(file, 'utf8'), Object.assign(win, { document: doc, navigator: win.navigator, location: win.location, fetch: win.fetch }));
const fire = (n, e) => (ls[n] || []).forEach(f => f(e));
const t = (x, y) => ({ touches: [{ clientX: x, clientY: y }], target: { closest: () => null } });
if (ypfade.length) {
  fire('touchstart', t(100, ypfade[0]));
  ypfade.slice(1).forEach(y => fire('touchmove', t(100, y)));
  fire('touchend', {});
}
console.log(JSON.stringify({ listeners: Object.keys(ls).length, reloads, fetches }));
"""


def lauf(standalone, pfad):
    out = subprocess.run(["node", "-e", RUNNER, str(SITE / "frisch.js"), "1" if standalone else "0", json.dumps(pfad)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


class Frisch(unittest.TestCase):
    def test_im_browser_passiert_nichts(self):
        r = lauf(False, [0, 100, 300])
        self.assertEqual(r, {"listeners": 0, "reloads": 0, "fetches": 0})

    def test_standalone_ziehen_ueber_schwelle_laedt_neu(self):
        r = lauf(True, [0, 100, 200, 300])  # 300 * 0.55 = 165 >= 80
        self.assertEqual(r["reloads"], 1)

    def test_standalone_kurzes_ziehen_laedt_nicht(self):
        r = lauf(True, [0, 40, 100])  # 100 * 0.55 = 55 < 80
        self.assertEqual(r["reloads"], 0)

    def test_standalone_ohne_ziehen_kein_neuladen(self):
        self.assertEqual(lauf(True, [])["reloads"], 0)
        self.assertGreater(lauf(True, [])["listeners"], 0)

    def test_seiten_laden_das_skript_ohne_inline(self):
        for f in ("index", "archiv", "protokoll", "regeln"):
            html = (SITE / f"{f}.html").read_text(encoding="utf-8")
            self.assertRegex(html, r'<script src="frisch\.js" defer></script>')
        self.assertTrue((SITE / "frisch.css").exists())

    def test_keine_fremden_ziele_und_kein_tracking(self):
        js = (SITE / "frisch.js").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"https?://|sendBeacon|XMLHttpRequest|localStorage|cookie", js))

    def test_sina_name_enthaelt_sichtbaren_text(self):
        js = (SITE / "js" / "index-11.js").read_text(encoding="utf-8")
        self.assertIn('setAttribute("aria-label",t?nm+": "+t:nm)', js)


if __name__ == "__main__":
    unittest.main()
