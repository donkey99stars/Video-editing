// Ambil setiap elemen sebagai PNG lutsinar + laporkan limpahan teks.
const {chromium}=require('playwright'),fs=require('fs');const W=process.argv[2];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
// ilustrasi muka, petak latar
await p.goto('file://'+W+'/art.html');await p.evaluate(()=>document.fonts.ready);
await (await p.$('#muka')).screenshot({path:W+'/muka_raw.png',omitBackground:true});
await p.setViewportSize({width:2300,height:2300});await (await p.$('#rays')).screenshot({path:W+'/rays.png'});
await p.setViewportSize({width:1920,height:1080});await (await p.$('#border')).screenshot({path:W+'/border.png',omitBackground:true});
require('child_process').execFileSync('python3',[__dirname+'/pixelate.py',W]);
await p.goto('file://'+W+'/scenes.html');await p.evaluate(()=>document.fonts.ready);
const sc=JSON.parse(fs.readFileSync(W+'/scenes.json'));
for(const s of sc){const info=await p.evaluate(n=>{document.querySelectorAll('.sc').forEach(x=>x.style.display=x.id==n?'block':'none');
 const E=[...document.querySelectorAll(`[id="${n}"] .el`)];return E.map((e,i)=>{e.id='e'+i;const r=e.getBoundingClientRect();
 const sh=e.classList.contains('card')?15:0,w=Math.max(r.width,e.scrollWidth)+sh;return{t:+e.dataset.t,a:e.dataset.a,hold:e.dataset.hold,r:[r.left,r.top,r.left+w,r.bottom+sh],over:e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1}})},s.name);
 await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>console.log('bad')))));
 info.forEach((a,i)=>{if(a.over)console.log('LIMPAH',s.name,i);if(a.r[3]>1030||a.r[2]>1920||a.r[0]<0)console.log('LUAR',s.name,i,a.r);
  info.forEach((c,j)=>{if(j>i&&a.r[0]<c.r[2]&&c.r[0]<a.r[2]&&a.r[1]<c.r[3]&&c.r[1]<a.r[3])console.log('TINDIH',s.name,i,j,a.r,c.r)})});
 for(let i=0;i<info.length;i++){await p.evaluate(i=>document.querySelectorAll('.sc .el').forEach(e=>e.style.visibility=e.id=='e'+i?'visible':'hidden'),i);
  await p.screenshot({path:`${W}/${s.name}_${i}.png`,omitBackground:true})}
 await p.evaluate(()=>document.querySelectorAll('.el').forEach(e=>{e.style.visibility='';e.id=''}));
 s.els=info}
fs.writeFileSync(W+'/layers.json',JSON.stringify(sc));await b.close()})();
