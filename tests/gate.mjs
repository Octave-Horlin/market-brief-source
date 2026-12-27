import assert from 'node:assert/strict';
import gate from '../gate.mjs';
const secret='test-only-credential-at-least-24-characters';
let calls=0;
const env={MARKET_BRIEF_PASSWORD:secret,ASSETS:{async fetch(req){calls++;assert(!req.headers.has('Authorization'));return new Response('asset',{headers:{'Cache-Control':'public'}})}}};
const req=(path,auth,method='GET')=>new Request('https://mb.example'+path,{method,headers:auth?{Authorization:auth}:{}});
const good='Basic '+btoa('reader:'+secret),bad='Basic '+btoa('reader:wrong');
for(const path of ['/','/index.html','/data/latest.json','/app.js','/style.css','/api/ask','/data/latest.json?cache=1']){
 assert.equal((await gate.fetch(req(path),env)).status,401);
 assert.equal((await gate.fetch(req(path,bad),env)).status,401);
 assert.equal((await gate.fetch(req(path,good),{...env,MARKET_BRIEF_PASSWORD:undefined})).status,503);
}
assert.equal(calls,0);
for(const path of ['/','/data/latest.json','/style.css']){const res=await gate.fetch(req(path,good),env);assert.equal(res.status,200);assert.equal(res.headers.get('Cache-Control'),'private, no-store')}
assert.equal(calls,3);assert.equal((await gate.fetch(req('/',good,'POST'),env)).status,405);assert.equal(calls,3);
assert.equal((await gate.fetch(req('/','Basic invalid***'),env)).status,401);
assert.equal((await gate.fetch(req('/','Basic '+btoa('somebody:'+secret)),env)).status,401);
console.log('Authentication gate: fail closed, all paths, wrong/missing/malformed credential, no credential forwarded, no public cache, method guard — PASS');
