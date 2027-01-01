import subprocess,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
V="/mnt/user-data/uploads/41dc2b2b-numariq-day15-negative-numbers.mp4"; A="/home/claude/trap/assets/"
def fr(t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",V,"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(1920,1080,3).astype(np.float32)
fs=np.stack([fr(t) for t in np.arange(0.3,30.5,0.9)])
plate=np.median(fs,0)
# clean board: masked blur where header / ink / resting hand sit
sat=plate.max(2)-plate.min(2); bad=(plate.min(2)<205)|(sat>18); bad=N.binary_dilation(bad,iterations=25); bad[170:460]=True
bad[:,930:]=True
yy,xx=np.mgrid[0:1920,0:1080]; Y=yy/1920-.5; X=xx/1080-.5
B=np.stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y],2); m=(~bad)&(yy%8==0)&(xx%8==0)
board=np.stack([B@np.linalg.lstsq(B[m],plate[...,c][m],rcond=None)[0] for c in range(3)],2).clip(225,253).astype(np.float32)
Image.fromarray(board.clip(0,255).astype(np.uint8)).save(A+"board.png")
t=0.05; f=fr(t); Image.fromarray(f.astype(np.uint8)).save("/tmp/h/f0.png")
d=f-board; sat=f.max(2)-f.min(2)
solid=(sat>24)|(f.mean(2)<135); solid[:480]=False
solid=N.binary_closing(solid,iterations=10); solid=N.binary_fill_holes(solid)
from PIL import ImageDraw
raw=((sat>24)|(f.mean(2)<150)); py,px=np.nonzero(raw[545:625,150:300]); pts=np.stack([px+150,py+545],1)
from scipy.spatial import ConvexHull
hull=pts[ConvexHull(pts).vertices]; mi=Image.new("L",(1080,1920)); ImageDraw.Draw(mi).polygon([tuple(map(int,p)) for p in hull],fill=1)
solid|=np.asarray(mi)>0
lab,n=N.label(solid); k=1+np.argmax(N.sum(solid,lab,range(1,n+1))); solid=N.binary_opening(lab==k,iterations=1)
ys,xs=np.nonzero(solid); i=np.argmin(xs); tip=(xs[i],ys[i]); print("tip",tip,ys.min(),xs.max())
sa=N.gaussian_filter(N.binary_erosion(solid,iterations=1).astype(np.float32),0.8)
ratio=(f.mean(2)/board.mean(2)).clip(0,1); sh=N.gaussian_filter(1-ratio,3); sh[sh<0.02]=0; sh[:470]=0
near=N.gaussian_filter(N.binary_dilation(solid,iterations=60).astype(np.float32),25); sh*=near; sh=sh.clip(0,.45)
sh*=((1080-np.arange(1080))/60).clip(0,1)[None]; al=sa+(1-sa)*sh; rgb=f*(sa/np.maximum(al,1e-4))[...,None]
x0=max(0,tip[0]-70); y0=480
sp=np.dstack([rgb,al*255]).clip(0,255).astype(np.uint8)[y0:,x0:]
Image.fromarray(sp,"RGBA").save(A+"ref/hand_old.png"); print("TIP",tip[0]-x0,tip[1]-y0,sp.shape)
