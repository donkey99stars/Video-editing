"""Muzik 120 BPM + kesan bunyi, disintesis sepenuhnya (tiada sampel luar). sound.py DL W OUT.m4a"""
import sys,json,subprocess as sp,numpy as np
DL,W,OUT=sys.argv[1:4];SR=48000;SC=json.load(open(W+'/sched.json'));FX=json.load(open(W+'/fx.json'))
T=SC[-1]['s']+SC[-1]['d'];N=int(T*SR);r=np.random.default_rng(5);at={s['n']:s['s'] for s in SC}
hz=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*SR))/SR
def saw(f,t,k): return sum(np.sin(2*np.pi*f*i*t)/i for i in range(1,k+1) if f*i<11000)
def hp(x): return np.diff(x,prepend=0)
t=tt(.32);kick=np.sin(2*np.pi*(48*t+ (150-48)*(1-np.exp(-t*32))/32))*np.exp(-t*9)*.95;kick[:120]+=r.normal(size=120)*.15
t=tt(.22);clap=hp(r.normal(size=len(t)))*(np.exp(-t*24)+.6*np.exp(-((t-.012)/.004)**2)+.6*np.exp(-((t-.024)/.004)**2))*.24
t=tt(.05);hat=hp(hp(r.normal(size=len(t))))*np.exp(-t*85)*.055
t=tt(.22);ohat=hp(hp(r.normal(size=len(t))))*np.exp(-t*16)*.045
t=tt(1.8);crash=hp(r.normal(size=len(t)))*np.exp(-t*2.6)*.13
def bass(m,d=.23): t=tt(d);return np.tanh(saw(hz(m),t,7)*1.3+np.sin(2*np.pi*hz(m-12)*t))*np.minimum(1,t/.004)*np.exp(-t*4)*np.minimum(1,(d-t)/.02)*.3
def stab(c,d=.28,k=9): t=tt(d);return sum(saw(hz(m)*(1+e),t,k) for m in c for e in(-.004,.004))*np.minimum(1,t/.003)*np.exp(-t*11)*.05
def bell(m,d=.5): t=tt(d);f=hz(m);return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*9)*np.sin(2*np.pi*3*f*t)))*np.exp(-t*7)*.15
def pad(c,d): t=tt(d);return sum(np.sin(2*np.pi*hz(m)*(1+e)*t) for m in c for e in(-.003,.003))*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.1)*.022
dr=np.zeros((2,N+SR*3));mu=np.zeros((2,N+SR*3));sf=np.zeros((2,N+SR*3))
def put(b,t,s,g=1,p=0):
    i=int(t*SR)
    if i<0:s=s[-i:];i=0
    s=s[:b.shape[1]-i];b[0,i:i+len(s)]+=s*g*min(1,1-p);b[1,i:i+len(s)]+=s*g*min(1,1+p)
CH=[(45,[69,72,76]),(41,[65,69,72]),(48,[67,72,76]),(43,[67,71,74])]
HOOK=[[(0,81),(1,84),(3,81),(4,79),(6,76)],[(0,77),(1,81),(3,84),(4,81),(6,77)],[(0,79),(1,84),(3,88),(4,84),(6,79)],[(0,79),(2,83),(3,86),(5,83),(6,79),(7,81)]]
def mode(t):
    n=[s for s in SC if s['s']<=t+1e-6][-1]['n']
    return 'ref' if n[:3]=='ref' else 'quiz' if n[0]=='q' else 'full'
B=.5
for bar in range(int(T/2)):
    t0=bar*2.;root,c=CH[bar%4];m=mode(t0);fill=mode(t0+2)!=m or bar%8==7
    for b in range(4):
        x=t0+b*B
        if m!='ref' or b%2==0: put(dr,x,kick,1 if m!='ref' else .55)
        if b%2 and m!='ref': put(dr,x,clap)
        if m=='ref' and b%2: put(dr,x,hat,1.2)
        if m!='ref':
            put(dr,x+.25,ohat,1,.3)
            for k in range(4): put(dr,x+k*.125,hat,.6+.4*(k%2),-.3)
    if fill and m!='ref':
        for k in range(4): put(dr,t0+1.5+k*.125,clap,.5+.17*k)
    for k in ([0,1.5,3,4,5.5,6.5,7] if m!='ref' else [0,3,4]): put(mu,t0+k*.25,bass(root-(0 if k!=6.5 else -12)),1 if m!='ref' else .6)
    put(mu,t0,pad(c,2.),1)
    for k in ([1,2.5,4.5,6] if m=='full' else [1,5] if m=='quiz' else [2,6]): put(mu,t0+k*.25,stab(c,k=9 if m!='ref' else 3),1,.35*(-1)**int(k))
    if m=='full':
        for k,n in HOOK[bar%4]:
            put(mu,t0+k*.25,bell(n),1,.15);put(mu,t0+k*.25+.375,bell(n),.28,-.6)
    elif m=='quiz':
        for k in range(8): put(mu,t0+k*.25,bell([c[0],c[1],c[2],c[1]][k%4],.25),.6,.4*(-1)**k)
# naik + dentum pada permulaan bahagian
for n in ['peng0','obj0','kuiz','hasil','tip','mb','rujukan','tamat']:
    x=at[n];put(dr,x,crash)
    d=1.;t=tt(d);put(dr,x-d,hp(r.normal(size=len(t)))*(t/d)**2.5*.1)
# denyut sidechain
t=np.arange(N+SR*3)/SR;duck=1-.5*np.exp(-(t%.5)*11);mu*=duck
ph=lambda f:2*np.pi*np.cumsum(f)/SR
def S(k):
    if k in('whoosh','swish'):
        d=.5 if k=='whoosh' else .28;t=tt(d);x=r.normal(size=len(t));K=np.ones(6)/6;x=hp(np.convolve(x,K,'same'));return x*np.sin(np.pi*t/d)**2*(.5 if k=='whoosh' else .28)
    if k=='pop': t=tt(.09);return np.sin(ph(420+900*t/.09))*np.exp(-t*38)*.17
    if k=='hit': t=tt(.3);return (np.sin(ph(60+140*np.exp(-t*30)))*.5+r.normal(size=len(t))*.12*np.exp(-t*50))*np.exp(-t*11)
    if k=='ding': t=tt(.7);return (np.sin(2*np.pi*1318*t)+.6*np.sin(2*np.pi*1976*np.maximum(t-.08,0))*(t>.08))*np.exp(-t*7)*.13
    t=tt(.05);return np.sin(2*np.pi*1900*t)*np.exp(-t*90)*.15
for x,k in FX: put(sf,x,S(k))
mix=(dr*.8+mu*1.0+sf*1.0)[:,:N]
A=at['ref0'];Z=at['rujukan'];t=np.arange(N)/SR;env=1-.80*np.clip((t-A+.3)/.6,0,1)*np.clip((Z-t)/.5,0,1)
mix=np.tanh(mix*1.25/np.percentile(np.abs(mix),99.7))*env;mix[:,-int(2*SR):]*=np.linspace(1,0,int(2*SR))**1.3
def mono(a,f): return np.frombuffer(sp.run(['ffmpeg','-v','error',*a,'-f','f32le','-ar',str(SR),'-ac','1','-'],check=True,stdout=sp.PIPE).stdout,dtype=np.float32)
V=np.zeros(N)
for s in SC:
    if 'audio' in s:
        v=mono(['-i',f"{DL}/{s['audio']}",'-af','highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=9'],0);i=int((s['s']+s['lead'])*SR);V[i:i+len(v)]+=v[:N-i]
# muzik dinormalkan berasingan, suara di atas
g=10**(-5/20);out=mix*g*.84+V*.71
p=sp.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','aresample=192000,alimiter=limit=0.56:attack=2:release=60:level=0,aresample=48000','-c:a','aac','-b:a','256k',OUT],stdin=sp.PIPE);p.communicate(out.T.astype(np.float32).tobytes());assert p.returncode==0
