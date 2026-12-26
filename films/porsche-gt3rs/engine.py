# engine note driven by the same rpm curve as the needle: varispeed of a real Porsche recording + harmonics of the firing order
import numpy as np,soundfile as sf
from numpy.fft import rfft,irfft,rfftfreq
SR=48000
def rd(p):
    import subprocess
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
def base_rpm(x):
    x=x.mean(1);n=len(x);S=np.abs(rfft(x*np.hanning(n)));f=rfftfreq(n,1/SR);best=None
    for r in np.arange(700,4500,5):
        s=sum(np.log(1e-9+S[np.abs(f-k*r/120)<.8].max()) for k in(3,6,9,12,18)); 
        if best is None or s>best[0]: best=(s,r)
    return best[1]
LOOP=None
def engine(rpm,load,seed=0):
    """rpm, load: arrays at SR"""
    global LOOP
    n=len(rpm)
    if LOOP is None:
        L=rd('fsd/113216.wav')[int(4*SR):int(13*SR)];LOOP=(L/np.abs(L).max(),base_rpm(L[:3*SR]))
    L,b=LOOP;rng=np.random.default_rng(seed)
    pos=np.cumsum(rpm/b)%(len(L)-2);i=pos.astype(int);u=(pos-i)[:,None];real=L[i]*(1-u)+L[i+1]*u
    jit=np.interp(np.arange(n),np.arange(n//2400+2)*2400,rng.standard_normal(n//2400+2))*.0025
    ph=2*np.pi*np.cumsum(rpm*(1+jit)/120)/SR;k=rpm/9000
    y=np.zeros(n)
    for h,a in((1.5,.14),(3,1.),(4.5,.22),(6,.72),(7.5,.16),(9,.55),(12,.42),(15,.24),(18,.26),(24,.16),(30,.10),(36,.06)):
        f=h*rpm/120;y+=a*np.sin(ph*h+h*h*.7)*(1/(1+(f/3800)**2))*(1 if h<=6 else (.35+.9*k))
    amp=1+.10*np.sin(ph*.5)+.08*np.sin(ph);y=np.tanh(y*amp*(.8+1.6*load*k))*.6
    ns=rng.standard_normal(n);N=rfft(ns);fr=rfftfreq(n,1/SR);N*=np.exp(-((np.log2(np.maximum(fr,1)/1900))**2)/1.3);nz=irfft(N,n);nz/=np.abs(nz).max();y+=nz*(.10+.22*k*load)*(1+.6*np.sin(ph*3))
    d=int(.0009*SR);st=np.stack([y,np.concatenate([np.zeros(d),y[:-d]])],1)
    out=(real*(.55-.30*k)[:,None]+st*(.42+.30*k)[:,None])*(.35+.65*load)[:,None]
    return out/np.abs(out).max()
if __name__=='__main__':
    t=np.arange(int(6.4*SR))/SR;import json;J=json.load(open('dialf/g01.json'));r=np.interp(t*24,range(len(J)),[j['rpm'] for j in J]);e=engine(r,np.ones(len(t)));print('base',LOOP[1]);sf.write('eng_test.wav',e*.8,SR)
