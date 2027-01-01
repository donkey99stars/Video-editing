"""render.py DL W OUT TINGGI CRF PRESET - gabung lapisan, gelombang suara, muzik."""
import sys,json,subprocess as sp,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
DL,W,OUT,H,CRF,PRE=sys.argv[1:7]; ONLY=tuple(sys.argv[7:]) or ('',); H=int(H); FPS=25; HERE=os.path.dirname(os.path.abspath(__file__))  # ONLY: awalan babak untuk render semula
def run(c,**k): return sp.run(c,check=True,**k)
ff=['ffmpeg','-v','error','-y']
S=json.load(open(W+'/layers.json')); LEAD,TAIL=.8,.8
def length(p): return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
t=0
for s in S:
    if s['dur'] is None: s['dur']=round((LEAD+length(f"{DL}/{s['audio']}")+TAIL)*FPS)/FPS
    s['start']=t; t+=s['dur']
TOTAL=t
LOOP=36 # putaran 18 darjah setiap 36 s = satu kala corak
def bg():
    run(ff+['-loop','1','-framerate','25','-i',W+'/rays.png','-i',W+'/border.png','-filter_complex',
     f"[0]crop=2260:2260,rotate=a='2*PI/20*t/{LOOP}':ow=1920:oh=1080[r];[r][1]overlay=0:1036,format=yuv420p",'-t',str(LOOP),'-c:v','libx264','-crf','10','-preset','ultrafast','-g','25',W+'/bg.mp4'])
def wave(s):
    a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f"{DL}/{s['audio']}",'-ac','1','-ar','16000','-f','f32le','-']),dtype=np.float32)
    n=int(round(s['dur']*FPS)); w,h,NB=1240,300,44; out=f"{W}/{s['name']}_w.mkv"
    p=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','25','-i','-','-c:v','ffv1',out],stdin=sp.PIPE)
    edges=np.geomspace(90,5000,NB+1); fr=np.fft.rfftfreq(1024,1/16000); win=np.hanning(1024)
    idx=[np.flatnonzero((fr>=edges[k])&(fr<edges[k+1])) if ((fr>=edges[k])&(fr<edges[k+1])).any() else np.array([np.abs(fr-edges[k]).argmin()]) for k in range(NB)]
    M=[]
    for i in range(n):
        o=int((i/FPS-LEAD)*16000); q=a[max(o,0):o+1024] if o+1024>0 else a[:0]; q=np.pad(q,(0,1024-len(q)))
        m=np.abs(np.fft.rfft(q*win)); M.append([20*np.log10(m[j].max()+1e-4) for j in idx])
    M=np.array(M); hi=np.percentile(M,98); M=np.clip((M-(hi-42))/42,0,1); lev=np.zeros(NB)
    cols=np.array([[211,22,44],[31,111,165],[44,110,54]])
    for i in range(n):
        lev=np.maximum(M[i],lev*.82); im=np.full((h,w,3),(255,253,247),np.uint8)
        for k in range(NB):
            x=10+k*28; hh=int(6+lev[k]*116); im[130-hh:130+hh,x:x+16]=cols[k%3]
        im[280:292]=(226,220,205); pr=np.clip((i/FPS-LEAD)/(s['dur']-LEAD-TAIL),0,1); im[280:292,:int(pr*w)]=(18,48,63)
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0
def seg(s):
    d=s['dur']; inp=['-ss',str(s['start']%LOOP),'-stream_loop','-1','-i',W+'/bg.mp4']; fc=''; cur='0:v'; last=s is S[-1]
    def lay(i,x,y,t0,a,hold):
        nonlocal fc,cur
        f=f'[{i}:v]format=rgba'
        if 'in' not in hold: f+=f',fade=in:st={t0}:d=0.4:alpha=1'
        if 'out' not in hold and not last: f+=f',fade=out:st={d-.35:.2f}:d=0.3:alpha=1'
        e=f'*pow(1-clip((t-{t0})/0.6,0,1),3)'; X,Y=str(x),str(y)
        if 'in' not in hold:
            if a in('up','pop'): Y+='+70'+e
            if a=='down': Y+='-70'+e
            if a=='left': X+='-120'+e
            if a=='right': X+='+120'+e
        fc+=f"{f}[l{i}];[{cur}][l{i}]overlay=x='{X}':y='{Y}'[v{i}];"; cur=f'v{i}'
    i=1
    for k,e in enumerate(s['els']):
        im=Image.open(f"{W}/{s['name']}_{k}.png"); bb=im.getbbox(); c=f"{W}/{s['name']}_{k}c.png"; im.crop(bb).save(c)
        inp+=['-loop','1','-framerate','25','-t',str(d),'-i',c]; lay(i,bb[0],bb[1],e['t'],e['a'],e['hold']); i+=1
    if s.get('audio'): inp+=['-i',f"{W}/{s['name']}_w.mkv"]; lay(i,340,490,.3,'up','')
    fc+=f"[{cur}]{'fade=in:d=0.5,' if s is S[0] else ''}{f'fade=out:st={d-1}:d=1,' if last else ''}scale=-2:{H}:flags=lanczos,format=yuv420p[o]"
    run(ff+inp+['-filter_complex',fc,'-map','[o]','-frames:v',str(round(d*FPS)),'-r','25','-c:v','libx264','-threads','2','-crf',CRF,'-preset',PRE,'-video_track_timescale','12800',f"{W}/{s['name']}_{H}.mp4"])
def audio():
    run(['python3',HERE+'/music.py',W+'/music.wav',str(TOTAL)])
    R=[s for s in S if s.get('audio')]; a,b=R[0]['start'],R[-1]['start']+R[-1]['dur']
    inp=['-i',W+'/music.wav']; fc=f"[0]loudnorm=I=-22:TP=-3,volume='1-0.78*clip((t-{a}+1)/1.5,0,1)*clip(({b}+1-t)/1.5,0,1)':eval=frame,afade=in:d=1,afade=out:st={TOTAL-2.5}:d=2.5[m];"; mix='[m]'
    for k,s in enumerate(R):
        inp+=['-i',f"{DL}/{s['audio']}"]; ms=int((s['start']+LEAD)*1000)
        fc+=f"[{k+1}]highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{k}];"; mix+=f'[a{k}]'
    run(ff+inp+['-filter_complex',fc+mix+f'amix=inputs={len(R)+1}:normalize=0,alimiter=limit=0.84:level=0[o]','-map','[o]','-t',str(TOTAL),'-ar','48000','-c:a','aac','-b:a','192k',W+'/audio.m4a'])
with ThreadPoolExecutor(3) as ex:
    fs=[] if ONLY!=('',) else [ex.submit(audio)]
    if not os.path.exists(W+'/bg.mp4'): fs.append(ex.submit(bg))
    fs+=[ex.submit(wave,s) for s in S if s.get('audio') and not os.path.exists(f"{W}/{s['name']}_w.mkv")]
    [f.result() for f in fs]; list(ex.map(seg,sorted((s for s in S if s['name'].startswith(ONLY)),key=lambda s:-s['dur'])))
open(W+'/list.txt','w').write(''.join(f"file '{s['name']}_{H}.mp4'\n" for s in S))
os.makedirs(os.path.dirname(os.path.abspath(OUT)),exist_ok=True)
run(ff+['-f','concat','-safe','0','-i',W+'/list.txt','-i',W+'/audio.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',OUT])
json.dump([(s['name'],s['start'],s['dur']) for s in S],open(W+'/times.json','w')); print('JUMLAH',TOTAL)
