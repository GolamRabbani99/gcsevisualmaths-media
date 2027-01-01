import sys,subprocess,json,runpy,numpy as np,soundfile as sf
sys.path.insert(0,"/home/claude/trap/j"); import sync
def run(V,slug,show=False):
    cfg=runpy.run_path(f"/home/claude/trap/j/cfg/{slug}.py"); times=json.load(open(f"/home/claude/voice/j/{slug}.json"))
    b=subprocess.run(["ffmpeg","-v","error","-i",V,"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout; fin=np.frombuffer(b,np.float32)
    src,sr=sf.read(f"/home/claude/voice/j/{slug}.wav",dtype="float32"); n=sr*8
    N=n+4096; c=np.fft.irfft(np.fft.rfft(fin[:n],N)*np.conj(np.fft.rfft(src[:n],N)),N); k=int(np.argmax(c)); k=k-N if k>N//2 else k
    n_l=len(cfg["LINES"]); y0=920; hh=1010+(n_l-1)*175+85-y0
    hh-=hh%2
    b=subprocess.run(["ffmpeg","-v","error","-i",V,"-vf",f"crop=1080:{hh}:0:{y0},scale=540:{hh//2}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    F=np.frombuffer(b,np.uint8).reshape(-1,hh//2,540,3); E=[]
    for j,(lt,txt,col) in enumerate(cfg["LINES"]):
        yc=(1010+j*175-y0)//2; R=F[:,max(0,yc-40):yc+40].astype(np.int16); m=(abs(R-np.array(col,np.int16)).sum(3)<110); last=int((cfg["END_T"]-.05)*60); base=m[last].any(0)
        xs=np.nonzero(base)[0]; W=[tuple(w) for w in times[2+j if j<n_l-1 else -1][4]]
        if j==n_l-1:
            cut=[q for q,w in enumerate(W) if w[0]=="comment"]; W=W[:cut[-1]] if cut else W
        T=sync.toks(txt); M=sync.match(T,W); keys=cfg["SYNC"][j]
        sys.argv=["x",f"/home/claude/trap/j/cfg/{slug}.py","/dev/null"]
        for i,(t0,_) in M.items():
            i0=int((t0-.25)*60); pre=m[i0].sum(); cnt=(m&m[last][None]).sum((1,2)).astype(int)
            f=i0
            lim=cnt[max(0,int(round(t0*60))-2)]
            f=next((q for q in range(int(round(t0*60))-2,min(len(cnt),int(t0*60)+30)) if cnt[q]>lim+4),None)
            if f is not None: E.append((round((f/60-t0)*1000),T[i][2],round(t0,3)))
    return k/sr*1000,E
if __name__=="__main__":
    k,E=run(sys.argv[1],sys.argv[2]); print(f"sound shift in finished file: {k:.2f} ms"); [print(f"  {w:>5} spoken {t:.3f}s  ink {d:+d} ms") for d,w,t in E]
