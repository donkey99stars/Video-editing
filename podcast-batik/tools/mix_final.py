"""Final mix. usage: mix_final.py voice16k.wav dump.json workdir out.wav
Voice is cleaned and levelled with ffmpeg; music (ducked) and SFX are summed on a 48 kHz stereo timeline."""
import json,subprocess,sys
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent; A=R.parent/"wau-bulan/assets"; vo,dump,wd,out=sys.argv[1:]; D=json.load(open(dump)); SR=48000; N=int(D["END"]*SR)
def load(f,af="anull"):
    b=subprocess.run(["ffmpeg","-v","error","-i",str(f),"-af",af,"-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
v=load(vo,"aresample=48000,highpass=f=85,afftdn=nr=10:nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.1:g=3,dynaudnorm=f=400:g=21:m=5:p=0.8,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=8")
mix=np.zeros((N,2),np.float32); n=min(N,len(v)); mix[:n]=v[:n]; mix[int((D["TALK"]+.05)*SR):]=0
t=np.arange(0,N,480)/SR; win=lambda a,b,i=.5,o=.8:np.clip((t-a)/i,0,1)*np.clip((b-t)/o,0,1)
g=.045*np.clip((t-D["COVE"]-.6)/1.5,0,1)*np.clip((D["TALK"]+.3-t)/.6,0,1)
for a,b in D["ST"]: g=g*(1-.9*win(a,b,.2,.8))          # bed steps aside for the section sting
def put(f,at,gain,fo=None):
    y=load(R/f"audio/{f}.wav")
    if fo: q=np.arange(len(y))/SR; y*=np.clip((fo[1]-q)/(fo[1]-fo[0]),0,1)[:,None]
    i=int(at*SR); y=y[:N-i]; mix[i:i+len(y)]+=y*gain
put("intro",0,.80,(12.3,13.6))
for a,b in D["ST"]: put("sting",a,.5,(1.7,2.6))
put("outro",D["TALK"]+.15,.36,(11.5,14.7))
E={p["label"]:p for p in json.load(open(R/"plan/edl_final.json"))}
calm=sum(win(E[k]["start"]-2.15,E[n]["start"]-2.15 if n!="b6" else E[n]["start"],.6,.6) for k,n in(("b3","b4"),("b5","b6")))
for f,m in(("lofi_gamelan_loop",1-calm),("calm_gamelan_loop",calm)):
    x=load(A/f"music/{f}.mp3","loudnorm=I=-18"); X=int(1*SR); body=x[:-X].copy(); r=np.linspace(0,1,X)[:,None]; body[:X]=x[:X]*r+x[-X:]*(1-r)   # seamless loop
    y=np.resize(body,(N,2)); mix+=y*np.interp(np.arange(N)/SR,t,g*m)[:,None].astype(np.float32)
C={}
for a,f,db,fr,du in D["SFX"]:
    s=C.setdefault(f,load(A/f"sfx/{f}.mp3"))[int(fr*SR):int((fr+du)*SR)].copy(); k=min(2400,len(s)); s[-k:]*=np.linspace(1,0,k)[:,None]; i=int(a*SR); s=s[:max(0,N-i)]; mix[i:i+len(s)]+=s*10**((db+6)/20)
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","alimiter=limit=0.84:level=0","-c:a","pcm_s16le",out],input=mix.astype(np.float32).tobytes(),check=True)
