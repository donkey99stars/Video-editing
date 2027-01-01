import sys,math
W=sys.argv[1]
N=20;c=1150;R=1700
rays=''.join(f'<path d="M{c} {c}L{c+R*math.cos(a)} {c+R*math.sin(a)}L{c+R*math.cos(b)} {c+R*math.sin(b)}Z" fill="#fbc65a"/>' for k in range(N) for a,b in [(2*math.pi*k/N,2*math.pi*(k+.5)/N)])
pet=''.join(f'<path d="M{x} 44Q{x+4} 20 {x+30} 2Q{x+56} 20 {x+60} 44Z" fill="{["#d3162c","#1f6fa5","#2c6e36"][i%3]}" stroke="#fffdf7" stroke-width="3"/>' for i,x in enumerate(range(0,1920,60)))
muka='''<svg id=muka xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 780" width=720 height=780 style="display:block">
<path d="M360 20C560 10 700 150 690 380S560 760 360 760 20 640 30 390 160 30 360 20Z" fill="#e8558f"/>
<path d="M130 760C140 620 250 590 360 590S580 620 590 760Z" fill="#1f6fa5" stroke="#12303f" stroke-width="10"/>
<path d="M300 520h120v100q-60 50-120 0Z" fill="#c9824f" stroke="#12303f" stroke-width="10"/>
<ellipse cx=180 cy=370 rx=34 ry=48 fill="#dd9a66" stroke="#12303f" stroke-width="10"/><ellipse cx=540 cy=370 rx=34 ry=48 fill="#dd9a66" stroke="#12303f" stroke-width="10"/>
<path d="M190 320C190 170 530 170 530 320V400C530 520 450 575 360 575S190 520 190 400Z" fill="#e8a873" stroke="#12303f" stroke-width="10"/>
<path d="M180 330C150 130 290 90 380 105 520 110 570 200 540 330 520 270 480 245 430 240 340 260 240 240 180 330Z" fill="#12303f"/>
<path d="M245 330q35-25 70 0M405 330q35-25 70 0" stroke="#12303f" stroke-width="13" fill="none" stroke-linecap="round"/>
<circle cx=280 cy=375 r=17 fill="#12303f"/><circle cx=440 cy=375 r=17 fill="#12303f"/>
<path d="M362 385q-22 50 4 58" stroke="#12303f" stroke-width="9" fill="none" stroke-linecap="round"/>
<path d="M285 475q75 70 150 0Z" fill="#fffdf7" stroke="#12303f" stroke-width="10" stroke-linejoin="round"/></svg>'''
open(W+'/art.html','w').write(f'<body style="margin:0">{muka}<svg id=rays width=2300 height=2300 style="display:block;background:#f7b431">{rays}</svg><svg id=border width=1920 height=44 style="display:block">{pet}</svg>')
