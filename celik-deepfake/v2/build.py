"""Bina komposisi v2 (rentak 120 BPM). build.py DL LOGO GSAP FONTS_MUKA OUT"""
import sys,os,json,subprocess as sp,base64,shutil,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
DL,LOGO,GSAP,OLD,W=[os.path.abspath(x) for x in sys.argv[1:6]]
sys.argv=['x',DL,LOGO,OLD]
from scenes import Q
FPS=30
for n in os.listdir(OLD):
    if n.endswith('.woff2') or n=='muka_raw.png': shutil.copy(f'{OLD}/{n}',W)
shutil.copy(GSAP,W)
for i in range(1,6): Image.open(f'{DL}/POSTER {i}.png').convert('RGB').save(f'{W}/p{i}.png')
g=Image.open(f'{DL}/GAMBAR PESERTA.png').convert('RGB')
for k in range(8):
    x=16+(k%4)*656; y=16+(k//4)*376; g.crop((x,y,x+640,y+360)).save(f'{W}/o{k}.png')
Image.open(f'{DL}/Screenshot 2027-01-01 224944.png').convert('RGB').crop((478,29,1372,224)).save(f'{W}/beware.png')
bub=[]
for i in range(1,6): # potong tepat pada gelembung WhatsApp asal
    im=Image.open(f'{DL}/maklum balas {i}.png').convert('RGB'); a=np.asarray(im).astype(int)
    m=np.abs(a-np.array([36,38,38])).sum(2)<6; c=np.flatnonzero(m.mean(0)>.3); r=np.flatnonzero(m.mean(1)>.3)
    b=im.crop((c[0],r[0],c[-1]+1,r[-1]+1)); b.save(f'{W}/b{i}.png'); bub.append(b.size)
print('gelembung',bub)
# ---- jadual
SC=[];t=0.
def add(n,d,**k):
    global t; SC.append(dict(n=n,s=t,d=d,**k)); t+=d
add('muka',6)
for i in range(4): add(f'peng{i}',3)
for i in range(3): add(f'obj{i}',3)
add('peserta',5);add('kuiz',2)
for i in range(10): add(f'q{i}',5)
add('hasil',2)
for i in range(1,6): add(f'poster{i}',4)
add('tip',12);add('mb',20)
def dur(p): return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
REF=[('NUR AMEERA NADIA','BINTI MOHD ALI','A201675','REFLEKSI AHLI 1 (AMEERA).mp3'),('NUR AINA SAFIA','BINTI JELATULAH','A200966','REFLEKSI AHLI 2 (AINA).mp3'),('MEI LISYA','A/P MALITOU','A202446','REFLEKSI AHLI 3 (MEY).mp3')]
LEAD=.6
for i,r in enumerate(REF):
    d=np.ceil((LEAD+dur(f'{DL}/{r[3]}')+.5)*2)/2
    if i==2:
        while (t+d)%2: d+=.5
    add(f'ref{i}',float(d),audio=r[3],lead=LEAD)
add('rujukan',8);add('tamat',6)
# ---- paras suara setiap bingkai
def levels(p,d,NB=48):
    a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-']),dtype=np.float32)
    e=np.geomspace(90,4500,NB+1);fr=np.fft.rfftfreq(1024,1/16000);w=np.hanning(1024);M=[]
    ix=[np.flatnonzero((fr>=e[k])&(fr<e[k+1])) if ((fr>=e[k])&(fr<e[k+1])).any() else np.array([np.abs(fr-e[k]).argmin()]) for k in range(NB)]
    for i in range(int(d*FPS)):
        o=int((i/FPS-LEAD)*16000);q=a[max(o,0):max(o+1024,0)];q=np.pad(q,(0,1024-len(q)))
        m=np.abs(np.fft.rfft(q*w));M.append([20*np.log10(m[j].max()+1e-4) for j in ix])
    M=np.array(M);M=np.clip((M-np.percentile(M,98)+40)/40,0,1)
    for i in range(1,len(M)): M[i]=np.maximum(M[i],M[i-1]*.84)
    return [''.join(f'{int(v*99):02d}' for v in r) for r in M]
LV={s['n']:levels(f"{DL}/{s['audio']}",s['d']) for s in SC if 'audio' in s}
json.dump(SC,open(f'{W}/sched.json','w'))
# ---- HTML
def L(x): return f'file://{LOGO}/{x}.png'
logos='<div class=logos>'+''.join(f'<img src="{L(n)}" style="height:{h}px">' for n,h in [('ukm',92),('tekad57',66),('citra',72),('sdg',64),('sdg4',86)])+'</div>'
def sec(n,bg,html,pat='burst',tick=True,pre=''):
    tk=('<div class=tick><div class=tk>'+'REAL KE AI? &nbsp;✦&nbsp; SEMAK DAHULU &nbsp;✦&nbsp; BARU KONGSI &nbsp;✦&nbsp; '*5+'</div></div>') if tick else ''
    return f'<section id={n} class="{bg}">{pre}<div class="pat {pat}"></div><div class=dots></div>{html}{tk}</section>'
def words(t,cls=''): return ' '.join(f'<span class="w {cls}">{x}</span>' for x in t.split(' '))
H=[]
H.append(sec('muka','ye',f'''<div class="drop">{logos}</div>
<div class="tag abs in-l" style="left:110px;top:200px">LMCP1022 &nbsp;·&nbsp; SET 9 &nbsp;·&nbsp; PROJEK KOMUNITI</div>
<div class="abs hero" style="left:96px;top:262px"><span class="ch re">Real</span> <span class="ch bl">ke</span> <span class="ch pk">AI?</span></div>
<div class="abs ribbon in-l" style="left:110px;top:510px">Bengkel Mini Celik Deepfake</div>
<div class="card abs in-u" style="left:100px;top:640px;width:1010px;padding:24px 34px"><div class=small>DISEDIAKAN OLEH:</div>
<div class=row><span>NUR AMEERA NADIA BINTI MOHD ALI</span><span>A201675</span></div><div class=row><span>NUR AINA SAFIA BINTI JELATULAH</span><span>A200966</span></div><div class=row><span>MEI LISYA A/P MALITOU</span><span>A202446</span></div><hr><div class="row l"><span><i>PENSYARAH:</i> PROF. MADYA DR. AFIFUDDIN HUSAIRI BIN HUSSAIN</span></div></div>
<canvas id=face class=abs width=720 height=780 style="left:1150px;top:200px"></canvas>
<div class="stk gr abs" style="left:1135px;top:575px">REAL?</div><div class="stk pu abs" style="left:1660px;top:760px">AI?</div>'''))
H.append(sec('peng0','pk',f'''<div class="kick abs">PENGENALAN</div><div class="big abs">{words('Projek komuniti dalam talian')}</div><div class="sub2 abs">untuk mengenali kandungan palsu <mark>janaan AI</mark></div>'''))
H.append(sec('peng1','bl',f'''<div class="kick abs">PENGENALAN</div><div class="big abs">{words('Apa itu deepfake?')}</div><div class="sub2 abs" style="top:480px;font-size:72px"><mark>Gambar, video atau suara</mark> yang dijana atau diubah dengan AI sehingga kelihatan benar</div>''','grid'))
H.append(sec('peng2','na',f'''<div class="kick abs">PENGENALAN</div><div class="big abs" style="font-size:112px;top:210px">{words('Boleh disalahgunakan untuk')}</div>
<div class="stamp abs" style="left:110px;top:500px">PENIPUAN</div><div class="stamp abs" style="left:640px;top:640px">PENYAMARAN IDENTITI</div><div class="stamp abs" style="left:1040px;top:460px">MAKLUMAT PALSU</div>''','stripe'))
H.append(sec('peng3','te',f'''<div class="kick abs">PENGENALAN</div><div class="duo abs in-l" style="left:130px;background:#ffb61e">Kuiz<br>interaktif</div><div class="plus abs">+</div><div class="duo abs in-r" style="left:1030px;background:#ff5c93">Poster<br>kesedaran</div><div class="sub2 abs" style="top:780px;width:1780px;font-size:56px">Belajar mengenali deepfake, sampaikan mesej kesedaran</div>'''))
O=[('Kenal pasti','Meningkatkan keupayaan peserta mengenal pasti <mark>tanda-tanda deepfake</mark> melalui kuiz interaktif.','re'),('Semak dahulu','Memupuk amalan <mark>menyemak sumber dan kesahihan</mark> kandungan sebelum mempercayai atau berkongsi.','bl'),('Hasilkan poster','Menggalakkan peserta menghasilkan <mark>poster kesedaran</mark> secara kreatif dan beretika menggunakan AI.','gr')]
for i,(a,b,c) in enumerate(O): H.append(sec(f'obj{i}',c,f'''<div class="huge abs">{i+1}</div><div class="kick abs" style="left:760px;top:170px">OBJEKTIF {i+1} / 3</div><div class="big abs" style="left:750px;top:295px;width:1120px;font-size:138px">{words(a)}</div><div class="sub2 abs" style="left:760px;top:490px;width:1040px">{b}</div>''',['burst','stripe','grid'][i]))
H.append(sec('peserta','ye','<div class="kick abs mid" style="top:60px">PESERTA BENGKEL</div>'+''.join(f'<div class="tile abs" style="left:{90+(k%4)*440}px;top:{230+(k//4)*340}px;--r:{[-3,2,-2,3,2,-3,3,-2][k]}deg"><img src=o{k}.png></div>' for k in range(8))))
H.append(sec('kuiz','pu','<div class="ttl abs" style="top:250px"><span class="ch ye2">Kuiz</span> <span class="ch wh">Kenali</span><br><span class="ch wh">Deepfake</span></div><img class="bew abs" src=beware.png>'))
CB=['pu','bl','te','re','na']
for i,(q,a) in enumerate(Q):
    two=len(a)==2
    H.append(sec(f'q{i}',CB[i%5],f'''<div class="qn abs">{i+1}</div><div class="qh abs">KUIZ KENALI DEEPFAKE &nbsp;·&nbsp; {i+1} / 10</div><div class="bar abs"><div class=fill></div></div><div class="card qc abs">{q}</div>'''+''.join(f'<div class="op c{j} abs" style="left:{100+(j%2)*880}px;top:{480+(j//2)*250}px;height:{460 if two else 220}px;{"font-size:80px" if two else ""}"><b>{"ABCD"[j]}</b><span>{x}</span></div>' for j,x in enumerate(a)),['burst','grid','stripe'][i%3],False))
H.append(sec('hasil','re',''.join(f'<img class="fan abs" src=p{i}.png>' for i in range(1,6))+'<div class="ttl abs" style="top:330px"><span class="ch ye2">Hasil Karya</span><br><span class="ch wh">Peserta</span></div>'))
for i in range(1,6):
    th=''.join(f'<img src=p{k}.png class="{"on" if k==i else ""}">' for k in range(1,6))
    H.append(f'''<section id=poster{i} class=na><div class=blur style="background-image:url(p{i}.png)"></div><div class="kick abs" style="left:120px;top:190px">HASIL KARYA PESERTA</div><div class="pn abs">Poster <span>{i}</span>/5</div><div class="th abs">{th}</div><div class="pos abs"><img src=p{i}.png><div class=shine></div></div></section>''')
T=[('Perhatikan','jari, tulisan, bayang dan gerakan bibir.','<circle cx=44 cy=44 r=28 /><path d="M65 65L92 92"/>'),('Semak','cari sumber asal di saluran rasmi atau Sebenarnya.my.','<path d="M18 54L42 78L86 24"/>'),('Berhenti','jangan terus percaya, bayar atau kongsi.','<path d="M34 12H68L90 34V68L68 90H34L12 68V34Z"/><path d="M32 51H70"/>')]
H.append(sec('tip','ye','<div class="kick abs mid" style="top:50px;font-size:64px">3 TIP MENGENAL DEEPFAKE</div>'+''.join(f'<div class="tip abs t{i}" style="left:{90+i*590}px"><svg viewBox="0 0 104 104">{s}</svg><h3>{a}</h3><p>{b}</p></div>' for i,(a,b,s) in enumerate(T))))
QU=['Apapun, projek ini terbaik!','Overall, such an awesome project!','Jujur cakap, program ni memang menghiburkan','benar-benar membuka mata saya','Aktiviti kuiz tadi sangat menarik dan berinformasi']
y=0;bb=''
for i,(w,h) in enumerate(bub):
    hh=int(700*h/w); bb+=f'<img class="bu" src=b{i+1}.png style="top:{y}px;height:{hh}px">'; y+=hh+16
print('tinggi sembang',y)
wash=lambda cs:''.join(f'<div class="wash" style="background:{c}"></div>' for c in cs)
hearts=''.join(f'<svg class="heart abs" viewBox="0 0 32 30" style="left:{1000+k*105}px"><path d="M16 29C-8 12 4-4 16 6 28-4 40 12 16 29Z" fill="{["#ffd23e","#fff","#ff9ec0"][k%3]}"/></svg>' for k in range(8))
H.append(sec('mb','te',hearts+f'''<div class="phone abs"><div class=ph><span class=av>✦</span><div>Maklum Balas Peserta</div></div><div class=chat style="height:{y}px">{bb}</div></div>
<div class="kick abs" style="left:990px;top:110px">MAKLUM BALAS PESERTA</div>'''+''.join(f'<div class="qt abs"><div class=qm>“</div><div class=qx>{words(x)}</div></div>' for x in QU),pre=wash(['#ff4f8b','#2456e6','#f08a00','#7a35d8','#0c9b86'])))
for i,(a,b,m,_) in enumerate(REF):
    H.append(sec(f'ref{i}',['pu','te','re'][i],''+f'''<div class="kick abs" style="left:780px;top:130px">REFLEKSI AHLI KUMPULAN &nbsp;{i+1} / 3</div><div class="ring abs r3"></div><div class="ring abs r2"></div><div class="ava abs">{a[0] if i!=1 else 'N'}</div><div class="rn abs"><div class=n1>{a}</div><div class=n2>{b}</div><span class=tag>{m}</span></div><div class="wv abs">{'<i></i>'*48}</div><div class="bar abs" style="top:950px"><div class=fill></div></div>''',['burst','grid','stripe'][i],False,wash([['#ff4f8b','#2456e6','#7a35d8'],['#2456e6','#f08a00','#0c9b86'],['#7a35d8','#0c9b86','#e5203a']][i])).replace(f'>{a[0]}<',f'>{["A","A","M"][i]}<'))
RJ=[('BERNAMA (30 Jun 2026)','Over 11,600 Deepfake Content Taken Down Since 2024 – Teo','bernama.com'),('TVS (30 Jun 2026)','Dewan Rakyat: 7,967 aduan ‘deepfake’ diterima MCMC setakat 15 Jun','tvsarawak.my'),('Portal Kerajaan Malaysia','Hotline NSRC 997','malaysia.gov.my'),('MCMC','Portal semakan fakta Sebenarnya.my','sebenarnya.my'),('MIT Media Lab','Detect Fakes','media.mit.edu/projects/detect-fakes')]
H.append(sec('rujukan','bl','<div class="kick abs mid" style="top:50px;font-size:64px">SUMBER RUJUKAN</div>'+''.join(f'<div class="card rj abs" style="top:{185+k*145}px"><b>{k+1}</b><div><strong>{a}</strong> {b}<br><em>{u}</em></div></div>' for k,(a,b,u) in enumerate(RJ))+'<div class="abs note">Video ini disunting dengan bantuan AI.</div>','grid'))
H.append(sec('tamat','pk','<div class=conf></div>'*70+f'<div class=drop>{logos}</div><div class="ttl abs" style="top:270px"><span class="ch ye2">Terima</span> <span class="ch wh">Kasih</span></div><div class="ribbon abs mid2" style="top:600px">Real ke AI? Semak dahulu sebelum kongsi.</div><div class="tag abs mid2" style="top:760px">LMCP1022 &nbsp;·&nbsp; Universiti Kebangsaan Malaysia</div>'))
here=os.path.dirname(os.path.abspath(__file__))
open(f'{W}/index.html','w').write('<meta charset=utf8><style>'+open(here+'/style.css').read()+'</style><div id=stage>'+''.join(H)+'<div id=wipe></div></div><script src=gsap.min.js></script><script>const SC='+json.dumps(SC)+',LV='+json.dumps(LV)+';'+open(here+'/anim.js').read()+'</script>')
print('JUMLAH',t)
