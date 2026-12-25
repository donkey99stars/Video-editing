import sherpa_onnx as so,soundfile as sf,numpy as np,json,glob
S="/tmp/claude-0/s/174155097282/scratchpad"
d=glob.glob(S+"/model/sherpa-onnx-omni*")[0]
r=so.OfflineRecognizer.from_omnilingual_asr_ctc(model=d+"/model.int8.onnx",tokens=d+"/tokens.txt",num_threads=3)
a,sr=sf.read(S+"/work/raw16.wav",dtype="float32")
o=sorted(sum([json.load(open(S+"/work/asr_%d.json"%k)) for k in (0,1)],[]),key=lambda x:x["start"])
out=[]
for x in o:
    s=int(x["start"]*sr);t=int(x["end"]*sr)
    st=r.create_stream();st.accept_waveform(sr,a[s:t]);r.decode_stream(st)
    out.append({"start":x["start"],"text":st.result.text,"tok":list(st.result.tokens),"ts":[x["start"]+q for q in st.result.timestamps]})
json.dump(out,open(S+"/work/ctc.json","w"),ensure_ascii=False)
for x in out: print("%.1f"%x["start"],x["text"])
