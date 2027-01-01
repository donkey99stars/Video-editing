"""Babak video LMCP1022. Setiap elemen: <div class=el data-t=masuk data-a=animasi>."""
import sys,json,os
DL,LOGO,W=sys.argv[1:4]
FPS=25
def f(n): return 'file://'+os.path.abspath(os.path.join(DL,n)).replace(' ','%20')
def el(html,x,y,w,t=0,a='up',h=None,cls='',hold='',style=''):
    hh=f'height:{h}px;' if h else ''
    return f'<div class="el {cls}" data-t="{t}" data-a="{a}" data-hold="{hold}" style="left:{x}px;top:{y}px;width:{w}px;{hh}{style}">{html}</div>'
def pill(t,hold='',at=0): return el(f'<span class="pill">{t}</span>',0,46,1920,at,'down',hold=hold,style='text-align:center')
logos=''.join(f'<img src="file://{os.path.abspath(LOGO)}/{n}.png" style="height:{h}px">' for n,h in [('ukm',92),('tekad57',66),('citra',72),('sdg',64),('sdg4',86)])
def logobar(y,t): return el(f'<div class="logos">{logos}</div>',300,y,1320,t,'down')
S=[]
def scene(name,dur,*els,**k): S.append(dict(name=name,dur=dur,html=''.join(els),**k))

scene('01_muka_depan',7,logobar(34,.1),
 el('LMCP1022 &nbsp;·&nbsp; SET 9',110,205,700,.5,'left',cls='tag'),
 el('Projek Komuniti',110,282,900,.7,'left',cls='sub'),
 el('<span class="title"><b class=r>Real</b> <b class=b>ke AI?</b></span>',100,340,1000,.9,'left'),
 el('Bengkel Mini Celik Deepfake',110,545,1000,1.3,'left',cls='sub'),
 el('''<div class=small>DISEDIAKAN OLEH:</div>
 <div class=row><span>NUR AMEERA NADIA BINTI MOHD ALI</span><span>A201675</span></div>
 <div class=row><span>NUR AINA SAFIA BINTI JELATULAH</span><span>A200966</span></div>
 <div class=row><span>MEI LISYA A/P MALITOU</span><span>A202446</span></div><hr>
 <div class=row><span><i>PENSYARAH:</i> PROF. MADYA DR. AFIFUDDIN HUSAIRI BIN HUSSAIN</span></div>''',100,655,1010,1.8,'up',cls='card',style='padding:26px 34px'),
 el(f'<img src="file://{os.path.abspath(W)}/muka.png" style="width:720px">',1150,215,720,.6,'right'))

scene('02a_pengenalan',18,pill('Pengenalan'),
 el('''“Real ke AI? Bengkel Mini Celik Deepfake” ialah projek komuniti dalam talian yang membantu peserta mengenali kandungan palsu janaan kecerdasan buatan (AI).''',190,190,1540,.5,'up',cls='card para'),
 el('''<b>Deepfake</b> ialah gambar, video atau suara yang dijana atau diubah dengan AI sehingga kelihatan benar. Kandungan sebegini boleh disalahgunakan untuk penipuan, penyamaran identiti dan penyebaran maklumat palsu.''',190,420,1540,4,'up',cls='card para'),
 el('''Peserta menguji pengetahuan mereka melalui kuiz interaktif, kemudian menghasilkan poster kesedaran dengan bantuan AI. Dengan cara ini, mereka bukan sahaja belajar mengenali deepfake, malah turut menyampaikan mesej kesedaran kepada orang lain.''',190,705,1540,9,'up',cls='card para'))
O=['Meningkatkan keupayaan peserta mengenal pasti <span style="white-space:nowrap">tanda-tanda</span> deepfake melalui kuiz interaktif.',
'Memupuk amalan menyemak sumber dan kesahihan kandungan sebelum mempercayai atau berkongsi.',
'Menggalakkan peserta menghasilkan poster kesedaran secara kreatif dan beretika menggunakan AI.']
def num(i,t): return f'<div class=num><span class="n n{i}">{i}</span><div>{t}</div></div>'
scene('02b_objektif',11,pill('Objektif'),*[el(num(i+1,o),210,215+i*260,1500,.5+i*2.4,'left',cls='card',style='padding:42px 46px') for i,o in enumerate(O)])
scene('03_peserta',6,pill('Peserta Bengkel'),
 el(f'<img src="{f("GAMBAR PESERTA.png")}" style="width:1720px;display:block">',80,270,1760,.4,'pop',cls='card',style='padding:20px'))

scene('04_kuiz_00',3,el('<span class="title mid"><b class=r>Kuiz</b> <b class=b>Kenali Deepfake</b></span>',0,350,1920,.1,'pop',style='text-align:center'),
 el(f'<div style="width:900px;height:196px;border-radius:14px;background:url({f("Screenshot 2027-01-01 224944.png")}) -476px -27px"></div>',492,640,936,.5,'up',cls='card',style='padding:18px'))
Q=[('Apakah maksud deepfake?',['Gambar lama yang dimuat naik semula ke media sosial','Kandungan yang dijana atau diubah dengan AI supaya kelihatan benar','Video sebenar yang dirakam dengan kamera beresolusi tinggi','Akaun media sosial yang telah digodam oleh penipu']),
('Antara berikut, yang manakah boleh dipalsukan menggunakan teknologi deepfake?',['Gambar sahaja','Video sahaja','Suara dan audio sahaja','Gambar, video dan suara']),
('Yang manakah petanda bahawa sesuatu video MUNGKIN deepfake?',['Gerakan bibir tidak selari dengan suara','Video mempunyai sari kata','Video dirakam pada waktu malam','Video berdurasi kurang daripada satu minit']),
('Ketika meneliti gambar yang disyaki dijana AI, bahagian manakah yang wajar diperiksa?',['Saiz fail gambar sahaja','Jumlah tanda suka pada hantaran','Jari, tulisan, bayang dan latar belakang','Warna baju orang dalam gambar']),
('Betul atau salah: Jika tiada sebarang kecacatan pada video, video itu pasti asli.',['Betul','Salah']),
('Anda melihat video seorang tokoh terkenal menjanjikan pulangan pelaburan berganda dalam sehari. Apakah tindakan terbaik?',['Melabur sedikit dahulu untuk mencuba','Berkongsi video supaya rakan turut untung','Bertanya kepada pengguna di ruangan komen','Menyemak saluran rasmi dan tidak menekan pautan']),
('Anda menerima panggilan yang bunyinya seperti ahli keluarga dan meminta wang segera. Apakah tindakan pertama anda?',['Tamatkan panggilan dan hubungi semula nombor asalnya','Pindahkan wang kerana suaranya memang sama','Berikan nombor akaun dan kod TAC kepadanya','Minta pemanggil menghantar nombor akaun lain']),
('Platform manakah boleh digunakan untuk menyemak kesahihan berita tular di Malaysia?',['Shopee','Canva','Sebenarnya.my','Google Classroom']),
('Anda baru tersedar telah memindahkan wang kepada penipu dalam talian. Apakah tindakan paling segera?',['Menunggu penipu memulangkan wang','Menghubungi bank dan talian NSRC 997','Memadam semua mesej dengan penipu','Membuat hantaran amaran di media sosial']),
('Anda menghasilkan poster menggunakan AI untuk dikongsi kepada umum. Apakah amalan yang beretika?',['Merahsiakan penggunaan AI daripada orang lain','Menggunakan wajah rakan tanpa memberitahunya','Menyatakan penggunaan AI dan menyemak fakta','Menyalin reka bentuk orang lain sepenuhnya'])]
for i,(q,a) in enumerate(Q):
    hold=('in ' if i else '')+('out' if i<9 else '')
    scene(f'04_kuiz_{i+1:02d}',6,pill('Kuiz Kenali Deepfake',hold),
     el(f'<div class=num><span class="n n{i%3+1}">{i+1}</span><div>{q}</div></div>',190,185,1540,.15,'left',h=210,cls='card q'),
     *[el(f'<span class=o></span>{x}',190,430+j*138,1540,.5+j*.15,'up',cls='card opt') for j,x in enumerate(a)])

scene('05_poster_0',3,el('<span class="title mid"><b class=r>Hasil Karya</b> <b class=b>Peserta</b></span>',0,410,1920,.1,'pop',style='text-align:center'))
for i in range(1,6):
    hold=('in ' if i>1 else '')+('out' if i<5 else '')
    scene(f'05_poster_{i}',6,
     el('<span class="pill">Hasil Karya Peserta</span>',110,350,760,0,'left',hold=hold),
     el(f'<span class="title" style="font-size:138px"><b class={"rb"[i%2]}>Poster {i} / 5</b></span>',110,480,800,.15,'left'),
     el(f'<img src="{f(f"POSTER {i}.png")}" style="height:920px;display:block;border-radius:8px">',1010,40,674,.1,'right',cls='card',style='padding:12px'))
T=[('Perhatikan:','jari, tulisan, bayang dan gerakan bibir.'),('Semak:','cari sumber asal di saluran rasmi atau Sebenarnya.my.'),('Berhenti:','jangan terus percaya, bayar atau kongsi.')]
scene('06_tip',12,pill('3 Tip Mengenal Deepfake'),*[el(num(i+1,f'<b>{a}</b> {b}'),210,215+i*260,1500,.5+i*2.2,'left',cls='card big',style='padding:48px 46px') for i,(a,b) in enumerate(T)])
def mb(i,y,w,h,t,crop): # crop = lebar sumber yang dipapar
    k=1360/crop
    return el(f'<div style="width:1360px;height:{int(h*k)}px;overflow:hidden;border-radius:12px"><img src="{f(f"maklum balas {i}.png")}" style="width:{int(w*k)}px"></div>',262,y,1396,t,'up',cls='card',style='padding:18px')
scene('07a_maklum_balas',22,pill('Maklum Balas Peserta','out'),mb(1,160,822,122,.4,822),mb(2,436,975,147,5,975),mb(3,715,942,146,11,942))
scene('07b_maklum_balas',15,pill('Maklum Balas Peserta','in'),mb(4,270,950,146,.3,950),mb(5,590,923,88,7,738))
for i,(n,m,a) in enumerate([('NUR AMEERA NADIA BINTI MOHD ALI','A201675','REFLEKSI AHLI 1 (AMEERA).mp3'),('NUR AINA SAFIA BINTI JELATULAH','A200966','REFLEKSI AHLI 2 (AINA).mp3'),('MEI LISYA A/P MALITOU','A202446','REFLEKSI AHLI 3 (MEY).mp3')]):
    hold=('in ' if i else '')+('out' if i<2 else '')
    scene(f'08_refleksi_{i+1}',None,pill('Refleksi Ahli Kumpulan',hold),
     el(f'<div class=nm>{n}</div><div class=mt>{m}</div>',260,260,1400,.2,'up',h=600,cls='card',style='text-align:center;padding:60px 40px'),audio=a)
scene('09_penutup',6,logobar(70,.1),
 el('<span class="title mid"><b class=r>Terima</b> <b class=b>Kasih</b></span>',0,350,1920,.3,'pop',style='text-align:center'),
 el('<span class="sub">Real ke AI? Semak dahulu sebelum kongsi.</span>',0,640,1920,.9,'up',style='text-align:center'),
 el('<span class="tag" style="display:inline-block">LMCP1022 &nbsp;·&nbsp; Universiti Kebangsaan Malaysia</span>',0,760,1920,1.3,'up',style='text-align:center'),end=True)
CSS='''@font-face{font-family:J;font-weight:500;src:url(plus-jakarta-sans-latin-500-normal.woff2)}@font-face{font-family:J;font-weight:700;src:url(plus-jakarta-sans-latin-700-normal.woff2)}@font-face{font-family:J;font-weight:800;src:url(plus-jakarta-sans-latin-800-normal.woff2)}@font-face{font-family:B;font-weight:800;src:url(bricolage-grotesque-latin-800-normal.woff2)}
*{box-sizing:border-box}body{margin:0;width:1920px;height:1080px;font-family:J;color:#12303f;position:relative;overflow:hidden}
.sc{position:absolute;inset:0;display:none}.el{position:absolute}
.card{background:#fffdf7;border:5px solid #12303f;border-radius:26px;box-shadow:10px 10px 0 #12303f}
.pill{display:inline-block;background:#12303f;color:#fffdf7;font:800 50px B;padding:16px 44px 20px;border-radius:22px}
.tag{width:max-content!important;background:#12303f;color:#fffdf7;font-weight:800;font-size:28px;letter-spacing:3px;padding:12px 26px;border-radius:12px}
.sub{font:800 52px B}.title{font:800 170px/1.05 B;letter-spacing:-4px;white-space:nowrap}.title.mid{font-size:150px}
.title b{paint-order:stroke;-webkit-text-stroke:22px #fffdf7;filter:drop-shadow(8px 8px 0 #12303f)}.r{color:#d3162c}.b{color:#1f6fa5}
.small{color:#d3162c;font-weight:800;font-size:22px;letter-spacing:2px;margin-bottom:8px}.row{display:flex;justify-content:space-between;font-weight:700;font-size:28px;line-height:1.5;white-space:nowrap}.row i{color:#d3162c;font-style:normal}.row:last-child{font-size:26px}hr{border:0;border-top:3px solid #d3162c;margin:10px 0}
.logos{display:flex;align-items:center;justify-content:space-around;background:#fffdf7;border-radius:18px;height:124px;padding:0 20px}
.para{font-weight:500;font-size:37px;line-height:1.42;padding:32px 46px}.para b{font-weight:800;color:#d3162c}
.num{display:flex;align-items:center;gap:36px;font-weight:700;font-size:42px;line-height:1.35}.n{flex:none;width:96px;height:96px;border-radius:50%;color:#fff;font:800 56px/92px B;text-align:center}.n1{background:#d3162c}.n2{background:#1f6fa5}.n3{background:#2c6e36}
.big .num{font-weight:500;font-size:46px}.big b{font-weight:800;color:#d3162c}
.q{padding:0 40px;display:flex;align-items:center}.opt{font-weight:500;font-size:37px;padding:25px 40px;display:flex;align-items:center;gap:28px;box-shadow:6px 6px 0 #12303f}.o{width:38px;height:38px;border:4px solid #1f6fa5;border-radius:50%;flex:none}
.nm{font:800 58px B}.mt{font-weight:700;font-size:36px;color:#d3162c;margin-top:8px}'''
if __name__=='__main__':
    open(f'{W}/scenes.html','w').write('<meta charset=utf8><style>'+CSS+'</style>'+''.join(f'<div class=sc id="{s["name"]}">{s["html"]}</div>' for s in S))
    json.dump([{k:v for k,v in s.items() if k!='html'} for s in S],open(f'{W}/scenes.json','w'))
