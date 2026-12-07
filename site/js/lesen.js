/* Lesbarkeit: gliedert lange Textblöcke in kurze Absätze (nur Darstellung, Inhalt und Wortlaut bleiben unverändert). Läuft nach dem Aufbau der Seite. */
(function(){
  var app=document.getElementById("app");if(!app)return;
  var KURZ=140,MIN=300,ZIEL=210;
  var BLOCK=/^(DIV|P|UL|OL|TABLE|DETAILS|SECTION|SVG|CANVAS|IMG|BUTTON|BR|H[1-6]|FIGURE|SUMMARY|SELECT|INPUT)$/i;
  var ABK=/(?:^|[\s(])(?:z\.\s?B|d\.\s?h|u\.\s?a|u\.\s?U|i\.\s?d\.\s?R|ca|bzw|vs|Nr|Mio|Mrd|ggf|evtl|sog|usw|inkl|e\.g|i\.e|approx|incl|Dr|St|Abb|ff|vgl|etc|p\.\s?a|Jan|Feb|Mrz|Apr|Jun|Jul|Aug|Sep|Sept|Okt|Nov|Dez|Mon|Di|Mi|Do|Fr|Sa|So|Mo|Tue|Wed|Thu|Fri|Sat|Sun)\.$/i;
  var LABEL=/^(Testergebnis[^:<]{0,80}|Ergebnis[^:<]{0,80}|Regeln[^:<]{0,70}|Beobachtung|Strenger Hälftentest[^:<]{0,60}|Voraussetzung|Fazit|Test result[^:<]{0,80}|Result[^:<]{0,80}|Rules[^:<]{0,70}|Observation|Prerequisite|Takeaway|Quellen|Sources)(:)/;
  function saetze(html){
    var re=/<[^>]+>|[.!?]["”)]?(?=\s+(?:[A-ZÄÖÜ„“(]|<))/g,m,depth=0,teile=[],start=0;
    while((m=re.exec(html))){
      var t=m[0];
      if(t.charAt(0)==="<"){
        if(t.charAt(1)==="/")depth--;else if(!/\/>$/.test(t)&&!/^<(br|img|hr)\b/i.test(t))depth++;
        continue;
      }
      if(depth!==0)continue;
      var ende=m.index+t.length,vor=html.slice(Math.max(0,m.index-12),ende);
      if(t.charAt(0)==="."&&ABK.test(vor))continue;
      teile.push(html.slice(start,ende));start=ende;
      while(/\s/.test(html.charAt(start)))start++;
      re.lastIndex=start;
    }
    if(start<html.length)teile.push(html.slice(start));
    return depth===0?teile:null;
  }
  function gliedern(el){
    if(el.getAttribute("data-lesen"))return;
    el.setAttribute("data-lesen","1");
    var txt=el.textContent.replace(/\s+/g," ").trim();
    if(txt.length<KURZ)return;
    for(var i=0;i<el.children.length;i++){if(BLOCK.test(el.children[i].tagName))return}
    el.classList.add("lesen");if(getComputedStyle(el).textAlign==="center"){el.style.marginLeft="auto";el.style.marginRight="auto"}if(parseFloat(getComputedStyle(el).fontSize)<13.5)el.style.fontSize="13.5px";
    if(txt.length<MIN)return;
    var html=el.innerHTML.trim(),s=saetze(html);
    if(!s||s.length<2)return;
    var abs=[],cur="";
    s.forEach(function(x){
      if(cur&&(cur+" "+x).replace(/<[^>]+>/g,"").length>ZIEL){abs.push(cur);cur=x}else cur=cur?cur+" "+x:x;
    });
    if(cur)abs.push(cur);
    if(abs.length<2)return;
    abs[0]=abs[0].replace(LABEL,'<strong class="lbl">$1</strong>$2');
    el.innerHTML=abs.map(function(a){return '<span class="pp">'+a+'</span>'}).join(" ");
  }
  function lauf(){
    app.querySelectorAll(".mute,.note,.intro,p,li,div").forEach(function(e){
      if(e.closest("svg,script,style,summary,table,.kav"))return;
      gliedern(e);
    });
  }
  var timer=null,mo=new MutationObserver(function(){clearTimeout(timer);timer=setTimeout(lauf,250)});
  mo.observe(app,{childList:true,subtree:true});
  lauf();
  setTimeout(lauf,1500);setTimeout(lauf,4000);
})();
