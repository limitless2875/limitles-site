# blue hour by the sea: grey car, black wheels, photographed clouds, lit town across the bay
def skin():
    M=bpy.data.materials;P=lambda n:next(x for x in M[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b=P('auto_15');b.inputs['Base Color'].default_value=(.178,.190,.192,1);b.inputs['Metallic'].default_value=.25;b.inputs['Roughness'].default_value=.36;b.inputs['Coat Roughness'].default_value=.02;b.inputs['Coat IOR'].default_value=1.5
    b=P('Calipers1');b.inputs['Base Color'].default_value=(.02,.02,.021,1);rimkit()
    t=M['auto'].node_tree;q=next(x for x in t.nodes if x.type=='TEX_IMAGE');tc=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Object'],s.inputs[0]);c=t.nodes.new('ShaderNodeMath');c.operation='LESS_THAN';c.inputs[1].default_value=1.;t.links.new(s.outputs[1],c.inputs[0])
    for l in [l for l in t.links if l.from_node==q and l.from_socket.name=='Color']:
        to=l.to_socket;h=t.nodes.new('ShaderNodeHueSaturation');t.links.new(c.outputs[0],h.inputs['Saturation']);t.links.new(q.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],to)
def rimkit():
    """satin blue centre-lock wheels, drilled discs that glow on the friction ring only"""
    M=bpy.data.materials;P=lambda n:next(x for x in M[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b=P('Color_M07');b.inputs['Base Color'].default_value=(.015,.062,.235,1);b.inputs['Metallic'].default_value=.72;b.inputs['Roughness'].default_value=.33;b.inputs['Coat Weight'].default_value=.35;b.inputs['Coat Roughness'].default_value=.18
    b=P('material_30');b.inputs['Base Color'].default_value=(.009,.009,.0095,1);b.inputs['Roughness'].default_value=.82;b.inputs['Specular IOR Level'].default_value=.22
    t,o=mats.nt(M['Brake_Discs1']);b=mats.pr(t,o,Metallic=.65,Roughness=.36);b.name='P'
    def m(op,a,c=None,e=None):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,c,e)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: t.links.new(x,n.inputs[i])
        return n.outputs[0]
    def ss(x,a,c,lo=0,hi=1):
        n=t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';t.links.new(x,n.inputs[0])
        for k,v in enumerate((a,c,lo,hi)): n.inputs[k+1].default_value=v
        return n.outputs[0]
    tc=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Object'],s.inputs[0]);y,z=s.outputs[1],s.outputs[2]
    r=m('SQRT',m('ADD',m('MULTIPLY',y,y),m('MULTIPLY',z,z)));th=m('ARCTAN2',y,z);N=30
    q=m('ADD',m('MULTIPLY',th,N/(2*math.pi)),m('MULTIPLY',r,22.));fl=m('FLOOR',q);u=m('MULTIPLY',m('SUBTRACT',m('SUBTRACT',q,fl),.5),m('MULTIPLY',r,2*math.pi/N))
    w=m('ADD',m('DIVIDE',r,.0165),m('MULTIPLY',m('MODULO',m('ADD',fl,600.),2.),.5));v=m('MULTIPLY',m('SUBTRACT',m('FRACT',w),.5),.0165)
    dd=m('SQRT',m('ADD',m('MULTIPLY',u,u),m('MULTIPLY',v,v)));ring=m('MULTIPLY',ss(r,.112,.115),ss(r,.1965,.1945));band=m('MULTIPLY',ss(r,.118,.121),ss(r,.193,.190))
    hole=m('MULTIPLY',ss(dd,.0034,.0028),band);solid=m('SUBTRACT',1.,hole)
    gr=t.nodes.new('ShaderNodeTexNoise');gr.noise_dimensions='1D';gr.inputs['Scale'].default_value=900;gr.inputs['Detail'].default_value=2;t.links.new(r,gr.inputs['W'])
    c=t.nodes.new('ShaderNodeMix');c.data_type='RGBA';c.inputs[6].default_value=(.012,.012,.013,1);c.inputs[7].default_value=(.115,.112,.110,1);t.links.new(m('MULTIPLY',m('MULTIPLY',ring,solid),m('ADD',.72,m('MULTIPLY',gr.outputs[0],.5))),c.inputs[0]);t.links.new(c.outputs[2],b.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.002;t.links.new(m('MULTIPLY',ring,solid),bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal'])
    hot=m('MULTIPLY',m('MULTIPLY',ss(r,.113,.140),ss(r,.1985,.180,.25,1)),m('ADD',.06,m('MULTIPLY',solid,.94)))
    b.inputs['Emission Color'].default_value=(1,.030,.022,1);g=t.nodes.new('ShaderNodeMath');g.name='GLOW';g.operation='MULTIPLY';g.inputs[1].default_value=0;t.links.new(hot,g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Emission Strength'])
def dusk(gain=1.0,rot=0,amb=1.0):
    sc=F.sc;w=sc.world.node_tree;bg=w.nodes['Background'];bg.inputs[1].default_value=gain
    im=bpy.data.images.load(os.path.abspath('env/dusk1.hdr'));tc=w.nodes.new('ShaderNodeTexCoord');mp=w.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,rot)
    e=w.nodes.new('ShaderNodeTexEnvironment');e.image=im;e.interpolation='Cubic';w.links.new(tc.outputs['Generated'],mp.inputs[0]);w.links.new(mp.outputs[0],e.inputs[0]);w.links.new(e.outputs[0],bg.inputs[0])
FOG=(.030,.050,.082)
def fog(names,dist=260.,mx_=.92,col=FOG):
    for n in names:
        m=bpy.data.materials.get(n)
        if not m or m.node_tree.nodes.get('FOG'): continue
        t=m.node_tree;o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket
        cd=t.nodes.new('ShaderNodeCameraData');a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=-1/dist;t.links.new(cd.outputs['View Distance'],a.inputs[0])
        x=t.nodes.new('ShaderNodeMath');x.operation='EXPONENT';t.links.new(a.outputs[0],x.inputs[0]);y=t.nodes.new('ShaderNodeMapRange');y.inputs[1].default_value=1;y.inputs[2].default_value=0;y.inputs[3].default_value=0;y.inputs[4].default_value=mx_;t.links.new(x.outputs[0],y.inputs[0])
        e=t.nodes.new('ShaderNodeEmission');e.name='FOG';e.inputs[0].default_value=(*col,1);q=t.nodes.new('ShaderNodeMixShader');t.links.new(y.outputs[0],q.inputs[0]);t.links.new(s,q.inputs[1]);t.links.new(e.outputs[0],q.inputs[2]);t.links.new(q.outputs[0],o.inputs[0])
def damp(m,lo=.10,hi=.46,sc=.35,dark=.42):
    """rain-damp asphalt: smoother, darker patches"""
    t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');g=t.nodes.new('ShaderNodeNewGeometry');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=7;t.links.new(g.outputs['Position'],n.inputs['Vector'])
    r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=.42;r.inputs[2].default_value=.60;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness'])
    c=b.inputs['Base Color'].links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.6;h.inputs['Value'].default_value=dark;t.links.new(c,h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=.5
    for x in t.nodes:
        if x.type=='NORMAL_MAP': x.inputs['Strength'].default_value=.45
def sea(z=-9.,size=9000):
    m=bpy.data.materials.new('sea');t,o=mats.nt(m);b=mats.pr(t,o,Base_Color=(.004,.009,.014),Roughness=.10,Specular_IOR_Level=.5)
    g=t.nodes.new('ShaderNodeNewGeometry');h=None
    for s,k in((.09,1.0),(.55,.22),(2.1,.05)):
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=3;t.links.new(g.outputs['Position'],n.inputs['Vector']);a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=k;a.inputs[2].default_value=0;t.links.new(n.outputs[0],a.inputs[0])
        if h: t.links.new(h.outputs[0],a.inputs[2])
        h=a
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.9;t.links.new(h.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z));bpy.context.object.data.materials.append(m)
def hillmat():
    """scrub and bare rock, sorted by slope"""
    m=bpy.data.materials.new('hill');t,o=mats.nt(m);b=mats.pr(t,o,Roughness=.95);g=t.nodes.new('ShaderNodeNewGeometry');mp=t.nodes.new('ShaderNodeMapping');t.links.new(g.outputs['Position'],mp.inputs[0])
    def im(f,sc):
        q=t.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(os.path.abspath(f'env/{f}'),check_existing=True);q.projection='BOX';q.projection_blend=.35;k=t.nodes.new('ShaderNodeMapping');k.inputs['Scale'].default_value=(sc,)*3;t.links.new(g.outputs['Position'],k.inputs[0]);t.links.new(k.outputs[0],q.inputs[0]);return q
    rk=im('aerial_rocks_02_Diffuse_4k.jpg',1/160);gs=im('aerial_grass_rock_Diffuse_4k.jpg',1/130)
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.035;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.68;t.links.new(g.outputs['Position'],n.inputs['Vector'])
    s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Normal'],s.inputs[0]);a=t.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.9;t.links.new(n.outputs[0],a.inputs[0]);t.links.new(s.outputs[2],a.inputs[2])
    r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=1.12;r.inputs[2].default_value=1.30;t.links.new(a.outputs[0],r.inputs[0])
    def hs(q,v,sa,tint):
        h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=v;h.inputs['Saturation'].default_value=sa;t.links.new(q.outputs[0],h.inputs['Color']);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(h.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*tint,1);return x.outputs[2]
    x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(r.outputs[0],x.inputs[0]);t.links.new(hs(rk,.62,.4,(.9,.88,.84)),x.inputs[6]);t.links.new(hs(gs,.34,.7,(.75,.95,.62)),x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=6;t.links.new(n.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);return m
def key(e=.55,az=-8,el=9,col=(1,.60,.42)):
    """last light on the horizon: gives the rock faces and ridges their relief"""
    l=bpy.data.lights.new('key','SUN');l.energy=e;l.color=col;l.angle=math.radians(14);o=bpy.data.objects.new('key',l);o.visible_glossy=False;F.sc.collection.objects.link(o);a=math.radians(az);k=math.radians(el);o.rotation_euler=Vector((math.cos(a)*math.cos(k),math.sin(a)*math.cos(k),math.sin(k))).to_track_quat('Z','Y').to_euler();return o
def town(c,z=-9.,a0=-150,a1=20,r0=720,seed=0,hm=210,n=5200):
    """hills around the bay with houses and lit windows; angles in degrees seen from c"""
    rk=hillmat();bl=F.mat('bldg',(.42,.40,.37),.8)
    def rid(p,o=6):
        v=0;w=1;s=1;f=1;t=0
        for i in range(o): n=1-abs(noise.noise((p[0]*f,p[1]*f,p[2]*f)))*1.7;n=max(0,n)**2;v+=n*w*s;t+=s;s*=.52;w=min(1,max(0,n*1.6));f*=2.03
        return v/t
    HC={}
    def Hh(a,u):
        k=(round(a,3),round(u,4))
        if k in HC: return HC[k]
        x=math.cos(math.radians(a))*(r0+620*u)/520;y=math.sin(math.radians(a))*(r0+620*u)/520
        big=.62+.55*noise.noise((a*.017+seed,1.7,0))+.30*noise.noise((a*.045,seed+4,0));e=min(1,max(0,(a-a0)/14))*min(1,max(.12,(a1-a)/22))
        r=rid((x,y,seed+2.2),7);crag=max(0,noise.noise((a*.05+3,2.2,seed)))   # long shoulders, a few limestone faces near the top
        t=max(0,u);s=t*.55+.45*(t*t*(3-2*t));face=.16*crag*(1/(1+math.exp(-(t-.62)*26)))
        h=hm*1.05*(s*(.35+big)+face+.17*t*(r-.35)*2)*e+5*fbm((x*16,y*16,seed),5)*min(1,t*4)*e;HC[k]=h;return h
    V=[];Q=[];A=np.arange(a0,a1+.01,.32);U=np.linspace(0,1,64);pos=lambda a,u:(c[0]+math.cos(math.radians(a))*(r0*(1+.10*noise.noise((a*.05,3,seed)))+620*u),c[1]+math.sin(math.radians(a))*(r0*(1+.10*noise.noise((a*.05,3,seed)))+620*u))
    for a in A:
        for u in U: V.append((*pos(a,u),z-1+Hh(a,u)))
    k=len(U)
    for i in range(len(A)-1):
        for j in range(k-1): b=i*k+j;Q.append((b,b+1,b+k+1,b+k))
    me=bpy.data.meshes.new('hills');me.from_pydata(V,[],Q);me.materials.append(rk);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));F.sc.collection.objects.link(bpy.data.objects.new('hills',me))
    BV=[];BQ=[];L={0:([],[]),1:([],[]),2:([],[])}
    def quad(S,p,rx,w,h):
        b=len(S[0]);S[0].extend([(p[0]-rx[0]*w,p[1]-rx[1]*w,p[2]-h),(p[0]+rx[0]*w,p[1]+rx[1]*w,p[2]-h),(p[0]+rx[0]*w,p[1]+rx[1]*w,p[2]+h),(p[0]-rx[0]*w,p[1]-rx[1]*w,p[2]+h)]);S[1].append((b,b+1,b+2,b+3))
    for i in range(n):
        a=a0+8+(a1-a0-16)*rnd(i+.13+seed);dens=.35+.65*(.5+noise.noise((a*.06,8,seed)));
        if rnd(i*2.9)>dens: continue
        u=.015+.42*rnd(i*1.37)**2.6;x,y=pos(a,u);g=z-1+Hh(a,u);w=5+11*rnd(i*3.3);h=5+ (26 if u<.10 and rnd(i*4.1)>.6 else 9)*rnd(i*5.9);t=math.radians(a+25*(rnd(i*7.)-.5));r=(-math.sin(t),math.cos(t));f=(math.cos(t),math.sin(t));d=w*.7
        b=len(BV)
        for zz in(g-6,g+h): BV+= [(x-r[0]*w-f[0]*d,y-r[1]*w-f[1]*d,zz),(x+r[0]*w-f[0]*d,y+r[1]*w-f[1]*d,zz),(x+r[0]*w+f[0]*d,y+r[1]*w+f[1]*d,zz),(x-r[0]*w+f[0]*d,y-r[1]*w+f[1]*d,zz)]
        BQ+=[(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7),(b+4,b+5,b+6,b+7)]
        cw=max(1,int(w*2/3.4));ch=max(1,int(h/3.1))
        for q in range(cw*ch):
            if rnd(i*9.1+q)>.085: continue
            s=((q%cw+.5)/cw*2-1)*w*.92;hz=g+1.6+(q//cw)*3.1;quad(L[0 if rnd(q+i*.7)<.72 else 1],(x+r[0]*s-f[0]*(d+.3),y+r[1]*s-f[1]*(d+.3),hz),r,.42+.3*rnd(q+i*.37),.42+.3*rnd(q*1.7+i*.51))
        if rnd(i*6.7)<.5: quad(L[2 if rnd(i*8.)<.8 else 1],(x-f[0]*(d+5),y-f[1]*(d+5),g+5),r,.5,.5)
    for i in range(170):   # quay lamps along the water
        a=a0+6+(a1-a0-12)*i/170;x,y=pos(a,0);t=math.radians(a);quad(L[2],(x-math.cos(t)*4,y-math.sin(t)*4,z+7),(-math.sin(t),math.cos(t)),.55,.55)
    me=bpy.data.meshes.new('bl');me.from_pydata(BV,[],BQ);me.materials.append(bl);F.sc.collection.objects.link(bpy.data.objects.new('bl',me))
    for k,(col,s) in enumerate((((1,.62,.30),11),((.80,.89,1),8),((1,.50,.17),34))):
        m=bpy.data.materials.new(f'win{k}');t,o=mats.nt(m);e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;t.links.new(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
        me=bpy.data.meshes.new('win');me.from_pydata(L[k][0],[],L[k][1]);me.materials.append(m);F.sc.collection.objects.link(bpy.data.objects.new('win',me))
def lamps(R,s0,s1,step=30,e=900,side=1):
    """street lamps on the cliff side"""
    pm=F.mat('lp',(.03,.03,.032),.5,.8);hm=bpy.data.materials.new('lh');t,o=mats.nt(hm);x=t.nodes.new('ShaderNodeEmission');x.inputs[0].default_value=(1,.60,.27,1);x.inputs[1].default_value=140;t.links.new(x.outputs[0],o.inputs[0]);hm.cycles.emission_sampling='NONE'
    d=s0
    while d<s1:
        h=R.head(d);p=R.at(d,side*4.4);F.box('pole',(*p,3.4),(.11,.11,6.9),pm);q=R.at(d,side*3.3);b=F.box('arm',(*R.at(d,side*3.85),6.85),(.08,1.2,.08),pm);b.rotation_euler=(0,0,h);b=F.box('hd',(*q,6.80),(.22,.55,.07),hm);b.rotation_euler=(0,0,h)
        l=bpy.data.lights.new('lamp','SPOT');l.energy=e;l.spot_size=math.radians(140);l.spot_blend=.9;l.shadow_soft_size=.18;l.color=(1,.60,.27);o=bpy.data.objects.new('lamp',l);o.location=(*q,6.7);F.sc.collection.objects.link(o);d+=step
def coast(kap,L=420,c=(170,0),lamp=None,gain=1.0,rot=0):
    skin();dusk(gain,rot);rd=mountain(kap,L,True)
    M=bpy.data.materials
    for k,v in(('rock',.34),('gr',.30)):
        t=M[k].node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');s=b.inputs['Base Color'].links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.45;h.inputs['Value'].default_value=v*1.6;t.links.new(s,h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color'])
    P=next(x for x in M['post'].node_tree.nodes if x.type=='BSDF_PRINCIPLED');P.inputs['Base Color'].default_value=(.07,.07,.072,1);P.inputs['Metallic'].default_value=0;P.inputs['Roughness'].default_value=.7
    damp(M['asp']);sea();town(c);key(.55*gain)
    for n in('wl',): next(x for x in M[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.55,.55,.54,1)
    fog(['asp','wl','rock','gr','met','post','b0','b1','b2'],520);fog(['hill','bldg'],2600,.80);fog(['sea'],1500,.75)
    if lamp: lamps(rd,*lamp)
    return rd
KC=lambda s:.016*math.sin(s*.026)+.007*math.sin(s*.061+1)
def plates(B=None,e=.35):
    """French LIMITLESS plates, embossed characters, front and rear"""
    m=bpy.data.materials.new('plate');t,o=mats.nt(m);b=mats.pr(t,o,Roughness=.34,Coat_Weight=.5,Coat_Roughness=.12);i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath('env/plate.png'));t.links.new(i.outputs[0],b.inputs['Base Color']);t.links.new(i.outputs[1],b.inputs['Alpha'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.0015;bp.invert=True;t.links.new(i.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal'])
    bk=F.mat('plb',(.012,.012,.013),.5)
    for nm,(y,z,ny,nz,cv) in(('rear',(2.268,.505,1,.20,0)),('front',(-2.275,.402,-1,-.02,.020))):
        n=Vector((0,ny,nz)).normalized();r=Vector((-1 if ny>0 else 1,0,0));u=n.cross(r);c=Vector((0,y,z))
        for off,w,h,mm in((0,.26,.055,m),(-.004,.264,.059,bk)):
            V=[];Q=[];K=12
            for k in range(K+1):
                x=2*k/K-1
                for s in(-1,1): V.append(c+r*x*w+u*s*h+n*(off-cv*x*x))
            for k in range(K): Q.append((2*k,2*k+2,2*k+3,2*k+1))
            me=bpy.data.meshes.new('pl');me.from_pydata(V,[],Q);uv=me.uv_layers.new()
            for l in me.loops: a=l.vertex_index;uv.data[l.index].uv=((a//2)/K,a%2)
            me.materials.append(mm);q=bpy.data.objects.new('plate_'+nm,me);F.sc.collection.objects.link(q);q.parent=B
    if e:
        for s in(-1,1):
            l=bpy.data.lights.new('pll','SPOT');l.energy=e;l.spot_size=2.4;l.spot_blend=1;l.shadow_soft_size=.02;l.color=(1,.97,.92);q=bpy.data.objects.new('pll',l);F.sc.collection.objects.link(q);q.parent=B;q.location=(s*.12,2.335,.60);q.rotation_euler=(Vector((s*.12,2.335,.60))-Vector((s*.10,2.26,.50))).to_track_quat('Z','Y').to_euler()
def lightson(B,pw=300,led=70,tl=1.0): leds(led);tail(tl);beams(B,pw);plates(B)

LP=(100,320,32)
def night_(g):
    F.sc.world.node_tree.nodes['Background'].inputs[1].default_value=g
def stage(lamp=LP,pw=300,led=70,tl=1.0,kap=None,L=330,gain=1.0):
    R,B=rig();rd=coast(kap or KC,L,lamp=lamp,gain=gain);lightson(B,pw,led,tl);return R,B,rd
def trackside(cam,n,rd,p,d,off,z,lens,lag=.02,up=.62,fst=5.6,shake=.004):
    q=rd.at(d,off);pan(cam,n,lambda t:(q[0],q[1],z),aimcar(p,.1,up,lag),lens,shake=shake,fst=fst)
@shot(96,ev=.9)
def k11(cam,n): # opening: headlights in the distance, then it rips past
    R,B,rd=stage(pw=420,led=150,kap=lambda s:.0035*math.sin(s*.022));p=attack(B,R,n,rd,112,31,0,1.2,.35,-1.2);trackside(cam,n,rd,p,214,2.3,.60,lambda t:lerp(105,24,ease((t-.5)/2.6)))
@shot(84,ev=1.0)
def k03(cam,n): # hero: standing on the quay, bay and town behind
    R,B,rd=stage((100,290,46),150,90,.9,kap=lambda s:0)
    x,y=rd.at(170,-1.3);R.location=(x,y,0);R.rotation_euler=(0,0,math.radians(101));c=Vector((x,y,0))
    for k in('AX_FL','AX_FR'): bpy.data.objects[k].rotation_euler=(0,0,-.30)
    fill(B,(3.8,-5.5,3.4),(0,-1,.6),300,3.0,(1,.95,.90));bpy.data.objects['fill'].visible_glossy=False
    pan(cam,n,lambda t:(lerp(x-6.6,x-6.0,t/3.4),lerp(y+3.6,y+4.0,t/3.4),.95),lambda t:(x+.1,y-.1,1.18),lambda t:29,shake=.0012,fst=9)
@shot(60,ev=.9)
def k01(cam,n): # rear three-quarter, the camera catches up
    R,B,rd=stage(pw=900);p=attack(B,R,n,rd,150,34,0,2.6,.45,.6);fill(B,(4.5,1,2.6),(0,0,.6),60,2.5,(.62,.78,1))
    follow(cam,n,p,lambda t:(-2.75,lerp(-5.6,-3.1,ease(t/2.2)),.80),lambda t:(0,lerp(-.4,.3,ease(t/2.2)),.68),lambda t:27,shake=.006,lag=.03)
@shot(60,ev=.95)
def k04(cam,n): # side tracking, sea and town behind
    R,B,rd=stage();p=attack(B,R,n,rd,165,36,0,.9,.5,-.7);fill(B,(5,-1,2.2),(0,0,.5),55,3,(1,.95,.90))
    follow(cam,n,p,lambda t:(-4.1,lerp(2.6,-.6,ease(t/2.3)),.78),lambda t:(0,.05,.66),lambda t:28,shake=.005,lag=.02)
@shot(90,ev=.9)
def k05(cam,n): # chase, rear plate
    R,B,rd=stage(pw=2600);p=attack(B,R,n,rd,110,35,2,0,1,-.6)
    follow(cam,n,p,lambda t:(1.2*math.sin(t*1.1+.6),-5.5+.7*math.sin(t*.9),.95),lambda t:(0,1.5,.72),lambda t:29,shake=.006,lag=.14)
@shot(48,ev=.9)
def k06(cam,n): # rear light and plate, macro
    R,B,rd=stage(pw=600);p=attack(B,R,n,rd,150,32,0,2.2,.4,-.6);F.UPD.append(lambda x:tail(lerp(.35,1.25,ease(x*2.2))))
    follow(cam,n,p,lambda t:(lerp(-1.25,-.55,ease(t/1.8)),-3.45,.78),lambda t:(lerp(-.35,-.05,t/2),-2.1,.62),lambda t:42,shake=0.0018,lag=0,fst=4)
@shot(66,ev=.9)
def k07(cam,n): # trackside, long bend
    R,B,rd=stage(pw=350,led=120);fill(B,(5.2,-2.8,2.6),(0,-.5,.55),140,3.4,(1,.95,.90));p=attack(B,R,n,rd,150,27,1,.4,1,-.8);trackside(cam,n,rd,p,197,4.1,.65,lambda t:lerp(62,25,ease(t/1.7)))
@shot(66,ev=.9)
def k09(cam,n): # launch
    R,B,rd=stage((100,290,28),350,110,1.2,kap=lambda s:0);fill(B,(5.2,-2.8,2.6),(0,-.5,.55),110,3.4,(1,.95,.90));a=10.5;p=lambda t:rd.at(150+.5*a*max(0,t-.42)**2+.0008*t,-1.0)
    drive(R,B,n,p,pitch=lambda t:-.028*ease((t-.38)/.25)*(1-.4*ease((t-1.4)/1)));q=rd.at(162,2.6);pan(cam,n,lambda t:(q[0],q[1],.70),aimcar(p,0,.62,.03),lambda t:lerp(44,25,ease(t/1.8)),shake=0.0018)
@shot(66,ev=.9)
def k10(cam,n): # flat out
    R,B,rd=stage((60,330,28),350,120,1.0,kap=lambda s:.004*math.sin(s*.02));fill(B,(5.2,-2.8,2.6),(0,-.5,.55),140,3.4,(1,.95,.90));p=attack(B,R,n,rd,95,58,0,.4,.3,-1);trackside(cam,n,rd,p,158,3.9,1.0,lambda t:lerp(66,25,ease(t/1.05)) if t<1.05 else lerp(25,70,ease((t-1.05)/1.4)),lag=.01,shake=0.0023)
@shot(48,ev=.9,shutter=.6)
def k13(cam,n): # bumper view, headlights on the damp road
    R,B,rd=stage(pw=5200);p=attack(B,R,n,rd,60,58,6,1,.8,-.4);follow(cam,n,p,lambda t:(0,2.55,.42),lambda t:(0,14,.85),lambda t:20,shake=0.0054,lag=0)
@shot(84,ev=.9)
def k02(cam,n): # low front, headlights
    R,B,rd=stage(pw=260,led=110);p=attack(B,R,n,rd,120,34,0,2.0,.8,-.6);fill(B,(3.5,-6,3.2),(0,-1.4,.6),60,2.5,(1,.95,.90))
    follow(cam,n,p,lambda t:(-2.4+1.4*ease(t/2.8),5.9-.8*t/2.5,.46),lambda t:(0,.3,.62),lambda t:30,shake=.006,lag=.02)
@shot(60,ev=.9)
def k14(cam,n): # from the cliff, braking into the bend
    R,B,rd=stage(pw=2600,tl=1.5);p=attack(B,R,n,rd,150,33,-6,1.2,1,-.8);trackside(cam,n,rd,p,184,3.6,3.6,lambda t:lerp(48,30,ease(t/1.6)),up=.4)
@shot(60,ev=1.0)
def k15(cam,n): # front wheel
    SPIN[0]=.15;R,B,rd=stage();p=attack(B,R,n,rd,135,32,0,.4,.8,-.6);fill(B,(3.4,-2.6,1.7),(.9,-1.2,.4),44,1.8,(.80,.90,1))
    follow(cam,n,p,lambda t:(-1.80-.2*t,lerp(-.55,.15,t/2.5),.38),lambda t:(-.92,1.25,.42),lambda t:27,shake=0.0036,lag=0,fst=4)
@shot(60,ev=.95)
def k16(cam,n): # drone
    R,B,rd=stage(pw=3200);p=attack(B,R,n,rd,130,32,0,1.2,1.1,-.8);follow(cam,n,p,lambda t:(1.0,lerp(-8.5,-5.5,ease(t/2.5)),lerp(7,11,ease(t/2.5))),lambda t:(0,3.0,0),lambda t:28,shake=0.0018,lag=.22)
@shot(84,ev=.9)
def k17(cam,n): # the night falls during the shot
    R,B,rd=stage(pw=2600);p=attack(B,R,n,rd,120,34,0,2,.9,-.6);F.UPD.append(lambda x:(night_(lerp(1.0,.16,ease(x*1.5-.15))),))
    follow(cam,n,p,lambda t:(lerp(2.4,-.6,ease(t/3.2)),-6.0,lerp(1.5,1.05,t/3.2)),lambda t:(0,2.0,.75),lambda t:27,shake=0.0027,lag=.14)
@shot(60,ev=1.0)
def k18(cam,n): # night, coming at us
    R,B,rd=stage(pw=420,led=140,gain=.16);fill(B,(3.5,-6,3.2),(0,-1.4,.6),45,2.5,(1,.95,.90));p=attack(B,R,n,rd,140,34,0,2,.8,-.6)
    follow(cam,n,p,lambda t:(1.6-2.6*ease(t/2.3),6.4-1.2*t/2.3,.52),lambda t:(0,.2,.62),lambda t:31,shake=0.0032,lag=.02)
@shot(48,ev=1.0)
def k19(cam,n): # night, glowing disc
    SPIN[0]=.09;R,B,rd=stage(pw=2600,tl=1.5,gain=.16);fill(B,(3.2,-2.6,2.0),(.9,-1.2,.5),52,1.6,(.7,.84,1));p=attack(B,R,n,rd,150,27,-4,.4,.8,-.6);F.UPD.append(lambda x:glow(lerp(.10,1.15,ease(x*1.4))))
    follow(cam,n,p,lambda t:(-2.75,1.95-.3*t,.50),lambda t:(-.86,1.12,.42),lambda t:44,shake=0.0036,lag=0,fst=4)
@shot(66,ev=.95)
def k20(cam,n): # over the roof, looking back at the wing
    R,B,rd=stage(pw=500);F.twill(.0036,3,6);fill(B,(-3.5,3.8,3.2),(0,2,1.1),95,3,(.72,.86,1));fill(B,(3,4.5,2.6),(0,2,1.1),55,2.5,(1,.95,.90));p=attack(B,R,n,rd,140,38,0,.8,.8,-.6);follow(cam,n,p,lambda t:(lerp(.95,.25,t/2.7),.15,1.74),lambda t:(0,-2.0,1.16),lambda t:27,shake=0.0032,lag=0,fst=5)
@shot(60,ev=.95)
def k21(cam,n): # low rear side, wing above, flat out
    R,B,rd=stage(pw=700);p=attack(B,R,n,rd,130,46,0,.3,.5,-.8);fill(B,(4.5,2.5,1.8),(0,1.2,.7),45,2.5,(1,.95,.90))
    follow(cam,n,p,lambda t:(lerp(-2.3,-2.0,t/2),lerp(-3.4,-2.5,ease(t/2.2)),.34),lambda t:(-.2,-1.0,.86),lambda t:25,shake=0.0036,lag=0,fst=5)
@shot(60,ev=.95)
def k22(cam,n): # carbon bonnet
    R,B,rd=stage(pw=600);F.twill(.0045,3.2,7);p=attack(B,R,n,rd,130,34,0,.6,.6,-.6);fill(B,(-1.5,-3.5,2.6),(0,-1.5,.7),40,1.8,(1,.95,.90))
    follow(cam,n,p,lambda t:(lerp(1.3,.5,t/2),3.1,1.45),lambda t:(0,1.1,.72),lambda t:30,shake=0.0023,lag=0,fst=5)
@shot(60,ev=.95)
def k23(cam,n): # over the carbon hood
    R,B,rd=stage(pw=4200);F.twill(.0045,3.2,7);p=attack(B,R,n,rd,110,46,3,.3,.8,-.4);follow(cam,n,p,lambda t:(-.38,.05,1.50),lambda t:(.12,5,.62),lambda t:21,shake=0.0040,lag=0,fst=8)
@shot(60,ev=.95)
def k24(cam,n): # rear wing detail
    R,B,rd=stage(pw=700);F.twill(.0036,3,6);p=attack(B,R,n,rd,150,34,0,1.6,.5,-.6);follow(cam,n,p,lambda t:(lerp(-1.7,-1.1,t/2.2),-3.2,1.42),lambda t:(lerp(-.3,.05,t/2.2),-1.9,1.12),lambda t:36,shake=0.0023,lag=0,fst=4)
@shot(72,ev=.9)
def k25(cam,n): # night, flat out towards the lens
    R,B,rd=stage(pw=520,led=190,gain=.30,kap=lambda s:.0035*math.sin(s*.022));p=attack(B,R,n,rd,118,33,0,1.0,.8,-1);trackside(cam,n,rd,p,226,1.2,1.0,lambda t:lerp(135,70,ease(t/2.9)),shake=0.0014)
@shot(72,ev=.95)
def k26(cam,n): # rolling shot from the sea side
    R,B,rd=stage(pw=400,led=100);p=attack(B,R,n,rd,140,40,0,.3,.6,.7);fill(B,(-4.5,-2,2.4),(0,-.4,.5),50,3,(.70,.84,1))
    follow(cam,n,p,lambda t:(lerp(4.4,3.6,t/3),lerp(1.2,3.6,ease(t/2.9)),.60),lambda t:(0,.2,.64),lambda t:28,shake=0.0023,lag=.02)
@shot(150,ev=.9)
def k27(cam,n): # quiet roll along the water
    R,B,rd=stage((100,290,46),220,60,.7,kap=lambda s:0);fill(B,(5.2,-2.8,2.6),(0,-.5,.55),170,3.4,(1,.95,.90));p=lambda t:rd.at(150+5.2*t,-1.4);drive(R,B,n,p);q=rd.at(172,2.9);pan(cam,n,lambda t:(q[0],q[1],1.25),aimcar(p,.1,.75,0),lambda t:lerp(40,30,ease(t/4)),shake=0)
@shot(240,ev=0)
def s11k(cam,n):
    F.SH['s11'][0](cam,n);skin();plates(None,.05)
