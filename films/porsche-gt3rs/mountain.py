# a modelled mountain pass: road ribbon along a spline, cliff on one side, guard rail and the photographed valley on the other
def tex(m,name,scale,bump=.6,tint=(1,1,1),rough=None,hue=None):
    t,o=mats.nt(m);b=mats.pr(t,o);uv=t.nodes.new('ShaderNodeUVMap');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/scale,1/scale,1);t.links.new(uv.outputs[0],mp.inputs[0])
    def im(k,cs):
        n=t.nodes.new('ShaderNodeTexImage');p=os.path.abspath(f'env/{name}_{k}_4k.jpg');n.image=bpy.data.images.load(p,check_existing=True);n.image.colorspace_settings.name=cs;t.links.new(mp.outputs[0],n.inputs[0]);return n
    c=im('Diffuse','sRGB');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;t.links.new(c.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*tint,1);t.links.new(mx.outputs[2],b.inputs['Base Color'])
    if rough is None: t.links.new(im('Rough','Non-Color').outputs[0],b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=bump;t.links.new(im('nor_gl','Non-Color').outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.35;return m
def fbm(p,o=5):
    v=0;a=1;f=1
    for i in range(o): v+=a*noise.noise((p[0]*f,p[1]*f,p[2]*f));a*=.5;f*=2.07
    return v
class Road:
    """centre line made of alternating bends; s = distance along it"""
    def __init__(s,kap,L=420,ds=.5):
        s.ds=ds;n=int(L/ds);h=0;x=y=0;P=[];Hh=[]
        for i in range(n): P.append((x,y));Hh.append(h);x+=math.cos(h)*ds;y+=math.sin(h)*ds;h+=kap(i*ds)*ds
        s.P=np.array(P);s.H=np.array(Hh);s.L=L
    def at(s,d,off=0):
        i=d/s.ds;k=max(0,min(len(s.P)-2,int(i)));u=i-k;p=s.P[k]*(1-u)+s.P[k+1]*u;h=s.H[k]*(1-u)+s.H[k+1]*u
        return(float(p[0]-math.sin(h)*off),float(p[1]+math.cos(h)*off))   # off>0 = left
    def head(s,d): return float(np.interp(d,np.arange(len(s.H))*s.ds,s.H))
def grid(name,R,rows,mat,s0=0,s1=None,step=1.0,uvs=1):
    """rows(d)->[(off,z,v)...] lofted along the road"""
    s1=s1 or R.L-1;D=np.arange(s0,s1,step);V=[];U=[];Fc=[];m=None
    for d in D:
        r=rows(d);m=len(r)
        for off,z,v in r: V.append((*R.at(d,off),z));U.append((d,v))
    for i in range(len(D)-1):
        for j in range(m-1): a=i*m+j;Fc.append((a,a+m,a+m+1,a+1))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],Fc);uv=me.uv_layers.new();U=np.array(U)
    li=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',li);uv.data.foreach_set('uv',U[li].astype(np.float32).ravel())
    me.materials.append(mat);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(name,me);F.sc.collection.objects.link(o);return o
def bush(seed,col):
    V=[];Q=[]
    for i in range(420):
        a=6.283*rnd(i+seed);el=1.45*rnd(i*3.1+seed);r=.55+.45*rnd(i*1.7+seed);c=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)*.8))*r
        s=.05+.07*rnd(i*2.3+seed);u=Vector((rnd(i+.1)-.5,rnd(i+.2)-.5,rnd(i+.3)-.2)).normalized();w=u.cross(c).normalized() if u.cross(c).length>0 else Vector((1,0,0))
        b=len(V);V+=[c-w*s*.4,c+w*s*.4,c+w*s*.2+u*s*2.6,c-w*s*.2+u*s*2.6];Q.append((b,b+1,b+2,b+3))
    me=bpy.data.meshes.new('bush');me.from_pydata(V,[],Q);me.materials.append(col);return me
NJ=58
def mountain(kap,L=420,night=False,s0=0,s1=None):
    R=Road(kap,L);s1=s1 or L-1
    asp=tex(bpy.data.materials.new('asp'),'asphalt_02',4.0,.7,(.80,.80,.82) if not night else (.7,.7,.72));rock=tex(bpy.data.materials.new('rock'),'aerial_rocks_02',9,1.0,(1.0,.86,.68));gr=tex(bpy.data.materials.new('gr'),'aerial_ground_rock',6,.8,(1.0,.9,.74))
    grid('road',R,lambda d:[(o,.0,o) for o in(-3.5,-1.8,0,1.8,3.5)],asp,s0,s1)
    wh=F.mat('wl',(.72,.72,.70),.6)
    for off in(-3.15,3.15): grid('line',R,lambda d,off=off:[(off-.06,.005,0),(off+.06,.005,1)],wh,s0,s1)
    for k in range(int(s0/9),int(s1/9)): grid('dash',R,lambda d:[(-.06,.005,0),(.06,.005,1)],wh,k*9,k*9+3.2,.5)
    # shoulder + cliff (left)
    def cl(d):
        o=[(3.5,0,3.5),(4.2,-.06,4.2),(4.9,-.02,4.9)]
        for j in range(NJ):
            u=j/(NJ-1);z=11*u**1.15*(1+.35*noise.noise((d*.021,9,1)));off=5.1+3.2*u+1.6*u*u
            p=(d*.16,z*.24,3.3);b=fbm(p,7)+.16*(abs(noise.noise((d*1.1,z*1.4,4)))*2-1);ledge=.5*noise.noise((d*.05,z*.9,7))
            o.append((off+(1.5*b+ledge)*min(1,.25+u*3),z+.3*noise.noise((d*.4,z*.5,2))*min(1,u*3),5+z*1.05))
        for j in range(1,7): o.append((o[2+NJ][0]+j*2.2,o[2+NJ][1]+j*.8+1.0*fbm((d*.08,j*.4,5),3),18+j*2.4))
        return o
    grid('cliff',R,cl,rock,s0,s1,.30)
    # outer shoulder, rail, slope falling away (right)
    grid('out',R,lambda d:[(-3.5,0,3.5),(-4.6,-.05,4.6),(-5.6,-.25+.12*fbm((d*.4,1,1),3),5.6),(-7.5,-1.6+.5*fbm((d*.2,2,1),3),7.5),(-11,-5,12),(-18,-14,22)],gr,s0,s1,.8)
    met=F.mat('met',(.50,.51,.52),.38,.9);post=F.mat('post',(.35,.35,.35),.5,.8)
    grid('rail',R,lambda d:[(-4.35,.50,0),(-4.29,.56,1),(-4.35,.64,2),(-4.29,.72,3),(-4.35,.80,4)],met,s0,s1,1)
    q=F.box('post',(0,0,-50),(.10,.12,.85),post)
    for i in range(int(s0/4),int(s1/4)):
        x,y=R.at(i*4,-4.45);o=bpy.data.objects.new('p',q.data);o.scale=(.10,.12,.85);o.location=(x,y,.38);o.rotation_euler=(0,0,R.head(i*4));F.sc.collection.objects.link(o)
    cols=[F.mat(f'b{i}',c,.9) for i,c in enumerate(((.075,.085,.022),(.15,.125,.04),(.04,.06,.018)))]
    Bs=[bush(i*17.3,cols[i%3]) for i in range(5)]
    for i in range(int((s1-s0)*1.5)):
        d=s0+(s1-s0)*rnd(i+.7);k=rnd(i*1.9);side=rnd(i*2.7)
        if side<.42: off=-(5.0+2.6*k);z=-.15-.75*max(0,k-.1);s=.35+.5*rnd(i*3.3)
        elif side<.6: off=4.6+.5*k;z=-.05;s=.22+.3*rnd(i*3.3)
        else:
            r=cl(d);j=int(6+(len(r)-7)*rnd(i*5.1));off,z,_=r[j];s=.35+.7*rnd(i*3.3)
        x,y=R.at(d,off);o=bpy.data.objects.new('bu',Bs[i%5]);o.location=(x,y,z);o.scale=(s,s,s*.9);o.rotation_euler=(0,0,6.28*rnd(i*7.7));F.sc.collection.objects.link(o)
    return R
def along(R,d0,v,acc=0,off=lambda t:0): return lambda t:R.at(d0+v*t+.5*acc*t*t,off(t))
def follow(cam,n,path,pos,aim,lens,shake=.004,fst=5.6,lag=.05):
    """camera attached to the car frame: pos/aim(t) = (right, forward, up) offsets, heading slightly lagging"""
    def fr(t):
        p=Vector((*path(t),0));q=Vector((*path(t+.02-lag),0))-Vector((*path(t-lag),0));f=q.normalized();return p,Vector((f.y,-f.x,0)),f
    def W(o):
        def g(t):
            p,r,f=fr(t);a=o(t);return p+r*a[0]+f*a[1]+Vector((0,0,a[2]))
        return g
    pan(cam,n,W(pos),W(aim),lens,shake,fst)
def beams(B,power=420):
    for s in(-1,1):
        l=bpy.data.lights.new('beam','SPOT');l.energy=power;l.spot_size=math.radians(62);l.spot_blend=.8;l.shadow_soft_size=.05;l.color=(.86,.94,1);o=bpy.data.objects.new('beam',l);F.sc.collection.objects.link(o);o.parent=B;o.location=(s*.69,-2.0,.66);o.rotation_euler=Vector((s*.10,-1,-.075)).to_track_quat('-Z','Y').to_euler()
