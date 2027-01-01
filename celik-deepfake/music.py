"""Muzik latar asal, disintesis sepenuhnya (tiada sampel/hak cipta pihak lain)."""
import sys,wave,numpy as np
out,dur=sys.argv[1],float(sys.argv[2]); SR=44100; B=60/84; n=int(dur*SR)
rng=np.random.default_rng(3)
def note(m,d,kind):
    t=np.arange(int(d*SR))/SR; f=440*2**((m-69)/12)
    if kind=='pad': return sum(np.sin(2*np.pi*f*k*(1+e)*t)/k**2 for k in(1,2,3) for e in(-.002,.002))*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.8)*.05
    if kind=='bass': return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*2)*np.minimum(1,t/.01)*.20
    return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.12*np.sin(8*np.pi*f*t)*np.exp(-t*12))*np.exp(-t*3.2)*np.minimum(1,t/.004)*.13
L=16*4*B; x=np.zeros((2,int(L*SR)))
def add(t,s,p=.5):
    i=(int(t*SR)+np.arange(len(s)))%x.shape[1]; x[0,i]+=s*(1-p)*1.4; x[1,i]+=s*p*1.4
CH=[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[57,60,65,69]),(43,[59,62,67,71])]
PAT=[[0,2,1,3,2,1,3,2],[3,2,1,2,0,2,3,1]]
for bar in range(16):
    b,c=CH[bar%4]; t0=bar*4*B
    for m in c: add(t0,note(m,4*B+.8,'pad'),.5)
    for k in(0,2.5): add(t0+k*B,note(b,1.6,'bass'))
    for k,j in enumerate(PAT[bar//4%2]):
        if bar//4==2 and k%2: continue
        add(t0+k*B/2,note(c[j]+12,1.5,'pluck')*(.8+.2*(k%4==0)),.3+.4*(k%2))
    if bar>=4:
        for k in range(8):
            s=rng.normal(size=int(.05*SR)); s=np.diff(s,prepend=0)*np.exp(-np.arange(len(s))/SR*90)
            add(t0+k*B/2,s*(.022 if k%2 else .01),.6)
y=np.tile(x,(1,n//x.shape[1]+1))[:,:n]; y=y/np.abs(y).max()*.7
with wave.open(out,'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y.T*32767).astype('<i2').tobytes())
