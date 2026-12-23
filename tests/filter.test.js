/* Der Filter blendet Zeilen aus Berichten aus (einzelne Aktien, eingezahlte Beträge, Kaufsätze).
   Er muss auf Deutsch und Englisch dieselben Zeilen treffen, sonst steht im Englischen, was im Deutschen fehlt. */
const test = require("node:test"), assert = require("node:assert"), fs = require("node:fs"), path = require("node:path");
const site = path.join(__dirname, "..", "site");

for (const datei of ["index-1.js", "archiv-1.js"])
  test(`${datei}: Berichtsfilter trifft Deutsch und Englisch gleich`, () => {
    const js = fs.readFileSync(path.join(site, "js", datei), "utf8");
    const muster = new RegExp(js.match(/OKL=l=>!\/(.+?)\/\.test\(String\(l\)\)/)[1]);
    for (const b of JSON.parse(fs.readFileSync(path.join(site, "reports.json"), "utf8")).items) {
      const weg = z => z.map((l, i) => muster.test(l) ? i : -1).filter(i => i >= 0);
      assert.deepStrictEqual(weg(b.lines), weg(b.lines_en));
    }
  });
