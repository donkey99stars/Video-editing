// usage: render.js out_dir fps from to [workers] | render.js out_dir stills t1,t2,...   (graphics/preview.html, 1280x720)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');const [,,out,mode,...r]=process.argv;fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();const url='file://'+path.resolve(__dirname,'../graphics/preview.html')+'?theme='+(process.env.THEME||'nila')+(process.env.BA?'&ba=1':'');
const T=mode=='stills'?r[0].split(',').map(Number):Array.from({length:Math.round((r[1]-r[0])*mode)},(_,i)=>+r[0]+i/mode),off=mode=='stills'?0:Math.round(r[0]*mode);let k=0;
await Promise.all(Array.from({length:+(r[2]||4)},async()=>{const p=await b.newPage({viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));await p.goto(url);await p.evaluate(()=>document.fonts.load('700 20px PJ').then(()=>Promise.all([document.fonts.load('800 20px BG'),document.fonts.load('800 20px FR')])));
while(k<T.length){const i=k++;await p.evaluate(t=>render(t),T[i]);await p.screenshot({path:`${out}/${String(i+off).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}}));await b.close()})()
