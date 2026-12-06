const CACHE='tahoma-hoops-shell-0.16.1';
const ROOT=new URL('./',self.location.href);
const SHELL=new URL('index.html',ROOT).href;
const ASSETS=['index.html','manifest.json','icon-192.png','icon-512.png','schedule.json'].map(x=>new URL(x,ROOT).href);
self.addEventListener('install',event=>event.waitUntil((async()=>{const cache=await caches.open(CACHE);await cache.addAll(ASSETS.map(url=>new Request(url,{cache:'reload'})));await self.skipWaiting()})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('tahoma-hoops-shell-')&&key!==CACHE)await caches.delete(key);await self.clients.claim()})()));
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==ROOT.origin||!u.pathname.startsWith(ROOT.pathname))return;
// Version checks must never be answered from an offline cache.
if(u.pathname===new URL('version.json',ROOT).pathname)return;
if(r.mode==='navigate'&&(u.pathname===ROOT.pathname||u.pathname===new URL('index.html',ROOT).pathname)){event.respondWith((async()=>{const c=await caches.open(CACHE);try{const res=await fetch(r,{cache:'no-store'});if(res.ok){try{await c.put(SHELL,res.clone())}catch(_){}return res}const old=await c.match(SHELL);return old||res}catch(e){return (await c.match(SHELL))||new Response('Tahoma Hoops is not cached yet. Connect to the internet and reopen.',{status:503,headers:{'Content-Type':'text/plain'}})}})());return}
if(ASSETS.includes(u.origin+u.pathname)){event.respondWith((async()=>{const c=await caches.open(CACHE);try{const res=await fetch(r,{cache:'no-store'});if(res.ok){try{await c.put(u.origin+u.pathname,res.clone())}catch(_){}return res}}catch(_){}return (await c.match(u.origin+u.pathname))||Response.error()})())}
});
