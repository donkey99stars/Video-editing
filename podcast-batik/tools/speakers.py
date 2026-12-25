import subprocess,numpy as np,json
S="/tmp/claude-0/s/174155097282/scratchpad"
# Labels: left(4..100,700..718) aina-tile bottom right, mei top right
def crop(x,y,w,h):
    return subprocess.Popen(["ffmpeg","-v","error","-threads","1","-i",S+"/drive/raw.mp4","-vf",f"fps=10,crop={w}:{h}:{x}:{y}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE),w,h
P={n:crop(*b) for n,b in {"L":(0,700,120,20),"M":(640,340,60,20),"A":(640,700,120,20)}.items()}
import concurrent.futures as cf
def rd(n):
    p,w,h=P[n]; d=np.frombuffer(p.stdout.read(),np.uint8).reshape(-1,h,w,3).astype(int)
    return n,((d[...,2]-d[...,1])>40).mean(axis=(1,2))
R=dict(cf.ThreadPoolExecutor(3).map(rd,P))
n=min(map(len,R.values())); 
for k in R: print(k,np.percentile(R[k],[5,50,95]).round(3))
lab=np.array(["-"]*n)
on={k:R[k][:n]>0.15 for k in R}
s=["".join(k for k in "LMA" if on[k][i]) or "-" for i in range(n)]
out=[];b=0
for i in range(1,n+1):
    if i==n or s[i]!=s[b]: out.append((b/10,i/10,s[b])); b=i
json.dump(out,open(S+"/work/spk.json","w"))
print(len(out)); print(" ".join(f"{a:.1f}-{c:.1f}{k}" for a,c,k in out if c-a>=0.5))
