// Faz as imagens das cartas de feitiço em realista/. Corre com: node ferramentas/cartas/gerar.js (precisa do Playwright)
const {chromium}=require('playwright'),path=require('path'),{pathToFileURL}=require('url');
const NOMES=['azulejo_francesinha','azulejo_pastel','azulejo_francesinha_mao','azulejo_pastel_mao','janela_sebastiao','janela_sebastiao_mao'];
(async()=>{
  const b=await chromium.launch({args:['--allow-file-access-from-files']});
  for(const n of NOMES){
    const p=await b.newPage({viewport:{width:1100,height:1200},deviceScaleFactor:.375});
    p.on('pageerror',e=>{console.error(n,e.message);process.exitCode=1});
    await p.goto(pathToFileURL(path.join(__dirname,'cartas.html'))+'#'+n);await p.waitForLoadState('networkidle');
    await p.locator('body > div').screenshot({path:path.join(__dirname,'../../realista',n+'.png'),omitBackground:true});await p.close();
  }
  await b.close();
})();
