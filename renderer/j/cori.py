import sys,json,re,numpy as np,soundfile as sf,glob
sys.path.insert(0,"/home/claude/trap/j"); import sync
from piper_tts import PiperVoice,SynthesisConfig
v=PiperVoice.load(glob.glob("/home/claude/voice/cori_dl/*/*.onnx")[0],include_alignments=True); sr=v.config.sample_rate
jobs={j["name"]:j for j in json.load(open("/home/claude/trap/j/job.json"))["jobs"]}
C=SynthesisConfig(length_scale=.9,noise_scale=.5,noise_w_scale=.7)
def say(x):
    A=[];G=[];n=0                                    # G: exact start sample of every spoken word
    for ch in v.synthesize(x,C,include_alignments=True):
        a=ch.audio_float_array; p=n; new=True
        for al in ch.phoneme_alignments or []:
            if al.phoneme==" ": new=True
            elif new and al.phoneme not in "^$_.,?!;:ˈˌ": G.append(p/sr); new=False
            p+=al.num_samples
        A.append(a); n+=len(a)
    return np.concatenate(A),G
for n in sys.argv[1:] or jobs:
    parts=[];T=[];t=0.;ex=tot=0
    for _,x in jobs[n]["lines"]:
        a,G=say(x); i=np.where(abs(a)>.012)[0]; s=max(0,i[0]-int(.03*sr)); a=a[s:i[-1]+int(.06*sr)]; G=[g-s/sr for g in G]; d=len(a)/sr
        S=[sync.nz(w) for w in x.split() if sync.nz(w)]
        if len(G)==len(S): st=G; ok=len(S)
        else:
            tw,_=sync.timed(a,sr,0,d,x); st=[];ok=0
            for _w,b,_e in tw:
                g=min(G,key=lambda q:abs(q-b)); near=abs(g-b)<.14; ok+=near; st.append(g if near else b)
            st=list(np.maximum.accumulate(st))
        ex+=ok; tot+=len(S); st=[max(0,q) for q in st]+[d]
        T.append([round(t,4),round(t+d,4),"C",x,[[S[k],round(t+st[k],4),round(t+st[k+1],4)] for k in range(len(S))]])
        parts+=[a,np.zeros(int(.3*sr),np.float32)]; t+=d+int(.3*sr)/sr
    y=np.concatenate(parts); y*=.89/abs(y).max()
    sf.write(f"/home/claude/voice/j/{n}.wav",y,sr); json.dump(T,open(f"/home/claude/voice/j/{n}.json","w")); print(n,round(t,1),f"exact words {ex}/{tot}",flush=True)
