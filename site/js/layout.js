/* Layout: ordnet die Blöcke zu zwei Spalten (Desktop). Auf dem Handy bestimmt layout.css die Reihenfolge. Läuft nach dem Aufbau der Seite. */
(function(){
  var app=document.getElementById("app"),g=function(i){return document.getElementById(i)};
  if(!app)return;
  function bau(){
  if(!g("news")||!g("hero")||document.querySelector(".top"))return false;
  var top=document.createElement("div"),L=document.createElement("div"),R=document.createElement("div");
  top.className="top";L.className="colL";R.className="colR";
  g("news").parentNode.insertBefore(top,g("news"));
  ["hero","cards","cardnote","glance"].forEach(function(i){if(g(i))L.appendChild(g(i))});
  ["cal","calc","news"].forEach(function(i){if(g(i))R.appendChild(g(i))});
  top.appendChild(L);top.appendChild(R);
  var gd=app.querySelector("details.more"),tc=app.querySelector(".tagcol");if(gd){gd.classList.add("guide");if(tc)tc.appendChild(gd)}
  return true;}
  if(bau())return;
  var mo=new MutationObserver(function(){if(bau())mo.disconnect()});
  mo.observe(app,{childList:true});
})();
