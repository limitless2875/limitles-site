# outdoor shots: car driven on photographed roads (camera at the panorama's nodal point)
import sys,os,math,time
sys.path.insert(0,'.')
import film as F
from film import bpy,Vector,noise,ease,lerp,mats,lin,rnd,leds,tail,glow
import numpy as np
FPS=24
def pano(name,sun=None,gain=1.0,sunE=4.0,suncol=(1,.86,.68),rot=0,k=.80,sat=1.0):
    """photographed sky/ground as light and backdrop + a real sun lamp (the photo clips the sun)"""
    sc=F.sc;w=sc.world.node_tree;bg=w.nodes['Background'];bg.inputs[1].default_value=gain
    im=bpy.data.images.load(os.path.abspath(f'env/pano/{name}.png'));im.colorspace_settings.name='sRGB'
    tc=w.nodes.new('ShaderNodeTexCoord');mp=w.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,rot)
    e=w.nodes.new('ShaderNodeTexEnvironment');e.image=im;e.interpolation='Cubic'
    w.links.new(tc.outputs['Generated'],mp.inputs[0]);w.links.new(mp.outputs[0],e.inputs[0])
    # inverse tone curve L/(1-kL): gives the 8-bit photo its highlights back before AgX
    def vm(op,a,b):
        n=w.nodes.new('ShaderNodeVectorMath');n.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=(x,)*3
            else: w.links.new(x,n.inputs[i])
        return n.outputs[0]
    c=e.outputs[0];d=vm('SUBTRACT',1.0,vm('MULTIPLY',c,k));o=vm('DIVIDE',c,d);w.links.new(o,bg.inputs[0])
    if sun:
        u,v=sun;az=(0.5-u)*2*math.pi-rot;el=(0.5-v)*math.pi
        d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))
        l=bpy.data.lights.new('sun','SUN');l.energy=sunE;l.color=suncol;l.angle=math.radians(.8);o=bpy.data.objects.new('sun',l);sc.collection.objects.link(o);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        return d
def az(u): return (0.5-u)*2*math.pi
def rig():
    sc=F.sc;dayfix();R=bpy.data.objects.new('RIG',None);B=bpy.data.objects.new('BODY',None);sc.collection.objects.link(R);sc.collection.objects.link(B);B.parent=R
    for o in list(sc.objects):
        if o in(R,B) or o.parent or o.type in('CAMERA','LIGHT'): continue
        o.parent=R if o.name.startswith('AX_') else B
    return R,B
def catcher(size=160,z=0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z));o=bpy.context.object;o.is_shadow_catcher=True;o.data.materials.append(F.mat('sc',(.18,.17,.16),.9));return o
SPIN=[.50]
def drive(R,B,n,path,slip=lambda t:0,steer=lambda t:0,roll=lambda t:0,pitch=lambda t:0,z=0,spinmax=1.7,bump=.006):
    """path(t in s)->(x,y). heading from the tangent, plus slip angle"""
    a=0;ax={k:bpy.data.objects['AX_'+k] for k in('FL','FR','RL','RR')};ph=None;h0=None
    for f in range(-1,n+2):
        t=f/FPS;p=Vector((*path(t),0));q=Vector((*path(t+.02),0));d=(q-p)
        h=math.atan2(d.y,d.x)+math.pi/2
        if h0 is not None:
            while h-h0>math.pi: h-=2*math.pi
            while h-h0<-math.pi: h+=2*math.pi
        h0=h
        R.location=(p.x,p.y,z);R.rotation_euler=(0,0,h+slip(t));B.location=(0,0,bump*noise.noise((t*9,3.1,0)))
        B.rotation_euler=(pitch(t)+.0015*noise.noise((t*7,1,5)),roll(t)+.002*noise.noise((t*6,4,2)),0)
        a+=min(SPIN[0],d.length/.02/FPS/.34)
        for k,e in ax.items(): e.rotation_euler=(a,0,steer(t) if k[0]=='F' else 0);e.keyframe_insert('rotation_euler',frame=f)
        for o in(R,B): o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    for o in[R,B,*ax.values()]: lin(o)
    for e in ax.values():
        for c in e.children: c.cycles.use_motion_blur=True;c.cycles.motion_steps=3
def pan(cam,n,pos,aim,lens,shake=.0025,fst=5.6,roll=lambda t:0):
    e0=None
    for f in range(-1,n+2):
        t=f/FPS;p=Vector(pos(t));tg=Vector(aim(t));d=tg-p;q=d.to_track_quat('-Z','Y')
        e=q.to_euler('XYZ',e0) if e0 else q.to_euler();e0=e.copy()
        s=shake;e.x+=s*(noise.noise((t*1.7,0,1))+.5*noise.noise((t*5,2,1)));e.z+=s*(noise.noise((t*1.5,7,3))+.5*noise.noise((t*4.6,5,1)));e.y+=roll(t)
        cam.location=p;cam.rotation_euler=e;cam.data.lens=lens(t);cam.data.dof.focus_distance=d.length;cam.data.dof.aperture_fstop=fst
        for k in('location','rotation_euler'): cam.keyframe_insert(k,frame=f)
        cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
    lin(cam);lin(cam.data)
def dayfix():
    M=bpy.data.materials;t=M['auto_17'].node_tree;s=next(n for n in t.nodes if n.type=='SEPXYZ');tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],s.inputs[0])
    for n,bl,ti in(('auto_14',.34,(.30,.33,.33)),('auto_21',.3,(.3,.31,.31))):
        for x in M[n].node_tree.nodes:
            if x.type=='LAYER_WEIGHT': x.inputs[0].default_value=bl
            if x.type=='BSDF_TRANSPARENT': x.inputs[0].default_value=(*ti,1)
SH={}
def shot(n,**kw):
    def d(fn): SH[fn.__name__]=(fn,n,kw);return fn
    return d
exec(open('mountain.py').read());exec(open('shots.py').read());exec(open('dark.py').read())
def main(name,frames,W,spp,out=None):
    fn,n,kw=SH[name];cam=F.base();F.UPD.clear();fn(cam,n);sc=F.sc
    r=sc.render;r.engine='CYCLES';cy=sc.cycles;r.resolution_x=W;r.resolution_y=int(round(W*.41875/2)*2);r.resolution_percentage=100
    cy.samples=spp;cy.use_adaptive_sampling=False;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.denoising_prefilter='FAST'
    cy.use_light_tree=False;cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=10;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.blur_glossy=.4
    sc.world.cycles.sampling_method='MANUAL';sc.world.cycles.sample_map_resolution=512
    r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=kw.get('shutter',.28);r.film_transparent=False
    r.image_settings.file_format='PNG';r.image_settings.compression=30
    sc.view_settings.view_transform='AgX';sc.view_settings.look=kw.get('look','AgX - Medium High Contrast');sc.view_settings.exposure=kw.get('ev',0)
    if os.environ.get('MATTE'):
        w=bpy.data.materials.new('W');t,o=mats.nt(w);e=t.nodes.new('ShaderNodeEmission');t.links.new(e.outputs[0],o.inputs[0])
        def rig(ob):                                          # the car is whatever hangs from the RIG empty: hills, town and road must not hide the title
            while ob.parent: ob=ob.parent
            return ob.name.startswith('RIG')
        for ob in list(sc.objects):
            if ob.type=='LIGHT' or ob.is_shadow_catcher or (ob.type!='CAMERA' and not rig(ob)): ob.hide_render=True
            elif ob.type=='MESH':
                for k in range(len(ob.data.materials)): ob.data.materials[k]=w
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=0;cy.use_denoising=False;cy.max_bounces=0;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;name+='m'
    d=out or f'frames/{name}';os.makedirs(d,exist_ok=True)
    for f in frames if frames else range(n):
        p=f'{d}/{f:04d}.png'
        if os.path.exists(p) and os.path.getsize(p)>1000: continue
        sc.frame_set(f)
        for u in F.UPD: u(f/(n-1))
        t=time.time();r.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True);print('TIME',name,f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv;fr=None if a[2]=='all' else [y for x in a[2].split(',') for y in (range(int(x.split('-')[0]),int(x.split('-')[1])+1) if '-' in x else [int(x)])]
    main(a[1],fr,int(a[3]),int(a[4]),a[5] if len(a)>5 else None)
