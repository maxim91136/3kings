/* Layout: ordnet die Blöcke zu zwei Spalten (Desktop). Auf dem Handy bestimmt layout.css die Reihenfolge. Läuft nach dem Aufbau der Seite. */
(function(){
  var app=document.getElementById("app"),g=function(i){return document.getElementById(i)};
  if(!app)return;

  var EN=(document.documentElement.lang||"de")==="en"||/[?&]lang=en/.test(location.search),T=function(d,e){return EN?e:d};
  function mk(tag,cls,html){var e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;return e}
  function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}
  /* Siegel als kleines Symbol plus Status-Punkt */
  /* Wachssiegel nach Stand der Akte: laufend (blau), offen (violett), aufgeklärt (gold), eingestellt (grau); sonst bleibt der einfache Kreis */
  var STAND={"#3e5c9a":"s-laufend","#7b4bb8":"s-offen","#d9a63b":"s-aufgeklaert","#6b7080":"s-eingestellt","#2e8c62":"s-rueckblick"};
  function siegel(hex){return STAND[String(hex||"").trim().toLowerCase()]||""}
  function zeile(d){
    var sm=d.querySelector("summary");if(!sm||sm.querySelector(".ic"))return;
    var pg=sm.querySelector("svg.sealk polygon"),tx=sm.querySelectorAll("svg.sealk text"),col=pg?pg.getAttribute("fill"):"#2e8c62",
        gl=tx[0]?tx[0].textContent:"▤",lab=tx[1]?tx[1].textContent.toLowerCase():"";
    var ic=mk("span","ic");ic.textContent=gl;ic.style.setProperty("--st",col);
    var sg=siegel(col);if(sg){ic.textContent="";ic.className="ic sg "+sg}
    sm.insertBefore(ic,sm.firstChild);
    var dot=mk("i","dot");dot.style.background=col;dot.title=lab;dot.setAttribute("aria-label",lab);
    var nm=mk("span","nm");while(ic.nextSibling){if(ic.nextSibling.nodeName&&ic.nextSibling.nodeName.toLowerCase()==="svg"){sm.removeChild(ic.nextSibling);continue}nm.appendChild(ic.nextSibling)}
    sm.appendChild(nm);sm.appendChild(dot);
    d.classList.add("zl");d.classList.remove("big");
  }
  /* Legende im Fragen-Kasten: nur die Zeichen, die dort vorkommen */
  function legende(box){
    if(!box||box.querySelector(".seals"))return;
    var L=mk("div","seals fl");
    L.innerHTML='<span><i class="sl r"></i>'+T("Rückblick-Test: mit vergangenen Daten gerechnet","Look-back test: computed on past data")+'</span><span><i class="sl o"></i>'+T("Fall offen: zusätzlich läuft ein Test nach vorn","Case open: a forward test is also running")+'</span>';
    box.appendChild(L);
  }
  /* Fragen: ein Kasten mit drei Reitern */
  function fragen(){
    var a=g("g-bel"),z=g("g-exp");if(!a||!z||g("fbox"))return;
    var kurz=[T("Maßstab","Benchmark"),T("Gold & Bitcoin","Gold & Bitcoin"),T("Zeitpunkt","Timing")],grp=[],cur=null,n=a;
    var nodes=[];while(n&&n!==z){nodes.push(n);n=n.nextElementSibling}
    nodes.forEach(function(x){if(x.classList.contains("grp-h")){cur={t:x.textContent.trim(),d:[]};grp.push(cur)}else if(cur&&x.tagName==="DETAILS")cur.d.push(x)});
    if(grp.length<2)return;
    var box=mk("section","fbox panel");box.id="fbox";
    var bar=mk("div","ftabs");bar.setAttribute("role","tablist");
    box.appendChild(mk("h4",null,T("Fragen und Antworten","Questions and answers")));box.appendChild(bar);
    grp.forEach(function(G,i){
      var b=mk("button","ft",esc(kurz[i]||G.t));b.type="button";b.setAttribute("role","tab");b.setAttribute("aria-selected",i===0?"true":"false");b.tabIndex=i===0?0:-1;b.id="ft"+i;b.setAttribute("aria-controls","fp"+i);b.dataset.p=i;bar.appendChild(b);
      var p=mk("div","fp");p.setAttribute("role","tabpanel");p.id="fp"+i;p.setAttribute("aria-labelledby","ft"+i);if(i!==0)p.hidden=true;p.appendChild(mk("div","fh",esc(G.t)));
      G.d.forEach(function(d){zeile(d);p.appendChild(d)});box.appendChild(p)});
    bar.addEventListener("click",function(ev){var b=ev.target.closest(".ft");if(!b)return;
      [].forEach.call(bar.children,function(x){x.setAttribute("aria-selected",x===b?"true":"false");x.tabIndex=x===b?0:-1});
      [].forEach.call(box.querySelectorAll(".fp"),function(p,i){p.hidden=String(i)!==b.dataset.p})});
    bar.addEventListener("keydown",function(ev){var d=ev.key==="ArrowRight"?1:ev.key==="ArrowLeft"?-1:0;if(!d)return;
      var B=[].slice.call(bar.children),b=B[(B.indexOf(document.activeElement)+d+B.length)%B.length];b.click();b.focus()});
    legende(box);
    a.parentNode.insertBefore(box,a);
    nodes.forEach(function(x){if(x.classList.contains("grp-h")&&x.parentNode)x.parentNode.removeChild(x)});
  }
  /* Kron-Akten: schlanke Liste */
  function akten(){
    var z=g("g-exp");if(!z||g("alist"))return;
    var L=mk("div","alist panel");L.id="alist";var n=z.nextElementSibling,mv=[];
    while(n){if(n.tagName==="DETAILS"&&n.id&&/^d-/.test(n.id))mv.push(n);else if(n.tagName==="FOOTER")break;n=n.nextElementSibling}
    if(!mv.length)return;
    mv[0].parentNode.insertBefore(L,mv[0]);mv.forEach(function(d){zeile(d);L.appendChild(d)});
  }
  /* Karte: Kronjuwelen gegen S&P 500 */
  function kron(){
    if(g("kc")||!g("cardnote"))return;
    Promise.all([fetch("watch.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}),fetch("calendar.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():null}).catch(function(){return null})]).then(function(R){
      var w=R[0],cal=R[1],e=w&&w.elite,sh=e&&e.shadow;if(!sh||!sh.lump||!sh.lump.length||g("kc"))return;
      var DS=EN?".":",",pc=function(v){var x=(v-1)*100;return(x>=0?"+":"−")+Math.abs(x).toFixed(1).replace(".",DS)+" %"};
      var fd=function(s){var p=s.split("-");return EN?new Date(+p[0],+p[1]-1,+p[2]).toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"}):p[2]+"."+p[1]+"."+p[0]};
      var L=sh.lump[sh.lump.length-1],S=(sh.rows&&sh.rows.length)?sh.rows[sh.rows.length-1]:null,nx=null;
      if(cal&&cal.items){nx=cal.items.filter(function(i){return /Saisonpr|Season review/.test(i.de+i.en)&&i.date>=(cal.today||"")})[0]}
      var dl=e.check&&e.check.season?e.check.season.days_left:null;
      var col=function(t,a,b,sub){return '<div class="kc-k"><h5>'+t+'</h5><div class="kc-z"><span class="kc-a"><b>'+pc(a)+'</b><small>'+T("Kronjuwelen","Crown Jewels")+'</small></span><span class="kc-s"><b>'+pc(b)+'</b><small>S&amp;P 500</small></span></div>'+(sub?'<div class="mute">'+sub+'</div>':"")+'</div>'};
      var c=mk("section","kc panel");c.id="kc";
      c.innerHTML='<div class="kc-h"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12l4 6-10 12L2 9z M2 9h20 M9 3l3 6 3-6 M7.5 9 12 21l4.5-12" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg><h4>'+T("Dreier-Kronjuwelen-Index gegen S&amp;P 500","Dreier Crown Jewels Index vs S&amp;P 500")+'</h4><span class="kc-t">'+T("Experiment","Experiment")+'</span></div>'
        +'<div class="mute kc-m">'+T("Nach festen Regeln · Vorwärtstest seit "+fd(sh.start)+" · Stand "+fd(L.date)+" · "+e.n+" Aktien, gleich gewichtet","Under fixed rules · forward test since "+fd(sh.start)+" · as of "+fd(L.date)+" · "+e.n+" stocks, equally weighted")+'</div>'
        +'<div class="kc-g">'+col(T("Einmalanlage","Lump sum"),L.elite,L.spy,"")+(S?col(T("Sparplan","Savings plan"),S.elite,S.spy,T("Wert je eingezahltem Euro","value per euro paid in")):"")+'</div>'
        +'<div class="kc-f"><span>'+'<a href="#offenlegung" class="offl">'+T("Offenlegung","Disclosure")+'</a> · '+T("Nächster Prüftermin","Next review")+': <b>'+(nx?(nx.approx?T("ca. ","approx. "):"")+fd(nx.date):"–")+'</b>'+(dl!=null?" ("+T("in "+dl+" Handelstagen","in "+dl+" trading days")+")":"")+'</span><a href="#d-jewels" class="kc-link">'+T("Zur Akte","Open file")+' →</a></div>'
        +'<div class="mute kc-w">'+T("Experiment: Beobachtung ohne Kapitaleinsatz, die Auswahl wurde vorab festgelegt. Noch zu kurz für ein Urteil. Vergangenheit ist kein Versprechen. Keine Anlageberatung.","Experiment: observation without capital, selection fixed in advance. Far too short for a verdict. Past results are no promise. Not investment advice.")+'</div>';
      var cn=g("cardnote");cn.parentNode.insertBefore(c,cn.nextSibling);
      c.querySelector(".kc-link").addEventListener("click",function(ev){ev.preventDefault();var d=g("d-jewels");if(d){d.open=true;d.scrollIntoView({behavior:"smooth",block:"start"})}});
    }).catch(function(){});
  }
  function bau(){
  if(!g("news")||!g("hero")||document.querySelector(".top"))return false;
  var top=document.createElement("div"),L=document.createElement("div"),R=document.createElement("div");
  top.className="top";L.className="colL";R.className="colR";
  g("news").parentNode.insertBefore(top,g("news"));
  ["hero","cards","cardnote","glance"].forEach(function(i){if(g(i))L.appendChild(g(i))});
  ["cal","calc","news","pl","reports"].forEach(function(i){if(g(i))R.appendChild(g(i))});
  top.appendChild(L);top.appendChild(R);
  fragen();akten();kron();
  var gd=app.querySelector("details.more"),tc=app.querySelector(".tagcol");if(gd){gd.classList.add("guide");if(tc)tc.appendChild(gd)}
  return true;}
  /* #39: Marktlage und Bitcoin-Check kompakter */
  function kompakt(){
    var gg=document.querySelectorAll("#glance .gg>.gt");
    gg.forEach(function(t){var sp=t.querySelector("span");if(sp&&/^(S&P 500|Bitcoin|Gold (je|per) .*)$/.test(sp.textContent.trim()))t.classList.add("dup")});
    var s=g("pl");if(!s)return false;var m=s.querySelector(":scope>.mute");
    if(m){var d=mk("details","more plx"),sm=mk("summary",null,T("Erklärung und Prüfregel","How it works and the rule"));d.appendChild(sm);s.insertBefore(d,m);d.appendChild(m)}
    return !!s.querySelector(".plx")&&gg.length>0;
  }
  var ko=new MutationObserver(function(){if(kompakt())ko.disconnect()});
  ko.observe(app,{childList:true,subtree:true});kompakt();
  /* zuletzt: waren die Daten schneller als dieses Skript, steht die Seite schon und es ist nichts abzuwarten */
  if(bau())return;
  var mo=new MutationObserver(function(){if(bau())mo.disconnect()});
  mo.observe(app,{childList:true});
})();
