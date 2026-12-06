/* Frisch halten, nur in der Home-Bildschirm-App (iOS/Android ohne Browserleiste).
   1. Kehrt man nach mindestens 30 Sekunden zurück, prüft die Seite leise per HEAD, ob es eine
      neue Fassung gibt (ETag/Last-Modified), und lädt dann neu.
   2. Ganz oben nach unten ziehen lädt neu, wie in einer normalen App.
   Im normalen Browser tut die Datei nichts. Kein Tracking, nur Anfragen an die eigene Seite. */
(function () {
  "use strict";
  var app = window.navigator.standalone === true ||
    (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches);
  if (!app) return;

  var de = (document.documentElement.lang || "de").indexOf("de") === 0;
  var stand = null, weg = 0;

  function kennung() {
    return fetch(location.pathname, { method: "HEAD", cache: "no-store" }).then(function (r) {
      return r.ok ? (r.headers.get("etag") || r.headers.get("last-modified") || "") : null;
    }).catch(function () { return null; });
  }
  kennung().then(function (k) { stand = k; });

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { weg = Date.now(); return; }
    if (!weg || Date.now() - weg < 30000) return;
    kennung().then(function (k) {
      if (k && stand && k !== stand) location.reload();
      else if (k) stand = k;
    });
  });

  /* Herunterziehen */
  var SCHWELLE = 80, y0 = null, x0 = 0, zug = 0;
  var kreis = document.createElement("div");
  kreis.className = "frisch";
  kreis.setAttribute("role", "status");
  kreis.setAttribute("aria-live", "polite");
  kreis.innerHTML = '<span class="frisch-ring" aria-hidden="true"></span><span class="frisch-text"></span>';
  var text = kreis.querySelector(".frisch-text");
  var css = document.createElement("link");
  css.rel = "stylesheet"; css.href = "/frisch.css";
  document.head.appendChild(css);
  document.body.appendChild(kreis);

  function zeigen(px) {
    kreis.style.setProperty("--zug", Math.min(px, SCHWELLE * 1.4) + "px");
    kreis.classList.toggle("bereit", px >= SCHWELLE);
    text.textContent = px >= SCHWELLE ? (de ? "Loslassen zum Aktualisieren" : "Release to refresh")
                                      : (de ? "Zum Aktualisieren ziehen" : "Pull to refresh");
  }
  function sperrig(el) {
    /* Felder, waagerecht scrollbare Bereiche und Markiertes behalten ihre eigene Geste */
    return el && el.closest && el.closest("input, textarea, select, .ftabs, table.pf, [data-keinzug]");
  }

  document.addEventListener("touchstart", function (e) {
    if (window.scrollY > 0 || e.touches.length !== 1 || sperrig(e.target)) { y0 = null; return; }
    y0 = e.touches[0].clientY; x0 = e.touches[0].clientX; zug = 0;
  }, { passive: true });

  document.addEventListener("touchmove", function (e) {
    if (y0 === null) return;
    if (Math.abs(e.touches[0].clientX - x0) > Math.abs(e.touches[0].clientY - y0)) { y0 = null; zug = 0; kreis.classList.remove("sichtbar", "bereit"); return; }
    zug = (e.touches[0].clientY - y0) * 0.55;
    if (zug <= 4 || window.scrollY > 0) { kreis.classList.remove("sichtbar"); return; }
    kreis.classList.add("sichtbar");
    zeigen(zug);
  }, { passive: true });

  document.addEventListener("touchcancel", function () {
    y0 = null; zug = 0; kreis.classList.remove("sichtbar", "bereit");
  }, { passive: true });

  document.addEventListener("touchend", function () {
    if (y0 === null) return;
    y0 = null;
    if (zug >= SCHWELLE) {
      kreis.classList.add("laedt");
      text.textContent = de ? "Wird aktualisiert …" : "Refreshing …";
      location.reload();
    } else {
      kreis.classList.remove("sichtbar", "bereit");
    }
    zug = 0;
  }, { passive: true });
})();
