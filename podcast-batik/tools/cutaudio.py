"""Assemble the voice track for an EDL with 12 ms crossfaded joins. usage: cutaudio.py raw16.wav edl.json out.wav"""
import json,sys,wave,numpy as np
wv=wave.open(sys.argv[1]); sr=wv.getframerate(); a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16)/32768
P=json.load(open(sys.argv[2])); X=int(.006*sr); T=P[-1]["end"]; o=np.zeros(int((T+1)*sr))
for p in P:
    for c in p["clips"]:
        s,e,q=[int(c[k]*sr) for k in "sep"]; g=a[max(0,s-X):e+X].copy(); r=np.linspace(0,1,2*X); g[:2*X]*=r; g[-2*X:]*=r[::-1]
        b=q-X; 
        if b<0: g=g[-b:]; b=0
        o[b:b+len(g)]+=g
w=wave.open(sys.argv[3],"wb"); w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr); w.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
