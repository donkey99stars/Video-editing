"""Build cut lists from word timings. Cuts land on the quietest point between words.
usage: edl.py <raw16.wav> ; writes plan/edl_full.json, plan/edl_preview.json, prints savings"""
import json,re,sys,wave
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent
wv=wave.open(sys.argv[1]); sr=wv.getframerate(); a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16)/32768
H=sr//100; rms=np.sqrt((a[:len(a)//H*H].reshape(-1,H)**2).mean(1)); rms=np.convolve(rms,np.ones(3)/3,"same")
segs=json.load(open(R/"transcription/transkrip.json"))
W=[dict(w,seg=i,spk=s["spk"]) for i,s in enumerate(segs) for w in s["words"]]
for i,w in enumerate(W): w["cut"]=bool(re.match(r"\((um|er|aa)\)",w["w"])) or w["w"].endswith("-")
for i,w in enumerate(W):           # false start: drop repeated lead-in words too ("yang tak- yang tidak")
    if w["w"].endswith("-"):
        nx=next(x for x in W[i+1:] if not x["cut"])
        if W[i-1]["w"].lower()==nx["w"].lower(): W[i-1]["cut"]=True
def quiet(lo,hi):
    i,j=int(lo*100),max(int(hi*100),int(lo*100)+1); return (i+int(rms[i:j].argmin()))/100
TH=0.012
def on(w,p):     # true onset: walk back from ctc time to silence
    lo=max(p["e"] if p else 0,w["s"]-.3); i=int(w["s"]*100)
    while i/100>lo and rms[i-1]>TH: i-=1
    return i/100
def off(w,n):
    hi=(n["s"]-.03) if n else w["e"]+1.5; i=int(w["e"]*100)
    while i/100<hi and rms[min(i,len(rms)-1)]>TH: i+=1
    return i/100
def clips(ws,keep=.34,turn=.5):
    out=[];p=None
    for w in ws:
        k=W.index(w) if False else w["i"]; pr=W[k-1] if k else None; nx=W[k+1] if k+1<len(W) else None
        o=on(w,pr); f=off(w,nx); w["on"],w["off"]=o,f
        if p is None: out.append([o-.08,f])
        else:
            gap=o-p["off"]; lim=turn if p["spk"]!=w["spk"] else keep; skipped=p["i"]!=k-1
            if skipped or gap>lim+.12:
                g=min(max(gap,0),lim) if not skipped else min(max(gap,.0),.12 if re.search(r"[a-z]$",p["w"]) else .3)
                c1=min(p["off"]+g*.55,quiet(p["off"],p["off"]+.05)+g*.55); c2=o-g*.45
                if skipped and w['w']=='1212': c1,c2=19.0,20.52
                elif skipped and gap<=.02: c1=quiet(p["e"],W[p["i"]+1]["s"]+.03); c2=quiet(W[k-1]["e"],w["s"]+.02)
                out[-1][1]=c1; out.append([c2,f])
            else: out[-1][1]=f
        p=w
    out[-1][1]+=.12
    return [[round(x,3),round(y,3)] for x,y in out]
for i,w in enumerate(W): w["i"]=i
def prog(name,items):
    """items: list of (label, [words], opts)"""
    t=0;P=[]
    for lab,ws,kw in items:
        t+=kw.pop("lead",0); c=clips(ws,**kw); t0=t; cc=[]
        for s,e in c: cc.append(dict(s=s,e=e,p=round(t,3))); t+=e-s
        def m(x):
            for q in cc:
                if x<=q["e"]+.001: return round(q["p"]+max(0,x-q["s"]),3)
            return round(t,3)
        P.append(dict(label=lab,start=round(t0,3),end=round(t,3),clips=cc,words=[dict(w=w["w"],spk=w["spk"],seg=w["seg"],a=m(w["s"]),b=m(min(w["off"],w["on"]+1.4))) for w in ws]))
    json.dump(P,open(R/f"plan/edl_{name}.json","w"),ensure_ascii=False,indent=0); return P,t
def sel(i,frm=None,to=None):
    ws=[w for w in W if w["seg"]==i and not w["cut"]]
    if frm: ws=ws[next(k for k,w in enumerate(ws) if w["w"].startswith(frm)):]
    if to: ws=ws[:next(k for k,w in enumerate(ws) if w["w"].startswith(to))+1]
    return ws
def find(tx): return next(i for i,s in enumerate(segs) if s["text"].startswith(tx))
kept=[w for w in W if not w["cut"]]
_,tot=prog("full",[("penuh",kept,{})])
n=sum(len(p["clips"]) for p in _); print("full: raw 672.6 s -> %.1f s, %d joins, words cut %d"%(tot,n-1,len(W)-len(kept)))
F=find
hook=[("hook_mei",sel(F("Manakala"),"AI")+sel(F("Sama seperti"),None,"seni"),dict(keep=.22)),
 ("hook_ameera",sel(F("Tapi Mei"))+sel(F("AI yang tentukan")),dict(keep=.25)),
 ("hook_aina",sel(F("Soalan besar"),"kalau"),dict(keep=.25,lead=.15)),
 ("intro",sel(F("Assalam"))+sel(F("Selamat datang"))+sel(F("Satu inis"))+sel(F("Saya Aina")),dict(lead=7.0)),
 ("stat",sel(F("Program ini")),dict(lead=.35)),
 ("dulu",sel(F("Kalau kita tengok"))+sel(F("Tapi sekarang")),dict(lead=.35)),
 ("motif",sel(F("Motif batik"))+sel(F("Motif-motif"))+sel(F("Persoalannya")),dict(lead=2.2))]
P,t=prog("preview",hook)
for p in P: print(p["label"],p["start"],p["end"],[(c["s"],c["e"]) for c in p["clips"]])
P2,t2=prog("beforeafter",[("after",sel(F("Okey, yang"))+sel(F("yang mana"))+sel(F("Kalau keaslian")),{})]); print("after",t2,[(c["s"],c["e"]) for c in P2[0]["clips"]])
# ---- final programme: hook, cover, five parts, outro
def rng(a,b): return [w for i in range(F(a),F(b)+1) for w in sel(i)]
final=[(l,w,dict(k)) for l,w,k in [("hook_mei",hook[0][1],dict(keep=.22)),("hook_ameera",hook[1][1],dict(keep=.25)),("hook_aina",hook[2][1],dict(keep=.25,lead=.15)),
 ("b0",rng("Assalam","Jadi, jom"),dict(lead=7.0)),("b1",rng("Untuk permulaan","Jadi hari ni"),dict(lead=2.4)),("b2",rng("(um) Baiklah","Jadi proses"),dict(lead=2.4)),
 ("b3",rng("(um) Jadi sekarang","Jadi karya"),dict(lead=2.4)),("b4",rng("Jadi mari","Namun, komuniti"),dict(lead=2.4)),("b5",rng("Baik, jadi kita","Yang pasti"),dict(lead=2.4)),("b6",rng("Jadi terima","Terima kasih semua"),dict(lead=.35))]]
P3,t3=prog("final",final)
c=P3[-1]["clips"][-1]; d=660.95-c["e"]; c["e"]=660.95; P3[-1]["end"]=round(P3[-1]["end"]+d,3)   # keep the panel's reply
json.dump(P3,open(R/"plan/edl_final.json","w"),ensure_ascii=False,indent=0)
print("FINAL",[(p["label"],round(p["start"],1),round(p["end"],1),len(p["clips"])) for p in P3])
