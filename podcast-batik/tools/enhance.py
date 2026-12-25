"""Enhance the Zoom tiles: Real-ESRGAN (general x4v3) on whoever is on the big tile, light sharpen on the rest, same colour grade on all.
usage: enhance.py raw.mp4 dump.json edl.json weights_dir out_dir [test raw_seconds]"""
import json,sys,subprocess,threading,queue,os
import numpy as np,cv2,openvino as ov
from concurrent.futures import ThreadPoolExecutor
raw,dump,edl,W,out=sys.argv[1:6]; test=[float(x) for x in sys.argv[7:]]
CROP=dict(L=(0,180,640,360),M=(641,1,600,336),A=(859,362,202,356)); IN=dict(L=(448,252),M=(420,234),A=(140,248)); OUT=dict(L=(1280,720),M=(1280,718),A=(606,1068))
D=json.load(open(dump)); need={"L":set(),"M":set(),"A":set()}; want=set()
for p in json.load(open(edl)):
    if not p["label"].startswith("b"): continue
    for c in p["clips"]:
        t=c["p"]
        while t<c["p"]+c["e"]-c["s"]:
            r=int((c["s"]+t-c["p"])*16+.001); want|={r-1,r,r+1}
            for q in (t,t-.6): need[[k for k in D["CUE"] if k[0]<=q][-1][1][0].upper()]|={r-1,r,r+1}   # keep .6 s after a hand-over
            t+=.03
if test: want={int(x*16) for x in test}; need={k:set(want) for k in need}
print({k:len(v) for k,v in need.items()},len(want),flush=True)
x=np.arange(256)/255; CON=dict(L=.018,M=.05,A=.045); cur=lambda k:np.clip(x+CON[k]*np.sin((x-.5)*2*np.pi)*(x*(1-x)*4)**.5,0,1)
GAIN=dict(L=(1.0,1.0,1.0),M=(.985,1.0,1.03),A=(1.0,1.0,1.0)); SAT=dict(L=.9,M=1.16,A=1.08)      # B,G,R ; small white-balance nudges, no skin retouching
LUT={k:np.stack([np.clip(cur(k)*g*255,0,255) for g in v],1).astype(np.uint8)[None] for k,v in GAIN.items()}
def grade(k,im):
    im=cv2.LUT(im,LUT[k]); g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im,SAT[k],g,1-SAT[k],0)
def save(k,n,im): cv2.imwrite(f"{out}/{k}/{n:06d}.jpg",grade(k,im),[1,90])
def plain(k,n,im):
    a=cv2.resize(im,OUT[k],interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(a,(0,0),3); save(k,n,cv2.addWeighted(a,1.45,b,-.45,0))
def fin(k,n,im,y):
    y=(np.clip(y[0].transpose(1,2,0),0,1)*255).astype(np.uint8)[:,:,::-1]; y=cv2.resize(y,OUT[k],interpolation=cv2.INTER_AREA); save(k,n,cv2.addWeighted(y,.86,cv2.resize(im,OUT[k],interpolation=cv2.INTER_CUBIC),.14,0))
pool=ThreadPoolExecutor(3); gate=threading.Semaphore(24)
def go(f,*a):
    gate.acquire(); pool.submit(f,*a).add_done_callback(lambda r:(gate.release(),r.exception() and print("ERR",r.exception(),flush=True)))
core=ov.Core(); Q={}
for k in "LMA":
    os.makedirs(f"{out}/{k}",exist_ok=True); m=core.read_model(f"{W}/enh_{k}.onnx"); Q[k]=ov.AsyncInferQueue(core.compile_model(m,"CPU",{"PERFORMANCE_HINT":"THROUGHPUT","INFERENCE_PRECISION_HINT":"bf16"}))
    Q[k].set_callback(lambda r,u:go(fin,*u,r.get_output_tensor(0).data.astype(np.float32).copy()))
p=subprocess.Popen(["ffmpeg","-v","error","-i",raw,"-map","0:v","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=1<<24)
n=0; last=max(want)
while n<=last:
    b=p.stdout.read(1280*720*3)
    if len(b)<1280*720*3: break
    if n in want:
        f=np.frombuffer(b,np.uint8).reshape(720,1280,3)
        for k,(x0,y0,w,h) in CROP.items():
            if os.path.exists(f"{out}/{k}/{n:06d}.jpg") and not test: continue
            im=f[y0:y0+h,x0:x0+w].copy()
            if n in need[k]:
                z=cv2.resize(im,IN[k],interpolation=cv2.INTER_AREA)[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255; Q[k].start_async({0:z},(k,n,im))
            else: go(plain,k,n,im)
    n+=1
    if n%800==0: print("raw s",n/16,flush=True)
[q.wait_all() for q in Q.values()]; pool.shutdown(); print("DONE",n,flush=True); p.kill()
