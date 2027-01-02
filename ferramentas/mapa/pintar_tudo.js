// Corre pintar.js e guarda o mapa (base.png), os recortes (rec/*.png) e as posições (mapa.json) na pasta de trabalho.
const{chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
for(const f of['pintar.html','pintar.js'])fs.copyFileSync(path.join(__dirname,f),f);
await p.goto('file://'+process.cwd()+'/pintar.html');
await p.evaluate(([a,b])=>{GEO=a;GRE=b},['geo.json','grelha.json'].map(f=>JSON.parse(fs.readFileSync(f))));
const r=await p.evaluate(()=>pinta()),png=(f,d)=>fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));
fs.rmSync('rec',{recursive:true,force:true});fs.mkdirSync('rec');
for(const k of r.recortes){png('rec/'+k.nome+'.png',k.png);delete k.png}
png('base.png',await p.evaluate(()=>document.getElementById('c').toDataURL()));
fs.writeFileSync('mapa.json',JSON.stringify(r));await b.close()})()
