# turns rendered frames into graded, transition-ready 1920x804 clips for HyperFrames
import cv2,numpy as np,subprocess,sys,os,json,zlib
from edl import CUT,NG
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);W,H=1920,804
def load(shot,f):
    p=f'frames/{shot}/{int(max(0,f)):04d}.png';im=cv2.imread(p)
    if im is None: raise SystemExit('missing '+p)
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    return im
def warp(im,dx=0,dy=0,s=1.,r=0.):
    M=cv2.getRotationMatrix2D((W/2,H/2),r,s);M[0,2]+=dx;M[1,2]+=dy
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def smear(im,fn,u0,u1,k=14):   # integrates a camera move over the exposure, with enough taps to leave no steps
    p,q=dict(dict(dx=0,dy=0,s=1,r=0),**fn(u0)),dict(dict(dx=0,dy=0,s=1,r=0),**fn(u1))
    d=max(abs(p['dx']-q['dx']),abs(p['dy']-q['dy']),abs(p['s']-q['s'])*W/2,abs(p['r']-q['r'])*.0175*W/2)
    if d<60:
        a=np.zeros_like(im);k=int(min(24,max(6,d/3)))
        for i in range(k): a+=warp(im,**fn(u0+(u1-u0)*(i+.5)/k))
        return a/k
    h=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA);a=np.zeros_like(h);k=int(min(90,d/2/5))
    for i in range(k):
        o=dict(dict(dx=0,dy=0,s=1,r=0),**fn(u0+(u1-u0)*(i+.5)/k));M=cv2.getRotationMatrix2D((W/4,H/4),o['r'],o['s']);M[0,2]+=o['dx']/2;M[1,2]+=o['dy']/2;a+=cv2.warpAffine(h,M,(W//2,H//2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    a/=k;a=cv2.GaussianBlur(a,(0,0),1.6);return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
K=5
MOVE={ # u: 0 -> 1 as the outgoing move accelerates; the incoming one mirrors it
 'whipL':(lambda u:dict(dx=-W*1.05*u**2.6,s=1+.08*u),lambda u:dict(dx=W*.95*(1-u)**2.6,s=1+.08*(1-u))),
 'whipR':(lambda u:dict(dx=W*1.05*u**2.6,s=1+.08*u),lambda u:dict(dx=-W*.95*(1-u)**2.6,s=1+.08*(1-u))),
 'whipU':(lambda u:dict(dy=-H*1.1*u**2.6,s=1+.06*u),lambda u:dict(dy=H*(1-u)**2.6,s=1+.06*(1-u))),
 'whipD':(lambda u:dict(dy=H*1.1*u**2.6,s=1+.06*u),lambda u:dict(dy=-H*(1-u)**2.6,s=1+.06*(1-u))),
 'push':(lambda u:dict(s=1+2.4*u**2.4),lambda u:dict(s=1+.55*(1-u)**2.4)),
 'spin':(lambda u:dict(r=70*u**2.4,s=1+.9*u**2),lambda u:dict(r=-60*(1-u)**2.4,s=1+.8*(1-u)**2)),
 'punch':(None,lambda u:dict(s=1+.16*(1-u)**2.2))}
def finish(im,seed,grade):
    if grade.get('gain'): v=im/255;im=255*np.clip(1-(1-np.clip(v,0,1))**grade['gain'],0,1)
    b=cv2.GaussianBlur(im,(0,0),1.2);im=im+(im-b)*.55
    s=cv2.resize(im,(480,201),interpolation=cv2.INTER_AREA);t=grade.get('bloom_at',170);h=np.clip((s-t)/(255-t),0,1)*s;h=cv2.resize(cv2.GaussianBlur(h,(0,0),10),(W,H))
    im=255-(255-np.clip(im,0,255))*(1-np.clip(h/255*grade.get('bloom',.45),0,1))
    x=im/255;x=np.clip(x,0,1);c=grade.get('con',.18);x=x*(1-c)+c*(x*x*(3-2*x))
    l=x.mean(2,keepdims=True);x=l+(x-l)*grade.get('sat',1.08)
    sh=(1-l)**2;x[...,0]+=.012*sh[...,0];x[...,2]-=.006*sh[...,0]        # cool shadows
    rng=np.random.default_rng(seed);g=rng.standard_normal((H//2+1,W//2+1)).astype(np.float32);g=cv2.resize(g,(W,H));x+=g[...,None]*.011*(1-.6*l)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def clip(name,ev):
    """ev: shot, a (first frame), n (output frames), speed or map, tin, tout, flash"""
    n=ev['n'];sp=ev.get('speed',1);a=ev.get('a',0);m=ev.get('map')
    src=lambda i:(np.interp(i,[p[0] for p in m],[p[1] for p in m]) if m else a+i*sp)
    out=f'gt3rs/assets/video/{name}.mp4'
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','14','-g','12','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
    def one(i):
        if 'burst' in ev:
            L=ev['burst'];q=min(len(L)-1,int(i*len(L)/n));i0=next(j for j in range(n) if min(len(L)-1,int(j*len(L)/n))==q);sh,f0=L[q];k=i-i0
            im=load(sh,f0+k);z=1+.10*(.45**k)+.012*k;im=smear(im,lambda v:dict(s=z+.05*(.4**k)*v,dx=(-1)**q*W*.06*(.35**k)*(1-v)),0,1,8) if k<2 else warp(im,s=z)
            if k==0: im=im*1.12+10
            G=dict(ev.get('grade',{}),**(NG if sh[0]=='n' else {}))
        else:
            G=ev.get('grade',{});s=src(i);f=int(s+1e-6);u=s-f;im=load(ev['shot'],f)
            if u>.08 and ev.get('blend',True): im=im*(1-u)+load(ev['shot'],f+1)*u
        if ev.get('floor'):                                   # lets the flat lower dashboard fall into the dark, edge tracked as (frame, height)
            e=np.interp(i,*zip(*ev['floor']));Y=np.linspace(0,1,H,dtype=np.float32)[:,None,None];q=np.clip((Y-e+.075)/.075,0,1);im=im*(1-.93*q*q*(3-2*q))
        if ev.get('night'):                                   # sweep from this shot into its night twin
            sh2,i0,i1=ev['night'];
            if i>=i0:
                im2=load(sh2,f);k=(i-i0+1)/(i1-i0+1);X=np.linspace(0,1,W,dtype=np.float32)[None,:,None];Y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
                d=(k*1.7-.35)-(X+.18*(1-Y));q=np.clip(d/.16+.5,0,1);q=q*q*(3-2*q);edge=np.exp(-(d/.07)**2)
                v=np.clip(im2/255,0,1);im2=255*(1-(1-v)**1.35);im=im*(1-q)+im2*q+edge*np.array([120,190,255],np.float32)*.55*(k<1)
        ti,to=ev.get('tin'),ev.get('tout')
        if to and to in MOVE and MOVE[to][0] and i>=n-K: j=i-(n-K);im=smear(im,MOVE[to][0],j/K,(j+1)/K)
        if ti and ti in MOVE and i<K+1: im=smear(im,MOVE[ti][1],i/(K+1),(i+1)/(K+1))
        fl=ev.get('flash')
        if fl and i<4: im=im+(255-im)*[.85,.5,.25,.1][i]*fl
        return finish(im,zlib.crc32(f'{name}{i}'.encode())&0xffff,G).tobytes()
    with ThreadPoolExecutor(4) as ex:
        for b in ex.map(one,range(n)): enc.stdin.write(b)
    enc.stdin.close();assert enc.wait()==0;return out

def slate():   # end shot: every 3rd frame rendered, slow push filled in by optical flow
    os.makedirs('frames/s11i',exist_ok=True);R=lambda k:cv2.imread(f'frames/s11k/{96+3*k:04d}.png')
    for k in range(48):
        a,b=R(k),R(min(k+1,47));ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(a,b)];fl=cv2.calcOpticalFlowFarneback(ga,gb,None,.5,4,41,3,7,1.5,0);fl=cv2.GaussianBlur(fl,(0,0),12);h,w=ga.shape;X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        for j in range(3):
            u=j/3;p=cv2.remap(a,X-fl[...,0]*u,Y-fl[...,1]*u,1,borderMode=2);q=cv2.remap(b,X+fl[...,0]*(1-u),Y+fl[...,1]*(1-u),1,borderMode=2);cv2.imwrite(f'frames/s11i/{3*k+j:04d}.png',(p*(1-u)+q*u).astype(np.uint8))
def cutout():  # the car alone, for the title behind it
    SK=json.load(open('shk.json'));n,a,b,ev=next(x for x in CUT if x[0]=='a02');N_=b-a
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-i','gt3rs/assets/video/a02.mp4','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','24','-i','-','-filter_complex','[1]alphaextract[m];[0]format=yuv444p[p];[p][m]alphamerge,format=yuva420p','-c:v','libvpx-vp9','-b:v','0','-crf','16','-auto-alt-ref','0','-row-mt','1','-cpu-used','3','-r','24','gt3rs/assets/video/a02cut.webm'],stdin=subprocess.PIPE)
    for i in range(N_):
        m=cv2.imread(f"frames/k03m/{ev.get('a',0)+i:04d}.png",0);ex,ez=SK[ev.get('a',0)+i];h_,w_=m.shape;kk=29/36*w_;m=cv2.warpAffine(m,np.float32([[1.004,0,-.002*w_-ez*kk],[0,1.004,-.002*h_-ex*kk]]),(w_,h_),flags=cv2.INTER_CUBIC)   # same counter-move as calm.py
        m=cv2.resize(m,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)[...,None].repeat(3,2)
        if i<K+1: m=smear(m,MOVE['punch'][1],i/(K+1),(i+1)/(K+1))
        if i>=N_-K: j=i-(N_-K);m=smear(m,MOVE['whipR'][0],j/K,(j+1)/K)
        al=np.clip((m[...,0]-20)/215,0,1)*255;P.stdin.write(np.dstack([np.zeros((H,W,3),np.uint8),al.astype(np.uint8)]).tobytes())
    P.stdin.close();assert P.wait()==0
if __name__=='__main__':
    for n,a,b,ev in CUT:
        if len(sys.argv)<2 or n in sys.argv[1:]:
            if ev.get('shot')=='s11i': slate()
            clip(n,dict(ev,n=b-a));print(n,b-a,flush=True)
            if n=='a02': cutout()
