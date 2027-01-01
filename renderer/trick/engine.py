"""Word-synced hand-writing Shorts (trick-list and two-ways formats).
A script = list of (spoken line, [(start_word, end_word, action, args...)]). Word indexes are into that line."""
import sys,glob,re,json,math,subprocess,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
sys.path.insert(0,"/home/claude/trap/j"); sys.path.insert(0,"/home/claude/trap")
import sync, sub
from piper_tts import PiperVoice,SynthesisConfig
W,H,FPS=1080,1920,60; A="/home/claude/trap/assets/"; XB="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
INK,BLUE,GREEN,RED,PINK,AMB=(28,28,34),(37,99,235),(22,163,74),(220,38,38),(190,40,120),(255,196,46)
K=lambda s:ImageFont.truetype(A+"fonts/kalam-700.ttf",s); X=lambda s:ImageFont.truetype(XB,s)
HAND=Image.open(A+"ref/hand_old.png").convert("RGBA"); TIP=(70,102)
JOIN={('on','the'),('of','the'),('in','the'),('of','a'),('to','the'),('for','the'),('with','the'),('from','the')}
def voice(lines,out,speed=.9,gap=.16):
    v=PiperVoice.load(glob.glob("/home/claude/voice/cori_dl/*/*.onnx")[0],include_alignments=True); sr=v.config.sample_rate
    C=SynthesisConfig(length_scale=speed,noise_scale=.5,noise_w_scale=.7); parts=[np.zeros(int(.05*sr),np.float32)]; t=.05; TT=[]
    for x in lines:
        G=[];n=0;au=[]
        for ch in v.synthesize(x,C,include_alignments=True):
            a=ch.audio_float_array; p=n; new=True
            for al in ch.phoneme_alignments or []:
                if al.phoneme==" ": new=True
                elif new and al.phoneme not in "^$_.,?!;:ˈˌ": G.append(p/sr); new=False
                p+=al.num_samples
            au.append(a); n+=len(a)
        a=np.concatenate(au); i=np.where(abs(a)>.012)[0]; s=max(0,i[0]-int(.03*sr)); a=a[s:i[-1]+int(.06*sr)]; G=[max(0,g-s/sr) for g in G]
        S=[sync.nz(w) for w in x.split() if sync.nz(w)]
        for k in range(len(S)-1):                       # Piper joins some small word pairs: split them
            if len(G)<len(S) and (S[k],S[k+1]) in JOIN: G.insert(k+1,(G[k]+G[k+1])/2)
        assert len(G)==len(S),(x,len(G),len(S))
        TT.append([(S[k],t+G[k],t+(G[k+1] if k+1<len(S) else len(a)/sr)) for k in range(len(S))])
        parts+=[a,np.zeros(int(gap*sr),np.float32)]; t+=len(a)/sr+int(gap*sr)/sr
    y=np.concatenate(parts); y*=.89/abs(y).max(); sf.write(out,y,sr); return TT,t
from fontTools.ttLib import TTFont
GL=set(TTFont(A+'fonts/kalam-700.ttf').getBestCmap())
def ease(x): x=max(0.,min(1.,x)); return 1-(1-x)**3
def sm(u): u=max(0.,min(1.,u)); return u*u*(3-2*u)
def layer(txt,size,col):
    assert all(ord(c) in GL for c in txt),txt
    f=K(size); a,d=f.getmetrics(); im=Image.new("RGBA",(int(f.getlength(txt))+30,a+d+20),(0,0,0,0)); ImageDraw.Draw(im).text((10,10+a),txt,font=f,fill=col,anchor="ls"); return im
class Scene:
    def __init__(s,bg,audio,dur,tsub=None,header=None): s.bg=bg; s.audio=audio; s.dur=dur; s.acts=[]; s.pts=[]; s.tsub=tsub; s.fade=None
    def write(s,t0,t1,txt,x,y,size=130,col=INK):       # x = left edge, y = middle
        L=layer(txt,size,col); cols=np.nonzero((np.asarray(L)[...,3]>120).sum(0)>=3)[0]; c0,c1=int(cols[0]),int(cols[-1]); t1=max(t1,t0+.14)
        s.acts.append(("w",t0,t1,L,x-10,y-L.height/2,c0,c1)); s.pts.append((t0,t1,lambda u,x=x,y=y:(x-10+c0+(c1-c0)*u,y+18+14*math.sin(u*(c1-c0)/16))))
    def box(s,t0,t1,x0,y0,x1,y1,col=BLUE):             # open tray: down, along, up
        P=[(x0,y0),(x0,y1),(x1,y1),(x1,y0)]; s.acts.append(("p",t0,t1,P,col)); s.pts.append((t0,t1,lambda u:along(P,u)))
    def line(s,t0,t1,a,b,col=INK): s.acts.append(("p",t0,t1,[a,b],col)); s.pts.append((t0,t1,lambda u:along([a,b],u)))
    def point(s,t0,t1,x,y): s.pts.append((t0,t1,lambda u:(x,y)))
    def glow(s,t0,t1,x0,y0,x1,y1,col=AMB): s.acts.append(("g",t0,t1,(x0,y0,x1,y1),col))
    def tip(s,t):
        pv=None
        for a,b,f in s.pts:
            if a<=t<=b: return f((t-a)/max(b-a,1e-3))
            if t<a:
                if pv is None: return f(0)
                p0,p1=pv[2](1),f(0); mv=min(max(.16,math.dist(p0,p1)/2600),a-pv[1]); u=sm((t-(a-mv))/max(mv,1e-3)); q=(p0[0]+(p1[0]-p0[0])*u,p0[1]+(p1[1]-p0[1])*u)
                return (q[0]+4*math.sin(t*2.1)*(1-u),q[1]+5*math.sin(t*2.9)*(1-u)-22*math.sin(math.pi*u))
            pv=(a,b,f)
        p0=pv[2](1); return (p0[0]+4*math.sin(t*2.1),p0[1]+5*math.sin(t*2.9))
    def frame(s,t,hand=True):
        im=s.bg.copy(); d=ImageDraw.Draw(im,"RGBA")
        for a in s.acts:
            if a[0]=="g" and a[1]<=t<a[2]:                 # highlighter: multiplies, so the ink stays black
                q=tuple(int(v) for v in a[3]); c=im.crop(q); m=Image.new("RGB",c.size,(255,255,255)); ImageDraw.Draw(m).rounded_rectangle([0,0,c.width-1,c.height-1],24,fill=(255,228,120)); im.paste(ImageChops.multiply(c,m),q[:2])
        for a in s.acts:
            if t<a[1] or a[0]=="g": continue
            u=min(1,(t-a[1])/max(a[2]-a[1],1e-3))
            if a[0]=="w":
                _,_,_,L,x,y,c0,c1=a; c=L.crop((0,0,int(c0+(c1-c0)*u)+(40 if u>=1 else 2),L.height)); im.paste(c,(int(x),int(y)),c)
            else:
                P=part(a[3],u); d.line(P,fill=a[4],width=9,joint="curve")
                for p in (P[0],P[-1]): d.ellipse([p[0]-4,p[1]-4,p[0]+4,p[1]+4],fill=a[4])
        if not hand: return im
        x,y=s.tip(t); im.paste(HAND,(round(x-TIP[0]),round(y-TIP[1])),HAND)
        if s.tsub: sub.MINI_CY,sub.SUB_CY=1770,1735; sub.draw_subscribe(im,t,s.tsub)
        return im
    def check(s):                                      # no two hand actions may overlap
        s.pts.sort(key=lambda p:p[0]); bad=[(round(a[1],2),round(b[0],2)) for a,b in zip(s.pts,s.pts[1:]) if b[0]<a[1]-.001]; 
        s.pts=[(a,min(b,s.pts[i+1][0]-.01) if i+1<len(s.pts) else b,f) for i,(a,b,f) in enumerate(s.pts)]; return bad
    def render(s,out):
        ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",s.audio,"-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad","-t",f"{s.dur:.2f}","-movflags","+faststart",out],stdin=subprocess.PIPE)
        for i in range(int(s.dur*FPS)): ff.stdin.write(s.frame(i/FPS).tobytes())
        ff.stdin.close(); ff.wait()
def along(P,u): return part(P,u)[-1]
def part(P,u):
    D=[math.dist(a,b) for a,b in zip(P,P[1:])]; r=u*sum(D); o=[P[0]]
    for a,b,l in zip(P,P[1:],D):
        if r>=l: o.append(b); r-=l
        else: o.append((a[0]+(b[0]-a[0])*r/l,a[1]+(b[1]-a[1])*r/l)); break
    return o if len(o)>1 else o*2
def squared():                                         # squared exercise-book page with soft light
    rng=np.random.default_rng(4); yy,xx=np.mgrid[0:H,0:W]; b=np.full((H,W,3),(246,246,241),np.float32)
    im=Image.fromarray(b.astype(np.uint8)); d=ImageDraw.Draw(im)
    for x in range(24,W,54): d.line([(x,0),(x,H)],fill=(182,200,224),width=2)
    for y in range(20,H,54): d.line([(0,y),(W,y)],fill=(182,200,224),width=2)
    a=np.asarray(im).astype(np.float32); g=1.02-.13*(((xx/W-.35)**2+(yy/H-.3)**2)); a=a*g[...,None]+rng.normal(0,1.6,(H,W,1)); return Image.fromarray(a.clip(0,255).astype(np.uint8))
def pill(im,cx,cy,txt,col,size=64,fg=(255,255,255)):
    d=ImageDraw.Draw(im); w=X(size).getlength(txt)+80; d.rounded_rectangle([cx-w/2,cy-size*.95,cx+w/2,cy+size*.95],26,fill=col); d.text((cx,cy),txt,font=X(size),fill=fg,anchor="mm")

def ding(p,ts):
    y,sr=sf.read(p,dtype="float32"); d,r=sf.read("/home/claude/voice/ding.wav",dtype="float32"); d=d if d.ndim==1 else d.mean(1)
    d=np.interp(np.arange(0,len(d)/r,1/sr),np.arange(len(d))/r,d); y=np.concatenate([y,np.zeros(sr,np.float32)])
    for t in ts: i=int(t*sr); n=min(len(d),len(y)-i); y[i:i+n]+=.32*d[:n]
    y*=.89/abs(y).max(); sf.write(p,y,sr)
