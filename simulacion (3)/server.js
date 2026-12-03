// Servidor del juego: sirve los archivos y retransmite las posiciones de los jugadores (WebSocket).
// Uso: npm install ws  &&  node server.js   (puerto en la variable PORT, por defecto 8080)
const http=require('http'),fs=require('fs'),path=require('path'),{WebSocketServer}=require('ws');
const ROOT=__dirname,TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png','.json':'application/json','.css':'text/css','.mp3':'audio/mpeg','.ogg':'audio/ogg','.woff2':'font/woff2'};
const srv=http.createServer((req,res)=>{let p=decodeURIComponent(req.url.split('?')[0]);if(p==='/')p='/index.html';const f=path.join(ROOT,path.normalize(p));
  if(!f.startsWith(ROOT)||f.endsWith('server.js')){res.writeHead(403);return res.end()}
  fs.readFile(f,(e,d)=>{if(e){res.writeHead(404);return res.end('no encontrado')}res.writeHead(200,{'Content-Type':TYPES[path.extname(f)]||'application/octet-stream','Cache-Control':'public, max-age=3600'});res.end(d)})});
const wss=new WebSocketServer({server:srv,maxPayload:4096});
wss.on('connection',ws=>{ws.on('message',buf=>{let m;try{m=JSON.parse(buf)}catch(_){return}if(!m||typeof m.id!=='string'||m.id.length>16)return;ws.pid=m.id;const out=JSON.stringify({t:'p',id:m.id,s:m.s});for(const c of wss.clients)if(c!==ws&&c.readyState===1)c.send(out)});
  ws.on('close',()=>{if(!ws.pid)return;const out=JSON.stringify({t:'bye',id:ws.pid});for(const c of wss.clients)if(c.readyState===1)c.send(out)})});
srv.listen(process.env.PORT||8080,()=>console.log('Juego en http://localhost:'+(process.env.PORT||8080)));
