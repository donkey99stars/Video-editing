"""Align the corrected transcript to character times from the CTC model -> word timings + Markdown/JSON."""
import json,re,difflib,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent; W=Path(sys.argv[1])
ctc=json.load(open(W/"ctc.json"))
A=[];T=[]
for c in ctc:
    if c["start"]<10: continue
    for k,t in zip(c["tok"],c["ts"]):
        for ch in k.lower():
            if ch.isalpha(): A.append(ch);T.append(t)
SP={"1211-":"duabelas","1212":"duabelasduabelas","21":"duapuluhsatu","2026":"duaribuduapuluhenam","500":"limaratus","100":"seratus","ai":"ai","mei":"mei"}
segs=[];B=[];O=[]
for ln in open(R/"transcription/dialog.txt",encoding="utf-8"):
    if ln.startswith("#") or not ln.strip(): continue
    sp,tx,note=ln.rstrip("\n").split("|"); ws=tx.split(); segs.append(dict(spk=sp,text=tx,note=note,words=[dict(w=w) for w in ws]))
    for i,w in enumerate(ws):
        k=re.sub(r"[^a-z0-9-]","",w.lower()); k=SP.get(k,k)
        for ch in k:
            if ch.isalpha(): B.append(ch);O.append((len(segs)-1,i))
m=difflib.SequenceMatcher(None,A,B,autojunk=False)
hit={}
for a,b,n in m.get_matching_blocks():
    for q in range(n): hit.setdefault(O[b+q],[]).append(T[a+q])
flat=[(i,j) for i,s in enumerate(segs) for j in range(len(s["words"]))]
S0=[min(hit[x]) if x in hit else None for x in flat]
print("chars matched %.3f, words unmatched %d/%d"%(sum(b.size for b in m.get_matching_blocks())/len(B),S0.count(None),len(flat)))
# fill + monotonic
last=T[0]
for i,v in enumerate(S0):
    if v is None or v<last:
        j=next((q for q in range(i+1,len(S0)) if S0[q] is not None and S0[q]>=last),None)
        nx=S0[j] if j else last+.3; S0[i]=last+(nx-last)/((j-i+1) if j else 1)
    last=S0[i]
E1=[max(hit.get(x,[s]))+.09 for x,s in zip(flat,S0)]
for q,(i,j) in enumerate(flat):
    w=segs[i]["words"][j]; w["s"]=round(S0[q],2); nx=S0[q+1] if q+1<len(flat) else S0[q]+.5
    w["e"]=round(max(S0[q]+.08,min(E1[q],nx)),2)
# checked by ear/waveform: wrong code "1211" 19.05-20.33, corrected "1212" from 20.55
for w in segs[2]["words"]:
    if w["w"]=="LMCR": w["e"]=18.96
    if w["w"]=="1211-": w["s"],w["e"]=19.05,20.33
    if w["w"]=="1212": w["s"],w["e"]=20.56,21.62
f=lambda t:"%02d:%04.1f"%(t//60,t%60)
md=["# Transkrip penuh (berdasarkan audio sebenar)","","Masa merujuk kepada `raw podcast.mp4`. `(um)` = bunyi pengisi, `-` = perkataan terputus, `[?]` = perlu pengesahan.","Penutur dikenal pasti melalui label aktif Zoom, disemak dengan skrip.","","| Masa | Penutur | Dialog | Nota suntingan |","|---|---|---|---|",
"| 00:00.0–00:10.0 | (sebelum mula) | Sembang ujian mikrofon, tidak jelas | **Buang** |"]
for s in segs:
    s["s"]=s["words"][0]["s"]; s["e"]=s["words"][-1]["e"]; md.append(f"| {f(s['s'])}–{f(s['e'])} | {s['spk']} | {s['text']} | {s['note']} |")
md.append("| 11:01.0–11:12.6 | (selepas tamat) | Bunyi hujung rakaman, menunggu rakaman ditutup | **Buang** |")
(R/"transcription/transkrip.md").write_text("\n".join(md)+"\n",encoding="utf-8")
json.dump(segs,open(R/"transcription/transkrip.json","w"),ensure_ascii=False,indent=0)
for s in segs: print(f(s["s"]),"%.1f"%(s["e"]-s["s"]),s["spk"],s["text"][:50])
