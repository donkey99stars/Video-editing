// Batik motifs drawn the way canting works: wax line first, dye after, and pixels when AI takes over.
const THEMES={
 biru:{bg:'#427A9F',ink:'#FFFFFF',acc:'#FFD84D',onacc:'#12303F',mid:'#17405A',f1:'#D3182B',f1b:'#E32A38',f2:'#2C4A1E',f2b:'#3A5E25',f3:'#FFD84D',f4:'#F08A3C',t1:'#17405A',t2:'#2C4A1E',lab:'#C2152A',sting:'#C4162A',stl:'#FFE27A',panel:'#17405A',paperink:'#12303F',batik:1}, // bg, ink = wax line + text on bg, acc = highlight, onacc = text on highlight, sting = section card
 nila:{bg:'#17164A',ink:'#FFF7E6',acc:'#FFB52E',onacc:'#17164A',mid:'#23216B',f1:'#E23B6D',f1b:'#F0567F',f2:'#17A398',f2b:'#1FBBAE',f3:'#FFB52E',f4:'#6FA8FF',t1:'#3A2FA0',t2:'#7A2E8E',lab:'#B0214F',sting:'#E23B6D',stl:'#FFE3A8'},
 soga:{bg:'#35170E',ink:'#FBEBCB',acc:'#E9AE45',onacc:'#35170E',mid:'#5A2A17',f1:'#B4441F',f1b:'#CB5B2B',f2:'#5E7340',f2b:'#738A4E',f3:'#E9AE45',f4:'#C98B4B',t1:'#7A3B1D',t2:'#8A2F1B',lab:'#963517',sting:'#A23A1A',stl:'#FBD48A',disp:'FR',h1:'100px',gap:158},
 cerah:{bg:'#FFF8EA',ink:'#1E2A78',acc:'#D93A2B',onacc:'#FFF8EA',mid:'#FFE9BF',f1:'#F2604D',f1b:'#FF8069',f2:'#1BA39C',f2b:'#3DBDB4',f3:'#FFC43D',f4:'#7DB4F0',t1:'#FFD879',t2:'#BFE3DF',lab:'#FFC43D',sting:'#FFC43D',stl:'#B52A1E',edge:'#1E2A78'},
 pantai:{bg:'#05474C',ink:'#FFF9EC',acc:'#FFD34E',onacc:'#05474C',mid:'#0B6066',f1:'#FF7A3D',f1b:'#FF965F',f2:'#F2709C',f2b:'#F78DB1',f3:'#FFD34E',f4:'#7FE0D3',t1:'#0E8088',t2:'#B8456F',lab:'#B8431A',sting:'#E8602A',stl:'#FFF0BD'}};
const TN=new URLSearchParams(location.search).get('theme')||'biru',TH=THEMES[TN];
const C={nila:TH.bg,nila2:TH.mid,lilin:TH.ink,kunyit:TH.f3,mengkudu:TH.f1,mengkudu2:TH.f1b,daun:TH.f2,daun2:TH.f2b,langit:TH.f4};
for(const k in TH)document.documentElement.style.setProperty('--'+k,TH[k]);document.documentElement.style.setProperty('--paperink',TH.paperink||TH.bg);document.documentElement.style.setProperty('--sb',TH.panel||TH.bg);document.documentElement.style.setProperty('--capbg',TH.panel||'transparent');document.documentElement.style.setProperty('--disp',TH.disp||'BG');document.documentElement.style.setProperty('--edge',TH.edge||'transparent');
const NS='http://www.w3.org/2000/svg',_m=document.createElementNS(NS,'path');
const P=(d,fill,delay=0,dur=1,w=3)=>{_m.setAttribute('d',d);return{d,p:new Path2D(d),len:_m.getTotalLength(),fill,delay,dur,w}};
const rot=(d,a)=>{ // rotate absolute-coordinate path about 0,0
  const c=Math.cos(a),s=Math.sin(a);let i=0,x;return d.replace(/-?\d+\.?\d*/g,n=>{n=+n;if(i++%2==0){x=n;return'@'+n}return'#'+n}).replace(/@(-?[\d.e-]+)([ ,]+)#(-?[\d.e-]+)/g,(_,a1,sp,b)=>`${(a1*c-b*s).toFixed(2)},${(a1*s+b*c).toFixed(2)}`)};
const circ=(x,y,r)=>`M${x-r},${y} A${r},${r} 0 1 1 ${x+r},${y} A${r},${r} 0 1 1 ${x-r},${y} Z`;
const MOTIF={};
{const L=[];const pet='M0,0 C-22,-20 -60,-52 -50,-92 C-44,-112 -26,-104 -16,-114 C-6,-122 8,-110 20,-112 C36,-114 50,-100 50,-84 C54,-50 20,-22 0,0 Z';
 const vs=['M0,-14 C-4,-44 -6,-70 -8,-94','M0,-14 C-12,-40 -26,-62 -34,-80','M0,-14 C10,-40 22,-62 32,-82'];
 for(let k=0;k<5;k++){const a=k*Math.PI*2/5;L.push(P(rot(pet,a),k%2?C.mengkudu:C.mengkudu2,k*.1,.45,3.4))}
 for(let k=0;k<5;k++)vs.forEach((v,j)=>L.push(P(rot(v,k*Math.PI*2/5),null,.4+k*.05+j*.02,.3,2)));
 L.push(P(circ(0,0,13),C.nila2,.55,.2,3));L.push(P('M0,0 C18,-14 38,-26 66,-34',null,.6,.25,5));
 [[70,-36],[62,-42],[60,-27],[50,-36],[72,-26],[48,-22]].forEach(([x,y],i)=>L.push(P(circ(x,y,4),C.kunyit,.7+i*.03,.12,2)));
 MOTIF.raya=L;}
{const L=[];const pet='M0,-10 C-34,-28 -38,-70 0,-100 C38,-70 34,-28 0,-10 Z',inn='M0,-24 C-14,-38 -16,-58 0,-74 C16,-58 14,-38 0,-24 Z',st='M0,-14 C0,-40 0,-60 0,-72';
 for(let k=0;k<4;k++)L.push(P(rot(pet,k*Math.PI/2),k%2?C.daun:C.daun2,k*.12,.4,3.4));
 for(let k=0;k<4;k++)L.push(P(rot(inn,k*Math.PI/2),C.kunyit,.4+k*.05,.25,2.2));
 for(let k=0;k<4;k++){const a=Math.PI/4+k*Math.PI/2;L.push(P(rot(st,a),null,.5+k*.04,.2,3));L.push(P(circ(80*Math.sin(a),-80*Math.cos(a),8),C.mengkudu,.62+k*.04,.15,2.5))}
 L.push(P(circ(0,0,14),C.mengkudu,.7,.2,3));MOTIF.cengkih=L;}
{const L=[];[-68,0,68].forEach((x,i)=>{const t=(w,h,b)=>`M${x-w},${b} C${x-w},${b-h*.45} ${x-w*.35},${b-h*.7} ${x},${b-h} C${x+w*.35},${b-h*.7} ${x+w},${b-h*.45} ${x+w},${b} Z`;
 const d=i*.15;L.push(P(t(33,190,95),i==1?C.mengkudu:C.langit,d,.4,3.4));L.push(P(t(21,132,95),i==1?C.kunyit:C.nila2,d+.2,.3,2.6));L.push(P(t(10,76,95),i==1?C.nila2:C.kunyit,d+.35,.2,2.2));L.push(P(circ(x,-112,5),C.kunyit,d+.5,.12,2))});
 L.push(P('M-108,99 L108,99',null,.55,.3,4));MOTIF.rebung=L;}
{const L=[];const spi=(cx,cy,r,a0,turn,dir)=>{let d='';for(let i=0;i<=40;i++){const u=i/40,a=a0+dir*u*turn,q=r*(1-u*.86);d+=(i?'L':'M')+(cx+q*Math.cos(a)).toFixed(1)+','+(cy+q*Math.sin(a)).toFixed(1)+' '}return d};
 L.push(P('M-112,60 C-92,-10 -62,-40 -30,-22 C4,-2 -2,46 34,44 C70,42 76,-20 112,-62',null,0,.6,5));
 L.push(P(spi(-54,12,38,-1.7,8.6,1),null,.25,.4,4));L.push(P(spi(52,2,38,1.5,8.6,1),null,.35,.4,4));L.push(P(spi(-4,-52,30,1.9,8,-1),null,.45,.35,3.6));
 const leaf=(x,y,a,s)=>{const c=Math.cos(a)*s,n=Math.sin(a)*s,p=(u,v)=>`${(x+u*c-v*n).toFixed(1)},${(y+u*n+v*c).toFixed(1)}`;return`M${p(0,0)} C${p(.2,-.42)} ${p(.7,-.42)} ${p(1,0)} C${p(.7,.42)} ${p(.2,.42)} ${p(0,0)} Z`};
 [[-104,34,-2.3,40,C.daun],[-84,-6,-1.9,40,C.mengkudu],[-36,-24,-1.0,34,C.daun],[8,34,1.9,42,C.mengkudu],[44,43,1.2,40,C.daun],[84,8,.5,38,C.kunyit],[98,-32,-2.4,38,C.mengkudu],[108,-58,-1.0,34,C.daun],[-96,22,.9,36,C.kunyit]].forEach(([x,y,a,s,f],i)=>L.push(P(leaf(x,y,a,s),f,.4+i*.05,.25,2.6)));
 MOTIF.larat=L;}
{const L=[];const y=C.kunyit;const q=(d,f,a,b,w)=>{const o=P(d,f,a,b,w);o.line=y;o.leaf=1;L.push(o)};
 q('M0,112 C-34,100 -40,84 -56,70 C-54,54 -66,38 -60,18 C-62,2 -48,-14 -46,-34 C-34,-52 -22,-84 6,-118 C16,-92 36,-70 38,-46 C52,-28 48,-8 56,12 C52,30 58,48 44,64 C40,84 24,100 0,112 Z',C.daun,0,.6,4);
 q('M0,150 C2,90 -8,20 6,-100',null,.2,.5,4);
 [[70,-46,44],[34,-52,4],[-2,-44,-34],[-36,-28,-68]].forEach(([y0,x1,y1],i)=>{q(`M-1,${y0} C-16,${y0-6} -34,${y0-14} ${x1},${y1}`,null,.4+i*.06,.25,2.6);q(`M0,${y0-8} C14,${y0-14} 30,${y0-22} ${-x1*.86},${y1-8}`,null,.44+i*.06,.25,2.6)});
 MOTIF.daun=L;}
if(TH.batik)MOTIF.larat.forEach(q=>q.line=C.kunyit);
// isen-isen: the rows of wax dots that fill petals and leaves on hand-drawn batik
function isen(g,q){g.fillStyle=q.leaf?C.kunyit:C.lilin;g.beginPath();const dot=(x,y,r)=>{g.moveTo(x+r,y);g.arc(x,y,r,0,7)};
 if(q.leaf){for(let v=-130;v<130;v+=9)for(let x=6;x<62;x+=6.2){const y=v-x*.62-x*x*.004;dot(x,y,1.35);dot(-x,y+4,1.35)}}
 else for(let r=24;r<124;r+=7.6){const n=Math.round(6.283*r/8.6);for(let i=0;i<n;i++){const a=i/n*6.283;dot(r*Math.cos(a),r*Math.sin(a),1.75)}}g.fill()}
// pale four-petal lattice behind everything
let _lat;function lattice(g,alpha,shift=0){if(!_lat){const s=84,c=document.createElement('canvas');c.width=c.height=s*2;const h=c.getContext('2d');h.scale(2,2);h.strokeStyle=h.fillStyle='#fff';h.lineWidth=1.3;
  const fl=(x,y,k)=>{for(let i=0;i<4;i++){h.save();h.translate(x,y);h.rotate(i*Math.PI/2+Math.PI/4*k);h.beginPath();h.moveTo(0,-5);h.bezierCurveTo(-15,-14,-12,-31,0,-26);h.bezierCurveTo(12,-31,15,-14,0,-5);h.stroke();h.beginPath();h.arc(0,-17,1.3,0,7);h.arc(0,-12.5,1,0,7);h.arc(0,-21.5,1,0,7);h.fill();h.restore()}h.beginPath();h.arc(x,y,4,0,7);h.stroke()};
  [[0,0],[s,0],[0,s],[s,s]].forEach(([x,y])=>fl(x,y,0));fl(s/2,s/2,0);
  [[s/2,0],[0,s/2],[s,s/2],[s/2,s]].forEach(([x,y])=>{h.beginPath();h.arc(x,y,2.6,0,7);h.fill();for(let i=0;i<8;i++){h.beginPath();h.arc(x+8*Math.cos(i*.785),y+8*Math.sin(i*.785),1.1,0,7);h.fill()}});_lat=c}
 g.save();g.globalAlpha=alpha;g.translate(-shift%84,-shift*.6%84);const p=g.createPattern(_lat,'repeat');p.setTransform(new DOMMatrix().scale(.5));g.fillStyle=p;g.fillRect(-90,-90,1500,960);g.restore()}
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ez=x=>{x=cl(x);return 1-Math.pow(1-x,3)},io=x=>{x=cl(x);return x*x*(3-2*x)},back=x=>{x=cl(x);const c=1.7;return Math.max(0,1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2))};
// u: 0..1 wax progress, dye: 0..1 colour bleed
function drawMotif(g,name,x,y,s,u,dye,o={}){g.save();g.translate(x,y);g.rotate(o.r||0);g.scale(s,s);g.lineCap=g.lineJoin='round';const A=g.globalAlpha;
 for(const q of MOTIF[name]){const k=cl((u*1.0-q.delay*.72)/(q.dur*.72));
  if(q.fill&&dye>0){const f=ez(dye*1.6-q.delay*.6);if(f>0){g.save();g.clip(q.p);g.globalAlpha=A*f;g.fillStyle=q.fill;if(TH.batik&&q.fill!=C.kunyit&&!q.leaf&&(name=='raya')){const G=g.createRadialGradient(0,0,8,0,0,118);G.addColorStop(0,'#6E0A1A');G.addColorStop(.42,'#A81022');G.addColorStop(.75,q.fill);g.fillStyle=G}g.beginPath();g.arc(0,0,170*f,0,7);g.fill();if(TH.batik&&s>.35&&name!='larat'&&name!='rebung'&&q.w>3){g.globalAlpha=A*cl(f*2-1);isen(g,q)}g.restore()}}
  if(k>0){g.strokeStyle=o.wax||q.line||C.lilin;g.lineWidth=q.w*(o.w||1);g.setLineDash([q.len*k,q.len+10]);g.stroke(q.p)}}
 g.restore()}
const _c={};
function pixelMotif(g,name,x,y,s,cell,o={}){ // the same motif as an AI-ish mosaic
 const n=Math.round(250*s/cell),id=name+n;let t=_c[id];
 if(!t){const big=document.createElement('canvas');big.width=big.height=500;drawMotif(big.getContext('2d'),name,250,250,2,1,1);t=document.createElement('canvas');t.width=t.height=n;const h=t.getContext('2d');h.imageSmoothingQuality='high';h.drawImage(big,0,0,n,n);_c[id]=t}
 g.save();g.imageSmoothingEnabled=false;g.drawImage(t,x-125*s,y-125*s,250*s,250*s);g.restore()}
