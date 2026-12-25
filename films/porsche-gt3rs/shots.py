import mathutils
class Sp:
    """arc-length Catmull-Rom road line"""
    def __init__(s,P):
        P=[np.array(p,float) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
        for i in range(1,len(P)-2):
            a,b,c,d=P[i-1:i+3]
            for u in np.linspace(0,1,60,endpoint=False): o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
        o.append(P[-2]);s.p=np.array(o);s.l=np.r_[0,np.cumsum(np.hypot(*np.diff(s.p,axis=0).T))];s.L=s.l[-1]
    def __call__(s,d):
        if d<0: v=s.p[1]-s.p[0];return tuple(s.p[0]+v/np.hypot(*v)*d)
        if d>s.L: v=s.p[-1]-s.p[-2];return tuple(s.p[-1]+v/np.hypot(*v)*(d-s.L))
        return float(np.interp(d,s.l,s.p[:,0])),float(np.interp(d,s.l,s.p[:,1]))
def at(sp,d0,v,acc=0): return lambda t:sp(d0+v*t+.5*acc*t*t)
def aimcar(path,off=0,z=.62,lag=0):
    def f(t):
        p=path(t-lag);q=path(t-lag+.02);d=np.array(q)-np.array(p);d=d/max(1e-6,np.hypot(*d));return(p[0]+d[0]*off,p[1]+d[1]*off,z)
    return f
H=1.6
GOE=Sp([(-90,-17.5),(-50,-10),(-25,-4.7),(0,1.7),(25,4.8),(60,10.8)])
ZST=Sp([(-7,20),(-5,8),(-2.6,-8),(1.2,-30),(9,-80),(17,-130)])
RST=Sp([(-45,12),(-32,5),(-20,0),(-8,-4.0),(5,-5.6),(20,-6.4),(45,-7),(80,-7)])
RUR=Sp([(-45,-24),(-25,-10.8),(-15,-5.2),(-7,-.4),(0,1.9),(10,1.2),(18,.6)])
RED=Sp([(34,31),(24,23.5),(13,16.6),(5.6,10.6),(3.2,5),(3.6,1),(6,-2.6),(10,-4.4),(16,-3.8),(26,-1),(40,3)])
VER=Sp([(-60,-1.8),(-25,1.7),(-10,4.0),(0,5.0),(10,6.2),(25,8.8),(60,15)])
ZWC=Sp([(-45,20),(-25,14),(-15,10.6),(-8,5.5),(-5.2,-1),(-5,-8),(-7.5,-17),(-13,-27),(-20,-38)])
ZWS=Sp([(-60,14),(-25,6.5),(0,2.6),(25,.2),(60,-3)])
@shot(96,ev=.1)
def d01(cam,n): # desert at sunrise: comes from the horizon and rips past the lens
    pano('goegap_road',(.5996,.4551),sunE=5,suncol=(1,.80,.56));R,B=rig();catcher();leds(60);tail(.5)
    p=at(GOE,8,31);drive(R,B,n,p)
    pan(cam,n,lambda t:(0,0,H),aimcar(p,0,.7,.02),lambda t:lerp(95,24,ease((t-.6)/2.2)),shake=.004)
@shot(84,ev=0)
def d02(cam,n): # hairpin above the sea
    pano('red_hill_curve',(.5527,.3086),sunE=4.5,suncol=(1,.95,.86));R,B=rig();catcher();leds(30);tail(.6)
    p=at(RED,8,15,1.5)
    drive(R,B,n,p,slip=lambda t:.16*ease((t-.7)/.7)*(1-ease((t-2.5)/.9)),steer=lambda t:-.10*ease((t-.8)/.6),roll=lambda t:.035*ease((t-.5)/.6)*(1-ease((t-2.8)/.6)))
    pan(cam,n,lambda t:(0,0,H),aimcar(p,.2,.6,.03),lambda t:lerp(46,25,ease((t-.2)/1.4)),shake=.005)
@shot(72,ev=0)
def d03(cam,n): # mountain pass, side pan
    pano('versveldpas',(.6084,.2363),sunE=4.5,suncol=(1,.95,.87));R,B=rig();catcher();leds(30);tail(.6)
    p=at(VER,18,30);drive(R,B,n,p)
    pan(cam,n,lambda t:(0,0,H),aimcar(p,.1,.62,.015),lambda t:lerp(60,30,ease(t/1.2)),shake=.004)
@shot(84,ev=.25)
def d04(cam,n): # race track at sunset
    pano('zwartkops_curve_sunset',(.6006,.4453),sunE=4.5,suncol=(1,.76,.5));R,B=rig();catcher();leds(70);tail(1)
    p=at(ZWC,6,22,1);drive(R,B,n,p,slip=lambda t:-.13*ease((t-.4)/.7)*(1-ease((t-2.6)/.8)),steer=lambda t:.08,roll=lambda t:-.03*ease((t-.4)/.6))
    pan(cam,n,lambda t:(0,0,H),aimcar(p,.1,.62,.02),lambda t:lerp(58,30,ease(t/1.8)),shake=.004)
KM=lambda s:.020*math.sin(s*.030)+.010*math.sin(s*.071+1)
DAY=('versveldpas',(.6084,.2363));GOLD=('goegap_road',(.5996,.4551));NIGHT=('qwantani_moonrise_puresky',(.6,.42))
def mday(rot=.25): pano(*DAY,sunE=4.8,suncol=(1,.91,.76),rot=rot)
def mgold(rot=.75): pano(*GOLD,sunE=6.0,suncol=(1,.70,.42),rot=rot)
def fill(B,pos,aim,e,size=2.5,col=(.62,.80,1)):
    l=bpy.data.lights.new('fill','AREA');l.energy=e;l.size=size;l.color=col;o=bpy.data.objects.new('fill',l);F.sc.collection.objects.link(o);o.parent=B;o.location=pos;o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
def mnight(rot=.9): pano(*NIGHT,gain=.13,sunE=.95,suncol=(.55,.74,1),rot=rot)
def attack(B,R,n,rd,d0,v,acc=0,ph=0,k=1,base=-1.1):
    w=1.55;p=along(rd,d0,v,acc,lambda t:base+1.35*k*math.sin(t*w+ph));drive(R,B,n,p,slip=lambda t:.055*k*math.sin(t*w+ph+.7),roll=lambda t:.034*k*math.sin(t*w+ph+.9),steer=lambda t:-.06*k*math.sin(t*w+ph+.2));return p
@shot(150,ev=.1)
def m01(cam,n): # chase, day (n01 is the same move at night, for the day-to-night switch)
    mday();R,B=rig();rd=mountain(KM,420);leds(30);tail(.8);p=attack(B,R,n,rd,40,36,2)
    follow(cam,n,p,lambda t:(1.3*math.sin(t*1.1+.6),-6.3+.9*math.sin(t*.9),1.15),lambda t:(0,2,.75),lambda t:27,shake=.006,lag=.16)
@shot(72,ev=.1)
def m02(cam,n): # low front, golden hour
    mgold(-.12);R,B=rig();rd=mountain(KM,330);leds(80);tail(.7);p=attack(B,R,n,rd,60,34,0,2)
    follow(cam,n,p,lambda t:(-2.6+1.5*ease(t/2.8),5.2,.42),lambda t:(0,.3,.62),lambda t:30,shake=.006,lag=.02)
@shot(54,ev=.12)
def m08(cam,n): # golden hour: low three-quarter rear, the camera is overtaken... no, it catches up with the car
    mgold(.75);R,B=rig();rd=mountain(KM,330);leds(60);tail(1.0);p=attack(B,R,n,rd,150,36,0,2.6,.45,1.0)
    follow(cam,n,p,lambda t:(2.55,lerp(-5.4,-2.9,ease(t/2.2)),.66),lambda t:(0,lerp(-.4,.35,ease(t/2.2)),.66),lambda t:27,shake=.006,lag=.03)
@shot(54,ev=.12)
def m09(cam,n): # golden hour: side tracking from the valley side
    mgold(.4);R,B=rig();rd=mountain(KM,330);leds(80);tail(.8);p=attack(B,R,n,rd,170,38,0,.9)
    follow(cam,n,p,lambda t:(-3.75,lerp(3.9,.9,ease(t/2.2)),.70),lambda t:(0,.1,.60),lambda t:29,shake=.006,lag=.02)
@shot(48,ev=.1,shutter=.6)
def m03(cam,n): # bumper POV, flat out
    mday();R,B=rig();rd=mountain(KM,420);p=attack(B,R,n,rd,30,58,6,1)
    follow(cam,n,p,lambda t:(0,2.45,.38),lambda t:(0,14,.75),lambda t:20,shake=.012,lag=.0)
@shot(60,ev=.15)
def m04(cam,n): # front wheel, golden hour, left side
    mgold();R,B=rig();rd=mountain(KM,330);leds(50);tail(.7);p=attack(B,R,n,rd,95,32,0,.4)
    follow(cam,n,p,lambda t:(1.72+.25*t,lerp(-.55,.15,t/2.5),.36),lambda t:(.92,1.25,.40),lambda t:26,shake=.008,lag=0,fst=4)
@shot(60,ev=.1)
def m05(cam,n): # drone, straight down then tilting
    mgold(.75);R,B=rig();rd=mountain(KM,330);leds(60);tail(.9);p=attack(B,R,n,rd,60,32,0,1.2,1.2)
    follow(cam,n,p,lambda t:(1.5,lerp(-7,-3,ease(t/2.5)),lerp(9,14,ease(t/2.5))),lambda t:(0,.8,0),lambda t:30,shake=.004,lag=.25)
@shot(66,ev=.1)
def m06(cam,n): # over the roof, looking back at the wing
    mgold(1.25);R,B=rig();F.twill(.0036,3,6);rd=mountain(KM,330);leds(30);tail(1.0);p=attack(B,R,n,rd,90,38,0,.8,.8)
    follow(cam,n,p,lambda t:(lerp(.95,.25,t/2.7),.15,1.72),lambda t:(0,-2.0,1.16),lambda t:27,shake=.007,lag=0,fst=5)
@shot(60,ev=.1)
def m07(cam,n): # over the carbon hood
    mday();R,B=rig();F.twill(.0045,3.2,7);rd=mountain(KM,420);leds(30);p=attack(B,R,n,rd,40,46,3,.3)
    follow(cam,n,p,lambda t:(-.38,.05,1.50),lambda t:(.12,5,.62),lambda t:21,shake=.009,lag=0,fst=8)
@shot(150,ev=.1)
def n01(cam,n):
    mnight();R,B=rig();rd=mountain(KM,420,True);leds(80);tail(1.15);beams(B,11000);fill(B,(2.5,7,4),(0,1,.7),130);p=attack(B,R,n,rd,40,36,2)
    follow(cam,n,p,lambda t:(1.3*math.sin(t*1.1+.6),-6.3+.9*math.sin(t*.9),1.15),lambda t:(0,2,.75),lambda t:27,shake=.006,lag=.16)
@shot(72,ev=.15)
def n02(cam,n): # night, headlights coming at us
    mnight(2.4);R,B=rig();rd=mountain(KM,330,True);leds(110);tail(1);beams(B,420);fill(B,(3.5,-6,3.2),(0,-1.4,.6),160);fill(B,(-4,-3,2.4),(0,0,.7),70,1.5,(1,.62,.35));p=attack(B,R,n,rd,60,33,0,2)
    follow(cam,n,p,lambda t:(-2.3+1.2*ease(t/3),6.6-1.2*t/3,.55),lambda t:(0,.2,.62),lambda t:30,shake=.007,lag=.02)
@shot(48,ev=.2)
def n03(cam,n): # night, glowing disc under braking
    mnight(2.0);R,B=rig();rd=mountain(KM,330,True);leds(80);tail(1.4);beams(B,3500);fill(B,(3.4,-2.4,2.2),(.9,-1,.5),75);p=attack(B,R,n,rd,95,27,-4,.4)
    F.UPD.append(lambda x:glow(lerp(.1,1.0,ease(x*1.5))))
    follow(cam,n,p,lambda t:(-2.1,2.5-.4*t,.50),lambda t:(-.86,1.0,.46),lambda t:33,shake=.008,lag=0,fst=4)
@shot(84,ev=.1)
def c01(cam,n): # hero on the grid at sunset
    pano('zwartkops_start_sunset',(.5996,.4414),sunE=5.2,suncol=(1,.80,.56));R,B=rig();catcher();leds(90);tail(.7)
    R.location=(-2.6,8.4,0);R.rotation_euler=(0,0,math.radians(-52+90));bpy.data.objects['AX_FL'].rotation_euler=(0,0,.32);bpy.data.objects['AX_FR'].rotation_euler=(0,0,.32)
    pan(cam,n,lambda t:(lerp(.25,-.35,t/3.5),lerp(.2,.5,t/3.5),1.15),lambda t:(-2.75,8.4,1.12),lambda t:27,shake=.0012,fst=6)
@shot(84,ev=.15)
def d05(cam,n): # launch
    pano('zwartkops_start_sunset',(.5996,.4414),sunE=5.2,suncol=(1,.80,.56));R,B=rig();catcher();leds(80);tail(1)
    a=9.0;p=lambda t:ZST(12.2+(.5*a*max(0,t-.45)**2 if t<3.5 else 0)+.0008*t)
    drive(R,B,n,p,pitch=lambda t:-.028*ease((t-.4)/.25)*(1-.4*ease((t-1.4)/1)))
    pan(cam,n,lambda t:(0,0,1.1),aimcar(p,0,.62,.03),lambda t:lerp(34,26,ease(t/1.5)),shake=.004)
@shot(66,ev=0)
def d06(cam,n): # flat out on the straight
    pano('zwartkops_straight_sunset',(.5996,.4414),sunE=4.5,suncol=(1,.72,.46));R,B=rig();catcher();leds(80);tail(1)
    p=at(ZWS,14,52);drive(R,B,n,p);pan(cam,n,lambda t:(0,0,1.3),aimcar(p,.1,.62,.01),lambda t:lerp(58,26,ease(t/1.0)) if t<1.0 else lerp(26,60,ease((t-1.0)/1.6)),shake=.005)
@shot(72,ev=0)
def d09(cam,n): # flat out towards the lens, long lens
    pano('zwartkops_straight_sunset',(.5996,.4414),sunE=4.5,suncol=(1,.72,.46));R,B=rig();catcher();leds(150);tail(.6)
    q=at(ZWS,62,40);p=lambda t:q(-t);v=lambda t:q(3.4-t);drive(R,B,n,lambda t:v(t));pan(cam,n,lambda t:(0,0,1.1),aimcar(v,0,.62,.02),lambda t:lerp(100,82,t/3),shake=.003)
@shot(66,ev=0)
def d08(cam,n): # cliff road above the sea
    pano('red_hill_straight',(.61,.31),sunE=4.5,suncol=(1,.95,.86));R,B=rig();catcher();leds(30);tail(.7)
    p=at(RST,14,29);drive(R,B,n,p,roll=lambda t:-.02);pan(cam,n,lambda t:(0,0,H),aimcar(p,.1,.62,.015),lambda t:lerp(50,27,ease(t/1.0)),shake=.004)
@shot(150,ev=.05)
def d07(cam,n): # next morning, going for bread
    pano('rural_asphalt_road',(.5996,.248),sunE=4.2,suncol=(1,.95,.87));R,B=rig();catcher();leds(20);tail(.4)
    p=at(RUR,28,6.0);drive(R,B,n,p);pan(cam,n,lambda t:(0,0,H),aimcar(p,.2,.62,.0),lambda t:lerp(44,34,ease(t/4)),shake=.0015)
def gauge(cam,n,t0,rate,cams,prefix,env=('zwartkops_start_sunset',(.5996,.4414)),night=False):
    """the instrument cluster, modelled: printed dial, needle, bezel, glass, hood; t0/rate map film time to the 0-312 km/h run"""
    sc=F.sc
    for o in list(sc.objects):
        if o.type!='CAMERA': bpy.data.objects.remove(o)
    pano(env[0],env[1],sunE=3.0,suncol=(1,.90,.74),gain=.03 if night else .30)
    os.makedirs(f'dialf/{prefix}',exist_ok=True)
    def em(name,img=None,col=(1,1,1),s=1.):
        m=bpy.data.materials.new(name);t,o=mats.nt(m);b=mats.pr(t,o,Base_Color=(.01,.01,.011),Roughness=.42)
        if img: 
            i=t.nodes.new('ShaderNodeTexImage');i.name='IMG';i.image=img;t.links.new(i.outputs[0],b.inputs['Emission Color']);t.links.new(i.outputs[0],b.inputs['Base Color'])
        else: b.inputs['Emission Color'].default_value=(*col,1)
        b.inputs['Emission Strength'].default_value=s;return m
    def disc(r,loc,mat,z=0):
        bpy.ops.mesh.primitive_plane_add(size=2*r,location=(loc[0],loc[1],z));o=bpy.context.object;o.data.materials.append(mat);return o
    def ring(r,w,loc,mat,z=0): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=160,minor_segments=20,location=(loc[0],loc[1],z));o=bpy.context.object;o.data.materials.append(mat);bpy.ops.object.shade_smooth();return o
    def tube(r,loc,mat,h):
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=160,end_fill_type='NOTHING',location=(loc[0],loc[1],h/2));o=bpy.context.object;o.data.materials.append(mat);bpy.ops.object.shade_smooth()
    import subprocess,json
    from importlib import import_module
    # frames of the live dial are drawn beforehand by dialframes.py
    J=json.load(open(f'dialf/{prefix}.json'))
    img=bpy.data.images.load(os.path.abspath(f'dialf/{prefix}/c0000.png'));im2=bpy.data.images.load(os.path.abspath(f'dialf/{prefix}/p0000.png'))
    dm=em('dial',img,s=1.5 if not night else .9);pm=em('panel',im2,s=1.6 if not night else .9)
    pm.node_tree.nodes['Principled BSDF' if 'Principled BSDF' in pm.node_tree.nodes else next(x.name for x in pm.node_tree.nodes if x.type=='BSDF_PRINCIPLED')].inputs['Roughness'].default_value=.12
    bpy.ops.mesh.primitive_circle_add(radius=.955,vertices=160,fill_type='NGON',location=(0,0,.06));o=bpy.context.object;o.data.materials.append(dm)
    uv=o.data.uv_layers.active or o.data.uv_layers.new()
    for l in o.data.loops: v=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5+v.x/2,.5+v.y/2)
    alu=F.mat('alu',(.55,.56,.57),.24,1);blk=F.mat('blk',(.010,.010,.011),.45);lea=F.mat('lea',(.016,.016,.017),.62);dk=F.mat('dkm',(.05,.052,.054),.30,.9)
    tube(.965,(0,0),dk,.30);ring(1.0,.045,(0,0),alu,.30);ring(1.075,.05,(0,0),blk,.24)
    pw,ph=8.6,2.4;bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.04*ph,0));o=bpy.context.object;o.scale=(pw,ph,1);o.data.materials.append(pm)
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.03));bpy.context.object.data.materials.append(blk)
    # yellow needle
    ye=em('needle',None,(1,.86,.03),1.0);V=[(-.028,-.16,.13),(.028,-.16,.13),(.008,.80,.13),(-.008,.80,.13),(-.018,-.16,.15),(.018,-.16,.15),(.005,.80,.142),(-.005,.80,.142)]
    me=bpy.data.meshes.new('ne');me.from_pydata(V,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(ye);N_=bpy.data.objects.new('needle',me);sc.collection.objects.link(N_)
    bpy.ops.mesh.primitive_cylinder_add(radius=.085,depth=.10,vertices=96,location=(0,0,.14));hub=bpy.context.object;hub.data.materials.append(alu);bpy.ops.object.shade_smooth()
    for f in range(-1,n+2):
        r=J[max(0,min(n-1,f))]['rpm'];N_.rotation_euler=(0,0,math.radians(207-23.4*r/1000-90));N_.keyframe_insert('rotation_euler',frame=f)
    lin(N_)
    # hood of the binnacle: an arch around the panel
    vs=[];fs=[];M_=60;PR=((0,0),(.9,.0),(1.15,.10),(1.2,.28),(.9,.45),(-.1,.55))
    for z,g_ in PR:
        for i in range(M_+1):
            a=math.pi*(-.03+1.06*i/M_);sx=math.copysign(abs(math.cos(a))**.72,math.cos(a));sy=math.copysign(abs(math.sin(a))**.80,math.sin(a));vs.append(((4.25+g_)*sx,-1.05+(2.42+g_)*sy,z))
    for k in range(len(PR)-1):
        for i in range(M_): b=k*(M_+1)+i;fs.append((b,b+1,b+M_+2,b+M_+1))
    me=bpy.data.meshes.new('hood');me.from_pydata(vs,[],fs);me.materials.append(lea);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('hood',me);sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-2.35,.6));o=bpy.context.object;o.scale=(9.5,2.1,1.4);o.data.materials.append(lea)
    # steering wheel in the foreground: perforated leather rim, stitching, hub
    W_=bpy.data.objects.new('wheel',None);sc.collection.objects.link(W_);W_.location=(0,-3.35,3.1)
    pl=bpy.data.materials.new('perf');t,o=mats.nt(pl);b=mats.pr(t,o,Base_Color=(.014,.014,.015),Roughness=.55);tc=t.nodes.new('ShaderNodeUVMap');mp_=t.nodes.new('ShaderNodeMapping');mp_.inputs['Scale'].default_value=(260,26,1);t.links.new(tc.outputs[0],mp_.inputs[0]);vo=t.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Randomness'].default_value=0;vo.inputs['Scale'].default_value=1;t.links.new(mp_.outputs[0],vo.inputs['Vector'])
    mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.12;mr.inputs[2].default_value=.24;t.links.new(vo.outputs['Distance'],mr.inputs[0]);bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.03;t.links.new(mr.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_torus_add(major_radius=4.55,minor_radius=.34,major_segments=220,minor_segments=28,generate_uvs=True);o=bpy.context.object;o.data.materials.append(pl);bpy.ops.object.shade_smooth();o.parent=W_
    st=F.mat('st',(.55,.46,.34),.8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=32);o=bpy.context.object;o.scale=(2.3,1.55,.55);o.location=(0,.25,-.3);o.data.materials.append(lea);bpy.ops.object.shade_smooth();o.parent=W_
    for f in range(-1,n+2): W_.rotation_euler=(0,0,.05*noise.noise((f*.06,2,2))+.012*noise.noise((f*.8,1,7)));W_.keyframe_insert('rotation_euler',frame=f)
    lin(W_)
    g=bpy.data.materials.new('gl');t,o=mats.nt(g);tr=t.nodes.new('ShaderNodeBsdfTransparent');gl=t.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;lw=t.nodes.new('ShaderNodeFresnel');lw.inputs[0].default_value=1.33;mx=t.nodes.new('ShaderNodeMixShader');t.links.new(lw.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_circle_add(radius=.97,vertices=128,fill_type='NGON',location=(0,0,.31));bpy.context.object.data.materials.append(g)
    mp=next(x for x in sc.world.node_tree.nodes if x.type=='MAPPING');sun=next((o for o in sc.objects if o.type=='LIGHT'),None)
    def u(x):
        f=int(round(x*(n-1)));img.filepath=os.path.abspath(f'dialf/{prefix}/c{f:04d}.png');img.reload();im2.filepath=os.path.abspath(f'dialf/{prefix}/p{f:04d}.png');im2.reload()
        mp.inputs['Rotation'].default_value=(math.radians(70),0,.4+x*1.3)
        if sun: sun.data.energy=(.05 if night else 3.4)*max(0,min(1,.55+2.2*noise.noise((f*.16,3,1))));sun.rotation_euler=(math.radians(48),math.radians(20*math.sin(f*.05)),0)
    F.UPD.append(u)
    for ps,e_,sz,co in (((-5,3.5,7.5),330,3.2,(1,.93,.84)),((6,-4,8),170,2.4,(1,.88,.74)),((0,-7.5,5.5),230,3.0,(1,.95,.9))):
        l=bpy.data.lights.new('cab','AREA');l.energy=e_;l.size=sz;l.color=co;o=bpy.data.objects.new('cab',l);sc.collection.objects.link(o);o.location=ps;o.rotation_euler=(Vector((0,-.6,.2))-Vector(ps)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False
    for f in range(-1,n+2):
        x=f/(n-1);p,tg,lens,fst=cams(x);r=J[max(0,min(n-1,f))]['rpm']/9000;j=.010*r*r
        p=Vector(p)+Vector((noise.noise((f*.9,1,1)),noise.noise((f*.9,5,2)),0))*j;d=Vector(tg)-p;z_=-d.normalized();x_=Vector((1,.012*noise.noise((f*.05,3,3)),0)).cross(z_).cross(z_)*-1;x_=(Vector((1,.012*noise.noise((f*.05,3,3)),0))-z_*z_.x).normalized();y_=z_.cross(x_);cam.location=p;cam.rotation_euler=mathutils.Matrix((x_,y_,z_)).transposed().to_euler();cam.data.lens=lens;cam.data.dof.focus_distance=d.length-.1;cam.data.dof.aperture_fstop=fst
        for k in('location','rotation_euler'): cam.keyframe_insert(k,frame=f)
        cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
    lin(cam)
@shot(156,ev=0,shutter=.35)
def g01(cam,n): gauge(cam,n,0,1,lambda x:(lerp((-.35,-1.6,9.6),(.10,-1.35,4.9),ease(x*1.15)),lerp((0,-.12,0),(.02,-.06,0),x),35,.6),'g01')
