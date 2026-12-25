"""Mix voice + ducked music + SFX for the preview. usage: mix.py voice.wav out.m4a"""
import json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent; A=R.parent/"wau-bulan/assets"
E={p["label"]:p for p in json.load(open(R/"plan/edl_preview.json"))}
wt=lambda l,s:next(w["a"] for w in E[l]["words"] if w["w"].lower().startswith(s))
cov=E["hook_aina"]["end"]+.25; st=E["dulu"]["end"]+.25; END=E["motif"]["end"]+1.4
F=[ # time, file, gain dB, trim-from, dur, why
 (E["hook_ameera"]["start"]-.12,"whoosh-short",-16,0,1,"sanggahan Ameera masuk"),
 (wt("hook_aina","ai"),"sparkle",-20,0,1.8,"bunga jadi piksel"),
 (cov-1.3,"riser",-20,8.6,1.4,"bina ke tajuk"),(cov,"impact-bass-1",-11,0,2.1,"tajuk"),(cov+2.4,"sparkle",-19,0,1.8,"canting ke piksel"),
 (E["intro"]["start"]-.75,"whoosh",-17,0,1,"masuk studio"),
 (wt("stat","lebih"),"whoosh-short",-20,0,1,"500+ naik"),
 *[(wt("stat",w),"pop",-22,0,.7,"cip "+w) for w in("pengusaha","artisan","pereka","mahasiswa","wakil")],
 (wt("dulu","berpuluh"),"sparkle",-19,0,1.8,"30 idea muncul"),
 (st,"whoosh-cinematic",-15,0,2,"stinger"),(st+.45,"gong",-19,0,4,"stinger"),
 *[(wt("motif",w),"pop",-19,0,.7,"motif "+w) for w in("pucuk","awan","bunga")],
 (wt("motif","persoal"),"impact-bass-1",-19,0,2.1,"soalan AI belajar")]
json.dump([dict(t=round(x[0],2),sfx=x[1],db=x[2],sebab=x[5]) for x in F],open(R/"audio/sfx_preview.json","w"),ensure_ascii=False,indent=1)
cmd=["ffmpeg","-v","error","-y","-i",sys.argv[1],"-stream_loop","-1","-i",str(A/"music/lofi_gamelan_loop.mp3")]
for x in F: cmd+=["-i",str(A/f"sfx/{x[1]}.mp3")]
up=lambda a,b:f"clip((t-{a:.2f})/0.5,0,1)*clip(({b:.2f}-t)/0.8,0,1)"
g=f"0.045+0.24*{up(cov,E['intro']['start'])}+0.17*{up(st,E['motif']['start'])}"
fc=[f"[0]aresample=48000,highpass=f=85,afftdn=nr=10:nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.1:g=3,dynaudnorm=f=400:g=21:m=5:p=0.8,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=8,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={END}[v]",
 f"[1]atrim=0:{END},loudnorm=I=-18,aresample=48000,aformat=channel_layouts=stereo,volume='{g}':eval=frame,afade=t=in:d=0.6,afade=t=out:st={END-1.2}:d=1.2[m]"]
for i,x in enumerate(F): fc.append(f"[{i+2}]atrim={x[3]}:{x[3]+x[4]},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={x[2]+6}dB,adelay={int(x[0]*1000)}:all=1[s{i}]")
fc.append("[v][m]"+"".join(f"[s{i}]" for i in range(len(F)))+f"amix=inputs={len(F)+2}:normalize=0:duration=longest,atrim=0:{END},alimiter=limit=0.89:level=0[o]")
subprocess.run(cmd+["-filter_complex",";".join(fc),"-map","[o]","-c:a","aac","-b:a","160k",sys.argv[2]],check=True); print("END",END)
