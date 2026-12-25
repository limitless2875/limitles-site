# final sound: original instrumental + French voice + engine (real recordings and rpm-driven note) + transitions
import numpy as np,soundfile as sf,subprocess,json,os,sys
from edl import CUT,D,V,TOTAL
from engine import rd,engine,SR
from numpy.fft import rfft,irfft,rfftfreq
from realeng import real
N=int(round(D*SR));rng=np.random.default_rng(3);T={n:(a/24,b/24) for n,a,b,_ in CUT}
def eq(x,pts):
    n=len(x)+SR//4;f=rfftfreq(n,1/SR);g=10**(np.interp(np.log2(np.maximum(f,1)),[np.log2(p[0]) for p in pts],[p[1] for p in pts])/20);return irfft(rfft(x,n,axis=0)*g.reshape(-1,*[1]*(x.ndim-1)),n,axis=0)[:len(x)]
def fade(x,i=.01,o=.01):
    x=x.copy();a=min(len(x),max(1,int(i*SR)));b=min(len(x),max(1,int(o*SR)));x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None];x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None];return x
def put(b,x,t,db=0.):
    i=int(round(t*SR));g=10**(db/20)
    if i<0: x=x[-i:];i=0
    e=min(len(b),i+len(x))
    if e>i: b[i:e]+=x[:e-i]*g
rms=lambda x:np.sqrt((x**2).mean())+1e-9
# ---- music, on a 150 bpm grid (bar = 1.6 s)
m=rd('mus_101.wav');bed=np.zeros((N+SR*6,2))
def seg(a,b,t,db=0,X=.012,fx=None,o=None):
    s=m[max(0,int((a-X)*SR)):int(b*SR)];s=fx(s) if fx else s;put(bed,fade(s,X,o or X),t-min(X,a),db)
def muffle(s):
    lo=eq(s,[(1,0),(180,0),(420,-14),(1200,-40),(24000,-90)]);k=np.linspace(0,1,len(s))[:,None]**3;return lo*(1-k*.4)+s*k*.25
OWN=len(sys.argv)>1 and sys.argv[1]=='own'
RAW='raw_own.wav' if OWN else 'raw_user.wav'
if OWN:
    seg(.0,6.25,.15,2,X=.4 if False else .0001);seg(35.05,68.65,6.4)
    seg(68.65,71.85,40.0,1,fx=muffle);seg(54.25,73.45,43.2)
    p=m[int(14.25*SR):int(20.65*SR)];put(bed,fade(p*(10**(-25/20)/rms(p)),.15,.05),62.4);put(bed,fade(muffle(m[int(35.05*SR):int(41.45*SR)]),.5,.02),62.4,-9)
    seg(35.05,38.25,68.8);seg(75.05,79.6,72.0,3,o=1.5)
else:
    m=rd('user_150.wav')
    def openf(s,lo0=260,lo1=9000,p=2.2):   # low-pass that opens
        n=len(s);bands=[260,600,1400,3500,9000];L=[eq(s,[(1,0),(c*.8,0),(c*1.6,-24),(c*4,-60),(24000,-90)]) for c in bands]+[s];k=np.linspace(0,1,n)**p*5;o=np.zeros_like(s)
        for i,l in enumerate(L): o+=l*np.clip(1-np.abs(k-i),0,1)[:,None]
        return o
    P=lambda k:.025+2.4*k
    seg(P(3)-6.4,P(3),0,-1,fx=openf);seg(P(3),P(17),6.4);seg(P(17),P(17)+3.2,40.0,-1,fx=openf);seg(P(17),P(25),43.2)
    low=lambda s:eq(s,[(1,0),(150,0),(400,-9),(900,-26),(3000,-60),(24000,-90)])
    seg(P(5),P(5)+4.0,62.4,-7,fx=low);seg(P(5)+4.0,P(5)+6.4,66.4,-6,fx=openf);seg(P(20),P(20)+3.2,68.8);seg(P(7),P(7)+6.4,72.0,-9,o=2.5,fx=low)
def tail(t,db,dur,dec):
    n=int(dur*SR);ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR*dec)[:,None];ir=eq(ir,[(1,-40),(120,-12),(300,0),(2500,-2),(7000,-14),(20000,-30)]);ir/=np.sqrt((ir**2).sum(0))
    s=fade(bed[int((t-.8)*SR):int(t*SR)],.2,.01);L=len(s)+n;w=irfft(rfft(s,L,axis=0)*rfft(ir,L,axis=0),L,axis=0)[len(s):];put(bed,fade(w,.004,dur*.4),t,db)
tail(40.0,-5,2.6,2.);tail(62.4,-5,3,1.8);tail(72.0,-3,5.5,1.)
bed/=rms(bed[int(8*SR):int(36*SR)])/10**(-10.8/20)
# ---- engine and cars
car=np.zeros((N+SR*8,2));lv=lambda x,d:x*(10**(d/20)/rms(x[np.abs(x).max(1)>.1*np.abs(x).max()]))
def rec(n,a,b,t,db,i=.05,o=.15,rate=1.):   # real recording, a..b, starting at film time t
    s=rd(f'fsd/{n}.wav')[int(a*SR):int(b*SR)]
    if rate!=1: q=np.arange(0,len(s)-1,rate);s=np.stack([np.interp(q,np.arange(len(s)),s[:,c]) for c in(0,1)],1)
    s=eq(s,[(1,-30),(45,-6),(90,4),(180,3),(400,0),(1200,3),(3000,7),(7000,5),(12000,0),(24000,-12)]) if n not in('71736','71738') else s
    s=lv(s,db);s=np.tanh(s*2.2)/2.2*1.15;put(car,fade(s,i,o),t)
def pan_(x,p0,p1): k=np.linspace(p0,p1,len(x));l=np.cos((k+1)*np.pi/4);r=np.sin((k+1)*np.pi/4);y=x.mean(1);return np.stack([y*l,y*r],1)*1.3
def eng(name,rp,db,load=1.,pre=.04,post=.10,seed=0,pan=(0,0),lead=0,cab=False):   # rpm keyframes [(0..1,rpm)]
    a,b=T[name];n=int((b-a+pre+post)*SR);u=np.linspace(0,1,n);r=np.interp(u,[q[0] for q in rp],[q[1] for q in rp]);l=np.full(n,load);y=real(r,l,seed);y=y/rms(y)+.38*(lambda q:q/rms(q))(engine(r,l,seed));y=eq(y,[(1,-30),(45,-4),(90,4),(200,2),(500,0),(1500,2),(3500,4),(8000,0),(24000,-14)])
    if cab: y=eq(y,[(1,-20),(60,0),(700,1),(2500,-5),(7000,-16),(20000,-30)])
    if pan!=(0,0): y=pan_(y,*pan)
    put(car,fade(lv(y,db),pre,post),a-pre)
rec('62931',0.2,7.0,-1.13,-9,.05,.8)                # opening fly-by: the peak lands as the car passes
g=[(i/3,None) for i in range(4)]
def shifts(lo,hi,k): # k upshifts
    o=[]
    for i in range(k+1): o+=[(i/(k+1)+.002*(i>0),lo if i==0 else hi*.74),((i+1)/(k+1)-.02,hi)]
    return o
eng('b1',shifts(5200,8900,3),-14);rec('90404',4.4,6.4,4.35,-14,.05,.1);rec('113215',.0,3.2,6.35,-15,.02,.6)
rec('62934',3.4,7.2,T['a03'][0]-.45,-13,.2,.5);rec('62933',1.7,5.4,T['a04'][0]-.15,-13,.2,.5)
eng('a05',shifts(4300,8800,1),-15,seed=1);rec('62932',4.9,8.4,T['a05'][0]-.05,-14,.1,.5);rec('90404',4.6,6.4,T['a06'][0],-15,.03,.3)
eng('a07',[(0,5200),(.45,8300),(.5,7200),(1,8700)],-15,pan=(-.7,.7),seed=2);rec('350674',8.9,11.4,T['a07'][0]+.1,-14,.2,.5);rec('71738',5.6,8.4,T['a07'][0]+.1,-26,.1,.3)
J=json.load(open('dialf/g01.json'));a,b=T['a08'];n=int((b-a+.1)*SR);r=np.interp(np.arange(n)/SR*24,range(len(J)),[j['rpm'] for j in J]);t_=np.arange(n)/SR
put(car,fade(lv(eq((lambda A,Z:A/rms(A)+.30*Z/rms(Z))(real(r,np.interp(t_,[0,.25,.6,8],[.25,.7,1,1]),5),engine(r,np.interp(t_,[0,.25,.6,8],[.25,.7,1,1]),5)),[(1,-20),(60,0),(700,1),(3000,-3),(8000,-10),(20000,-24)]),-10.5),.05,.08),a)
eng('a09',[(0,7600),(.12,6900),(.48,9000),(.52,5900),(1,8600)],-12,pan=(.7,-.5),seed=6);rec('71736',3.6,6.2,T['a09'][0]+.0,-24,.02,.5)
rec('62931',2.6,5.2,T['a10'][0]-.35,-11,.2,.5)
eng('a11',[(0,7400),(1,8900)],-14,cab=True,seed=7)
eng('a12',[(0,6200),(.75,8700),(.8,6400),(1,7300)],-15,seed=8);eng('a13',[(0,8300),(.3,5200),(.36,6900),(.7,4900),(1,6500)],-15,load=.7,seed=9);rec('71738',7.8,10.2,T['a13'][0]+.15,-24,.1,.3)
eng('a14',[(0,4700),(1,6900)],-15,seed=10);eng('a15',[(0,6700),(.7,8900),(.76,6300),(1,7100)],-15,seed=11)
eng('a16',[(0,4600),(.55,8900),(.58,6200),(1,8000)],-15,seed=12);eng('a17',[(0,6200),(.8,8900),(.84,6400),(1,6900)],-14,seed=13)
eng('a18',[(0,8300),(.5,5600),(.56,7200),(1,4900)],-15,load=.5,seed=14);rec('71738',5.7,7.1,T['a18'][0],-25,.05,.2)
eng('a19',[(0,5200),(.6,8800),(.63,6500),(1,7600)],-17,cab=True,seed=15);eng('a22',[(0,6400),(.8,8900),(.85,6500),(1,6900)],-17,cab=True,seed=16)
rec('62934',3.6,7.0,T['a24'][0]+.05,-14,.3,.6);rec('62932',4.6,8.0,T['a25'][0]-.1,-13,.2,.4);rec('62933',2.2,4.6,T['a16'][0]+.1,-14,.2,.5);rec('62931',3.2,5.2,T['a17'][0]-.1,-13,.15,.4);rec('350674',9.3,11.0,T['a20'][0]+.1,-14,.15,.4);eng('a26',[(0,6900),(1,8900)],-17,seed=17)
eng('a27',[(0,1900),(.45,2300),(.55,2100),(1,2700)],-26,load=.2,post=.3,seed=18)
eng('b2',shifts(5400,8950,3),-13,seed=19);rec('62934',3.9,8.2,70.75,-9,.1,1.0);rec('113217',.0,3.4,72.3,-20,.05,1.2)
# ---- transitions and hits
fx=np.zeros((N+SR*8,2));S={k:rd(f'sfx/{k}.wav') for k in('riser','impact-bass-1','impact-bass-2','whoosh','whoosh-short','whoosh-cinematic')};pk={k:(int(np.abs(v).max(1).argmax()),np.abs(v).max()) for k,v in S.items()}
def hit(k,t,db): put(fx,S[k]/pk[k][1],t-pk[k][0]/SR,db)
def riser(t,db,L=3.): r=S['riser'][:int(4.3*SR)]/pk['riser'][1];r=r[-int(L*SR):];put(fx,fade(r,.4,.03),t-L,db)
for n,a,b,d in CUT[1:]:
    if 'burst' in d:
        for i in range(1,len(d['burst'])): hit('whoosh-short',(a+(b-a)*i/len(d['burst']))/24,-25)
    ti=d.get('tin');hit({'push':'whoosh-short','punch':'whoosh','spin':'whoosh-cinematic'}.get(ti,'whoosh'),a/24,{'push':-18,'spin':-13,'punch':-14}.get(ti,-14))
hit('impact-bass-1',6.4,-5);hit('impact-bass-2',T['a08'][0],-13);hit('impact-bass-2',43.2,-6);hit('impact-bass-1',72.0,-5);hit('impact-bass-2',74.4,-11);hit('impact-bass-1',40.0,-11)
riser(6.4,-14,2.4);riser(43.2,-15,2.6);riser(68.8,-17,2.4);riser(27.2,-19,2)
# ---- voice
import voix
vo=np.zeros((N+SR*8,2));V=[]
for s,t in voix.takes():
    s=s*np.clip(.125/rms(s),.4,6);put(vo,np.stack([s,s],1),t);V.append((0,len(s)/SR,t))
print('gaps',[round(V[i+1][2]-V[i][2]-V[i][1],2) for i in range(len(V)-1)])
act=np.abs(vo).max(1);h=480;env=np.array([act[i*h:(i+1)*h].max() for i in range(len(act)//h)]);on=(env>.02).astype(float);on=np.array([on[max(0,i-22):i+12].max() for i in range(len(on))]);g=np.zeros(len(on));c=0
for i,o in enumerate(on): c+=(o-c)*(.14 if o>c else .05);g[i]=c
G=np.interp(np.arange(len(act)),np.arange(len(g))*h,g);dk=lambda d:(10**(-d*G/20))[:len(bed),None]
def pad(x,n): return np.concatenate([x,np.zeros((n-len(x),2))]) if len(x)<n else x[:n]
L=N;bed=bed[:L];car=car[:L];fx=fx[:L];vo=vo[:L];G=G[:L];dk=lambda d:(10**(-d*G/20))[:,None]
vo=eq(vo,[(1,0),(900,0),(2200,3),(4200,3),(7000,1),(24000,0)]);vo=np.tanh(vo*2.75/.8)*.8
carve=lambda x:x*(1-G[:,None])+eq(x,[(1,0),(220,0),(450,-4),(1200,-6),(3500,-6),(6000,-2),(9000,0),(24000,0)])*G[:,None]
bed=carve(bed);car=carve(car);fx=carve(fx)
ce=np.sqrt(np.convolve((car**2).mean(1),np.ones(7200)/7200,'same'));cd=np.clip(ce/.16,0,1)*(1-G)
bed=bed*dk(5)*(10**(-5*cd/20))[:,None];car=car*1.6*dk(9.5);fx=fx*.75*dk(4)
def lufs(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1];q=lambda k:float([l for l in o.splitlines() if l.strip().startswith(k)][0].split()[1]);return q('I:'),q('Peak:'),q('LRA:')
def master(x,out,target):
    x=x.copy();e=int(.9*SR);x[-e:]*=np.cos(np.linspace(0,np.pi/2,e))[:,None];sf.write(RAW,x,SR,subtype='FLOAT');gain=target-lufs(RAW)[0]
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i',RAW,'-af',f'volume={gain}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=false,aresample=48000','-ar','48000','-c:a','pcm_s16le',out],check=True);r=lufs(out);gain+=target-r[0]
    print(out,'LUFS %.1f TP %.1f LRA %.1f'%r)
if OWN: master(bed+car+fx+vo,'mix_own.wav',-14)
else: master(bed+car+fx+vo,'gt3rs/assets/audio/mix.wav',-14);master(car*1.25+fx+vo,'mix_nomusic.wav',-15)
bp=lambda x:20*np.log10(rms(eq(x,[(1,-90),(250,-60),(300,0),(4000,0),(4600,-60),(24000,-90)])))
B_=bed+car+fx;print('voice over bed (dB, 300-4000 Hz):',[round(float(bp(vo[int(t*SR):int((t+b-a)*SR)])-bp(B_[int(t*SR):int((t+b-a)*SR)])),1) for a,b,t in V])
print('level per 2 s  music/car/fx:',[(int(20*np.log10(rms(bed[i:i+2*SR]))),int(20*np.log10(rms(car[i:i+2*SR]))),int(20*np.log10(rms(fx[i:i+2*SR])))) for i in range(0,L-2*SR,2*SR)])
