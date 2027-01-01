// render.js W OUTDIR SKALA PEKERJA | render.js W OUTDIR SKALA still t1,t2,...
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');const [W,O,SC,N,ST]=process.argv.slice(2);
(async()=>{fs.mkdirSync(O,{recursive:true});const b=await chromium.launch();
const mk=async()=>{const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:+SC});p.on('pageerror',e=>console.log('RALAT',e.message));await p.goto('file://'+W+'/index.html');const i=await p.evaluate(()=>window.ready);return[p,await p.context().newCDPSession(p),i]};
const shot=async([p,c],f)=>{await p.evaluate(f=>window.seek(f),f);const r=await c.send('Page.captureScreenshot',{format:'jpeg',quality:94});return Buffer.from(r.data,'base64')};
const first=await mk();fs.writeFileSync(W+'/fx.json',JSON.stringify(first[2].fx));
if(N=='still'){for(const t of ST.split(','))fs.writeFileSync(`${O}/s_${(+t).toFixed(2).padStart(6,'0')}.jpg`,await shot(first,Math.round(t*30)));await b.close();return}
const total=first[2].frames,CH=300,jobs=[];for(let a=0;a<total;a+=CH)jobs.push([a,Math.min(a+CH,total)]);const names=jobs.map(j=>`${O}/c${String(j[0]).padStart(5,'0')}.mp4`);let k=0;
const work=async pg=>{while(k<jobs.length){const i=k++,[a,z]=jobs[i];const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','1','-preset',+SC<1?'veryfast':'fast','-crf',+SC<1?'23':'18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',names[i]],{stdio:['pipe','inherit','inherit']});
 const done=new Promise((r,j)=>ff.on('close',c=>c?j(new Error('ffmpeg '+c)):r()));for(let f=a;f<z;f++)if(!ff.stdin.write(await shot(pg,f)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await done}};
const pgs=[first];for(let i=1;i<+N;i++)pgs.push(await mk());await Promise.all(pgs.map(work));fs.writeFileSync(O+'/list.txt',names.map(n=>`file '${n}'`).join('\n'));await b.close();console.log('bingkai',total)})().catch(e=>{console.error(e);process.exit(1)});
