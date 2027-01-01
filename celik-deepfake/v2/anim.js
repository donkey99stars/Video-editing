const tl=gsap.timeline({paused:true}),$=(s,r=document)=>[...r.querySelectorAll(s)],by=n=>document.getElementById(n);
const rnd=(i,k=1)=>{const x=Math.sin(i*127.1*k+3.7)*43758.5;return x-Math.floor(x)};
const wipe=by('wipe');for(let i=0;i<144;i++)wipe.append(document.createElement('div'));const cells=[...wipe.children];
const FX=[];const fx=(t,k)=>FX.push([+t.toFixed(3),k]);
const back='back.out(1.9)',ex='expo.out';
// peralihan piksel (tema: real -> AI)
function pix(t,cols){fx(t-.25,'whoosh');cells.forEach((c,i)=>{const x=i%16,y=i/16|0,o=(x+y*.6)/21*.2+rnd(i)*.05;
 tl.set(c,{background:cols[(rnd(i,2)*cols.length)|0]},t-.3);tl.fromTo(c,{scale:0},{scale:1.02,duration:.1,ease:'none',immediateRender:false},t-.3+o*.8);tl.to(c,{scale:0,duration:.12,ease:'none'},t+.04+o)})}
const PX=[['#ffd23e','#e5203a','#14213d'],['#ff4f8b','#2456e6','#ffd23e'],['#0c9b86','#ffd23e','#fffdf7']];
const BIGCUT={peng0:0,obj0:1,peserta:2,kuiz:0,hasil:1,tip:2,mb:0,ref0:1,ref1:2,ref2:0,rujukan:1,tamat:0};
SC.forEach((s,i)=>{const e=by(s.n),t=s.s,d=s.d,q=x=>$(x,e),F=(x,a,at,o={})=>tl.from(q(x),{duration:.35,ease:ex,...a},t+at,o);
 tl.set(e,{visibility:'visible',zIndex:i+1},t);if(i<SC.length-1)tl.set(e,{visibility:'hidden'},t+d+.4);
 const pat=q('.pat')[0];if(pat){if(pat.classList.contains('burst'))tl.fromTo(pat,{rotation:0},{rotation:9*d,duration:d+.4,ease:'none'},t);else{const g=pat.classList.contains('grid'),P=g?120:140*Math.SQRT2,D=3;tl.fromTo(pat,{x:0,y:0},{x:g?-P:P,y:g?-P:0,duration:D,repeat:Math.ceil((d+.4)/D),ease:'none'},t)}}
 if(q('.tk')[0])tl.fromTo(q('.tk'),{x:0},{x:-180*Math.min(d,14),duration:d+.4,ease:'none'},t);
 if(s.n in BIGCUT)pix(t,PX[BIGCUT[s.n]]);
 else if(i){fx(t-.05,'swish');const v=[{xPercent:100},{yPercent:100},{xPercent:-100}][i%3];tl.from(e,{...v,duration:.3,ease:'expo.out'},t)}
 const n=s.n;
 if(n=='muka'){F('.drop',{y:-200},.1);F('.in-l',{x:-900,stagger:.25},.35);F('.ch',{scale:0,rotation:-20,stagger:.18,ease:back},.5);F('.in-u',{y:600,ease:back,duration:.45},1.4);
  tl.from(by('face'),{scale:0,rotation:15,duration:.5,ease:back},t+.3);F('.stk',{scale:0,ease:back,stagger:.5},1.2);tl.to(q('.stk'),{rotation:(k)=>k?7:-7,duration:.25,yoyo:true,repeat:17,ease:'sine.inOut'},t+1.5);[.5,.68,.86,1.2,1.7].forEach(x=>fx(t+x,'pop'))}
 if(/^peng|^obj/.test(n)){F('.kick',{x:-700},.1);F('.w',{y:160,opacity:0,rotation:8,stagger:.06,ease:back},.15);F('.sub2',{x:200,opacity:0},.45);
  if(q('.stamp')[0]){tl.fromTo(q('.stamp'),{scale:3,opacity:0,rotation:0},{scale:1,opacity:1,rotation:k=>[-5,3,5][k],duration:.22,ease:'power4.in',stagger:.4},t+.6);[.82,1.22,1.62].forEach(x=>fx(t+x,'hit'))}
  F('.in-l',{x:-1000,ease:back,duration:.4},.25);F('.in-r',{x:1000,ease:back,duration:.4},.55);F('.plus',{scale:0,rotation:-180,ease:back},.85);
  F('.huge',{scale:2.6,opacity:0,rotation:-25,duration:.35,ease:'power4.out'},.02);if(q('.huge')[0]){fx(t+.1,'hit');tl.to(q('.huge'),{rotation:-5,scale:1.05,duration:d-.5,ease:'none'},t+.4)}}
 if(n=='peserta'){F('.kick',{y:-200},.15);q('.tile').forEach((x,k)=>{const r=parseFloat(x.style.getPropertyValue('--r'));tl.fromTo(x,{scale:0,rotation:r*9},{scale:1,rotation:r,duration:.38,ease:back},t+.3+k*.14);fx(t+.35+k*.14,'pop')})}
 if(n=='kuiz'||n=='hasil'||n=='tamat'){F('.ch',{scale:0,rotation:-12,stagger:.16,ease:back,duration:.45},.15);F('.bew',{y:500,rotation:-10,ease:back},.5);fx(t+.2,'pop');fx(t+.4,'pop');
  q('.fan').forEach((x,k)=>tl.fromTo(x,{y:900,rotation:0},{y:20,x:(k-2)*360,rotation:(k-2)*9,duration:.5,ease:back},t+.05+k*.07));tl.to(q('.ch'),{scale:1.02,duration:.25,yoyo:true,repeat:2*Math.floor((d-1)),ease:'sine.inOut'},t+1)}
 if(/^q\d/.test(n)){F('.qn',{scale:0,rotation:-180,ease:back},.1);F('.qc',{y:-120,scale:.8,opacity:0,ease:back},.1);F('.op',{scale:.3,opacity:0,stagger:.09,ease:back},.35);tl.fromTo(q('.fill'),{scaleX:1},{scaleX:0,duration:d-.4,ease:'none'},t+.3);tl.to(q('.fill'),{background:'#ff3b3b',duration:.3},t+d-1.6);q('.op').forEach((_,k)=>fx(t+.4+k*.09,'pop'));[3.5,4,4.5].forEach(x=>fx(t+x,'tick'))}
 if(/^poster/.test(n)){const k=+n[6];tl.fromTo(q('.blur'),{scale:1,rotation:-3},{scale:1.25,rotation:3,duration:d+.4,ease:'none'},t);tl.fromTo(q('.pos'),{y:1100,rotation:k%2?22:-22},{y:0,rotation:k%2?2:-2,duration:.5,ease:back},t+.05);tl.to(q('.pos'),{rotation:k%2?-1:1,scale:1.02,duration:d-.6,ease:'none'},t+.6);tl.fromTo(q('.shine'),{x:0},{x:1700,duration:.7,ease:'power1.inOut'},t+.9);F('.kick',{x:-700},.1);F('.pn',{x:-900},.2);F('.pn span',{scale:0,ease:back},.4);F('.th img',{y:200,opacity:0,stagger:.05},.4)}
 if(n=='tip'){F('.kick',{y:-250},.2);q('.tip').forEach((x,k)=>{const a=.5+k*2;tl.from(x,{y:1100,rotation:k%2?14:-14,duration:.5,ease:back},t+a);tl.from(x.querySelector('svg'),{scale:0,rotation:-120,duration:.4,ease:back},t+a+.25);fx(t+a+.05,'hit');tl.to(x,{y:-22,duration:.25,yoyo:true,repeat:1,ease:'sine.out'},t+7+k*.5);tl.to(x,{y:-22,duration:.25,yoyo:true,repeat:1,ease:'sine.out'},t+9+k*.5)})}
 if(n=='mb'){tl.set(q('.wash'),{opacity:0},t);tl.set(q('.wash')[0],{opacity:1},t);F('.phone',{x:-1000,rotation:-20,ease:back,duration:.5},.2);tl.to(q('.phone'),{rotation:-2,duration:.3},t+.8);F('.kick',{x:1100},.3);
  const Qs=q('.qt'),B=q('.bu'),W=q('.wash');tl.set(Qs,{opacity:0},t);for(let k=0;k<5;k++){const a=t+k*4+(k?0:.5);if(k){tl.set(W[k],{opacity:1},a);tl.fromTo(W[k],{clipPath:'circle(0px at 500px 600px)'},{clipPath:'circle(2200px at 500px 600px)',duration:.5,ease:'power2.in'},a)}
   tl.from(B[k],{scale:0,transformOrigin:'0% 100%',duration:.35,ease:back},a);fx(a,'ding');tl.to(B,{opacity:j=>j==k?1:(j<k?.45:1),duration:.2},a);tl.set(Qs[k],{opacity:1},a+.15);tl.from($('.w',Qs[k]),{y:120,opacity:0,rotation:10,stagger:.07,duration:.35,ease:back},a+.2);tl.from($('.qm',Qs[k]),{scale:0,duration:.3,ease:back},a+.15);if(k<4)tl.to(Qs[k],{x:1100,opacity:0,duration:.25,ease:'power3.in'},t+k*4+3.75)}
  tl.to(B,{opacity:1,duration:.3},t+19);q('.heart').forEach((h,k)=>{for(let r=0;r<5;r++)tl.fromTo(h,{y:0,x:0,rotation:-15},{y:-1250,x:(rnd(k,r+2)-.5)*260,rotation:20,duration:2.6,ease:'none',immediateRender:false},t+.6+r*3.9+rnd(k,r+5)*1.1)})}
 if(/^ref/.test(n)){tl.set(q('.wash'),{opacity:0},t);const W=q('.wash');let z=1;for(let a=10,k=0;a<d-5;a+=10,k++){const w=W[k%3];W.forEach(o=>tl.set(o,{zIndex:o==w?-1:(k&&o==W[(k-1)%3]?-2:-3),opacity:o==w||(k&&o==W[(k-1)%3])?1:0},t+a));tl.fromTo(w,{clipPath:k%2?'circle(0px at 1700px 800px)':'circle(0px at 420px 400px)'},{clipPath:k%2?'circle(2400px at 1700px 800px)':'circle(2400px at 420px 400px)',duration:.9,ease:'power2.inOut',immediateRender:false},t+a)}
  F('.kick',{x:1300},.15);F('.n1,.n2,.rn .tag',{x:1200,stagger:.08},.25);tl.fromTo(q('.fill'),{scaleX:0},{scaleX:1,duration:d-1.1,ease:'none'},t+.6)}
 if(n=='rujukan'){F('.kick',{y:-250},.2);F('.rj',{x:k=>k%2?1900:-1900,stagger:.14,duration:.45},.3);F('.note',{opacity:0},1.4);q('.rj').forEach((_,k)=>fx(t+.35+k*.14,'pop'))}
 if(n=='tamat'){F('.drop',{y:-250},.2);F('.ribbon',{scale:0,ease:back},.7);F('.tag',{y:500},.95);q('.conf').forEach((c,k)=>{tl.set(c,{left:rnd(k)*1900,background:['#ffd23e','#2456e6','#fffdf7','#0c9b86','#e5203a'][k%5]},t);tl.fromTo(c,{y:-40,rotation:0},{y:1250,rotation:720*(rnd(k,3)-.5),duration:2+rnd(k,4)*1.6,repeat:2,ease:'none'},t+rnd(k,5)*1.2)})}
});
const TOTAL=SC.at(-1).s+SC.at(-1).d;tl.to({},{duration:.01},TOTAL);
// muka: petak piksel yang berdenyut pada separuh kanan
const im=new Image();im.src='muka_raw.png';const cv=by('face').getContext('2d'),tmp=document.createElement('canvas'),tc=tmp.getContext('2d');
function face(t){const n=[48,36,24,18,30,20,40,24][(t*4|0)%8],c=t<.9?720:Math.round(360+Math.sin(t*2.2)*70);cv.clearRect(0,0,720,780);cv.imageSmoothingEnabled=false;cv.drawImage(im,0,0);const w=720/n|0,h=780/n|0;tmp.width=w;tmp.height=h;tc.imageSmoothingEnabled=true;tc.drawImage(im,0,0,w,h);cv.save();cv.beginPath();cv.rect(c,0,720,780);cv.clip();cv.clearRect(0,0,720,780);cv.drawImage(tmp,0,0,720,780);cv.restore()}
window.seek=f=>{const t=f/30;tl.time(t,false);if(t<7)face(t);const s=SC.find(x=>x.audio&&t>=x.s&&t<x.s+x.d);if(s){const e=by(s.n),r=LV[s.n][Math.min(LV[s.n].length-1,Math.round((t-s.s)*30))];let m=0;$('.wv i',e).forEach((b,i)=>{const v=+r.substr(i*2,2)/99;m+=v;b.style.transform=`scaleY(${.1+v*.9})`});m/=48;$('.ava',e)[0].style.transform=`scale(${1+m*.1}) rotate(${Math.sin(t*2)*4}deg)`;$('.r2',e)[0].style.transform=`scale(${1+m*.45})`;$('.r3',e)[0].style.transform=`scale(${1+m*.8})`}};
window.ready=Promise.all([document.fonts.ready,im.decode(),...[...document.images].map(i=>i.decode())]).then(()=>({frames:Math.round(TOTAL*30),fx:FX}));
