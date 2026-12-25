// Cartas de azulejo dos feitiços e janelas com nevoeiro. Corre com gerar.js.
const AZ='#1f4e9e',AZE='#143a7a',OC='#e3a51f',VI='#f5f2e6';
function rama(L,B){ // cercadura: rama ondulada com folhas, pintada a branco sobre azul
  let n=Math.round(L/184),p=L/n,h=B/2,s='',d=`M0 ${h}`;
  for(let i=0;i<n;i++){const x=i*p;d+=` C${x+p*.18} ${h-h*.95},${x+p*.32} ${h-h*.95},${x+p*.5} ${h} S${x+p*.82} ${h+h*.95},${x+p} ${h}`;
    for(const [c,k] of [[.25,1],[.75,-1]]){const cx=x+p*c,cy=h+k*h*.20;
      s+=`<g transform="translate(${cx} ${cy}) scale(1 ${k})"><path d="M0 -4C-30 -6 -34 22 -8 26C-20 14 -10 6 0 8C10 6 20 14 8 26C34 22 30 -6 0 -4Z" fill="${VI}"/><circle cy="13" r="7.5" fill="${OC}"/></g>`}
  }
  return `<path d="${d}" fill="none" stroke="${VI}" stroke-width="8"/>${s}`}
function canto(B){let s=`<rect width="${B}" height="${B}" fill="${VI}"/><rect x="7" y="7" width="${B-14}" height="${B-14}" fill="none" stroke="${AZ}" stroke-width="5"/>`;
  for(let k=0;k<4;k++)s+=`<g transform="translate(${B/2} ${B/2}) rotate(${k*90})"><path d="M0 0C-26 -14 -22 -40 0 -36C22 -40 26 -14 0 0Z" fill="${AZ}"/><path d="M0 -8C-10 -14 -8 -27 0 -25C8 -27 10 -14 0 -8Z" fill="#8fb0dc"/><path transform="rotate(45)" d="M0 -14L-6 -38L0 -50L6 -38Z" fill="${OC}"/></g>`;
  return s+`<circle cx="${B/2}" cy="${B/2}" r="10" fill="${OC}" stroke="${AZE}" stroke-width="3"/>`}
function ponte(){ // Ponte Luís I e casario da Ribeira
  let s='',b=(o,p)=>s+=`<path d="${p}" fill="none" stroke="${AZ}" stroke-width="${o}" stroke-linecap="round"/>`;
  s+=`<path d="M0 420L0 250C60 232 120 236 190 270L190 420Z" fill="#7fa3d6"/><path d="M824 420L824 210C760 200 690 220 640 270L640 420Z" fill="#7fa3d6"/>`;
  // casario
  let r=7;const R=()=>(r=(r*37+11)%101)/101;
  for(let i=0;i<9;i++){const w=34+R()*16,x=-10+i*24,h=60+R()*60,y=330-i*3;s+=`<path d="M${x} ${y+90}V${y-h*.4}L${x+w/2} ${y-h*.4-18}L${x+w} ${y-h*.4}V${y+90}Z" fill="${i%2?'#dfe9f5':'#b9cfec'}" stroke="${AZ}" stroke-width="4"/>`;for(let a=0;a<3;a++)for(let q=0;q<2;q++)s+=`<rect x="${x+8+q*14}" y="${y-h*.4+10+a*22}" width="7" height="12" fill="${AZ}"/>`}
  s+=`<path d="M70 262V120L78 112V84L86 70V48L90 30L94 48V70L102 84V112L110 120V262Z" fill="#dfe9f5" stroke="${AZ}" stroke-width="4"/><path d="M84 88h12v18h-12zM84 130h12v22h-12z" fill="${AZ}"/>`;
  // arco
  const f=t=>[180+470*t,372-250*Math.sin(Math.PI*t)],g=t=>[205+420*t,378-212*Math.sin(Math.PI*t)];
  let A='M',G='M';for(let i=0;i<=30;i++){A+=f(i/30).join(' ')+' L';G+=g(i/30).join(' ')+' L'}
  b(9,A.slice(0,-1));b(7,G.slice(0,-1));for(let i=1;i<30;i++){const p=f(i/30),q=g((i+(i%2?.9:-.9))/30);b(3.5,`M${p.join(' ')}L${q.join(' ')}`)}
  s+=`<rect x="-10" y="100" width="850" height="17" fill="${AZ}"/><path d="M-10 90H840" stroke="${AZ}" stroke-width="4"/>`;for(let x=0;x<840;x+=16)b(2.5,`M${x} 90V100`);
  s+=`<rect x="170" y="330" width="490" height="12" fill="${AZ}"/>`;for(let i=3;i<28;i+=3){const p=f(i/30);if(p[1]>124)b(4,`M${p[0]} 116V${p[1]}`)}
  for(let i=7;i<24;i+=2){const p=g(i/30);b(3,`M${p[0]} ${p[1]}V332`)}
  s+=`<rect x="160" y="110" width="26" height="310" fill="#b9cfec" stroke="${AZ}" stroke-width="5"/><rect x="642" y="110" width="26" height="310" fill="#b9cfec" stroke="${AZ}" stroke-width="5"/>`;
  return s}
function belem(){let s='',st=`stroke="${AZ}" stroke-width="5"`,c='#dfe9f5';
  const am=(x,y,w,n)=>{let p=`M${x} ${y}`;const q=w/(2*n-1);for(let i=0;i<2*n-1;i++)p+=i%2?`v14h${q}v-14`:`h${q}`;return p};
  const ameias=(x,y,w,n)=>`<path d="${am(x,y,w,n)}V${y+26}H${x}Z" fill="${c}" ${st}/>`;
  const gua=(x,y)=>`<path d="M${x-15} ${y+44}V${y}C${x-15} ${y-22} ${x+15} ${y-22} ${x+15} ${y}V${y+44}Z" fill="#b9cfec" ${st}/><path d="M${x} ${y-18}V${y-34}" ${st}/>`;
  s+=`<path d="M0 392Q200 372 412 386T824 380V460H0Z" fill="#7fa3d6"/>`;
  s+=`<rect x="250" y="128" width="190" height="270" fill="${c}" ${st}/><rect x="238" y="112" width="214" height="22" fill="#b9cfec" ${st}/>`+ameias(234,82,222,7)+gua(244,92)+gua(446,92);
  s+=`<rect x="284" y="22" width="122" height="62" fill="${c}" ${st}/>`+ameias(276,6,138,5)+gua(284,14)+gua(406,14);
  for(const x of [285,345,405])s+=`<path d="M${x-12} 188v-22a12 12 0 0 1 24 0v22z" fill="${AZ}"/>`;s+=`<rect x="262" y="206" width="166" height="26" fill="#b9cfec" ${st}/>`;for(let x=272;x<424;x+=20)s+=`<path d="M${x} 230v-14a7 7 0 0 1 14 0v14z" fill="${AZ}"/>`;
  s+=`<path d="M440 420V300H610L640 326V420Z" fill="${c}" ${st}/>`+ameias(436,276,190,6)+gua(620,286)+gua(462,276);for(const x of [492,540,588])s+=`<path d="M${x-10} 372v-14a10 10 0 0 1 20 0v14z" fill="${AZ}"/>`;
  s+=`<path d="M690 300C700 284 716 284 722 298C728 284 744 284 754 300M120 90C130 74 146 74 152 88C158 74 174 74 184 90M600 120C608 107 620 107 626 118C632 107 644 107 652 120" fill="none" stroke="${AZ}" stroke-width="6" stroke-linecap="round"/>`;
  s+=`<path d="M60 396h110l-18 30H80z" fill="${AZ}"/><path d="M112 392V280C150 300 160 350 158 384ZM104 384H66C70 350 84 322 104 306Z" fill="${c}" ${st}/>`;
  return s}
const CENA={francesinha:ponte,pastel:belem};
function azulejo(id,o){const W=o.W,H=o.H,B=o.B,E=B/96;
  const IW=W-2*B,IH=H-2*B;
  return `<div class="carta azulejo" style="--k:${o.k||1}"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">
  <defs><filter id="m${id}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="3" seed="4" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="5" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".012 .03" numOctaves="4" seed="9" result="a"/><feColorMatrix in="a" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 1.1 0 0 -.44" result="agua"/><feComposite in="agua" in2="d" operator="in" result="ag"/><feMerge><feMergeNode in="d"/><feMergeNode in="ag"/></feMerge></filter>
  <linearGradient id="ceu${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c4e8"/><stop offset=".45" stop-color="#e3ecf4"/><stop offset="1" stop-color="${VI}"/></linearGradient>
  <radialGradient id="q${id}" cx=".5" cy=".58" r=".5"><stop offset="0" stop-color="${o.calor}" stop-opacity=".95"/><stop offset=".55" stop-color="${o.calor}" stop-opacity=".45"/><stop offset="1" stop-color="${o.calor}" stop-opacity="0"/></radialGradient>
  <linearGradient id="v${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".22" stop-color="#fff" stop-opacity=".12"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".8" stop-color="#0a2650" stop-opacity="0"/><stop offset="1" stop-color="#0a2650" stop-opacity=".22"/></linearGradient>
  <clipPath id="c${id}"><rect x="${B}" y="${B}" width="${IW}" height="${IH}"/></clipPath></defs>
  <rect width="${W}" height="${H}" rx="22" fill="${VI}"/>
  <g filter="url(#m${id})"><rect x="12" y="12" width="${W-24}" height="${H-24}" rx="12" fill="${AZ}"/>
   <g transform="translate(${B} ${12*E}) scale(${E})">${rama(IW/E,76)}</g><g transform="translate(${B} ${H-B+8*E}) scale(${E})">${rama(IW/E,76)}</g>
   <g transform="translate(${B-8*E} ${B}) rotate(90) scale(${E})">${rama(IH/E,76)}</g><g transform="translate(${W-12*E} ${B}) rotate(90) scale(${E})">${rama(IH/E,76)}</g>
   ${[[0,0],[W-B,0],[0,H-B],[W-B,H-B]].map(([x,y])=>`<g transform="translate(${x+(x?-2:4)*E} ${y+(y?-2:4)*E}) scale(${E})">${canto(94)}</g>`).join('')}</g>
  <g clip-path="url(#c${id})"><rect x="${B}" y="${B}" width="${IW}" height="${IH}" fill="url(#ceu${id})"/><g filter="url(#m${id})" opacity="1" transform="translate(${B-4-(816-IW)/2} ${B+o.dy})">${CENA[id]()}</g><rect x="${B}" y="${B}" width="${IW}" height="${IH}" fill="url(#q${id})"/>
   <rect x="${B}" y="${H-B-172}" width="${IW}" height="172" fill="${VI}"/><path d="M${B} ${H-B-172}H${W-B}" stroke="${AZ}" stroke-width="7"/><path d="M${B} ${H-B-158}H${W-B}" stroke="${OC}" stroke-width="5"/></g>
  <rect x="${B}" y="${B}" width="${IW}" height="${IH}" fill="none" stroke="${VI}" stroke-width="12"/><rect x="${B+7}" y="${B+7}" width="${IW-14}" height="${IH-14}" fill="none" stroke="${AZE}" stroke-width="5"/>
  <rect width="${W}" height="${H}" rx="22" fill="url(#v${id})"/></svg><div class="bisel"></div><img class="v1" src="vapor1.png"><img class="prato" src="../../realista/carta_${id}.png" style="${o.pos}"><img class="v2" src="vapor2.png"></div>`}
// janela de uma tropa com nevoeiro por trás e pela frente
function janela(id,o){return `<div class="jan" style="width:${o.W}px;height:${o.H}px"><img class="n1" src="nevoa1.png"><img class="fig" src="../../realista/carta_${id}.png"><img class="n2" src="nevoa2.png"></div>`}
// 8 píxeis por cada píxel do jogo: carta dos menus (126x146), carta da mão (108x138) e as janelas de cada uma
const M={W:1008,H:1168,B:96},P={W:864,H:1104,B:72};
const PECAS={
  azulejo_francesinha:()=>azulejo('francesinha',{...M,calor:'#ff9a3c',pos:'left:8px;top:84px;width:990px;clip-path:inset(0 0 17.5% 0)',dy:10}),
  azulejo_pastel:()=>azulejo('pastel',{...M,calor:'#ffd569',pos:'left:22px;top:104px;width:964px',dy:14}),
  azulejo_francesinha_mao:()=>azulejo('francesinha',{...P,calor:'#ff9a3c',pos:'left:2px;top:118px;width:862px;clip-path:inset(0 0 17.5% 0)',dy:20}),
  azulejo_pastel_mao:()=>azulejo('pastel',{...P,calor:'#ffd569',pos:'left:12px;top:134px;width:840px',dy:24}),
  janela_sebastiao:()=>janela('sebastiao',{W:928,H:864}),
  janela_sebastiao_mao:()=>janela('sebastiao',{W:784,H:816})};
document.body.innerHTML=PECAS[location.hash.slice(1)]();
