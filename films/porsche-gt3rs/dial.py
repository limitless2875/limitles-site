# instrument cluster drawn after the owner's reference photo (GT3 cluster: analogue rev counter between two screens)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,numpy as np
def font(sz,w=600,wd=100,it=False):
    f=ImageFont.truetype('obj/archivo-it.ttf' if it else 'obj/archivo.ttf',int(sz));f.set_variation_by_axes([w,wd]);return f
INK=(236,240,241);DIM=(150,158,162);YEL=(236,226,40);RED=(232,34,30);BLU=(52,120,170)
def P(c,r,a): return(c[0]+r*math.cos(a),c[1]-r*math.sin(a))
RA=lambda r:math.radians(207-23.4*r/1000)          # rev counter
VA=lambda v:math.radians(209-33.4*v/50)            # speedometer
N=1536
def face():
    S=2;M=N*S;im=Image.new('RGB',(M,M),(7,7,8));d=ImageDraw.Draw(im);c=(M/2,M/2);u=M/2   # u = outer radius
    d.ellipse([c[0]-u*.98,c[1]-u*.98,c[0]+u*.98,c[1]+u*.98],fill=(16,17,18))
    def arc(r,a0,a1,col,w): d.arc([c[0]-u*r,c[1]-u*r,c[0]+u*r,c[1]+u*r],-math.degrees(a0),-math.degrees(a1),fill=col,width=int(w*u))
    arc(.955,RA(0),RA(3600),(30,70,102),.045);arc(.955,RA(9000),RA(10000),RED,.115)
    # number ring
    d.ellipse([c[0]-u*.80,c[1]-u*.80,c[0]+u*.80,c[1]+u*.80],fill=(62,65,68));d.ellipse([c[0]-u*.565,c[1]-u*.565,c[0]+u*.565,c[1]+u*.565],fill=(5,5,6),outline=(128,133,136),width=int(.012*u))
    lo=Image.new('L',(M,M),0);ld=ImageDraw.Draw(lo);ld.pieslice([c[0]-u*.81,c[1]-u*.81,c[0]+u*.81,c[1]+u*.81],36,144,fill=255);im.paste((16,17,18),mask=Image.composite(lo,Image.new('L',(M,M),0),Image.eval(lo,lambda x:255)))
    d=ImageDraw.Draw(im);d.ellipse([c[0]-u*.565,c[1]-u*.565,c[0]+u*.565,c[1]+u*.565],fill=(5,5,6),outline=(128,133,136),width=int(.012*u))
    arc(.80,RA(9000),RA(10000),(120,22,20),.23)
    for k in range(int(.62*0),0): pass
    for y in range(6): d.line([(c[0]-u*.42+y*u*.03,c[1]+u*(.62+y*.028)),(c[0]+u*.42-y*u*.03,c[1]+u*(.62+y*.028))],fill=(30,31,32),width=int(.006*u))
    for r in range(0,10001,100):
        a=RA(r);big=r%1000==0;mid=r%500==0;col=INK if big else (YEL if r<9000 else (255,235,230));R0=.845 if big else .895 if mid else .915;w=.020 if big else .010 if mid else .007
        d.line([P(c,u*R0,a),P(c,u*.965,a)],fill=col,width=int(w*u))
    f=font(.165*u,600,100)
    for k in range(11): d.text(P(c,u*.683,RA(k*1000)),str(k),font=f,fill=INK,anchor='mm')
    d.text((c[0],c[1]-u*.23),'GT3 RS',font=font(.135*u,640,122,True),fill=INK,anchor='mm')
    d.text((c[0],c[1]+u*.86),'1/min ×1000',font=font(.055*u,520,100),fill=DIM,anchor='mm')
    return im.resize((N,N),Image.LANCZOS)
BASE=None;PAN=None
U=400;PW,PH=3440,960;OX,OY=PW/2,PH*.46            # panel: 400 px per unit, origin under the rev counter centre
C=lambda x,y:(OX+x*U,OY-y*U)
def panel():
    im=Image.new('RGB',(PW,PH),(4,5,6));d=ImageDraw.Draw(im)
    def circ(c,r,col=(132,142,150),w=7): d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=col,width=w)
    a=C(-3.30,-.24);circ(a,.585*U);d.text((a[0],a[1]-46),'12:42',font=font(62,560),fill=INK,anchor='mm');d.line([a[0]-120,a[1],a[0]+120,a[1]],fill=DIM,width=3);d.text((a[0],a[1]+50),'18,5 °C',font=font(56,560),fill=INK,anchor='mm')
    s=C(-1.92,-.11);circ(s,.70*U)
    for v in range(0,351,10):
        t=VA(v);d.line([P(s,(.575 if v%50==0 else .625)*U,t),P(s,.675*U,t)],fill=INK if v%50==0 else YEL,width=8 if v%50==0 else 5)
    for v in range(50,351,50): d.text(P(s,.475*U,VA(v)),str(v),font=font(50,560),fill=INK,anchor='mm')
    d.text((s[0],s[1]+.50*U),'km/h',font=font(38,520),fill=DIM,anchor='mm')
    t=C(1.97,-.07);circ(t,.735*U);d.text((t[0],t[1]-.50*U),'Véhicule',font=font(46,600),fill=INK,anchor='mm')
    for i,(n,v) in enumerate((('Eau','92 °C'),('Huile','104 °C'),('Pression','5,1 bar'),('Batterie','14,2 V'))):
        y=t[1]-.27*U+i*.185*U;d.text((t[0]-.55*U,y),n,font=font(38,520),fill=DIM,anchor='lm');d.text((t[0]+.56*U,y),v,font=font(42,600),fill=INK,anchor='rm')
        x0,x1=t[0]-.12*U,t[0]+.18*U;d.rectangle([x0,y-7,x1,y+7],fill=(70,76,80));d.rectangle([x0,y-7,x0+16,y+7],fill=BLU);d.rectangle([x1-16,y-7,x1,y+7],fill=RED)
    d.text((t[0],t[1]+.56*U),'SPORT',font=font(44,680,112),fill=YEL,anchor='mm')
    g=C(3.36,-.21);circ(g,.60*U)
    for k in range(0,41): q=math.radians(205-230*k/40);d.line([P(g,(.49 if k%10==0 else .53)*U,q),P(g,.57*U,q)],fill=INK if k%10==0 else YEL,width=6 if k%10==0 else 4)
    d.text((g[0],g[1]),'412 km',font=font(56,600),fill=INK,anchor='mm')
    return im
def live(kmh,gear,rpm,p):
    global BASE,PAN
    if BASE is None: BASE=face();PAN=panel()
    im=BASE.copy();d=ImageDraw.Draw(im);c=N/2;u=N/2
    d.text((c,c+.315*u),str(int(kmh)),font=font(.235*u,640,96),fill=INK,anchor='mm');d.text((c,c+.485*u),'km/h',font=font(.075*u,560),fill=INK,anchor='mm')
    d.text((c+.36*u,c+.30*u),gear,font=font(.15*u,720),fill=(255,60,46) if rpm>8500 else YEL,anchor='mm');im.save(p%'c')
    im=PAN.copy();d=ImageDraw.Draw(im);s=C(-1.92,-.11);a=VA(kmh);n=a+math.pi/2;tip=P(s,.60*U,a);w=9
    d.polygon([(s[0]+w*math.cos(n),s[1]-w*math.sin(n)),(tip[0]+3*math.cos(n),tip[1]-3*math.sin(n)),(tip[0]-3*math.cos(n),tip[1]+3*math.sin(n)),(s[0]-w*math.cos(n),s[1]+w*math.sin(n))],fill=YEL)
    d.ellipse([s[0]-.09*U,s[1]-.09*U,s[0]+.09*U,s[1]+.09*U],fill=(150,154,158));d.ellipse([s[0]-.05*U,s[1]-.05*U,s[0]+.05*U,s[1]+.05*U],fill=(90,94,98));im.save(p%'p')
TOP=[82,128,172,217,264,312]
def speed(t): return 312*(1-math.exp(-t/8.27)) if t>0 else 0   # passes 100 km/h at 3.2 s
def sim(t,shift=.10):
    v=speed(t);g=0
    while g<5 and v>TOP[g]: g+=1
    r=v/TOP[g]*9000
    if g==0: r=max(r,min(8200,900+t*18000) if t<.45 else 8200-(t-.45)*4200)
    if g>0:
        ts=-8.27*math.log(1-TOP[g-1]/312);k=(t-ts)/shift
        if k<1: r=9000+(r-9000)*k*k*(3-2*k)
    return v,g+1,max(900,min(9050,r))
if __name__=='__main__': live(100,'2',7000,'obj/dial_%s.png')
