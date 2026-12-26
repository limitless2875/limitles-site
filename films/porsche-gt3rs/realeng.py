# engine voice built from a real recording of a Porsche at full throttle on track, replayed at the rpm of the picture
import numpy as np
from engine import rd,SR
def _grain():
    x=rd('fsd/62932.wav').mean(1);a,b=5.55,7.35;s=x[int(a*SR):int(b*SR)];t=np.arange(len(s))/SR+a
    f=np.interp(t,[5.5,5.75,6.25,6.75,7.25],[286,288,294,306,314])          # firing note as recorded
    ph=np.cumsum(f/300)/1.;q=np.arange(0,ph[-1]-1);s=np.interp(np.interp(q,ph,np.arange(len(s))),np.arange(len(s)),s)
    e=np.sqrt(np.convolve(s**2,np.ones(4800)/4800,'same'))+1e-6;return s/e*.15
G=_grain()
def real(rpm,load,seed=0):
    n=len(rpm);r=np.clip(rpm,800,9200)/20/300*1.0;pos=np.cumsum(r)+seed*7919%len(G);X=int(.22*SR);P=len(G)-X;k=np.floor(pos/P);u=pos-k*P
    g=lambda p:np.interp(p,np.arange(len(G)),G)
    y=g(u);w=np.clip(u/X,0,1);y=np.where((u<X)&(k>0),y*np.sin(w*np.pi/2)+g(u+P)*np.cos(w*np.pi/2),y)
    z=np.clip((rpm-1500)/7500,0,1);y=y*(.35+.65*z)*(.45+.55*load);y=np.tanh(y*(2.2+2.5*z))
    return np.stack([y,np.roll(y,int(.0006*SR))],1)
