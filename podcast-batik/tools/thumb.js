// frontpage and a big-title thumbnail as JPG: thumb.js out_dir
const {chromium}=require('playwright'),path=require('path');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5}),o=process.argv[2];
await p.goto('file://'+path.resolve(__dirname,'../graphics/cover.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:o+'/Motif_Siapa_frontpage.jpg',type:'jpeg',quality:93});
await p.addStyleTag({content:`.who,.pp{display:none!important}.ct{top:132px!important;left:52px!important}.k{font-size:23px!important}h1{font-size:204px!important;line-height:.93!important;white-space:normal!important;width:640px;margin-top:18px!important}h1 .wd+.wd{margin-left:0!important}h1 .lt{-webkit-text-stroke-width:20px!important}.sub{font-size:45px!important;margin-top:22px!important}`});
await p.screenshot({path:o+'/Motif_Siapa_thumbnail.jpg',type:'jpeg',quality:93});await b.close()})()
