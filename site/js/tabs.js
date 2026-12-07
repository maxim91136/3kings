/* Registerkarten: Heute | Markt & Belege | Kron-Akten. Blendet nur ein und aus, Inhalte und Reihenfolge bleiben. Ohne dieses Skript ist alles sichtbar. */
(function(){
  var app=document.getElementById("app");if(!app)return;
  var EN=(document.documentElement.lang||"de")==="en"||/[?&]lang=en/.test(location.search),T=function(d,e){return EN?e:d};
  var ZUORD={hero:"heute",cards:"heute",cardnote:"heute",kc:"heute",cal:"heute",news:"heute",
             glance:"markt",calc:"markt",pl:"markt",reports:"markt",fbox:"markt",
             "g-exp":"akten",alist:"akten"};
  var TABS=[["heute",T("Heute","Today")],["markt",T("Markt & Belege","Market & evidence")],["akten",T("Kron-Akten","Case files")]];
  function aktiv(t,scroll){
    document.body.setAttribute("data-tab",t);
    var bar=document.getElementById("tabbar");
    if(bar)bar.querySelectorAll("button").forEach(function(b){var on=b.getAttribute("data-t")===t;b.classList.toggle("on",on);b.setAttribute("aria-selected",on?"true":"false");b.tabIndex=on?0:-1});
    if(scroll&&bar)bar.scrollIntoView({block:"start",behavior:"smooth"});
  }
  function markieren(){
    Object.keys(ZUORD).forEach(function(id){var e=document.getElementById(id);if(e&&!e.getAttribute("data-tab"))e.setAttribute("data-tab",ZUORD[id])});
    /* Kron-Akten: Überschrift bis vor die Fußzeile gehören zusammen */
    var h=document.getElementById("g-exp");
    if(h){for(var n=h.nextElementSibling;n&&n.tagName!=="FOOTER";n=n.nextElementSibling){if(!n.getAttribute("data-tab"))n.setAttribute("data-tab","akten")}}
  }
  function leiste(){
    var top=app.querySelector(":scope>.top");if(!top||document.getElementById("tabbar"))return !!document.getElementById("tabbar");
    var bar=document.createElement("div");bar.id="tabbar";bar.className="tabbar";bar.setAttribute("role","tablist");
    TABS.forEach(function(x){
      var b=document.createElement("button");b.type="button";b.setAttribute("role","tab");b.setAttribute("data-t",x[0]);b.textContent=x[1];
      b.addEventListener("click",function(){aktiv(x[0],false)});
      bar.appendChild(b);
    });
    bar.addEventListener("keydown",function(ev){
      var k=ev.key;if(k!=="ArrowRight"&&k!=="ArrowLeft")return;
      var cur=document.body.getAttribute("data-tab"),i=TABS.findIndex(function(x){return x[0]===cur});
      i=(i+(k==="ArrowRight"?1:TABS.length-1))%TABS.length;aktiv(TABS[i][0],false);bar.querySelector('[data-t="'+TABS[i][0]+'"]').focus();
    });
    app.insertBefore(bar,top);
    aktiv(document.body.getAttribute("data-tab")||"heute",false);
    return true;
  }
  /* Sprung zu einem Abschnitt in einem anderen Reiter: Reiter wechseln, dann hinscrollen */
  function ziel(hash){
    if(!hash||hash.length<2)return;
    var e=document.getElementById(decodeURIComponent(hash.slice(1)));if(!e)return;
    var t=e.closest("[data-tab]");if(!t)return;
    if(document.body.getAttribute("data-tab")!==t.getAttribute("data-tab")){aktiv(t.getAttribute("data-tab"),false);setTimeout(function(){e.scrollIntoView()},60)}
  }
  document.addEventListener("click",function(ev){
    var l=ev.target.closest&&ev.target.closest(".kc-link");if(l)aktiv("akten",false);
  },true);
  addEventListener("hashchange",function(){ziel(location.hash)});
  var timer=null,mo=new MutationObserver(function(){clearTimeout(timer);timer=setTimeout(function(){markieren();leiste()},120)});
  mo.observe(app,{childList:true,subtree:true});
  markieren();leiste();
  setTimeout(function(){markieren();leiste();ziel(location.hash)},1200);
  setTimeout(function(){markieren();ziel(location.hash)},3500);
})();
