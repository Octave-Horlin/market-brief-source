const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const {parseHTML}=require("linkedom");
const html=fs.readFileSync("web/index.html","utf8");
const {document}=parseHTML(html);
let storage=new Map(),fail=false;const snapshot=JSON.parse(fs.readFileSync("web/data/latest.json","utf8"));
let ctx={document,URL,Intl,Date,JSON,Number,Math,Set,console,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},fetch:async()=>fail?{ok:false}:{ok:true,json:async()=>structuredClone(snapshot)}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync("web/app.js","utf8"),ctx);
let $=id=>document.getElementById(id);
async function run(){
 await new Promise(r=>setImmediate(r));
 const n=document.querySelectorAll(".card").length;assert(n>0);assert.equal(document.querySelectorAll(".market").length,6);
 assert.equal($("count").textContent,n+" articles");
 let macro=[...$("categories").children].find(x=>x.textContent==="Macro");
 macro.onclick();assert.equal([...$("categories").children].find(x=>x.textContent==="Macro").getAttribute("aria-pressed"),"true");
 [...$("categories").children].find(x=>x.textContent==="Tout").onclick();
 $("q").value="impossible-query-xyz";$("q").oninput();assert.equal(document.querySelectorAll(".card").length,0);
 $("q").value="";$("q").oninput();assert.equal(document.querySelectorAll(".card").length,n);
 document.querySelector(".card button").onclick();$("saved").onclick();assert.equal(document.querySelectorAll(".card").length,1);$("saved").onclick();
 $("question").value="taux";await $("ask").onsubmit({preventDefault(){}});assert.match($("answer").textContent,/Articles potentiellement|Aucun article/);
 $("theme").onclick();assert(document.documentElement.classList.contains("light"));
 fail=true;await $("refresh").onclick();assert.match($("error").textContent,/Aucun nouveau relevé/);assert.equal(document.querySelectorAll(".card").length,n);
 fail=false;snapshot.hosted_mode=true;snapshot.markets=snapshot.markets.map(m=>["SP500","HY","VIX"].includes(m.id)?{id:m.id,label:m.label,source:m.source,url:m.url,ok:true,link_only:true}:m);await $("refresh").onclick();assert.equal([...document.querySelectorAll(".market")].filter(c=>c.textContent.includes("Consulter la cotation à la source")).length,3);assert($("ai-settings").hidden);assert.equal($("aimode").textContent,"Recherche locale");
 console.log("DOM integration: live snapshot, filters, search, saves, assistant, theme, refresh outage retained and restricted hosted cards — PASS",n,"articles");
}
run().catch(e=>{console.error(e);process.exit(1)});
