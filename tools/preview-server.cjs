/* 本地静态预览服务器：node tools/preview-server.cjs 然后打开 http://127.0.0.1:4173/ */
const http = require('http');
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
const MIME = {'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8',
  '.wasm':'application/wasm','.task':'application/octet-stream','.svg':'image/svg+xml','.png':'image/png','.json':'application/json','.css':'text/css'};
http.createServer((req,res)=>{
  let p = decodeURIComponent(req.url.split('?')[0]);
  if(p==='/') p='/index.html';
  const fp = path.join(ROOT, p);
  if(!fp.startsWith(ROOT)){ res.writeHead(403); res.end('forbidden'); return; }
  fs.readFile(fp,(e,d)=>{
    if(e){ res.writeHead(404,{'Content-Type':'text/plain'}); res.end('not found'); return; }
    res.writeHead(200,{'Content-Type':MIME[path.extname(fp).toLowerCase()]||'application/octet-stream','Cache-Control':'no-store'});
    res.end(d);
  });
}).listen(4173,'127.0.0.1',()=>console.log('preview on http://127.0.0.1:4173/'));
