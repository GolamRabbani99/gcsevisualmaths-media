from PIL import Image; import numpy as np
p="/home/claude/trap/assets/ref/hand_old.png"; a=np.asarray(Image.open(p)).copy()[:-20]; h,w=a.shape[:2]; n=420; W2=w+400
c=np.zeros((h+n,W2,4),np.uint8); S=next(r for r in range(h//2,h) if (a[r,:,3]>240).any() and np.nonzero(a[r,:,3]>240)[0][-1]>=w-16)-4; E0=None; print('S',S,h)
for r in range(h+n):
    src=r if r<h else h-1-((r-h)%100); dx=0 if r<h else int(round(.28*(r-src)))
    row=np.zeros((W2,4),np.uint8); row[dx:dx+w]=a[src]; op=np.nonzero(row[:,3]>240)[0]
    if r>=S and len(op):
        e=op[-1]
        if E0 is None: E0=e
        tgt=int(E0+.30*(r-S)+4*np.sin((r-S)/23))
        if tgt>e-14:
            e-=14; k=tgt-e
            if k>0:
                seg=row[e-160:e][::-1]; row[e:e+k]=np.resize(seg,(k,4)) if k>160 else seg[:k]; row[e:e+k,3]=255
                row[e+k:]=0; row[e+k:e+k+4,:3]=row[e+k-1,:3]; row[e+k:e+k+4,3]=[200,140,80,40]; g=np.arange(40); row[e+k+4:e+k+44,:3]=0; row[e+k+4:e+k+44,3]=(34*(1-g/40)*min(1,(r-S)/60)).astype(np.uint8)
    c[r]=row
Image.fromarray(c).save(p)
