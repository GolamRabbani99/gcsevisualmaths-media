# independent check: word times heard in the finished MP4 vs when ink actually appears in its frames
import sys,subprocess,numpy as np,runpy,soundfile as sf
sys.path.insert(0,"/home/claude/voice/asr"); import t as asr
V,cfg=sys.argv[1],runpy.run_path(sys.argv[2])
subprocess.run(["ffmpeg","-v","error","-y","-i",V,"-ac","1","-ar","16000","/tmp/chk.wav"]); a,sr=sf.read("/tmp/chk.wav",dtype="float32")
b=subprocess.run(["ffmpeg","-v","error","-i",V,"-vf","scale=540:960","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F=np.frombuffer(b,np.uint8).reshape(-1,960,540,3)
for j,(lt,txt,col) in enumerate(cfg["LINES"]):
    y=(1010+j*175)//2; end=cfg["SYNC"][j][-1][0]; last=int((cfg["END_T"]-.1)*30)
    R=F[:,y-38:y+38].astype(np.int16); m=(abs(R-np.array(col)).sum(3)<70)
    fin=m[last].any(0); xs=np.nonzero(fin)[0]; fin_on=m[last]
    # first frame in which each column's final ink is present and stays
    vis=(m&fin_on[None]).sum(1)>=0.6*np.maximum(fin_on.sum(0),1)
    t0=int((lt-.2)*30); first={}
    for x in xs:
        f=np.nonzero(vis[t0:,x])[0]; first[x]=(t0+f[0])/30
    print(f"\n{txt!r}: ink starts {min(first.values()):.2f}s, complete {max(first.values()):.2f}s (timing plan {lt:.2f}-{end:.2f})")
    T0=max(0,lt-.3); print("   heard:",[(round(T0+t,2),w) for t,w in asr.words(a[int(T0*sr):int((end+.3)*sr)],sr)])
