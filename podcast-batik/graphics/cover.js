// Frontpage. t = seconds since the cover starts; t>=6 is the finished still.
const LOGO=['ukm','tekad57','citra','sdg','sdg4'],LH=[70,46,53,47,58];
function coverHTML(){return `<div id=cv><canvas id=cvc width=1920 height=1080></canvas>
<div class=logos>${LOGO.map((l,i)=>`<img src="logo/${l}.png" style="height:${LH[i]}px">`).join('')}</div>
<div class=ct><div class=k>LMCR1212 &nbsp;·&nbsp; SASTERA SIBER &nbsp;·&nbsp; SET 9</div><div class=pp>Projek Podcast</div>
<h1><span>Motif</span> <span>Siapa?</span></h1><div class=sub>Batik, AI dan Harta Intelek</div></div>
<div class=who><div class=wl>DISEDIAKAN OLEH:</div>
<div class=row><b>NUR AMEERA NADIA BINTI MOHD ALI</b><i>A201675</i></div><div class=row><b>NUR AINA SAFIA BINTI JELATULAH</b><i>A200966</i></div><div class=row><b>MEI LISYA A/P MALITOU</b><i>A202446</i></div>
<div class="row pn"><span>PENSYARAH:</span><b>PROF. MADYA DR. AFIFUDDIN HUSAIRI BIN HUSSAIN</b></div></div></div>`}
function coverDraw(t){const g=document.getElementById('cvc').getContext('2d');g.setTransform(1.5,0,0,1.5,0,0);g.fillStyle=C.nila;g.fillRect(0,0,1280,720);
 const u=cl(t/2.0),d=cl((t-1.1)/1.3),px=io((t-2.4)/1.3),X=985,Y=432,Z=2.35;
 if(TH.batik){lattice(g,.62*cl(t/.8));const v=g.createLinearGradient(0,0,1280,0);v.addColorStop(0,C.nila);v.addColorStop(.42,C.nila);v.addColorStop(.62,C.nila+'00');g.fillStyle=v;g.fillRect(0,0,1280,720);
  drawMotif(g,'daun',800,600,1.25,u,d,{r:-2.2});drawMotif(g,'daun',742,300,1.0,u,d,{r:-1.05});drawMotif(g,'daun',930,640,1.0,u,d,{r:2.75})}
 else{g.globalAlpha=.30;drawMotif(g,'larat',640,640,1.5,u,0,{w:.8});drawMotif(g,'larat',700,150,1.0,u,0,{w:.8,r:2.6});g.globalAlpha=1}
 // hibiscus: hand-drawn on the left, turning into squares toward the right edge
 const edge=1330-px*310;g.save();g.beginPath();g.rect(0,0,edge,720);g.clip();drawMotif(g,'raya',X,Y,Z,u,d);g.restore();
 if(px>0){[[edge,8],[edge+88,16],[edge+168,32]].forEach(([x0,c],i,a)=>{g.save();g.beginPath();g.rect(x0,0,(a[i+1]?a[i+1][0]:1400)-x0,720);g.clip();g.fillStyle=C.nila;g.fillRect(x0,0,500,720);pixelMotif(g,'raya',X,Y,Z,c);g.restore()})}
 const s=(q,a,b,dy=26)=>{const e=document.querySelector('#cv '+q),k=ez((t-a)/b);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*dy}px)`};
 s('.logos',.15,.6,-40);s('.k',.7,.5);s('.pp',.85,.5);s('h1',1.0,.6,50);s('.sub',1.4,.5);s('.who',1.8,.6,40)}
