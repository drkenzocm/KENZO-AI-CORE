const CACHE="kenzo-ai-core-v1";
const SHELL=["/app","/app/app.css","/app/app.js","/app/icon.svg","/manifest.webmanifest"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener("fetch",e=>{
  const url=new URL(e.request.url);
  // Never cache API/MCP/health: live data and tokens stay out of the cache.
  if(url.pathname.startsWith("/api/")||url.pathname==="/mcp"||url.pathname==="/health")return;
  if(e.request.method!=="GET")return;
  e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request)));
});
