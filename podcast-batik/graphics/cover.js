// Frontpage intro, cut to audio/intro.wav (112 BPM). t = seconds from the start; about t=6.9 is the finished still.
const LOGO=['ukm','tekad57','citra','sdg','sdg4'],LH=[70,46,53,47,58];
const BEAT=60/112,B0=2*BEAT,CAST=B0+12*BEAT,HIT=B0+20*BEAT;                 // TV switches on, beat drops, cast scene, final hit
const K={nav:'#12303F',mari:'#F6B52E',mari2:'#FBC95A',red:'#D3182B',blue:'#1F6E9E',grn:'#2F6B34',mint:'#8FE3CF',pink:'#E8558A',cream:'#FFFDF7'};
const letters=(w,c)=>`<span class=wd>${[...w].map(x=>`<i class=lt style="color:${c}">${x}</i>`).join('')}</span>`;
function coverHTML(){return `<div id=tv></div><div id=cv><canvas id=cvc width=1920 height=1080></canvas>
<div class=logos>${LOGO.map((l,i)=>`<img src="logo/${l}.png" style="height:${LH[i]}px">`).join('')}</div>
<div class=ct><div class=k>LMCR1212 &nbsp;·&nbsp; SENI SIBER &nbsp;·&nbsp; SET 9</div><div class=pp>Projek Podcast</div>
<h1>${letters('Motif',K.red)} ${letters('Siapa?',K.blue)}</h1><div class=sub>Batik, AI dan Harta Intelek</div></div>
<div class=who><div class=wl>DISEDIAKAN OLEH:</div>
<div class=row><b>NUR AMEERA NADIA BINTI MOHD ALI</b><i>A201675</i></div><div class=row><b>NUR AINA SAFIA BINTI JELATULAH</b><i>A200966</i></div><div class=row><b>MEI LISYA A/P MALITOU</b><i>A202446</i></div>
<div class="row pn"><span>PENSYARAH:</span><b>PROF. MADYA DR. AFIFUDDIN HUSAIRI BIN HUSSAIN</b></div></div><canvas id=noi width=320 height=180></canvas></div>`}
const bpm=t=>{const q=(t-B0)/BEAT;return q<0?0:Math.exp(-4.5*(q%1))},hsh=n=>{n=Math.sin(n*127.1)*43758.5;return n-Math.floor(n)};
function rays(g,x,y,a,c1,c2){g.fillStyle=c1;g.fillRect(0,0,1280,720);g.fillStyle=c2;for(let i=0;i<16;i++){const p=a+i*Math.PI/8;g.beginPath();g.moveTo(x,y);g.lineTo(x+1700*Math.cos(p),y+1700*Math.sin(p));g.lineTo(x+1700*Math.cos(p+.196),y+1700*Math.sin(p+.196));g.fill()}}
function bars(g,x,y,w,h,t,cols,n=26){const s=Math.floor((t-B0)/(BEAT/2)),f=((t-B0)/(BEAT/2))%1,q=w/n;for(let i=0;i<n;i++){const v=k=>.18+.82*hsh(i*3.7+k*11.3)*Math.sin((i+.5)/n*Math.PI),a=t<B0?.04:(v(s-1)+(v(s)-v(s-1))*ez(f*2.2))*(1-.35*f),H=Math.max(6,h*a);g.fillStyle=cols[i%cols.length];g.beginPath();g.roundRect(x+i*q,y-H,q*.62,H,q*.3);g.fill()}}
// studio microphone, its grille woven from kawung petals
function mic(g,x,y,s,r=0){g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);g.lineJoin=g.lineCap='round';g.strokeStyle=K.nav;g.lineWidth=9;const S=(f,p)=>{g.fillStyle=f;g.beginPath();p();g.fill();g.stroke()};
 g.lineWidth=20;g.beginPath();g.moveTo(0,190);g.lineTo(0,330);g.stroke();g.lineWidth=9;S(K.red,()=>g.roundRect(-100,318,200,34,14));
 g.lineWidth=30;g.beginPath();g.arc(0,30,128,.05,Math.PI-.05);g.stroke();g.lineWidth=13;g.strokeStyle=K.red;g.beginPath();g.arc(0,30,128,.05,Math.PI-.05);g.stroke();g.strokeStyle=K.nav;g.lineWidth=9;
 S(K.mint,()=>g.roundRect(-150,6,44,40,8));S(K.mint,()=>g.roundRect(106,6,44,40,8));
 S(K.red,()=>g.roundRect(-92,-10,184,150,[10,10,80,80]));S('#F04A44',()=>g.roundRect(-104,2,208,34,10));S('#F04A44',()=>g.roundRect(-96,52,192,24,10));
 S(K.mint,()=>g.roundRect(-92,-196,184,200,[92,92,8,8]));g.save();g.beginPath();g.roundRect(-88,-192,176,192,[88,88,6,6]);g.clip();g.fillStyle=K.nav;
 for(let j=-7;j<1;j++)for(let i=-4;i<5;i++){const a=i*30+(j&1)*15,b=j*27-6;for(let k=0;k<4;k++){g.save();g.translate(a,b);g.rotate(k*Math.PI/2+.785);g.beginPath();g.ellipse(0,-7.5,3.1,5.6,0,0,7);g.fill();g.restore()}}
 g.fillStyle='#ffffff66';g.beginPath();g.ellipse(-54,-128,12,46,.32,0,7);g.fill();g.restore();g.restore()}
function coverDraw(t){const g=document.getElementById('cvc').getContext('2d');g.setTransform(1.5,0,0,1.5,0,0);const p=bpm(t),b=t-B0,FX=1030,FY=410;
 rays(g,FX,FY,t*.09,K.mari,K.mari2);const m=g.createLinearGradient(0,0,1280,0);m.addColorStop(0,K.mari);m.addColorStop(.3,K.mari+'cc');m.addColorStop(.6,K.mari+'00');g.fillStyle=m;g.fillRect(0,0,1280,720);
 if(TH.batik)lattice(g,.5);
 g.fillStyle=K.pink;g.beginPath();for(let i=0;i<=90;i++){const a=i/90*6.2832,r=(296+16*p)*back((b-.05)/.5)*(1+.045*Math.cos(a*12+t*.8));g.lineTo(FX+r*Math.cos(a),FY+r*Math.sin(a))}g.fill();
 bars(g,676,692,600,300,t,[K.blue,K.red,K.grn,K.blue,K.cream]);
 const u=cl((b-.1)/1.3),d=cl((b-.45)/.9),px=io((b-1.7)/.9),Z=2.02*(1+.025*p),edge=1400-px*335;
 drawMotif(g,'daun',860,250,1.0,u,d,{r:-1.0});drawMotif(g,'daun',1200,650,1.05,u,d,{r:2.4});
 g.save();g.beginPath();g.rect(0,0,edge,720);g.clip();drawMotif(g,'raya',FX,FY,Z,u,d);g.restore();
 if(px>0)[[edge,8],[edge+70,16],[edge+140,30]].forEach(([x0,c],i,a)=>{g.save();g.beginPath();g.rect(x0,0,(a[i+1]?a[i+1][0]:1500)-x0,720);g.clip();pixelMotif(g,'raya',FX,FY,Z,c);g.restore()});
 const mk=back((b-.15)/.5);mic(g,806,430+(1-mk)*560,.78*(1+.03*p),-.14+.03*Math.sin(b*Math.PI/BEAT));
 for(let i=0;i<31;i++){const x=i*43;g.fillStyle=[K.red,K.grn,K.blue][i%3];g.beginPath();g.moveTo(x-20,720);g.quadraticCurveTo(x-17,705,x,692);g.quadraticCurveTo(x+17,705,x+20,720);g.fill();g.strokeStyle=K.cream;g.lineWidth=2;g.stroke()}
 const s=(q,a,w,dx,dy)=>{const e=document.querySelector('#cv '+q),k=back((b-a)/w);e.style.opacity=cl((b-a)/.12);e.style.transform=`translate(${(1-k)*dx}px,${(1-k)*dy}px)`};
 s('.logos',.1,.45,0,-130);s('.k',.55,.4,-80,0);s('.pp',.65,.4,-80,0);s('.sub',1.25,.4,-80,0);s('.who',1.45,.5,0,200);
 document.querySelectorAll('#cv .lt').forEach((e,i)=>{const a=i*BEAT/8,k=back((b-a)/.34),w=Math.sin((b-a)*3.4-i*.55)*2.2*cl(b-1.2);e.style.opacity=cl((b-a)/.06);e.style.transform=`translateY(${(1-k)*70+w}px) scale(${.3+.7*k}) rotate(${(1-k)*(i%2?28:-28)}deg)`});
 // old TV switching on: a bright line opens into a small screen, snow, then the camera dives in on the beat
 const cv=document.getElementById('cv'),tv=document.getElementById('tv'),no=document.getElementById('noi');if(t<B0+.12){const o=ez((t-.14)/.16),v=ez((t-.27)/.2),z=.36+.03*cl(t)+.61*Math.pow(cl((t-B0+.3)/.3),3);tv.style.display='';cv.style.transform=`scale(${z*o},${z*Math.max(.012,v)})`;cv.style.borderRadius=46*(1-cl((t-B0+.12)/.12))+'px';cv.style.boxShadow='0 0 160px 26px #7fd6ffb0';
  const h=no.getContext('2d'),I=h.createImageData(320,180),n=Math.floor(t*25);let sd=n*7919+13;for(let i=0;i<I.data.length;i+=4){sd=(sd*1103515245+12345)&0x7fffffff;const y=(i/4/320|0),l=((sd>>16)&255)*.75+((y+n*9)%60<10?70:0);I.data[i]=l;I.data[i+1]=l*1.04;I.data[i+2]=l*1.12;I.data[i+3]=255}h.putImageData(I,0,0);no.style.opacity=t<B0?1:0;
  const f=cl(1-(t-B0)/.12);no.style.display='';if(t>=B0){no.style.opacity=f;h.fillStyle='#fff';h.fillRect(0,0,320,180)}}
 else{tv.style.display='none';no.style.display='none';cv.style.transform='';cv.style.borderRadius='';cv.style.boxShadow=''}}
// cast scene, all on one canvas so the talk can be revealed through a hole in it
const CAS=[['A','Pengacara',['Nur Aina Safia','binti Jelatulah'],K.blue,'#2F86BC'],['L','Pereka batik',['Nur Ameera Nadia','binti Mohd Ali'],K.red,'#E8434F'],['M','Pengguna AI',['Mei Lisya','a/p Malitou'],K.grn,'#458A49']],CIM={};
const loadCast=dir=>Promise.all(CAS.map(([k])=>{const i=CIM[k]=new Image();i.src=dir+k+'.png';return i.decode()}));
function blob(g,x,y,r,rev){g.beginPath();for(let i=0;i<=80;i++){const a=(rev?-1:1)*i/80*6.2832,q=r*(1+.06*Math.sin(a*7+1)+.03*Math.sin(a*13));g[i?'lineTo':'moveTo'](x+q*Math.cos(a),y+q*Math.sin(a))}}
function castDraw(g,t){const c=t-CAST,p=bpm(t),out=(t-HIT)/.75;if(c<-.36||out>1.05)return;g.save();
 const inn=q=>-1700+2500*Math.pow(cl((c+.36-q)/.4),.8);                      // three colour bands sweep across, then the scene
 [[0,K.pink],[.07,K.blue],[.14,K.mari]].forEach(([q,f])=>{const x=inn(q);g.fillStyle=f;g.beginPath();g.moveTo(-600,0);g.lineTo(x+900,0);g.lineTo(x+660,720);g.lineTo(-600,720);g.fill()});
 if(c>.0||inn(.14)>600){g.save();const x=inn(.14);g.beginPath();g.moveTo(-600,0);g.lineTo(x+900,0);g.lineTo(x+660,720);g.lineTo(-600,720);g.clip();rays(g,640,380,t*.12,K.mari,K.mari2);
  g.font='800 92px BG';g.lineWidth=2.5;g.textBaseline='middle';for(let j=0;j<8;j++){const on=Math.floor((t-CAST)/BEAT)%8==j,dx=((j%2?1:-1)*t*90)%620;g.strokeStyle=K.red;g.fillStyle=K.red;for(let i=-1;i<4;i++){const X=i*620+dx;on?g.fillText('MOTIF SIAPA?',X,48+j*92):g.strokeText('MOTIF SIAPA?',X,48+j*92)}}
  CAS.forEach(([k,role,nm,f,f2],i)=>{const a=c-i*2*BEAT;if(a<-.05)return;const e=back((a+.05)/.42),X=34+i*410,W=392,Y=52+(1-e)*760,H=616;g.save();g.translate(X+W/2,Y+H/2);g.rotate((1-e)*.12+[-.012,.01,-.008][i]);g.translate(-W/2,-H/2);
   g.fillStyle=K.nav;g.beginPath();g.roundRect(10,12,W,H,22);g.fill();g.fillStyle=f;g.beginPath();g.roundRect(0,0,W,H,22);g.fill();g.save();g.beginPath();g.roundRect(0,0,W,H,22);g.clip();
   g.fillStyle=f2;for(let q=0;q<14;q++){const z=t*.25+q*.4488;g.beginPath();g.moveTo(W/2,250);g.lineTo(W/2+700*Math.cos(z),250+700*Math.sin(z));g.lineTo(W/2+700*Math.cos(z+.2244),250+700*Math.sin(z+.2244));g.fill()}g.globalAlpha=1;
   drawMotif(g,['cengkih','raya','rebung'][i],W-58,74,.42,cl(a/.8),cl((a-.2)/.6));
   const im=CIM[k];if(im){const s=back((a-.12)/.38),h0=[500,520,455][i]*(1+.012*p),w0=im.width*h0/im.height,bx=[0,0,0][i];g.save();g.translate(W/2+bx,H-96+(1-s)*420);g.rotate(Math.sin(t*3+i)*.012);g.drawImage(im,-w0/2,-h0,w0,h0);g.restore()}
   g.fillStyle=K.nav;g.fillRect(0,H-150,W,150);g.restore();
   g.textBaseline='alphabetic';g.textAlign='left';const n=cl((a-.25)/.3);g.save();g.beginPath();g.rect(0,H-190,W*ez(n),200);g.clip();g.fillStyle='#FFD84D';g.font='800 25px PJ';const rw=g.measureText(role).width+34;g.beginPath();g.roundRect(20,H-176,rw,46,10);g.fill();g.fillStyle=K.nav;g.fillText(role,37,H-144);g.fillStyle='#fff';g.font='800 39px BG';g.fillText(nm[0],22,H-80);g.fillText(nm[1],22,H-34);g.restore();g.restore()});
  g.restore()}
 if(out>-.12){[[-.12,K.red],[-.05,K.blue],[.02,K.cream]].forEach(([q,f])=>{const r=1150*io(out-q);if(r>0){g.fillStyle=f;blob(g,640,340,r);g.fill()}});const r=1250*io(out-.12);if(r>0){g.globalCompositeOperation='destination-out';blob(g,640,340,r);g.fill()}}
 g.restore()}
