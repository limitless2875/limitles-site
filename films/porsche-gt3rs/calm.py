# removes the hand-held shake and the shimmer of tiny lights from a slow shot: exact counter-move, then motion-compensated averaging
import cv2,numpy as np,json,os,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);src,dst,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);RAD=4;W,H=1600,670;os.makedirs(f'frames/{dst}',exist_ok=True)
S=json.load(open(sys.argv[4])) if len(sys.argv)>4 else [(0,0)]*N;k=29/36*1600;Z=1.004
def ld(i):
    im=cv2.imread(f'frames/{src}/{i:04d}.png').astype(np.float32);ex,ez=S[i];M=np.float32([[Z,0,(1-Z)*W/2-ez*k*SG[0]],[0,Z,(1-Z)*H/2-ex*k*SG[1]]]);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
def jig(F):
    g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[60:260,100:1500] for f in F];w=cv2.createHanningWindow((1400,200),cv2.CV_32F);d=np.array([cv2.phaseCorrelate(a,b,w)[0] for a,b in zip(g,g[1:])]);sm=np.stack([np.convolve(np.pad(d[:,c],4,'edge'),np.ones(9)/9,'valid') for c in(0,1)],1);return (d-sm).std(0)
best=None
for sx in(0,.4,.6,.8,1):
    for sy in(1,):
        SG=(sx,sy);j=jig([ld(i) for i in range(20,45)]);print(SG,j.round(3))
        if best is None or j.sum()<best[0]: best=(j.sum(),SG)
SG=best[1];F=[ld(i) for i in range(N)];g=[np.clip(np.maximum(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),0)**.6*9,0,255).astype(np.uint8) for f in F]
def fl(p):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setUseSpatialPropagation(True);return d.calc(g[p[0]],g[p[1]],None)
with ThreadPoolExecutor(3) as ex:
    fw=np.stack(list(ex.map(fl,[(i,i+1) for i in range(N-1)])));bw=np.stack(list(ex.map(fl,[(i+1,i) for i in range(N-1)])))
def sm(a):   # the move is steady: average the motion field over time, median against flicker
    o=np.empty_like(a)
    for i in range(len(a)): o[i]=np.median(a[max(0,i-3):i+4],0)
    return o
fw,bw=sm(fw),sm(bw);X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
lo=lambda a:cv2.GaussianBlur(a,(0,0),3)
def one(i):
    c=F[i];cl=lo(c);A=c.copy();B=np.ones((H,W,1),np.float32)
    for sgn,ff in((1,fw),(-1,bw)):
        px,py=X.copy(),Y.copy()
        for s in range(1,RAD+1):
            j=i+sgn*s
            if not 0<=j<N: break
            q=ff[j-1] if sgn==1 else ff[j];px=px+cv2.remap(q[...,0],px,py,1,borderMode=1);py2=py+cv2.remap(q[...,1],px,py,1,borderMode=1);py=py2
            w=cv2.remap(F[j],px,py,cv2.INTER_CUBIC,borderMode=1);d=np.abs(lo(w)-cl).max(2)/(6+.22*cl.max(2));m=np.exp(-d**2)[...,None]*(1-.12*s)*((px>=0)&(px<W)&(py>=0)&(py<H))[...,None];A+=w*m;B+=m
    cv2.imwrite(f'frames/{dst}/{i:04d}.png',np.clip(A/B+.5,0,255).astype(np.uint8))
with ThreadPoolExecutor(3) as ex: list(ex.map(one,range(N)))
print('ok',dst,'jig after',jig([cv2.imread(f'frames/{dst}/{i:04d}.png').astype(np.float32) for i in range(20,45)]).round(3))
