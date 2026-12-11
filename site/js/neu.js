/* Block "Was ist neu": die letzten 5 Einträge aus neu.json plus Feed-Link. Nur eigene Datei, nichts Externes. */
(function(){
  var app=document.getElementById("app");if(!app)return;
  var EN=(document.documentElement.lang||"de")==="en";
  function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}
  function tag(s){var p=s.split("-");return EN?p[0]+"-"+p[1]+"-"+p[2]:p[2]+"."+p[1]+"."+p[0]}
  function ok(u){return /^https:\/\/3kings\.dev\//.test(u)}
  fetch("neu.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){
    var it=(d.items||[]).filter(function(i){return i&&i.date&&i.title&&ok(i.link)}).slice(0,5);
    if(!it.length||document.getElementById("neu"))return;
    var s=document.createElement("section");s.id="neu";s.className="panel";s.setAttribute("data-tab","heute");
    s.innerHTML='<h4>'+(EN?"What’s new":"Was ist neu")+'</h4><ul>'+it.map(function(i){
      return '<li><time datetime="'+esc(i.date)+'">'+tag(i.date)+'</time> <a href="'+esc(EN&&i.link_en&&ok(i.link_en)?i.link_en:i.link)+'">'+esc(EN&&i.title_en||i.title)+'</a><span>'+esc(EN&&i.text_en||i.text||"")+'</span></li>'}).join("")+
      '</ul><p><a href="feed.xml">'+(EN?"Feed (Atom)":"Feed abonnieren (Atom)")+'</a></p>';
    var f=app.querySelector("footer");if(f)app.insertBefore(s,f);else app.appendChild(s);
  }).catch(function(){});
})();
