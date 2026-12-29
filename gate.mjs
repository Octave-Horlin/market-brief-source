// A separate HTTP authentication gate for every asset on the personal dashboard.
// A missing credential is always a hard denial. No credential appears in source.
const encoder=new TextEncoder();
const deny=(status=401)=>new Response(status===503?'Private access is not configured.':'Sign-in required.',{status,headers:{'Cache-Control':'private, no-store','Content-Type':'text/plain; charset=utf-8','X-Robots-Tag':'noindex, nofollow',...(status===401?{'WWW-Authenticate':'Basic realm="Market Brief", charset="UTF-8"'}:{})}});
async function same(a,b){
  const [x,y]=await Promise.all([crypto.subtle.digest('SHA-256',encoder.encode(a)),crypto.subtle.digest('SHA-256',encoder.encode(b))]);
  let diff=0;const aa=new Uint8Array(x),bb=new Uint8Array(y);for(let i=0;i<aa.length;i++)diff|=aa[i]^bb[i];return diff===0;
}
export default {
  async fetch(request,env){
    const password=env.MARKET_BRIEF_PASSWORD;
    if(typeof password!=='string'||password.length<24)return deny(503);
    const auth=request.headers.get('Authorization')||'';
    if(!/^Basic [A-Za-z0-9+/=]+$/i.test(auth)||auth.length>1024)return deny();
    let decoded;try{decoded=atob(auth.slice(6));}catch{return deny();}
    const username=env.MARKET_BRIEF_USERNAME||'reader';
    if(!await same(decoded,username+':'+password))return deny();
    if(request.method!=='GET'&&request.method!=='HEAD')return new Response('Method not allowed',{status:405,headers:{'Allow':'GET, HEAD','Cache-Control':'private, no-store'}});
    const headers=new Headers(request.headers);headers.delete('Authorization');
    const response=await env.ASSETS.fetch(new Request(request,{headers}));
    const safeHeaders=new Headers(response.headers);safeHeaders.set('Cache-Control','private, no-store');safeHeaders.set('X-Robots-Tag','noindex, nofollow');
    return new Response(response.body,{status:response.status,statusText:response.statusText,headers:safeHeaders});
  }
};
