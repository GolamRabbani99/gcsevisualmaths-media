import sys,json,subprocess,difflib,re,numpy as np
sys.path.insert(0,"/home/claude/voice/asr"); import t as asr
fix=lambda s:s.replace("’","'")
for s in open("slugs.txt").read().split():
    f=f"v_{s}.mp4"; a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    got=[re.sub(r"[^a-z']","",w) for _,w in asr.words(a,16000)]; want=" ".join(json.load(open(f"s_{s}.json"))).split()
    m=difflib.SequenceMatcher(None,want,got,autojunk=False); miss=[(" ".join(want[i:j]),"→"," ".join(got[k:l])) for op,i,j,k,l in m.get_opcodes() if op!="equal"]
    L=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=re.findall(r"I:\s+(-?[\d.]+) LUFS",L)[-1]; P=re.findall(r"Peak:\s+(-?[\d.]+)",L)[-1]
    print(s,f"{len(a)/16000:.1f}s",f"heard {m.ratio():.0%}",f"{I} LUFS peak {P}",miss)
