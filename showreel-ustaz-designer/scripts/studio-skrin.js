// Hasilkan tiga skrin meja suntingan: node scripts/studio-skrin.js <folder projek> <folder hasil>
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.argv[2],dir=process.argv[3];
const s=http.createServer((q,r)=>{const p=q.url.startsWith('/pub/')?path.join(root,'public',q.url.slice(5)):path.join(__dirname,'studio-skrin.html');fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':p.endsWith('html')?'text/html':'image/webp'});r.end(d)})}).listen(0,async()=>{
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});await p.goto('http://127.0.0.1:'+s.address().port+'/');await p.waitForLoadState('networkidle');
for(const k of 'abc'){await p.evaluate(k=>document.querySelectorAll('.w').forEach(e=>e.style.display=e.id==k?'block':'none'),k);await p.screenshot({path:`${dir}/skrin-${k}.png`})}
await b.close();s.close()});
