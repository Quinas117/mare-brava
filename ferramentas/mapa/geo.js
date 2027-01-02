const fs=require('fs'),t=require('topojson-client');const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json'));
const f=n=>t.feature(w,w.objects.countries).features.find(f=>f.properties.name===n).geometry.coordinates.map(p=>p[0]);
const pt=f('Portugal'),es=f('Spain');const c=p=>[p.reduce((a,q)=>a+q[0],0)/p.length,p.reduce((a,q)=>a+q[1],0)/p.length];
const pc=pt.filter(p=>c(p)[0]>-11),az=pt.filter(p=>c(p)[0]<-20);
const esp=es.filter(p=>{const q=c(p);return q[0]>-10&&p.length>100}).sort((a,b)=>b.length-a.length).slice(0,1);
const riv={};for(const a of ['rios.json','rios2.json'])for(const g of JSON.parse(fs.readFileSync(a)).features){const n=g.properties.name||'';if(/^(Douro|Duero|Tejo|Tagus|Tajo|Mondego|Guadiana|Minho|Miño|Sado|Zêzere|Vouga)$/i.test(n)&&g.geometry){(riv[n]??=[]).push(...(g.geometry.type==='LineString'?[g.geometry.coordinates]:g.geometry.coordinates))}}
console.log(pc.map(p=>p.length),az.map(p=>[p.length,c(p).map(v=>v.toFixed(2)).join()]),esp.map(p=>p.length),Object.fromEntries(Object.entries(riv).map(([k,v])=>[k,v.length])));
fs.writeFileSync('geo.json',JSON.stringify({pt:pc,az,es:esp,rios:riv}));
