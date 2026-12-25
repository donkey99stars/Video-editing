import sys,json,sherpa_onnx as so,soundfile as sf,numpy as np
S="/tmp/claude-0/s/174155097282/scratchpad"; k=int(sys.argv[1]); n=int(sys.argv[2])
a,sr=sf.read(S+"/work/raw16.wav",dtype="float32")
# split at quietest points, 10-24s chunks
hop=1600; e=np.array([np.sqrt((a[i:i+hop]**2).mean()) for i in range(0,len(a)-hop,hop)])
e=np.convolve(e,np.ones(3)/3,'same')
cuts=[0]
while cuts[-1]+240<len(e): 
    p=cuts[-1]; w=e[p+100:p+240]; cuts.append(p+100+int(w.argmin()))
cuts.append(len(e))
m=S+"/model/sherpa-onnx-whisper-turbo/turbo-"
r=so.OfflineRecognizer.from_whisper(m+"encoder.int8.onnx",m+"decoder.int8.onnx",m+"tokens.txt",language="ms",num_threads=2,enable_segment_timestamps=True)
out=[]
ch=list(zip(cuts,cuts[1:]))
for i in range(k,len(ch),n):
    s,t=ch[i][0]*hop,ch[i][1]*hop
    st=r.create_stream(); st.accept_waveform(sr,np.concatenate([a[s:t],np.zeros(8000,'float32')])); r.decode_stream(st)
    o=json.loads(str(st.result)) if str(st.result).startswith('{') else {"text":st.result.text}
    out.append({"start":s/sr,"end":t/sr,**{q:o[q] for q in o if q in("text","segment_timestamps","segment_durations","segment_texts")}})
    json.dump(out,open(f"{S}/work/asr_{k}.json","w"),ensure_ascii=False)
