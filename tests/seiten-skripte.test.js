// Rauchtest der Browser-Skripte unter site/: Jede Seite lädt ihre Skripte in der Reihenfolge des HTML in einen leeren Kontext
// mit einem nachgebauten Dokument (ohne Netz, ohne Browser). Abrufe werden aus den Dateien unter site/ beantwortet,
// danach laufen die angemeldeten Ereignisse und Zeitgeber einmal. Geprüft wird:
//  - jedes Skript lässt sich laden (keine Syntaxfehler),
//  - jeder Abruf zeigt auf eine Datei, die es unter site/ gibt (keine toten Adressen),
//  - kein Skript schreibt auf Adressen außerhalb der Seite (keine fremden Abrufe).
const test = require("node:test");
const assert = require("node:assert");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

const SITE = path.resolve(__dirname, "..", "site");
const SEITEN = ["index.html", "archiv.html", "protokoll.html", "regeln.html"];
// Das Archiv fragt Monatsdateien an, die es erst gibt, wenn der Monat archiviert wurde; fehlt eine, zeigt die Seite sie einfach nicht (get() fängt 404).
const OPTIONAL = /^archive\/(news|shadow)-\d{4}-\d{2}\.json$/;
const OHNE_ELTERN = new Set(["firstChild", "lastChild", "firstElementChild", "lastElementChild", "nextSibling", "nextElementSibling",
  "previousSibling", "previousElementSibling", "offsetParent", "nextNode"]);
const TEXTE = new Set(["textContent", "innerHTML", "innerText", "value", "className", "id", "href", "src", "title", "name", "type", "outerHTML", "alt", "placeholder"]);
const LISTEN = new Set(["children", "childNodes", "attributes"]);
const SUCHEN = new Set(["querySelectorAll", "getElementsByClassName", "getElementsByTagName", "getElementsByName"]);

function attrappe(tiefe, handler) {
  const speicher = {}, zaehler = {};
  const ziel = function () {};
  const p = new Proxy(ziel, {
    get(_t, k) {
      if (k === Symbol.toPrimitive) return () => "";
      if (typeof k === "symbol") return k === Symbol.iterator ? function* () {} : undefined;
      if (k in speicher) return speicher[k];
      if (k === "then") return undefined;
      if (k === "length") return 0;
      if (k === "nodeType") return 1;
      if (k === "firstChild" || k === "lastChild") {  // zweimal ein Kind, dann keines: Schleifen „solange ein Kind da ist“ enden
        zaehler[k] = (zaehler[k] || 0) + 1;
        return zaehler[k] <= 2 ? attrappe(tiefe + 1, handler) : null;
      }
      if (OHNE_ELTERN.has(k)) return null;
      if (k === "parentNode" || k === "parentElement") return tiefe < 3 ? attrappe(tiefe + 1, handler) : null;
      if (TEXTE.has(k)) return "";
      if (LISTEN.has(k)) return [];
      if (SUCHEN.has(k)) return () => [attrappe(tiefe + 1, handler)];
      if (k === "addEventListener") return (_art, cb) => { if (typeof cb === "function") handler.push(cb); };
      if (k === "dataset") return new Proxy({}, { get: (_o, d) => (typeof d === "string" ? "BTC" : undefined) });
      if (k === "getAttribute") return () => null;
      if (k === "hasAttribute" || k === "contains" || k === "matches") return () => false;
      return attrappe(tiefe + 1, handler);
    },
    set(_t, k, v) { speicher[k] = v; return true; },
    has() { return true; },
    apply() { return attrappe(tiefe + 1, handler); },
    construct() { return attrappe(tiefe + 1, handler); },
  });
  return p;
}

function seite(html) {
  const text = fs.readFileSync(path.join(SITE, html), "utf8");
  const skripte = [...text.matchAll(/<script[^>]*\ssrc="([^"#?]+\.js)"/g)].map((m) => m[1]).filter((s) => !/^https?:/.test(s));
  const aufrufe = [], abrufe = [], fremd = [], zeitgeber = [], handler = [];
  const fenster = {};
  const dok = attrappe(0, handler);
  const speicher = { getItem: () => null, setItem() {}, removeItem() {} };
  Object.assign(fenster, {
    document: dok, location: { search: "", hash: "", href: "https://3kings.dev/", pathname: "/", hostname: "3kings.dev", origin: "https://3kings.dev" },
    navigator: { language: "de-DE", userAgent: "test", standalone: false, clipboard: attrappe(1, handler) },
    localStorage: speicher, sessionStorage: speicher, history: attrappe(1, handler), screen: { width: 390, height: 800 },
    innerWidth: 390, innerHeight: 800, devicePixelRatio: 1, scrollY: 0, scrollX: 0,
    matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener: (_a, cb) => { if (typeof cb === "function") handler.push(cb); },
    removeEventListener() {}, scrollTo() {}, scroll() {}, open() {}, print() {}, getComputedStyle: () => attrappe(1, handler),
    requestAnimationFrame: (cb) => { zeitgeber.push(cb); return zeitgeber.length; }, cancelAnimationFrame() {},
    setTimeout: (cb) => { if (typeof cb === "function") zeitgeber.push(cb); return zeitgeber.length; }, clearTimeout() {},
    setInterval: (cb) => { if (typeof cb === "function") zeitgeber.push(cb); return zeitgeber.length; }, clearInterval() {},
    IntersectionObserver: class { observe() {} unobserve() {} disconnect() {} },
    ResizeObserver: class { observe() {} unobserve() {} disconnect() {} },
    MutationObserver: class { observe() {} disconnect() {} },
    CustomEvent: class { constructor(a, b) { this.type = a; this.detail = b && b.detail; } },
    Event: class { constructor(a) { this.type = a; } },
    Image: class {}, URL, URLSearchParams, TextEncoder, TextDecoder, console: { log() {}, warn() {}, error() {} },
    fetch: async (adresse) => {
      const a = String(adresse);
      if (/^[a-z]+:/i.test(a) || a.startsWith("//")) { fremd.push(a); throw new Error("fremd"); }
      const rel = a.split(/[?#]/)[0].replace(/^\//, "");
      const datei = path.join(SITE, rel);
      abrufe.push(rel);
      if (!datei.startsWith(SITE) || !fs.existsSync(datei) || !fs.statSync(datei).isFile()) return { ok: false, status: 404, json: async () => { throw new Error("404"); }, text: async () => "" };
      const t = fs.readFileSync(datei, "utf8");
      return { ok: true, status: 200, json: async () => JSON.parse(t), text: async () => t, headers: { get: () => null } };
    },
  });
  fenster.window = fenster; fenster.self = fenster; fenster.globalThis = fenster; fenster.top = fenster; fenster.parent = fenster;
  const ctx = vm.createContext(fenster);
  const fehler = [];
  for (const s of skripte) {
    const datei = path.join(SITE, s);
    const quelle = fs.readFileSync(datei, "utf8");
    try {
      new vm.Script(quelle, { filename: pathToFileURL(datei).href }).runInContext(ctx, { timeout: 3000 });
      aufrufe.push(s);
    } catch (e) { fehler.push([s, e]); if (process.env.DBG) console.error("LOAD", s, String(e.stack).split("\n").slice(0,3).join(" | ")); }
  }
  return { skripte, ctx, fehler, abrufe, fremd, zeitgeber, handler };
}

async function ablaufen(s) {
  for (let runde = 0; runde < 4; runde++) {
    await new Promise((r) => setImmediate(r));
    const dran = [...s.zeitgeber.splice(0), ...s.handler.splice(0)];
    for (const cb of dran) {
      try { cb(attrappe(1, [])); } catch (_e) { if (process.env.DBG) console.error("CB", String(_e.stack).split("\n").slice(0,3).join(" | ")); }
    }
  }
  await new Promise((r) => setImmediate(r));
}

for (const html of SEITEN) {
  test(`${html}: Skripte laden und laufen im nachgebauten Dokument`, async () => {
    const s = seite(html);
    assert.ok(s.skripte.length > 0, "keine Skripte gefunden");
    for (const [name, e] of s.fehler) assert.ok(!(e instanceof SyntaxError) && e.name !== "SyntaxError", `${name}: ${e}`);
    await ablaufen(s);
    assert.deepEqual(s.fremd, [], "Abruf fremder Adressen");
    const tot = [...new Set(s.abrufe)].filter((r) => !fs.existsSync(path.join(SITE, r)) && !OPTIONAL.test(r));
    assert.deepEqual(tot, [], "Abruf zeigt auf fehlende Datei");
  });
}

test("alle Skripte unter site/ gehören zu einer Seite", () => {
  const eingebunden = new Set();
  for (const f of fs.readdirSync(SITE).filter((n) => n.endsWith(".html"))) {
    for (const m of fs.readFileSync(path.join(SITE, f), "utf8").matchAll(/<script[^>]*\ssrc="([^"#?]+\.js)"/g)) eingebunden.add(m[1]);
  }
  const alle = [...fs.readdirSync(SITE).filter((n) => n.endsWith(".js")), ...fs.readdirSync(path.join(SITE, "js")).map((n) => "js/" + n)];
  assert.deepEqual(alle.filter((n) => !eingebunden.has(n)), []);
});

test("protokoll: Zahlen bekommen im Deutschen ein Komma, Tagesdaten und Tausender bleiben", () => {
  const quelle = fs.readFileSync(path.join(SITE, "js", "protokoll-1.js"), "utf8");
  const inl = vm.runInNewContext("const EN=false,esc=(s)=>s;" + quelle.match(/const inl=[\s\S]*?;\n/)[0] + "inl");
  for (const [ein, aus] of [["bis 2026-12-09.", "bis 09.12.2026."], ["Sharpe 1.25, Stand 21.12.", "Sharpe 1,25, Stand 21.12."], ["seit 17.11.2026", "seit 17.11.2026"],
    ["27.499 € bei 13.9 %", "27.499 € bei 13,9 %"], ["14. und 15.12.) 1.018", "14. und 15.12.) 1,018"]]) assert.strictEqual(inl(ein), aus);
});
