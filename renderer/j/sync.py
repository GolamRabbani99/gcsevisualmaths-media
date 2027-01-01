import sys,re,difflib,soundfile as sf
sys.path.insert(0,"/home/claude/voice/asr"); import t as asr
ON="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TE="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def card(n):
    if n<20: return [ON[n]]
    if n<100: return [TE[n//10]]+([ON[n%10]] if n%10 else [])
    if n<1000: return card(n//100)+["hundred"]+((["and"]+card(n%100)) if n%100 else [])
    return card(n//1000)+["thousand"]+(card(n%1000) if n%1000 else [])
def forms(tok):
    k=tok.strip("()?,_")
    S={"×":["times","multiplied","multiply"],"+":["plus","add"],"−":["minus","away","less"],"÷":["divided","divide","dividing","halved"],"=":["is","equals","becomes","are","get"],
       "√":["root"],"²":["squared"],"³":["cubed"],"d.p.":["decimal"],"→":["so","ends","starts"],"%":["percent"],"Try:":["turn"],">":["beats"],"x":["x"],"m":["metre"],"cm":["centimetres"],"and":["and"]}
    if tok in S: return [[w] for w in S[tok]]
    m=re.fullmatch(r"(\d+)/(\d+)",k)
    if m: return ([["half"]] if k=="1/2" else [])+[[card(int(m[1]))[-1]]]+([["a"]] if m[1]=="1" else [])
    if re.fullmatch(r"\d+",k):
        n=int(k); dg=[ON[int(c)] for c in k]; f=[card(n),[w for w in card(n) if w!="and"],dg,["oh" if w=="zero" else w for w in dg]]
        if n in(100,1000): f.append(["hundred" if n==100 else "thousand"])
        if len(k)==3: f.append([dg[0]]+card(n%100)) 
        if len(k)==4: f.append(card(n//100)+(card(n%100) if n%100>9 else ["oh",ON[n%100]]))
        return f
    if re.fullmatch(r"\d+\.\d+",k):
        a,b=k.split("."); return [card(int(a))+["point"]+[ON[int(c)] for c in b]]
    return [[k.lower()]] if k else []
def toks(s):
    return [(m.start(),m.end(),m.group()) for m in re.finditer(r"d\.p\.|Try:|\d+/\d+|\d+\.\d+|\d+|[×+−÷=√²³→%>]|[A-Za-z]+",s)]
nz=lambda w:re.sub(r"[^a-z']","",w.lower())
def timed(a,sr,x,y,txt):
    """[(word,start,end)] for the script words, timed from the recorded audio"""
    W=asr.words(a[int(x*sr):int(y*sr)],sr); S=[nz(w) for w in txt.split() if nz(w)]
    st=[None]*len(S)
    for b in difflib.SequenceMatcher(None,S,[w for _,w in W],autojunk=False).get_matching_blocks():
        for i in range(b.size): st[b.a+i]=W[b.b+i][0]
    hit=sum(v is not None for v in st)/len(S); st[0]=st[0] or 0.; st.append(y-x)
    i=0
    while i<len(st):
        if st[i] is None:
            j=i
            while st[j] is None: j+=1
            for k in range(i,j): st[k]=st[i-1]+(st[j]-st[i-1])*(k-i+1)/(j-i+1)
            i=j
        i+=1
    return [(S[i],x+st[i],x+st[i+1]) for i in range(len(S))],hit
def match(T,W):
    """best in-order match of written tokens to spoken words -> {tok:(t0,t1)}"""
    w=[x[0] for x in W]; from functools import lru_cache
    F=[forms(t[2]) for t in T]
    @lru_cache(None)
    def go(i,p):
        if i==len(T): return (0,0,())
        best=go(i+1,p); num=T[i][2][0].isdigit()
        for f in F[i]:
            for q in range(p,len(w)-len(f)+1):
                if w[q:q+len(f)]==f:
                    r=go(i+1,q+len(f)); gap=(r[2][0][1]-q-len(f)) if r[2] else 0
                    c=(r[0]+(3 if num else 1)+.01*len(f),r[1]-gap,((i,q,q+len(f)),)+r[2])
                    if (c[0],c[1])>(best[0],best[1]): best=c
        return best
    return {i:(W[a][1],W[b-1][2]) for i,a,b in go(0,0)[2]}
def line_keys(txt,W,end):
    T=toks(txt); M=match(T,W); K=[]; n=len(T)
    if not M: return [(W[0][1]+.1,0),(max(end-.1,W[0][1]+.8),len(txt))],0
    ix=sorted(M); first=M[ix[0]][0]; last=M[ix[-1]][1]
    spans={}
    for i in range(n):
        if i in M: spans[i]=(M[i][0],max(M[i][0]+.16,M[i][1]-.03))
    i=0
    while i<n:                                   # unspoken marks: written in the gap around them
        if i in spans: i+=1; continue
        j=i
        while j<n and j not in spans: j+=1
        if i==0: b=spans[j][0]; a=max(W[0][1],b-.22*(j-i))
        else:
            b=spans[j][0] if j<n else max(spans[i-1][1]+.2*(j-i),end); a=spans[i-1][1] if j<n else max(spans[i-1][1],b-.4*(j-i))
        for k in range(i,j): spans[k]=(a+(b-a)*(k-i)/(j-i),a+(b-a)*(k-i+1)/(j-i))
        i=j
    prev=0
    for i in range(n):
        a,b=spans[i]; a=max(a,prev); b=max(b,a+.08); prev=b
        K+=[(round(a,4),0 if i==0 else T[i][0]),(round(b,4),len(txt) if i==n-1 else T[i][1])]
    return K,len(M)/n

def occ(opt, W):
    """every place the whole option is spoken -> [(first word, last word+1)]"""
    T=toks(re.sub(r"(\d) (\d)",r"\1\2",opt)); w=[x[0] for x in W]; out=[]
    F=[forms(t[2]) for t in T]
    def go(i,p):
        if i==len(T): return p
        for g in (0,1):
            if g and not i: break
            for f in F[i]:
                if w[p+g:p+g+len(f)]==f:
                    e=go(i+1,p+g+len(f))
                    if e: return e
        return None
    for p in range(len(w)):
        e=go(0,p) if T else None
        if e: out.append((p,e))
    return out
