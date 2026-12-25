"""Original intro music, synthesised from scratch (no samples, no licence needed). 112 BPM, D minor pentatonic, upbeat funk kit + gamelan-style bronze plucks.
usage: intro_music.py out_dir -> intro.wav (TV switch-on, 5 bars, final hit), sting.wav (section card, ~2.2 s), outro.wav (loop for the closing cards)"""
import sys,numpy as np,soundfile as sf
SR=48000; B=60/112; rng=np.random.default_rng(7); out=sys.argv[1]
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    X=np.fft.rfft(x,len(x)+4096); f=np.fft.rfftfreq(len(x)+4096,1/SR)+1e-9
    if hi: X=X/np.sqrt(1+(f/hi)**(2*o))
    if lo: X=X/np.sqrt(1+(lo/f)**(2*o))
    return np.fft.irfft(X)[:len(x)]
def kick(): t=T(.32); return np.tanh(2.2*np.sin(2*np.pi*(48*t+(118/28)*(1-np.exp(-28*t))))*np.exp(-9*t))*.95+filt(rng.normal(size=len(t)),2500)*np.exp(-260*t)*.25
def snare(): t=T(.24); return .55*np.sin(2*np.pi*(185*t+6*(1-np.exp(-30*t))))*np.exp(-22*t)+filt(rng.normal(size=len(t)),900,9500)*np.exp(-19*t)*.5
def clap(): t=T(.22); n=filt(rng.normal(size=len(t)),900,6500); e=sum((t>=d)*np.exp(-160*np.clip(t-d,0,1)) for d in(0,.011,.022))+(t>=.03)*np.exp(-20*np.clip(t-.03,0,1))*.8; return n*e*.42
def hat(d=45): t=T(.2 if d<30 else .07); return filt(rng.normal(size=len(t)),7500)*np.exp(-d*t)*.32
def bass(n,d):
    t=T(d); f=440*2**((n-69)/12); s=sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(1.5+k*2.2)) for k in range(1,9)); return np.tanh(1.7*s)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)*.55
def bronze(n,d=.9):   # bonang-like: slightly inharmonic partials
    t=T(d); f=440*2**((n-69)/12); s=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,4.2),(1.003,.35,3.6),(2.01,.45,7),(2.76,.32,10),(4.1,.16,16),(5.43,.12,24))); return s*np.minimum(1,t/.0015)*np.minimum(1,(d-t)/.05)*.34
def stab(ns,d=.2):
    t=T(d); s=0
    for n in ns:
        f=440*2**((n-69)/12); s=s+np.sin(2*np.pi*f*t+1.6*np.exp(-9*t)*np.sin(2*np.pi*f*2*t))+.4*np.sin(2*np.pi*f*1.004*t)
    return s*np.exp(-7*t)*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.03)*.15
def brass(ns,d=.5):
    t=T(d); s=0
    for n in ns:
        f=440*2**((n-69)/12)
        for dt in(.994,1,1.006): s=s+sum(np.sin(2*np.pi*f*dt*k*t)/k for k in range(1,12))
    return filt(s,180,3800)*np.minimum(1,t/.012)*np.exp(-3*t)*np.minimum(1,(d-t)/.06)*.075
class Tr:
    def __init__(s,d): s.x=np.zeros((int(d*SR),2)); s.wet=np.zeros((int(d*SR),2))
    def add(s,t,y,g=1,p=0,w=0):
        i=int(t*SR); y=y[:max(0,len(s.x)-i)]; st=np.stack([y*np.sqrt(.5*(1-p)),y*np.sqrt(.5*(1+p))],1)*1.2*g; s.x[i:i+len(y)]+=st; s.wet[i:i+len(y)]+=st*w
    def done(s,pk=.9):
        n=int(1.1*SR); t=np.arange(n)/SR; o=s.x.copy()
        for c in(0,1):
            ir=filt(rng.normal(size=n),300,6000)*np.exp(-5.5*t)*.035; L=len(ir)+len(o); o[:,c]+=np.fft.irfft(np.fft.rfft(s.wet[:,c],L)*np.fft.rfft(ir,L))[:len(o)]
        o=np.tanh(o/np.abs(o).max()*1.5); return o/np.abs(o).max()*pk
sw=lambda q:q*B/4+(B/4*.16 if q%2 else 0)     # 16th grid with swing
ROOT=[38,38,43,41,38]; CH=[(62,65,69,72),(62,65,69,72),(62,65,67,70),(60,65,69,72),(62,65,69,74)]
HOOK=[(0,74),(3,77),(6,79),(8,81),(11,79),(14,77)],[(0,74),(2,77),(4,74),(7,72),(10,69),(12,72),(14,74)]
def bar(tr,t0,i,full=1,fill=0,mel=1,vol=1):
    A=lambda q,y,g=1,p=0,w=0:tr.add(t0+sw(q),y,g*vol,p,w)
    for q in(0,6,8+2*(i%2),): A(q,kick())
    for q in(4,12): A(q,snare(),.62,0,.35); A(q,clap(),.8,.12,.4)
    for q in range(0,16): A(q,hat(16 if q in(2,10) else 48),(.75 if q%4==2 else .4)*(.9+.2*rng.random()),.3 if q%2 else -.25)
    r=ROOT[i%5]
    for q,o,l in((0,0,1.6),(3,0,.8),(6,12,.8),(8,0,1.4),(11,7,.8),(14,10,1.2)): A(q,bass(r+o,l*B/4*1.5),.9)
    if full:
        for q in(2,5,10,13): A(q,stab(CH[i%5]),.95,-.35 if q in(2,10) else .35,.5)
    if mel:
        for q,n in HOOK[i%2]: A(q,bronze(n),.85,.22*(-1)**q,.7); A(q,bronze(n-12,.6),.35,0,.5)
    if fill:
        for k,q in enumerate((12,13,14,14.5,15,15.5)): A(q,snare(),.35+.09*k,0,.3)
def crash(d=1.8): t=T(d); return filt(rng.normal(size=len(t)),3200)*np.exp(-2.6*t)*.4
def riser(d): t=T(d); return filt(rng.normal(size=len(t)),1200,9000)*(t/d)**2.4*.35+np.sin(2*np.pi*(180*t+700*t**2/(2*d)))*(t/d)**2*.12
# ---- intro
B0=2*B; dur=B0+20*B+2.2; tr=Tr(dur)
t=T(.03); tr.add(.10,filt(rng.normal(size=len(t)),700,5000)*np.exp(-190*t),1.6)                                   # switch
t=T(.55); tr.add(.16,np.sin(2*np.pi*(60*t+900*(1-np.exp(-7*t))/7))*np.exp(-3*t)*.30,1,0,.3)                       # tube powering up
t=T(B0-.22); tr.add(.20,filt(rng.normal(size=len(t)),1500,8000)*.16*np.minimum(1,t/.05)*(1-(t/t[-1])**6)*(1+.5*np.sign(np.sin(2*np.pi*13*t))),1)     # static
tr.add(B0-.75,riser(.75),1.1)
for i in range(5): bar(tr,B0+i*4*B,i,full=1,fill=i in(2,4),mel=1)
tr.add(B0,crash(),.9,0,.3); tr.add(B0,brass((50,57,62,65,69)),1,0,.5)
tr.add(B0+12*B,crash(),.8,0,.3); tr.add(B0+12*B,brass((50,57,62,65,69)),1,0,.5)
for k,q in enumerate((14,15.5)): tr.add(B0+12*B-(16-q)*B/4*1.0,brass((48,55,60,64),.18),.8)
E=B0+20*B; tr.add(E,kick(),1.1); tr.add(E,crash(2),1,0,.4); tr.add(E,brass((50,57,62,65,69,74),1.0),1.25,0,.7); tr.add(E,bass(38,.9),1); 
for k,n in enumerate((74,77,81,86)): tr.add(E+k*.07,bronze(n,1.6),.8,0,.9)
o=tr.done(); f=int(1.0*SR); o[-f:]*=np.linspace(1,0,f)[:,None]; sf.write(out+"/intro.wav",o,SR); print("intro",dur,"beat start",B0,"cast",B0+12*B,"end hit",E)
# ---- section sting: pickup fill, hit, short lick
tr=Tr(2.6); tr.add(0,riser(.42),.9)
for k,q in enumerate((0,.5,1,1.5)): tr.add(.2+k*B/8,snare(),.3+.1*k,0,.3)
h=.2+B/2; tr.add(h,kick(),1); tr.add(h,crash(1.4),.7,0,.4); tr.add(h,brass((50,57,62,65,69),.4),1.1,0,.6); tr.add(h,bass(38,.5),1)
for q,n in((2,77),(3,79),(4,81),(6,86)): tr.add(h+q*B/4,bronze(n,1.0),.8,.2*(-1)**q,.8)
for q in(4,): tr.add(h+q*B/4,kick(),.8); tr.add(h+q*B/4,clap(),.8,0,.4)
o=tr.done(.85); f=int(.7*SR); o[-f:]*=np.linspace(1,0,f)[:,None]; sf.write(out+"/sting.wav",o,SR); print("sting hit",h)
# ---- outro
tr=Tr(28*B+2); 
for i in range(7): bar(tr,i*4*B,i%5,full=1,fill=i==6,mel=1)
E=28*B; tr.add(E,kick(),1); tr.add(E,crash(),.9,0,.4); tr.add(E,brass((50,57,62,65,69),.9),1.1,0,.6)
o=tr.done(.85); sf.write(out+"/outro.wav",o,SR); print("outro",len(o)/SR)
