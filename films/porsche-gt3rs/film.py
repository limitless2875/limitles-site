import bpy,sys,math,os,time
sys.path.insert(0,'.')
from mathutils import Vector,Matrix,noise
import mats
FPS=24
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def outq(x): x=max(0,min(1,x)); return 1-(1-x)**3
def lerp(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*x
sc=None
def base():
    global sc
    bpy.ops.wm.open_mainfile(filepath='obj/car.blend'); sc=bpy.context.scene
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True
    b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.003,.005,.0065,1);b.inputs[1].default_value=1
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);sc.collection.objects.link(o);sc.camera=o;c.clip_start=.02;c.clip_end=2000
    c.dof.use_dof=True;c.sensor_width=36
    return o
def emis(name,strength,color,soft=.25):
    m=bpy.data.materials.new(name);t,o=mats.nt(m);e=t.nodes.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=(*color,1);e.inputs[1].default_value=strength
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0])
    prev=None
    for i in(0,1):
        a=t.nodes.new('ShaderNodeMath');a.operation='PINGPONG';a.inputs[1].default_value=.5;t.links.new(sp.outputs[i],a.inputs[0])
        r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[2].default_value=soft;t.links.new(a.outputs[0],r.inputs[0])
        if prev is None: prev=r.outputs[0]
        else:
            q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(prev,q.inputs[0]);t.links.new(r.outputs[0],q.inputs[1]);prev=q.outputs[0]
    q=t.nodes.new('ShaderNodeMath');q.name='S';q.operation='MULTIPLY';q.inputs[1].default_value=strength;t.links.new(prev,q.inputs[0]);t.links.new(q.outputs[0],e.inputs[1])
    t.links.new(e.outputs[0],o.inputs[0]);return m
def panel(name,loc,look,sx,sy,strength,color=(1,1,1),soft=.3,cam=False):
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.name=name;o.scale=(sx,sy,1);o.location=loc
    d=Vector(look)-Vector(loc);o.rotation_euler=(-d).to_track_quat('Z','Y').to_euler() if abs(d.normalized().z)<.999 else (0,0,0)
    m=emis(name,strength,color,soft);o.data.materials.append(m);o.visible_camera=cam;return o
def S(o): return o.data.materials[0].node_tree.nodes['S'].inputs[1]
def floor(rough=.12,wet=True,size=80,color=(.010,.010,.011)):
    bpy.ops.mesh.primitive_plane_add(size=size);o=bpy.context.object;m=bpy.data.materials.new('floor');o.data.materials.append(m)
    t,out=mats.nt(m);b=mats.pr(t,out,Base_Color=color,Roughness=rough,Specular_IOR_Level=.5)
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=28;n.inputs['Detail'].default_value=5
    r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.7;r.inputs[3].default_value=rough*.5;r.inputs[4].default_value=rough*2.1
    t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness']);return o
def leds(v): bpy.data.materials['LED'].node_tree.nodes['E'].inputs[1].default_value=v
def tail(v):
    bpy.data.materials['auto_17'].node_tree.nodes['TAIL'].inputs[1].default_value=v*5
    bpy.data.materials['auto_22'].node_tree.nodes['P'].inputs['Emission Strength'].default_value=v*.35
def glow(v): bpy.data.materials['Brake_Discs1'].node_tree.nodes['GLOW'].inputs[1].default_value=v
def rnd(i):
    x=math.sin(i*127.1+11.7)*43758.5453; return x-math.floor(x)
def mat(name,color,rough,metal=0):
    m=bpy.data.materials.new(name);t,o=mats.nt(m);mats.pr(t,o,Base_Color=color,Roughness=rough,Metallic=metal);return m
def box(name,loc,size,m,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=size;o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def inst(src,loc,parent,scale=None,rot=None):
    o=bpy.data.objects.new(src.name+'i',src.data);o.location=loc;o.scale=scale or src.scale;o.rotation_euler=rot or src.rotation_euler;sc.collection.objects.link(o);o.parent=parent;return o
def studio():
    f=floor();return f
def tunnel(n0=-114,n1=168,S0=0):
    P=bpy.data.objects.new('WORLD',None);sc.collection.objects.link(P)
    # asphalt with lines (static plane, texture coords from moving object)
    m=bpy.data.materials.new('road');t,o=mats.nt(m);b=mats.pr(t,o,Base_Color=(.02,.02,.021),Roughness=.3)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,85,0));r=bpy.context.object;r.scale=(13,n1-n0,1);r.location=(0,-(n1+n0)/2,0);bpy.ops.object.transform_apply(scale=True,location=True);r.data.materials.append(m);r.parent=P
    tc=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.55;n.inputs['Detail'].default_value=6;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Location'].default_value=(0,-S0,0);t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs[0])
    mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.38;mr.inputs[2].default_value=.62;mr.inputs[3].default_value=.07;mr.inputs[4].default_value=.42;t.links.new(n.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],b.inputs['Roughness'])
    wall=mat('wall',(.055,.058,.062),.55);dark=mat('dk',(.02,.021,.022),.4)
    # arch shell
    vs=[];fs=[];N=20
    for k,y in enumerate((-n1,-n0)):
        for i in range(N+1):
            a=math.pi*i/N;vs.append((6.4*math.cos(a),y,.0+5.2*math.sin(a)))
    for i in range(N): fs.append((i,i+1,N+2+i,N+1+i))
    me=bpy.data.meshes.new('shell');me.from_pydata(vs,[],fs);me.materials.append(wall);so=bpy.data.objects.new('shell',me);sc.collection.objects.link(so);so.parent=P
    # ribs & lights
    ln=emis('L',26,(.86,.95,1),.12);tl=emis('T',12,(.12,.85,.9),.2)
    def quad(nm,sx,sy,mm):
        me=bpy.data.meshes.new(nm);me.from_pydata([(-sx/2,-sy/2,0),(sx/2,-sy/2,0),(sx/2,sy/2,0),(-sx/2,sy/2,0)],[],[(0,1,2,3)]);me.materials.append(mm);return me
    A=quad('la',.32,4.2,ln);B=quad('lb',.10,5.4,tl)
    rib=[]
    for i in range(N+1): a=math.pi*i/N;rib.append((a,))
    vs=[];fs=[]
    for i in range(N+1):
        a=math.pi*i/N
        for (rr,yy) in((6.4,-.25),(6.05,-.25),(6.05,.25),(6.4,.25)): vs.append((rr*math.cos(a),yy,rr*5.2/6.4*math.sin(a)))
    for i in range(N):
        for j in range(3): fs.append((i*4+j,i*4+j+1,i*4+j+5,i*4+j+4))
    rm=bpy.data.meshes.new('rib');rm.from_pydata(vs,[],fs);rm.materials.append(dark)
    y=n0
    while y<n1:
        for x,z,rx in((-2.5,4.55,0),(2.5,4.55,0)):
            o=bpy.data.objects.new('l',A);o.location=(x,-y,z);sc.collection.objects.link(o);o.parent=P
        for s in(-1,1):
            o=bpy.data.objects.new('t',B);o.location=(s*6.0,-y,.95);o.rotation_euler=(0,math.radians(90),0);sc.collection.objects.link(o);o.parent=P
        o=bpy.data.objects.new('r',rm);o.location=(0,-y-3.5,0);sc.collection.objects.link(o);o.parent=P
        y+=7
    ck=bpy.data.materials.new('cap');t,o=mats.nt(ck);e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.002,.004,.005,1);t.links.new(e.outputs[0],o.inputs[0])
    for yy in(112,-104): box('cap',(0,yy,3),(16,.05,8),ck)
    return P
def spin(f0,f1,rate):
    for k in('FL','FR','RL','RR'):
        e=bpy.data.objects['AX_'+k]
        for f in(f0-1,f1+1): e.rotation_euler=(rate*f,0,0);e.keyframe_insert('rotation_euler',frame=f)
        lin(e)
        for c in e.children: c.cycles.use_motion_blur=True;c.cycles.motion_steps=3
def lin(o):
    ad=o.animation_data; act=ad.action
    try: fcs=act.fcurves
    except AttributeError: fcs=act.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    for fc in fcs:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
def camkeys(cam,fn,n):
    for f in range(-1,n+2):
        p,tg,lens,foc,fst=fn(f/ (n-1))
        cam.location=p;d=Vector(tg)-Vector(p);q=d.to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler('XYZ',cam.rotation_euler) if f>-1 else q.to_euler()
        cam.data.lens=lens;cam.data.dof.focus_distance=foc if foc else d.length;cam.data.dof.aperture_fstop=fst
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
    lin(cam);lin(cam.data)
MATTE=os.environ.get('MATTE');UPD=[]  # per-frame callbacks (scene properties without blur)
# ---------------------------------------------------------------- shots
def s01(cam,n): # wing silhouette, one strip sliding
    studio();tail(0);leds(0)
    a=panel('a',(0,3.4,2.7),(0,1.6,1.1),5.5,.5,0,(.75,.95,1),.35);b=panel('b',(-3.4,2.2,1.6),(0,1.9,1.1),.35,3.2,0,(.2,.85,.95),.4)
    def u(x): S(a).default_value=48*ease(x*1.8);a.location.x=lerp(-3.2,.6,ease(x));S(b).default_value=20*ease((x-.2)*2)
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((-2.05,3.35,1.12),(-1.35,3.55,1.24),x),(.12,1.8,1.10),62,None,2.8),n)
def s02(cam,n): # headlight ignition
    studio();tail(0)
    a=panel('a',(1.4,-2.2,2.6),(.3,-1.5,.7),.5,5,0,(.8,.95,1),.4);b=panel('b',(3.6,-3.0,1.2),(.7,-1.5,.6),.4,2.2,0,(.25,.85,.95),.4)
    def u(x):
        S(a).default_value=15*ease(x*2.2);S(b).default_value=8*ease(x*2);a.location.x=lerp(2.3,.7,x)
        f=x*n
        leds(0 if f<n*.5 else (70 if f<n*.5+2 else (8 if f<n*.5+4 else 70*min(1,.55+(f-n*.5-4)/14))))
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((1.75,-3.05,.98),(1.42,-3.0,.86),x),lerp((.62,-1.62,.70),(.60,-1.66,.68),x),75,None,4.0),n)
def s03(cam,n): # wheel macro (left side)
    studio();tail(0);leds(0)
    a=panel('a',(3.0,-1.2,2.3),(.8,-1.2,.35),3.6,.45,0,(1,.97,.92),.4);b=panel('b',(2.7,-3.4,.7),(.8,-1.2,.35),.35,1.6,0,(.3,.88,.98),.4);c=panel('c',(3.4,.6,.5),(.8,-1.2,.35),.4,1.4,9,(1,.93,.85),.4)
    def u(x): S(a).default_value=38*ease(x*3);a.location.y=lerp(-3.6,.6,x);S(b).default_value=24
    UPD.append(u);spin(0,n,.018)
    camkeys(cam,lambda x:(lerp((2.5,-2.12,.30),(2.35,-1.72,.44),x),(.86,-1.2,.37),60,None,3.2),n)
def s04(cam,n): # rear, light bar ignition
    studio();leds(0)
    a=panel('a',(0,2.6,3.0),(0,1.4,.8),3.4,.5,30,(.85,.95,1),.4);b=panel('b',(3.6,3.4,1.3),(.3,1.9,.7),.4,2.4,20,(.25,.85,.95),.4)
    def u(x):
        a.location.y=lerp(4.2,1.8,x);f=x*n;k=.5
        tail(0 if f<n*k else (1.6 if f<n*k+2 else (.3 if f<n*k+4 else 1.35)))
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((1.75,4.35,.82),(1.15,4.55,.72),x),lerp((.42,1.9,.82),(.2,1.9,.84),x),52,None,3.2),n)
def s05(cam,n): # HERO
    studio();tail(.8);leds(55)
    a=panel('top',(0,-.2,3.3),(0,-.2,0),1.5,6.5,0,(.93,.98,1),.35)
    b=panel('rim',(4.6,2.6,1.7),(0,0,.7),.55,4.6,0,(.22,.85,.95),.4);c=panel('key',(-4.6,-4.6,1.5),(-.4,-1,.6),.5,3.4,0,(1,.95,.88),.4)
    d=panel('back',(-1.5,6.5,1.7),(0,0,.6),7,.35,0,(.5,.9,1),.4)
    def u(x):
        k=.3+.7*outq(x*12);S(a).default_value=20*k;S(b).default_value=20*k;S(c).default_value=30*k;S(d).default_value=12*k;a.location.x=lerp(-1.1,.7,x);leds(lerp(140,45,outq(x*9)))
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((-3.35,-5.35,.50),(-4.35,-4.85,.66),ease(x)*.7+x*.3),(-.62,-.15,.64),36,None,4.5),n)
CH=int(os.environ.get('CHUNK','0'));CL=24
def drive(n,v=1.35,start=0):
    S0=7*round(v*CH*CL/7);P=tunnel(S0=S0)
    for f in(-1,n+1): P.location=(0,start+v*f-S0,0);P.keyframe_insert('location',frame=f)
    lin(P);spin(-1,n,1.05);tail(1.0);leds(60);return P
def shake(f,a): return Vector((noise.noise((f*.35,1.3,0))*a,0,noise.noise((f*.35,7.7,2))*a))
def s06(cam,n):
    drive(n)
    camkeys(cam,lambda x:(tuple(Vector(lerp((2.35,-5.7,.42),(3.1,-4.6,.62),ease(x)))+shake(x*n,.035)),(.62,-.6,.62),34,None,5.6),n)
def s07(cam,n): # wheel at speed, brake glow
    drive(n,start=20)
    UPD.append(lambda x:glow(lerp(0,.95,ease((x-.12)*1.7))))
    camkeys(cam,lambda x:(tuple(Vector(lerp((2.25,-2.95,.34),(2.4,-2.35,.38),x))+shake(x*n,.02)),(.80,-.95,.42),40,None,4),n)
def s08(cam,n): # chase
    drive(n,v=1.7,start=10);tail(1.3)
    camkeys(cam,lambda x:(tuple(Vector(lerp((-1.1,6.6,.75),(.7,5.4,1.05),ease(x)))+shake(x*n,.045)),lerp((-.2,0,.75),(.12,0,.78),x),32,None,5.6),n)
def s09(cam,n): # aero: side, flowing ribbons
    studio();tail(.6);leds(30)
    a=panel('top',(-.6,0,3.4),(-.2,0,0),1.2,6.5,8,(.85,.96,1),.4);b=panel('bk',(5.5,0,1.1),(0,0,.7),6.5,.5,12,(.25,.85,.95),.4);c=panel('lo',(-5.0,0,.9),(0,0,.45),.35,6.5,9,(1,.97,.92),.4)
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    CUR=[]
    m=bpy.data.materials.new('air');t,o=mats.nt(m);e=t.nodes.new('ShaderNodeEmission');tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader')
    uv=t.nodes.new('ShaderNodeObjectInfo');gp=t.nodes.new('ShaderNodeNewGeometry');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(gp.outputs['Position'],sp.inputs[0])
    ph=t.nodes.new('ShaderNodeMath');ph.name='PH';ph.operation='ADD';ph.inputs[1].default_value=0;sc2=t.nodes.new('ShaderNodeMath');sc2.operation='MULTIPLY';sc2.inputs[1].default_value=-.42;t.links.new(sp.outputs[1],sc2.inputs[0]);t.links.new(sc2.outputs[0],ph.inputs[0])
    ad=t.nodes.new('ShaderNodeMath');ad.operation='ADD';t.links.new(ph.outputs[0],ad.inputs[0]);t.links.new(uv.outputs['Random'],ad.inputs[1])
    fr=t.nodes.new('ShaderNodeMath');fr.operation='FRACT';t.links.new(ad.outputs[0],fr.inputs[0]);pw=t.nodes.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3.2;t.links.new(fr.outputs[0],pw.inputs[0])
    fo=t.nodes.new('ShaderNodeMath');fo.operation='ABSOLUTE';t.links.new(sp.outputs[1],fo.inputs[0]);mrn=t.nodes.new('ShaderNodeMapRange');mrn.inputs[1].default_value=2.6;mrn.inputs[2].default_value=4.6;mrn.inputs[3].default_value=1;mrn.inputs[4].default_value=0;t.links.new(fo.outputs[0],mrn.inputs[0])
    ml=t.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY';t.links.new(pw.outputs[0],ml.inputs[0]);t.links.new(mrn.outputs[0],ml.inputs[1])
    t.links.new(ml.outputs[0],mx.inputs[0]);e.inputs[0].default_value=(.35,.95,1,1);e.inputs[1].default_value=5;t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    def ground(x,y):
        ok,loc,*_=sc.ray_cast(dg,Vector((x,y,3)),Vector((0,0,-1)));return loc.z if ok else 0
    for i in range(22):
        x0=-.82+1.64*(i%11)/10+.03*(rnd(i)-.5);lift=.035+.13*(i//11)+.03*rnd(i+50)
        ys=[-4.8+.12*k for k in range(81)];zs=[max(ground(x0,y),.10) for y in ys]
        # upper envelope + smoothing
        nose=max(zs[k] for k in range(81) if -2.2<ys[k]<-1.85);wing=1.30
        zs=[nose if y<-2.1 else (max(z,wing) if 1.75<y else z) for y,z in zip(ys,zs)]
        zs=[max(zs[max(0,k-2):k+3]) for k in range(81)]
        for _ in range(7): zs=[(zs[max(0,k-1)]+2*zs[k]+zs[min(80,k+1)])/4 for k in range(81)]
        base0=.55+.25*rnd(i+9)
        pts=[]
        for k,y in enumerate(ys):
            blend=ease((abs(y+.1)-2.2)/1.6)
            z=(zs[k]+lift)*(1-blend)+((base0 if y<0 else wing+lift+.22+.2*rnd(i+3)))*blend
            pts.append((x0,y,z))
        cu=bpy.data.curves.new('air','CURVE');cu.dimensions='3D';cu.bevel_depth=.0019;cu.bevel_resolution=1;s_=cu.splines.new('POLY');s_.points.add(80)
        for p,q in zip(s_.points,pts): p.co=(*q,1)
        ob=bpy.data.objects.new(f'air{i}',cu);cu.materials.append(m);sc.collection.objects.link(ob)
    def u(x): m.node_tree.nodes['PH'].inputs[1].default_value=x*n*.052;e.inputs[1].default_value=2.6*ease(x*4)
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((-7.3,-1.8,1.30),(-7.0,1.2,1.10),ease(x)*.6+x*.4),lerp((0,-.35,.62),(0,.35,.70),x),46,None,8),n)
def s10(cam,n): # sunset circuit
    w=sc.world.node_tree;b=w.nodes['Background'];sk=w.nodes.new('ShaderNodeTexSky')
    try: sk.sky_type='MULTIPLE_SCATTERING'
    except Exception: pass
    sk.sun_elevation=math.radians(3.2);sk.sun_rotation=math.radians(200);sk.sun_intensity=.35;sk.sun_size=math.radians(1.2)
    w.links.new(sk.outputs[0],b.inputs[0]);b.inputs[1].default_value=.25
    P=bpy.data.objects.new('WORLD',None);sc.collection.objects.link(P)
    def strip(nm,x,wd,z,col,r,ns=None):
        m=bpy.data.materials.new(nm);t,o=mats.nt(m);bs=mats.pr(t,o,Base_Color=col,Roughness=r)
        me=bpy.data.meshes.new(nm);me.from_pydata([(x-wd/2,-420,z),(x+wd/2,-420,z),(x+wd/2,200,z),(x-wd/2,200,z)],[],[(0,1,2,3)]);me.materials.append(m);ob=bpy.data.objects.new(nm,me);sc.collection.objects.link(ob);ob.parent=P
        if ns:
            tc=t.nodes.new('ShaderNodeTexCoord');nn=t.nodes.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=ns;nn.inputs['Detail'].default_value=8;t.links.new(tc.outputs['Object'],nn.inputs[0])
            r1=t.nodes.new('ShaderNodeMix');r1.data_type='RGBA';r1.inputs[6].default_value=(*[c*.55 for c in col],1);r1.inputs[7].default_value=(*[c*1.5 for c in col],1);t.links.new(nn.outputs[0],r1.inputs[0]);t.links.new(r1.outputs[2],bs.inputs[0])
            bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.3;bp.inputs['Distance'].default_value=.004;t.links.new(nn.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],bs.inputs['Normal'])
        return m
    strip('grass',0,500,-.03,(.035,.05,.018),.95,.8);strip('asph',-2.2,10,0,(.045,.045,.047),.62,3.0)
    strip('lineL',-6.3,.14,.004,(.7,.7,.68),.6);strip('lineR',2.05,.14,.004,(.7,.7,.68),.6)
    red=mat('kr',(.5,.02,.015),.5);wh=mat('kw',(.75,.75,.73),.5);met=mat('rail',(.45,.46,.47),.35,.9);tree=mat('tree',(.012,.018,.008),.95)
    K=[box('k0',(0,0,0),(1.0,1.5,.05),red),box('k1',(0,0,0),(1.0,1.5,.05),wh)]
    R=box('rl',(0,0,0),(.06,8,.32),met);Q=box('po',(0,0,0),(.12,.12,.9),met)
    for o in K+[R,Q]: o.location=(0,0,-50)
    for i in range(-70,170):
        for x in(-7.0,2.7): inst(K[i%2],(x,-i*1.5,.02),P)
    for i in range(-16,42):
        for x in(-12.5,7.5):
            inst(R,(x,-i*8,.62),P);inst(R,(x,-i*8,1.02),P);inst(Q,(x+.12,-i*8,.5),P)
    TT=[]
    for k in range(4):
        vs=[];fs=[];L=9;N=11
        for l in range(L):
            z0=.06+.86*l/L;rad=.21*(1-l/L)**.85+.012
            for zz,rr in((z0,rad),(z0+.17,rad*.12)):
                for q in range(N):
                    a=6.2832*q/N;w_=1+.45*(rnd(q*7+l*31+k*101)-.5) if rr==rad else 1;vs.append((rr*w_*math.cos(a),rr*w_*math.sin(a),zz-(.035*rnd(q+l*13+k*57) if rr==rad else 0)))
            b0=len(vs)-2*N
            for q in range(N): fs.append((b0+q,b0+(q+1)%N,b0+N+(q+1)%N,b0+N+q))
        me=bpy.data.meshes.new('tr%d'%k);me.from_pydata(vs,[],fs);me.materials.append(tree);T=bpy.data.objects.new('tr%d'%k,me);T.location=(0,0,-90);sc.collection.objects.link(T);TT.append(T)
    for i in range(1750):
        s=-1 if i%2 else 1;y=-330+650*rnd(i+.3);dd=rnd(i+2.2);h=6+5*rnd(i+7.1)+4*dd;inst(TT[i%4],(s*(48+75*dd),y,-.2),P,(h*1.05,h*1.05,h),(0,0,6.28*rnd(i+4)))
    v=1.5
    for f in(-1,n+1): P.location=(0,v*f,0);P.keyframe_insert('location',frame=f)
    lin(P);spin(-1,n,1.05);tail(.9);leds(45)
    camkeys(cam,lambda x:(tuple(Vector(lerp((-3.4,-6.4,.36),(-4.6,-3.2,.50),ease(x)))+shake(x*n,.04)),lerp((-.35,-.9,.62),(-.25,.1,.62),x),38,None,5.6),n)
def s11(cam,n): # finale, frontal
    studio();tail(0)
    a=panel('top',(0,.2,3.2),(0,.2,0),2.6,.55,0,(.9,.97,1),.4);b=panel('l',(-3.6,-.6,1.4),(0,-.8,.6),.35,4.6,0,(.25,.85,.95),.4);d=panel('lo',(0,-6.5,.25),(0,-2,.35),4.5,.3,0,(.6,.92,1),.4);c=panel('r',(3.6,-.6,1.4),(0,-.8,.6),.35,4.6,0,(.25,.85,.95),.4)
    def u(x):
        t_=x*n/FPS;k=ease(t_/.8)*(1-.985*ease((t_-3.96)/.75));S(a).default_value=17*k;S(d).default_value=15*k;S(b).default_value=15*k;S(c).default_value=15*k
        leds(75*ease(t_/.35)*(1-ease((t_-7.6)/1.3))+.0)
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((0,-5.9,.62),(0,-7.3,.72),outq(x*1.35)),(0,-1,lerp(.66,.90,ease(x*1.9))),42,None,5.6),n)
def twill(p,a,b):
    for nd in bpy.data.materials['auto_2'].node_tree.nodes:
        if nd.type=='MATH' and nd.operation=='MULTIPLY' and abs(nd.inputs[1].default_value-1/.0021)<1: nd.inputs[1].default_value=1/p
        if nd.type=='MAP_RANGE' and abs(nd.inputs[1].default_value-1.6)<.01 and abs(nd.inputs[2].default_value-5)<.01: nd.inputs[1].default_value=a;nd.inputs[2].default_value=b
def s12(cam,n): # carbon hood & roof from above, light sweep
    studio();tail(0);leds(0);twill(.0045,3.2,7)
    a=panel('a',(0,-3,4.2),(0,-.6,.8),4.5,.7,30,(.92,.97,1),.4);b=panel('b',(-3.6,-.5,2.2),(0,-.5,.8),.5,4.5,16,(.25,.85,.95),.4);c=panel('c',(3.4,.4,2.6),(0,-.5,.8),.4,3.5,10,(1,.95,.88),.4)
    def u(x): a.location.y=lerp(-4.6,1.9,x);a.rotation_euler=(Vector(a.location)-Vector((0,-.6,.8))).to_track_quat('Z','Y').to_euler()
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((-1.55,-3.25,2.05),(-.75,-2.75,2.45),x),lerp((.05,-1.25,.75),(.05,-.75,.95),x),44,None,4.0),n)
def s13(cam,n): # carbon rear wing seen over the roof
    studio();tail(.5);leds(0);twill(.0036,3.0,6)
    a=panel('a',(0,3.2,3.4),(0,1.9,1.2),3.8,.6,30,(.92,.97,1),.4);b=panel('b',(-3.2,2.6,1.9),(0,1.7,1.1),.4,3.6,20,(.25,.85,.95),.4);c=panel('c',(2.8,.6,2.4),(0,1.6,1.1),.3,2.6,9,(1,.95,.88),.4)
    def u(x): a.location.y=lerp(4.6,1.6,x)
    UPD.append(u)
    camkeys(cam,lambda x:(lerp((-1.35,.55,1.86),(-.55,.35,1.98),x),lerp((-.22,1.9,1.17),(-.02,1.9,1.17),x),40,None,3.5),n)
SH={'s01':(s01,96),'s02':(s02,96),'s03':(s03,96),'s04':(s04,96),'s05':(s05,144),'s06':(s06,96),'s07':(s07,96),'s08':(s08,144),'s09':(s09,144),'s10':(s10,144),'s11':(s11,240),'s12':(s12,96),'s13':(s13,96)}
def main(name,frames,W=1600,spp=16,out=None):
    fn,n=SH[name];cam=base();fn(cam,n)
    r=sc.render;r.engine='CYCLES';cy=sc.cycles;r.resolution_x=W;r.resolution_y=int(round(W*.41875/2)*2);r.resolution_percentage=100
    cy.samples=spp;cy.use_adaptive_sampling=False;cy.adaptive_threshold=.04;cy.adaptive_min_samples=8
    cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.denoising_prefilter='FAST'
    cy.use_light_tree=name in('s06','s07','s08');cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=8;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.blur_glossy=.4
    r.use_persistent_data=True;r.use_motion_blur=name in('s06','s07','s08','s10');r.motion_blur_shutter=.5
    if MATTE:
        w=bpy.data.materials.new('W');t,o=mats.nt(w);e=t.nodes.new('ShaderNodeEmission');t.links.new(e.outputs[0],o.inputs[0])
        bk=bpy.data.materials.new('B');t,o=mats.nt(bk);e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=0;t.links.new(e.outputs[0],o.inputs[0])
        for ob in list(sc.objects):
            if ob.type=='LIGHT': ob.hide_render=True
            if ob.type!='MESH': continue
            if ob.name in('top','rim','key','back'): ob.hide_render=True;continue
            isf=ob.data.materials and ob.data.materials[0] and ob.data.materials[0].name=='floor'
            for k in range(len(ob.data.materials)): ob.data.materials[k]=bk if isf else w
        cy.use_denoising=False;cy.max_bounces=0;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    r.image_settings.file_format='PNG';r.image_settings.compression=30;r.film_transparent=False
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    if MATTE: sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    d=out or f'frames/{name}'+('m' if MATTE else '');os.makedirs(d,exist_ok=True)
    for f in frames if frames else (range(CH*CL,min(n,CH*CL+CL)) if name in('s06','s07','s08') else range(n)):
        p=f'{d}/{f:04d}.png'
        if not out and os.path.exists(p) and os.path.getsize(p)>1000: continue
        sc.frame_set(f)
        for u in UPD: u(f/(n-1))
        t=time.time();r.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True);print('TIME',name,f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv;fr=[int(x) for x in a[2].split(',')] if len(a)>2 and a[2]!='all' else None
    main(a[1],fr,int(a[3]) if len(a)>3 else 1600,int(a[4]) if len(a)>4 else 16,a[5] if len(a)>5 else None)
