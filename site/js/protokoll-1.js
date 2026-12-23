const qs=new URLSearchParams(location.search);let LANG=qs.get("lang")||(()=>{try{return localStorage.getItem("lang")}catch(e){return null}})()||(navigator.language||"de").slice(0,2);if(LANG!=="en")LANG="de";try{localStorage.setItem("lang",LANG)}catch(e){}
const EN=LANG==="en";setTimeout(()=>{const a=document.getElementById("rb");if(a)a.href="regeln?lang="+LANG},0);document.documentElement.lang=LANG;document.getElementById(EN?"len":"lde").className="on";document.getElementById("lde").href="?lang=de&v="+Date.now();document.getElementById("len").href="?lang=en&v="+Date.now();document.getElementById("back").href="./?lang="+LANG;
if(EN){document.title="3Kings · Log";document.getElementById("back").textContent="← Back to overview";document.getElementById("ttl").textContent="Log";document.getElementById("lead").innerHTML='Every decision, test and change with its date. What applies today is in the <a href="regeln?lang=en">rule book</a>.'}
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
const inl=s=>esc(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/`(.+?)`/g,"<code>$1</code>")
 .replace(/\b(20\d\d)-(\d\d)-(\d\d)\b/g,EN?"$&":"$3.$2.$1")
 /* Zahlen mit Punkt bekommen im Deutschen ein Komma, Tagesdaten wie 21.12. und Tausender wie 27.499 € nicht */
 .replace(/(^|[^\d.])(\d+)\.(\d+)(?![\d.]*\.?\d)(\.?)(?=( [€$]| px)?)/g,(z,v,a,b,p,u)=>EN||(u&&b.length===3)||(p&&+a>0&&+a<=31&&/^(0?[1-9]|1[0-2])$/.test(b))?z:v+a+","+b+p);
function md(t){let o="",list=false,para=[];
 const fp=()=>{if(para.length){o+="<p>"+inl(para.join(" "))+"</p>";para=[]}};
 const fl=()=>{if(list){o+="</ul>";list=false}};
 for(const raw of t.split("\n")){const l=raw.trimEnd();
  if(!l.trim()){fp();fl();continue}
  let m;
  if(m=l.match(/^(#{1,3})\s+(.*)/)){fp();fl();const n=m[1].length;
   if(n===1)continue;o+=`<h${n}>${inl(m[2])}</h${n}>`;continue}
  if(m=l.match(/^\s*[-*]\s+(.*)/)){fp();if(!list){o+="<ul>";list=true}o+="<li>"+inl(m[1])+"</li>";continue}
  if(list&&/^\s{2,}/.test(raw)){o=o.replace(/<\/li>$/," "+inl(l.trim())+"</li>");continue}
  fl();para.push(l.trim())}
 fp();fl();return o}
/* Neueste Einträge zuerst, nach Tagen gruppiert und zugeklappt; das Suchfeld filtert und klappt Treffer auf */
fetch(EN?"REGELN.en.md":"REGELN.md",{cache:"no-store"}).then(r=>r.text()).then(t=>{
 const teile=t.split(/\n(?=## )/),kopf=teile.shift(),doc=document.getElementById("doc"),tage=new Map();
 teile.reverse().forEach(x=>{const m=x.match(/^## (\d{4}-\d{2}-\d{2}):?\s*(.*)/)||[0,"",x.split("\n")[0].replace(/^## /,"")];if(!tage.has(m[1]))tage.set(m[1],[]);tage.get(m[1]).push([m[2],x.slice(x.indexOf("\n")+1||x.length)])});
 const tag=d=>{const[a,b,c]=d.split("-");return EN?new Date(+a,+b-1,+c).toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"}):c+"."+b+"."+a};let n=0;
 doc.innerHTML=md(kopf)+`<p class="suche"><input type="search" id="q" autocomplete="off" placeholder="${EN?"Search the log, e.g. gold":"Protokoll durchsuchen, z. B. Gold"}" aria-label="${EN?"Search the log":"Protokoll durchsuchen"}"><span id="qn" role="status">${teile.length} ${EN?"entries, newest first":"Einträge, neueste zuerst"}</span></p>`+
  [...tage].map(([d,E])=>`<section><h2>${d?tag(d):""}</h2>${E.map(([ti,tx])=>`<details class="ein"${n++<1?" open":""}><summary>${inl(ti)}</summary>${md(tx)}</details>`).join("")}</section>`).join("");
 const alle=[...doc.querySelectorAll("details.ein")].map(e=>[e,e.textContent.toLowerCase(),e.open]),qn=document.getElementById("qn"),start=qn.textContent;
 document.getElementById("q").addEventListener("input",ev=>{const q=ev.target.value.trim().toLowerCase();let k=0;
  alle.forEach(([e,tx,auf])=>{const ok=!q||tx.includes(q);e.hidden=!ok;e.open=q.length>2?ok:auf;if(ok)k++});
  doc.querySelectorAll("section").forEach(s=>s.hidden=!s.querySelector("details.ein:not([hidden])"));
  qn.textContent=q?k+" "+(EN?"of ":"von ")+alle.length+(EN?" entries":" Einträgen"):start})})
 .catch(()=>{document.getElementById("doc").textContent=EN?"The log could not be loaded.":"Das Protokoll konnte nicht geladen werden."});
