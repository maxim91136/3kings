/* Wer trug die Krone? Je Kalenderjahr seit 1975 der König mit der höchsten Jahresveränderung (kronen.json aus kronen.py, Regeln: Protokoll 2026-12-23). */
(function(){
  var app=document.getElementById("app");if(!app)return;
  var EN=(document.documentElement.lang||"de")==="en",T=function(d,e){return EN?e:d};
  var K=[["SPY","S&amp;P 500","#5B7FD0","spx"],["GLD","Gold","#D9A63B","gold"],["BTC","Bitcoin","#E8833A","btc"]];
  function pz(v){return(v<0?"−":"+")+(Math.abs(v)*100).toLocaleString(EN?"en-US":"de-DE",{minimumFractionDigits:1,maximumFractionDigits:1})+" %"}
  function sieger(z){var b=0;[1,2].forEach(function(i){if(z[i+1]!=null&&z[i+1]>z[b+1])b=i});return b}
  fetch("kronen.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){
    var J=d.jahre,F=d.vorlaeufig?J.slice(0,-1):J,s=F.map(sieger),best=[0,0],D=(d.mit_dividenden||[]).join(", ").replace(/, (\d+)$/,T(" und "," and ")+"$1")||T("keine weitere","no more"),von=0,wechsel=0;
    s.forEach(function(k,i){if(i&&k!==s[i-1]){von=i;wechsel++}if(i-von+1>best[0])best=[i-von+1,von]});
    var b=document.createElement("section");b.id="kronen";b.className="panel";b.setAttribute("data-tab","markt");
    var mz=Math.max.apply(null,K.map(function(k){return d.kronen[k[0]]}));
    b.innerHTML='<h4>'+T("Wer trug die Krone?","Who wore the crown?")+'</h4><p class="kr-f">'+T("Jedes Jahr trägt sie der König mit der höchsten Jahresveränderung, seit "+J[0][0]+".","Each year it goes to the king with the highest change over the year, since "+J[0][0]+".")+'</p>'
      +'<div class="kr-s">'+K.map(function(k){return '<div style="--c:'+k[2]+'"><img src="img/'+k[3]+'-k.webp" alt="" width="34" height="34"><span><b>'+d.kronen[k[0]]+'×</b> '+k[1]+(k[0]==="BTC"?T(" (seit 2013)"," (since 2013)"):"")+'<i style="width:'+d.kronen[k[0]]/mz*100+'%"></i></span></div>'}).join("")+'</div>'
      +'<div class="kr-g">'+J.map(function(z,i){var k=K[sieger(z)],o=i>=F.length;return '<button type="button" data-i="'+i+'"'+(i?"":' style="grid-column-start:'+(z[0]%10+1)+'"')+' class="'+k[3]+(o?" offen":"")+'" aria-label="'+z[0]+": "+k[1]+(o?T(", vorläufig",", provisional"):"")+'"><img src="img/'+k[3]+'-k.webp" alt="" loading="lazy" width="30" height="30"><span>'+String(z[0]).slice(2)+'</span></button>'}).join("")+'</div>'
      +'<div class="kr-d" aria-live="polite"></div>'
      +'<p class="mute">'+T("Längste Herrschaft: "+K[s[best[1]]][1]+", "+best[0]+" Jahre ("+F[best[1]][0]+" bis "+F[best[1]+best[0]-1][0]+"). Die Krone wechselte "+wechsel+"-mal. In Dollar, S&amp;P 500 ohne Dividenden; mit Dividenden bekäme er auch "+D+". Rückblick, keine Anlageberatung.",
        "Longest reign: "+K[s[best[1]]][1]+", "+best[0]+" years ("+F[best[1]][0]+" to "+F[best[1]+best[0]-1][0]+"). The crown changed hands "+wechsel+" times. In dollars, S&amp;P 500 without dividends; with dividends it would also get "+D+". A look back, not investment advice.")+'</p>';
    function zeig(i){var z=J[i];[].forEach.call(b.querySelectorAll(".kr-g button"),function(x,n){x.setAttribute("aria-pressed",String(n===i))});
      b.querySelector(".kr-d").innerHTML='<b>'+z[0]+(i>=F.length?T(" (läuft noch)"," (still running)"):"")+'</b>'+K.map(function(k,n){return z[n+1]==null?"":'<span style="--c:'+k[2]+'"'+(n===sieger(z)?' class="s"':"")+'>'+k[1]+' <b>'+pz(z[n+1])+'</b></span>'}).join("")}
    b.querySelector(".kr-g").addEventListener("click",function(ev){var x=ev.target.closest("button");if(x)zeig(+x.getAttribute("data-i"))});
    zeig(J.length-1);
    function setzen(){var r=app.querySelector(".top>.colR");if(r)r.appendChild(b);return !!r}
    if(!setzen()){var mo=new MutationObserver(function(){if(setzen())mo.disconnect()});mo.observe(app,{childList:true})}
  }).catch(function(){});
})();
