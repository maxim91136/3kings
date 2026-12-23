/* Zeitmaschine (Regeln: Protokoll 2026-12-23): sofort einsteigen oder auf X % unter dem Hoch warten, S&P 500 seit 12/1927.
   Jeder Einstiegsmonat ist ein Stich im Wandteppich. Gerechnet wird hier im Browser aus spx_long.json; Gegenrechnung: zeitmaschine.py. */
/* p: Monatsschlüsse, x: Marke (0.2 = 20 % unter dem Hoch), n: Frist in Monaten. Je Monat {s: sofort, w: warten, k: Kaufmonat oder -1}; null = Frist noch nicht um */
function zeitmaschine(p,x,n){
  var hoch=[],kauf=[],m=0,nx=-1,i;
  for(i=0;i<p.length;i++){m=Math.max(m,p[i]);hoch.push(m)}
  for(i=p.length-1;i>=0;i--){if(p[i]<=hoch[i]*(1-x))nx=i;kauf[i]=nx}
  return p.map(function(v,j){var e=j+n,k=kauf[j];if(e>=p.length)return null;if(k<0||k>e)return{s:p[e]/v,w:1,k:-1};return{s:p[e]/v,w:p[e]/p[k],k:k}});
}
(function(){
  var app=document.getElementById("app");if(!app)return;
  var EN=(document.documentElement.lang||"de")==="en",T=function(d,e){return EN?e:d};
  var GOLD="#D9A63B",LILA="#A578E8",GRAU="#4B4B57";
  var MON=T("Januar Februar März April Mai Juni Juli August September Oktober November Dezember","January February March April May June July August September October November December").split(" ");
  var R,P,E,x=20,j=20,i0=0,box,cv,LOC=EN?"en-US":"de-DE";
  var ORTE=[["1929-08",T("Vor dem Crash 1929","Before the 1929 crash")],["1955-01",T("Im Aufschwung der 50er","In the 1950s upswing")],["1972-12",T("Vor der Ölkrise 1973","Before the 1973 oil crisis")],["1987-08",T("Vor dem Oktober 1987","Before October 1987")],["2000-08",T("Am Dotcom-Hoch 2000","At the 2000 dotcom high")]];
  function q(s){return box.querySelector(s)}
  function monat(i){var a=R[i][0].split("-");return MON[+a[1]-1]+" "+a[0]}
  function geld(v){return Math.round(v*1000).toLocaleString(LOC)}
  function dauer(n){var a=Math.floor(n/12),b=n%12,o=[];if(a)o.push(a+" "+(EN?(a===1?"year":"years"):(a===1?"Jahr":"Jahre")));if(b)o.push(b+" "+(EN?(b===1?"month":"months"):(b===1?"Monat":"Monate")));return o.join(T(" und "," and "))}
  function wer(r){return r.k>=0&&r.w===r.s?"g":r.s>r.w?"s":"w"}
  function wahl(id,werte,akt,txt,name){return '<div class="zm-seg" role="group" aria-label="'+name+'" id="'+id+'"><span>'+name+'</span>'+werte.map(function(v){return '<button type="button" data-v="'+v+'" aria-pressed="'+(v===akt)+'">'+txt(v)+'</button>'}).join("")+'</div>'}
  function geruest(){
    box=document.createElement("section");box.id="zm";box.className="panel";box.setAttribute("data-tab","heute");box.setAttribute("aria-labelledby","zm-h");
    box.innerHTML='<div class="zm-k"><div><h2 id="zm-h">'+T("Zeitmaschine","Time machine")+'</h2><p class="zm-f">'+T("Sofort einsteigen oder auf den Absturz warten? Einen Monat seit 1928 aussuchen und nachsehen.","Invest at once or wait for the crash? Pick a month since 1928 and find out.")+'</p></div>'
      +'<div class="zm-s">'+wahl("zm-x",[10,20,30],x,function(v){return "−"+v+" %"},T("Warten auf","Wait for"))+wahl("zm-j",[10,20,30],j,function(v){return v+T(" Jahre"," years")},T("Bilanz nach","Result after"))+'</div></div>'
      +'<div class="zm-t"><canvas aria-hidden="true"></canvas><div class="zm-a" aria-hidden="true"></div></div>'
      +'<input type="range" id="zm-r" min="0" step="1" aria-label="'+T("Einstiegsmonat","Entry month")+'">'
      +'<div class="chl zm-l"><span style="--c:'+GOLD+'"><i></i>'+T("sofort lag vorn","at once was ahead")+' <b></b></span><span style="--c:'+LILA+'"><i></i>'+T("warten lag vorn","waiting was ahead")+' <b></b></span><span style="--c:'+GRAU+'"><i></i>'+T("gleich, Marke schon erreicht","equal, mark already reached")+' <b></b></span></div>'
      +'<div class="zm-g"><div class="zm-c"></div><div class="zm-e"><div aria-live="polite"><h3></h3><div class="zm-z"><span class="a"><b></b><small>'+T("sofort","at once")+'</small></span><span class="b"><b></b><small>'+T("gewartet","waited")+'</small></span></div><p class="zm-p"></p></div><span class="joker zm-n" aria-hidden="true"></span></div></div>'
      +'<div class="zm-o">'+ORTE.map(function(o){return '<button type="button" data-m="'+o[0]+'">'+o[1]+'</button>'}).join("")+'<button type="button" data-m="">'+T("Zufall","Random")+'</button></div>'
      +'<p class="zm-b"></p>'
      +'<details class="more"><summary>'+T("So wird gerechnet, mit Gegenprobe","How it is calculated, with cross-check")+'</summary><div class="gd"><p>'
      +T("Monatsschlüsse des S&amp;P 500 (Kursindex in Dollar), ohne Dividenden, ohne Zins auf Bargeld, ohne Kosten, Steuern und Inflation. „Sofort“ kauft im gewählten Monat. „Gewartet“ kauft beim ersten Monatsschluss, der mindestens so weit unter dem bisherigen Hoch liegt; bis dahin bleibt das Geld bar. Jeder Stich im Teppich ist ein Einstiegsmonat, jede Spalte ein Jahr. Kräftige Farbe heißt großer Unterschied. Die Zeiträume überlappen sich stark, die Zahl der Monate täuscht deshalb Sicherheit vor.",
         "Month-end closes of the S&amp;P 500 (price index in dollars), without dividends, interest on cash, costs, taxes or inflation. “At once” buys in the chosen month. “Waited” buys at the first month-end close at least that far below the high so far; until then the money stays in cash. Each stitch in the tapestry is an entry month, each column a year. Strong colour means a big difference. The periods overlap heavily, so the number of months suggests more certainty than there is.")
      +'</p><p><b>'+T("Gegenprobe mit Dividenden und Zins","Cross-check with dividends and interest")+'.</b> '
      +T("Mit Dividenden und verzinstem Bargeld (−20 %, 20 Jahre, Einstiege bis 2003) lag Warten häufiger vorn: in 299 Monaten, sofort in 248, gleich 360. Im Mittel lagen beide gleichauf (9,14 gegen 9,17 je eingesetztem Dollar). Der beste Fall des Wartens brachte 41 % mehr, der schlechteste 60 % weniger.",
         "With dividends and interest on cash (−20 %, 20 years, entries up to 2003) waiting was ahead more often: in 299 months, at once in 248, equal in 360. On average both were level (9.14 versus 9.17 per dollar invested). The best case of waiting brought 41 % more, the worst 60 % less.")
      +'</p><p>'+T("Rückblick, keine Prognose, keine Anlageberatung. Regeln im ","A look back, no forecast, not investment advice. Rules in the ")+'<a href="protokoll?lang='+(EN?"en":"de")+'">'+T("Protokoll","log")+'</a>.</p></div></details>';
    cv=q("canvas");
  }
  /* Wandteppich: eine Spalte je Jahr, zwölf Stiche je Spalte */
  function teppich(){
    var w=cv.parentNode.clientWidth;if(!w)return;
    var J0=+R[0][0].slice(0,4)+1,J=+R[R.length-1][0].slice(0,4)-J0+1,d=Math.min(3,window.devicePixelRatio||1),c=w/J,h=Math.max(7,Math.min(c,12)),l=c>6?1.2:.6,g=cv.getContext("2d");
    cv.width=w*d;cv.height=h*12*d;cv.style.height=h*12+"px";g.scale(d,d);
    R.forEach(function(r,i){var a=r[0].split("-"),sp=+a[0]-J0,z=+a[1]-1,e=E[i];if(sp<0)return;
      g.globalAlpha=e?(wer(e)==="g"?.75:Math.min(1,.42+Math.abs(Math.log(e.w/e.s))*1.1)):1;g.fillStyle=e?{s:GOLD,w:LILA,g:GRAU}[wer(e)]:"rgba(255,255,255,.05)";g.fillRect(sp*c,z*h,c-l,h-l);
      if(i===i0){g.globalAlpha=1;g.fillStyle="rgba(255,255,255,.16)";g.fillRect(sp*c,0,c-l,h*12);g.strokeStyle="#fff";g.lineWidth=2;g.strokeRect(sp*c-1,z*h-1,c-l+2,h-l+2)}});
    var A="";for(var y=1930;y<J0+J;y+=w<600?20:10)A+='<span style="left:'+((y-J0+.5)/J*100)+'%">'+y+'</span>';q(".zm-a").innerHTML=A;
  }
  function kurve(){
    var e=E[i0],n=j*12,S=innerWidth<600,W=S?360:660,H=S?210:250,L=4,U=22,mx=1,a=[],b=[],i,v;
    for(i=0;i<=n;i++){v=P[i0+i]/P[i0];a.push(v);b.push(e.k<0||i0+i<e.k?1:P[i0+i]/P[e.k]);mx=Math.max(mx,v,b[i])}
    var X=function(i){return L+i/n*(W-2*L)},Y=function(v){return 12+(1-v/mx)*(H-U-12)},D=function(s){return s.map(function(v,i){return(i?"L":"M")+X(i).toFixed(1)+" "+Y(v).toFixed(1)}).join("")};
    var o='<svg viewBox="0 0 '+W+" "+H+'" class="chart" role="img" aria-label="'+T("Verlauf von 1.000 über die gewählte Frist, sofort und gewartet","1,000 over the chosen horizon, at once and waited")+'">';
    o+='<line x1="'+L+'" x2="'+(W-L)+'" y1="'+Y(1)+'" y2="'+Y(1)+'" stroke="rgba(255,255,255,.22)" stroke-dasharray="3 4"/><text x="'+(W-L)+'" y="'+(Y(1)+13)+'" text-anchor="end" class="zm-x">1.000</text>'.replace("1.000",T("1.000","1,000"));
    o+='<path d="'+D(a)+"L"+X(n)+" "+Y(0)+"L"+X(0)+" "+Y(0)+'Z" fill="'+GOLD+'" opacity=".1"/><path d="'+D(b)+'" fill="none" stroke="'+LILA+'" stroke-width="2.2" stroke-linejoin="round"/><path d="'+D(a)+'" fill="none" stroke="'+GOLD+'" stroke-width="2.2" stroke-linejoin="round"/>';
    if(e.k>i0){var kx=X(e.k-i0);o+='<line x1="'+kx+'" x2="'+kx+'" y1="'+Y(1)+'" y2="'+Y(a[e.k-i0])+'" stroke="'+LILA+'" stroke-dasharray="2 3"/><circle cx="'+kx+'" cy="'+Y(1)+'" r="4.5" fill="#120D17" stroke="'+LILA+'" stroke-width="2.2"/>'}
    var y0=+R[i0][0].slice(0,4);[0,.5,1].forEach(function(t){o+='<text x="'+X(n*t)+'" y="'+(H-4)+'" text-anchor="'+(t===0?"start":t===1?"end":"middle")+'" class="zm-x">'+(y0+j*t)+'</text>'});
    q(".zm-c").innerHTML=o+"</svg>";
  }
  function zeige(){
    var e=E[i0],w=wer(e),d=e.k-i0,pr=e.k<0?0:P[e.k]/P[i0]-1,pz=Math.round(Math.abs(pr)*100),ra=Math.round(Math.abs(e.w/e.s-1)*100);
    q("h3").textContent=T("Einstieg ","Entry ")+monat(i0)+T(", Bilanz nach ",", result after ")+j+T(" Jahren"," years");
    q(".zm-z .a b").textContent=geld(e.s);q(".zm-z .b b").textContent=geld(e.w);q(".zm-z").className="zm-z "+w;
    q(".zm-p").textContent=T("Aus 1.000 wurden diese Beträge. ","1,000 turned into these amounts. ")+(e.k<0?T("Die Marke −"+x+" % kam in "+j+" Jahren nie, das Geld blieb bar.","The −"+x+" % mark never came in "+j+" years, the money stayed in cash.")
      :w==="g"?T("Der Kurs stand schon "+x+" % oder mehr unter dem Hoch: Beide kauften im selben Monat.","The price was already "+x+" % or more below the high: both bought in the same month.")
      :T("Gewartet wurde "+dauer(d)+", gekauft im "+monat(e.k)+(pz?", "+pz+" % "+(pr>0?"teurer":"günstiger"):"")+". Ergebnis: "+ra+" % "+(e.w>e.s?"mehr":"weniger")+" als sofort.","The wait lasted "+dauer(d)+", bought in "+monat(e.k)+(pz?", "+pz+" % "+(pr>0?"higher":"lower"):"")+". Result: "+ra+" % "+(e.w>e.s?"more":"less")+" than at once."));
    q(".zm-n").textContent=e.k<0?T("Nie gekauft. Autsch.","Never bought. Ouch."):w==="g"?T("Gleichstand, Majestät.","A draw, Your Majesty."):w==="w"?T("Geduld zahlte sich aus. Diesmal.","Patience paid off. This time."):ra>25?T("Zu lange gezögert, Majestät.","Hesitated too long, Your Majesty."):T("Knapp, aber zu spät.","Close, but too late.");
    var r=q("#zm-r");r.value=i0;r.setAttribute("aria-valuetext",monat(i0));
    [].forEach.call(box.querySelectorAll(".zm-o button"),function(b){var m=b.getAttribute("data-m");b.setAttribute("aria-pressed",String(m===R[i0][0]));b.hidden=!!m&&!(E[R.findIndex(function(z){return z[0]===m})])});
    teppich();kurve();
  }
  function rechne(){
    E=zeitmaschine(P,x/100,j*12);var ok=E.filter(Boolean),z={s:0,w:0,g:0},mi=1,ma=1,ms=0,mw=0;
    ok.forEach(function(e){z[wer(e)]++;mi=Math.min(mi,e.w/e.s);ma=Math.max(ma,e.w/e.s);ms+=e.s;mw+=e.w});
    var B=box.querySelectorAll(".zm-l b");B[0].textContent=z.s;B[1].textContent=z.w;B[2].textContent=z.g;
    var pp=function(v){return Math.round(Math.abs(v-1)*100)+" %"},dm=Math.round((1-mw/ms)*100);
    q(".zm-b").innerHTML=T("<b>Was der Teppich zeigt:</b> Von "+ok.length.toLocaleString(LOC)+" Einstiegsmonaten lag sofort "+z.s+"-mal vorn, warten "+z.w+"-mal. Warten brachte im besten Fall "+pp(ma)+" mehr, kostete im schlechtesten aber "+pp(mi)+". Im Mittel blieben "+dm+" % weniger.",
      "<b>What the tapestry shows:</b> out of "+ok.length.toLocaleString(LOC)+" entry months, at once was ahead "+z.s+" times, waiting "+z.w+" times. Waiting brought "+pp(ma)+" more at best but cost "+pp(mi)+" at worst. On average it left "+dm+" % less.");
    var r=q("#zm-r");r.min=1;r.max=ok.length-1;r.style.width=ok.length/P.length*100+"%";i0=Math.max(1,Math.min(i0,ok.length-1));zeige();
  }
  function start(){
    var top=app.querySelector(".top");if(!top||document.getElementById("zm"))return !!top;
    geruest();top.parentNode.insertBefore(box,top.nextSibling);
    [["#zm-x",function(v){x=v}],["#zm-j",function(v){j=v}]].forEach(function(a){q(a[0]).addEventListener("click",function(ev){var b=ev.target.closest("button");if(!b)return;a[1](+b.getAttribute("data-v"));[].forEach.call(q(a[0]).querySelectorAll("button"),function(y){y.setAttribute("aria-pressed",String(y===b))});rechne()})});
    q("#zm-r").addEventListener("input",function(ev){i0=+ev.target.value;zeige()});
    q(".zm-o").addEventListener("click",function(ev){var b=ev.target.closest("button");if(!b)return;var m=b.getAttribute("data-m"),n=E.filter(Boolean).length;i0=m?R.findIndex(function(z){return z[0]===m}):1+Math.floor(Math.random()*(n-1));zeige()});
    var zieh=function(ev){var k=cv.getBoundingClientRect(),J0=+R[0][0].slice(0,4)+1,J=+R[R.length-1][0].slice(0,4)-J0+1,s=Math.floor((ev.clientX-k.left)/k.width*J),m=Math.max(0,Math.min(11,Math.floor((ev.clientY-k.top)/k.height*12))),i=1+s*12+m;if(E[i]&&i!==i0){i0=i;zeige()}};
    cv.addEventListener("pointerdown",function(ev){if(ev.pointerType!=="touch")cv.setPointerCapture(ev.pointerId);zieh(ev)});
    cv.addEventListener("pointermove",function(ev){if(ev.buttons)zieh(ev)});
    if(typeof ResizeObserver==="function")new ResizeObserver(teppich).observe(cv.parentNode);
    i0=R.findIndex(function(z){return z[0]===ORTE[0][0]});rechne();return true;
  }
  fetch("spx_long.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){
    R=d.rows;P=R.map(function(z){return z[1]});if(!R.length)return;
    if(!start()){var mo=new MutationObserver(function(){if(start())mo.disconnect()});mo.observe(app,{childList:true})}
  }).catch(function(){});
})();
