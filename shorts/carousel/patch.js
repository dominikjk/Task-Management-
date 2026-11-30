const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const S=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3],st=fs.readFileSync('/root/work/stills.txt','utf8').split(/\s+/);fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'patch.html'));
await p.evaluate(async()=>{await document.fonts.load('italic 900 80px Montserrat');await document.fonts.load('800 30px Montserrat');await document.fonts.ready});
for(const [i,s] of S.entries()){await p.evaluate(([s,i,n,bg])=>go(s,i,n,bg),[s,i,S.length,'file://'+path.resolve(__dirname,'../media/rockstar_site',st[+s.bg.slice(1)])]);
await p.waitForFunction(()=>document.getElementById('bg').complete);await p.waitForTimeout(150);await p.screenshot({path:`${out}/${String(i+1).padStart(2,'0')}.png`});}await b.close()})();
