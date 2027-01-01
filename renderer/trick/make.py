import sys,re; from engine import *; from newdata import *
C={"B":BLUE,"R":RED,"G":GREEN,"I":INK}; slug=sys.argv[1]; mode=sys.argv[2]; W_=f"w_{slug}.wav"
def parse(s):                                          # "[tag]words" -> text, [(tag, first word, last word)]
    txt=[];tg=[]
    for m in re.finditer(r"\[([^\]]+)\]([^\[]*)",s):
        w=[x for x in m[2].split() if sync.nz(x)]; tg.append((m[1],len(txt),len(txt)+len(w)-1)); txt+=m[2].split()
    return " ".join(txt),tg
def span(c): a,b=c.split("-"); return int(a),int(b)
SPD,GAP=.93,.2
if slug in LISTS:
    D=LISTS[slug]; assert [D["calc"](n) for n in D["nums"]]==D["ans"],slug
    for (ex_,p),a in zip(D["rows"],D["ans"]):
        if p: assert "".join(x[:-1] for x in (p[:1] if D.get("strike") else p))==str(a),(ex_,p,a)
    L=[(r,)+parse(s) for r,s in D["lines"]]; T,end=voice([x[1] for x in L],W_,SPD,GAP)
    sz=D.get("size",140); f=K(sz); ex=f.getlength; rows=D["rows"]; Y0,ST=470,285; mx=max(ex(r[0]+" =") for r in rows); am=max(sum(ex(x[:-1]) for x in r[1]) for r in rows)
    tot=mx+30+am; XL=max(44,(1000-tot)/2); XQ=XL+mx; RX=XQ+30
    bg=squared(); hs=58
    while X(hs).getlength(D["head"])>880: hs-=1
    pill(bg,540,180,D["head"],(16,24,58),hs); d0=ImageDraw.Draw(bg)
    for i,(e_,_) in enumerate(rows): l=layer(e_+" =",sz,INK); bg.paste(l,(int(XQ-ex(e_+" =")-10),int(Y0+i*ST-l.height/2)),l)
    sc=Scene(bg,W_,end+.5,tsub=end-2.6); dings=[]
    for k,(r,_,tags) in enumerate(L):
        e_,pc=rows[r]; y=Y0+r*ST; x0=XQ-ex(e_+" ="); PX=[RX]
        for p in pc: PX.append(PX[-1]+ex(p[:-1])+3)
        for n,(t_,a,b) in enumerate(tags):
            t0,t1=T[k][a][1],T[k][b][2]
            if t_=="q":
                m=re.search(r"( [×÷] |% of |²)",e_); q=.55; lx=x0+ex(e_[:m.start()])*.5; rx=x0+ex(e_)-45
                sc.point(t0,t0+(t1-t0)*q,lx,y+90); sc.point(t0+(t1-t0)*.78,t1,rx,y+90)
            elif t_[0]=="b": i,j=span(t_[1:]); sc.box(t0,min(t1,t0+.7),x0+ex(e_[:i])-8,y-18,x0+ex(e_[:j])+5,y+72)
            elif t_[0]=="h": i,j=span(t_[1:]); sc.glow(t0,t1,x0+ex(e_[:i])-12,y-80,x0+ex(e_[:j])+10,y+75); sc.point(t0,t0+.1,x0+ex(e_[:1])*.5,y+90); sc.point(t1-.2,t1,x0+ex(e_)-60,y+90)
            elif t_[0]=="x":
                cs=[int(v) for v in t_[1:].split(",")]
                for m,c in enumerate(cs): u=t0+(t1-t0)*m/len(cs); xa=x0+ex(e_[:c]); sc.line(u,u+.28,(xa-4,y+52),(xa+ex(e_[c])+6,y-52),RED)
            elif t_[0]=="s": p=int(t_[1:]); sc.line(t0+.05,t0+.4,(PX[p]-4,y+52),(PX[p+1]+2,y-52),RED)
            elif t_.isdigit():
                N=sum(len(pc[int(c)])-1 for c in t_); u=t0; dt=min(t1-t0,.42*N)
                for c in t_: q=pc[int(c)]; du=dt*(len(q)-1)/N; sc.write(u,u+du-.01,q[:-1],PX[int(c)],y,sz,C[q[-1]]); u+=du
                if slug=="pct10": dings.append(t0)
            elif t_=="f":
                last=PX[1] if D.get("strike") else PX[-1]; sc.glow(t0,t1+.15,RX-12,y-82,last+10,y+76); sc.point(t0+.05,t1,(RX+last)/2,y+92)
                if slug!="pct10": dings.append(t0)
            elif t_=="y":
                if n==0: sc.point(t0,t1,x0+30,y+90)
                else: sc.glow(t0,sc.dur+1,x0-12,y-82,XQ+8,y+76); sc.point(t0,t1,x0+ex(e_)*.55,y+90)
            elif t_=="?": sc.write(t0,t0+.45,"?",RX+30,y,sz+20,PINK)
else:
    D=WAYS[slug]; k0=list(WAYS).index(slug); E_=ENDS[k0%2]; S=D["school"]
    L=[parse(s) for s in D["lines"]]; T,end=voice([D["say"]+" School way, or fast way?"]+[x[0] for x in L]+[E_],W_,SPD,GAP)
    bg=Image.open(A+"board.png").convert("RGB"); pill(bg,265,190,"SCHOOL WAY",BLUE,50); pill(bg,770,190,"FAST WAY",RED,50); d=ImageDraw.Draw(bg); d.rounded_rectangle([514,300,522,1480],4,fill=(60,64,80))
    q=D["expr"]; sz=112
    while K(sz).getlength(q)>440: sz-=2
    f=K(sz); ex=f.getlength; y=450; l=layer(q,sz,INK); bg.paste(l,(EX-10,int(y-l.height/2)),l)
    big=K(130); fx=430; sc=Scene(bg,W_,end+.5,tsub=end-2.6)
    def dig(t0,dt,txt,y,size,col,right):               # school side writes itself, right to left like column working
        fo=K(size); x=right
        for i,c in enumerate(txt[::-1]):
            x-=fo.getlength(c); Lx=layer(c,size,col); cs=np.nonzero((np.asarray(Lx)[...,3]>120).sum(0)>=3)[0]
            if len(cs): sc.acts.append(("w",t0+i*dt,t0+i*dt+dt*.5,Lx,x-10,y-Lx.height/2,int(cs[0]),int(cs[-1])))
    endT=T[-1]; done=[w[1] for w in endT if w[0]=="same"][0]; s0=T[1][0][1]+.2
    if "steps" in S:
        l=layer("16% of 25",92,INK); bg.paste(l,(40,int(y-l.height/2)),l); n=len(S["steps"]); dt=(done-s0)/n
        for i,tx in enumerate(S["steps"]):
            Lx=layer(tx,104,GREEN if i==n-1 else INK); cs=np.nonzero((np.asarray(Lx)[...,3]>120).sum(0)>=3)[0]; sc.acts.append(("w",s0+i*dt,s0+(i+.85)*dt,Lx,40,640+i*170-Lx.height/2,int(cs[0]),int(cs[-1])))
        ay=640+(n-1)*170; agl=(28,ay-85,250,ay+80)
    else:
        sgn=1 if S["op"]!="−" else -1; top,bot=int(S["top"]),int(S["bot"]); ans=top*bot if S["op"]=="×" else top+sgn*bot; assert str(ans)==S["ans"]
        if S["rows"]: assert sum(map(int,S["rows"]))==ans and int(S["rows"][0])==top*(bot%10) and int(S["rows"][1])==top*(bot//10*10)
        def rt(tx,yy): a=layer(tx,130,INK); bg.paste(a,(int(fx-big.getlength(tx)-10),int(yy-a.height/2)),a)
        rt(S["top"],y); rt(S["op"]+" "+S["bot"],620); d=ImageDraw.Draw(bg); d.line([(70,715),(455,715)],fill=INK,width=8)
        if S["rows"]:
            cnt=sum(map(len,S["rows"]))+len(S["ans"])+1; dt=(done-s0)/cnt; t=s0
            for i,r_ in enumerate(S["rows"]): dig(t,dt,r_,825+i*165,130,INK,fx); t+=dt*len(r_)
            sc.acts.append(("p",t,t+.3,[(70,1085),(455,1085)],INK)); dig(t+dt,dt,S["ans"],1195,130,GREEN,fx); ay=1195
        else:
            ay=840; w1=big.getlength("0"); n=6; dt=(done-s0)/n
            if S.get("borrow"):                        # 500 -> 4 9 10
                for i,(c,tx) in enumerate([(0,"4"),(1,"9"),(2,"10")]):
                    x=fx-big.getlength("500"[c:]); a,b=(x-2,y+50),(x+big.getlength("500"[c])+2,y-50); t=s0+i*dt; sc.acts.append(("p",t,t+.35,[a,b],RED)); dig(t+.4,.5,tx,y-110,66,RED,x+big.getlength("500"[c])*.5+K(66).getlength(tx)/2)
                dig(s0+3*dt,dt,S["ans"],ay,130,GREEN,fx)
            else:                                      # carries
                for i in range(3):
                    t=s0+i*2*dt; dig(t,dt,S["ans"][2-i],ay,130,GREEN,fx-big.getlength(S["ans"][3-i:]))
                    if i<2: dig(t+dt,dt,"1",ay+110,66,RED,fx-big.getlength(S["ans"][2-i:])-20)
        agl=(fx-big.getlength(S["ans"])-16,ay-88,fx+14,ay+82)
    P={}
    for n_,(tx,x,yy,size,c) in D["P"].items():
        w=K(size).getlength(tx)
        if isinstance(x,str):
            if x[0]=="@": i,j=span(x[1:]); x=EX+(ex(q[:i])+ex(q[:j]))/2-w/2
            else: m=re.match(r">(\w)\+?(\d*)",x); p=P[m[1]]; x=p[1]+p[5]+int(m[2] or 4)
        P[n_]=(tx,x,yy,size,C[c],w); assert x+w<1068,(slug,n_,x+w)
    o=T[0]; n0=len(o)-5; cut=next(i for i,w in enumerate(o) if w[0] in("times","minus","percent","plus","squared")); 
    sc.point(o[0][1],o[max(0,cut-1)][2],EX+ex(q[:2])*.6,y+112); 
    if q!="54²": sc.point(o[cut+1][1],o[n0-1][2],EX+ex(q)-50,y+112)
    sc.point(o[n0][1],o[n0+1][2],265,262); sc.point(o[n0+3][1],o[n0+4][2],770,262)
    for k,(_,tags) in enumerate(L):
        for t_,a,b in tags:
            t0,t1=T[k+1][a][1],T[k+1][b][2]
            if t_[0]=="h": i,j=span(t_[1:]); xa,xb=EX+ex(q[:i]),EX+ex(q[:j]); sc.glow(t0,t1+.2,xa-8,y-72,xb+8,y+66); sc.point(t0,t1,(xa+xb)/2,y+84)
            elif t_[0]=="p": p=P[t_[1]]; sc.point(t0,t1,p[1]+p[5]/2,p[2]+84)
            elif t_[0]=="*": p,r=P[t_[1]],P[t_[-1]]; gx=(p[1]-14,p[2]-105,r[1]+r[5]+14,p[2]+100); sc.glow(t0,99,*gx); sc.point(t0+.1,t1,(gx[0]+gx[2])/2,gx[3]+14); dings=[t0]
            elif t_ in P:
                p=P[t_]; sc.write(t0,min(t1,t0+.42*len(p[0].replace(" ",""))),p[0],p[1],p[2],p[3],p[4])
                if k==len(L)-1: sc.glow(min(t1,t0+.42*len(p[0]))+.05,99,p[1]-14,p[2]-112,p[1]+p[5]+14,p[2]+104); dings=[t0]
    sc.point(endT[0][1],done-.3,(agl[0]+agl[2])/2,agl[3]+40); sc.glow(done,99,*agl); iw=[w[0] for w in endT].index("which"); sc.point(done+.05,endT[iw-1][2],(agl[0]+agl[2])/2,agl[3]+40)
    sc.point(endT[iw][1],endT[iw+1][2],265,262); sc.point(endT[iw+2][1],endT[-1][2],770,262)
bad=sc.check(); ding(W_,dings); json.dump([" ".join(w[0] for w in l) for l in T],open(f"s_{slug}.json","w")); print(slug,"clash",bad,"dur",round(sc.dur,1),flush=True)
if mode=="sheet":
    ts=np.linspace(0,sc.dur-.05,8); sh=Image.new("RGB",(270*8,480))
    for i,t in enumerate(ts): sh.paste(sc.frame(t).resize((270,480),Image.LANCZOS),(270*i,0))
    sh.save(f"p_{slug}.png")
elif mode=="go":
    im=sc.frame(end-2.7 if slug in LISTS else 0,hand=False); sc.render(f"v_{slug}.mp4")
    dd=ImageDraw.Draw(im); dd.rectangle([0,1640,W,1830],fill=im.getpixel((20,1600))) if 0 else None
    im.save(f"v_{slug}.jpg",quality=90)
