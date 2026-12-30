"""Film « plaque avis Google NFC » — plans 3D (Blender / Cycles).
usage : python3 film.py PLAN dossier_sortie [--frames 0,10] [--pct 100] [--spp 24]"""
import bpy, math, sys, os, random, argparse
from mathutils import Vector, Matrix, Euler
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--frames'); ap.add_argument('--pct', type=int, default=100)
ap.add_argument('--spp', type=int, default=24); ap.add_argument('--ui', default='ui'); A = ap.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); A.out = os.path.abspath(A.out); os.makedirs(A.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
CY = (0.10, 0.72, 0.78); ICE = (0.55, 0.95, 1.0); GOLD = (1.0, 0.56, 0.03)

# ---------- outils
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def seg(t, a, b): return cl((t-a)/(b-a))
def eo(x, p=4): return 1-(1-cl(x))**p
def ei(x, p=3): return cl(x)**p
def eio(x): x = cl(x); return x*x*x*(x*(6*x-15)+10)
def back(x, s=1.6): x = cl(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2 if x > 0 else 0
def lerp(a, b, k): return a+(b-a)*k
def v3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))

def mat(name, base=(.8, .8, .8), rough=.4, metal=0., coat=0., em=None, es=0., trans=0., ior=1.45, tex=None, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; b = n.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .02; b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior
    b.inputs['Specular IOR Level'].default_value = spec
    if em: b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = es
    if tex:
        t = n.new('ShaderNodeTexImage'); t.image = tex; t.extension = 'EXTEND'; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
def emi(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s; nt.links.new(e.outputs[0], o.inputs[0]); return m
def add(name, data, parent=None, m=None):
    o = bpy.data.objects.new(name, data); col.objects.link(o); o.rotation_mode = 'QUATERNION'
    if parent: o.parent = parent
    if m: data.materials.append(m)
    return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def curve_mesh(name, splines, depth, bevel, m, parent=None, res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = res
    for pts in splines:
        s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts): p.co = (q[0], q[1], 0, 1)
    return add(name, c, parent, m)
def rrect(w, h, r, n=14):
    out = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        out += [(cx+r*math.cos(math.radians(a0+90*i/n)), cy+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return out
def decal(name, w, h, r, z, m, parent):
    """surface plate à coins ronds, UV 0..1, normale +Z"""
    pts = rrect(w, h, r, 16); me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))])
    uv = me.uv_layers.new()
    for l in me.loops: x, y = pts[l.vertex_index]; uv.data[l.index].uv = (x/w+.5, y/h+.5)
    return add(name, me, parent, m)
def star_pts(R, r=.47, round_=.12):
    P = [(R*(1 if i % 2 == 0 else r)*math.cos(math.pi/2+i*math.pi/5), R*(1 if i % 2 == 0 else r)*math.sin(math.pi/2+i*math.pi/5)) for i in range(10)]
    out = []
    for i, p in enumerate(P):
        a, b = P[i-1], P[(i+1) % 10]; k = round_*(1.6 if i % 2 == 0 else 1.)
        p0 = v3(p, a, k); p1 = v3(p, b, k)
        for j in range(7):
            t = j/6; out.append(tuple((1-t)**2*p0[c]+2*t*(1-t)*p[c]+t*t*p1[c] for c in (0, 1)))
    return out
def text(s, size, depth, bevel, m, parent=None, font='SpaceGrotesk-700.ttf', align='CENTER'):
    c = bpy.data.curves.new('T'+s, 'FONT'); c.body = s; c.font = bpy.data.fonts.load(f'{H}/fonts/{font}', check_existing=True); c.size = size; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = 4; c.align_x = align; c.align_y = 'CENTER'; c.resolution_u = 24
    return add('T'+s, c, parent, m)
def torus(name, R, r, m, parent=None, maj=160):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=12); o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'; smooth(o); o.data.materials.append(m); o.parent = parent; return o
def area(name, loc, target, sx, sy, power, c):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = c
    o = add(name, l); o.location = loc; o.rotation_quaternion = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y'); return o
def look(o, loc, tgt, roll=0.): o.location = loc; q = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
def value(m, i=1): return next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[i]

# ---------- décor commun
def setup():
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = A.pct; r.fps = 30
    r.use_motion_blur = True; r.motion_blur_shutter = .55; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.compression = 15
    c = sc.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.004, .014, .018, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
    cam = bpy.data.cameras.new('cam'); o = add('cam', cam); sc.camera = o; cam.lens = 50; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.dof.use_dof = True; cam.dof.aperture_fstop = 1.2; cam.clip_start = .01
    return o
def floor():
    me = bpy.data.meshes.new('sol'); s = 30; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    m = mat('sol', (.006, .012, .015), .16, 0, 0, spec=.8); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    g = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.3; no.inputs['Detail'].default_value = 5
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .05; mr.inputs[4].default_value = .30
    nt.links.new(g.outputs['Object'], no.inputs[0]); nt.links.new(no.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    return add('sol', me, None, m)
def motes(n=70, seed=3, box=((-5, 5), (-2, 8), (.1, 7)), s=(.004, .013)):
    random.seed(seed); m = emi('mote', (.25,.85,.95), 5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); base = bpy.context.object; base.data.materials.append(m); base.hide_render = True; L = []
    for i in range(n):
        o = add(f'm{i}', base.data); p = [random.uniform(*b) for b in box]; k = random.uniform(*s); o.scale = (k,)*3; o.location = p; L.append((o, Vector(p), Vector([random.uniform(-.006, .006) for _ in range(3)])))
    return L
T = .13
def plate():
    root = add('plaque', None)
    m = mat('acryl', (.93, .95, .96), .12, 0, 1.); curve_mesh('corps', [rrect(1.96, 1.96, .20)], T/2-.02, .02, m, root)
    img = bpy.data.images.load(f'{H}/textures/face.png'); f = mat('face', rough=.22, coat=1., tex=img); decal('face', 1.99, 1.99, .21, T/2+.0015, f, root)
    return root
UP = Euler((math.pi/2, 0, 0)).to_quaternion()   # plaque debout, face vers -Y
def stand(o, x=0, y=0, z=0, yaw=0., lean=0., roll=0.): o.location = (x, y, z+1.0*math.cos(lean)); o.rotation_quaternion = Euler((0, 0, yaw)).to_quaternion() @ Euler((-lean, 0, 0)).to_quaternion() @ UP @ Euler((0, 0, roll)).to_quaternion()
def neon(R=1.75, y=1.3, z=1.35, s=14):
    m = emi('neon', (.03, .62, .72), s); o = torus('neon', R, .011, m); o.location = (0, y, z); o.rotation_quaternion = UP; return o, m
def lights(k=1.):
    L = {}
    L['key'] = area('key', (-2.6, -3.6, 4.6), (0, 0, 1), 2.2, 2.6, 620*k, (.93, .98, 1)); L['rimL'] = area('rimL', (-3.4, 1.7, 1.6), (0, 0, 1), .5, 4, 260*k, CY); L['rimR'] = area('rimR', (3.4, 1.4, 1.9), (0, 0, 1), .5, 4, 300*k, (.2, .75, .95))
    L['top'] = area('top', (0, .8, 5.2), (0, 0, 1), 3, .5, 150*k, ICE); return L

# ---------- plans : chaque fonction prépare et renvoie (durée, animer(f))
def S1():
    cam = setup(); floor(); mo = motes(60, 5); S = []
    for i in range(5):
        m = mat(f'et{i}', (.02, .03, .035), .22, .9, 1., em=GOLD, es=0); o = curve_mesh(f'etoile{i}', [star_pts(.43)], .06, .035, m); S.append((o, m, 7.5*(i+1)))
        l = bpy.data.lights.new(f'p{i}', 'POINT'); l.energy = 0; l.color = (1, .55, .12); l.shadow_soft_size = .3; q = add(f'p{i}', l); q.location = ((i-2)*.88, -.55, .5); S[-1] += (l,)
    area('a', (-3, 2.5, 3), (0, 0, .4), .6, 5, 240, CY); area('b', (3.5, 1.5, 2.2), (0, 0, .4), .5, 4, 260, (.3, .8, 1)); area('c', (0, -4, 5), (0, 0, .4), 4, .6, 60, (1, 1, 1)); n, nm = neon(2.1, 2.4, 1.0, 5)
    def an(f):
        for i, (o, m, t0, l) in enumerate(S):
            k = eo((f-t0)/10, 3); hit = math.exp(-max(0, f-t0)/4) if f >= t0 else 0
            o.location = ((i-2)*.88, 0, .41+.10*hit); o.rotation_quaternion = Euler((math.pi/2, 0, 0)).to_quaternion() @ Euler((0, .5*(1-back((f-t0)/12)) if f >= t0 else .5, 0)).to_quaternion(); s = 1+.16*hit; o.scale = (s, s, s)
            b = m.node_tree.nodes['Principled BSDF'].inputs; b['Emission Strength'].default_value = (.16*k+1.6*hit); b['Base Color'].default_value = (*v3((.02, .03, .035), (1, .52, .03), k), 1); l.energy = 9*k+45*hit
        k = eio(seg(f, -8, 42)); z = eio(seg(f, 20, 47)); p = v3((-2.9, -2.0, .42), (.9, -3.4, .6), k); p = v3(p, (0, -12.2, 1.1), z); tg = v3((-1.65, 0, .45), (1.45, 0, .45), k); tg = v3(tg, (0, 0, .95), z)
        look(cam, p, tg, lerp(-.10, 0, z)); cam.data.dof.focus_distance = (Vector(p)-Vector(v3((-2.0, 0, .5), (0, 0, .5), k))).length
        for o, b, d in mo: o.location = b+d*f
    return 45, an
def _macro(cam0, cam1, t0, t1, n, lens=70, fs=.9, sweep=None, amb=.3, bp=26, power=1., roll=(0, 0)):
    cam = setup(); floor(); p = plate(); stand(p); cam.data.lens = lens; cam.data.dof.aperture_fstop = fs; mo = motes(40, 8)
    area('rimL', (-3.2, 1.4, 1.6), (0, 0, 1), .3, 4, 260*power, CY); area('rimR', (3.2, 1.2, 1.8), (0, 0, 1), .3, 4, 230*power, (.25, .8, 1)); area('fond', (0, -5, 5.5), (0, 0, 1), 3, 1, 45*amb, (.8, .95, 1))
    bar = area('barre', (0, -1.6, 1), (0, 0, 1), .18, 4, bp, (.75, .97, 1))
    def an(f):
        k = f/n; a, b = sweep or (-3.2, 3.2); x = lerp(a, b, eio(k)); bar.location = (x, -1.5, 1.6); bar.rotation_quaternion = (Vector((x*.25, 0, 1))-bar.location).to_track_quat('-Z', 'Y')
        e = lerp(k, eo(k, 2), .6); c = v3(cam0, cam1, e); t = v3(t0, t1, e); look(cam, c, t, lerp(*roll, e)); cam.data.dof.focus_distance = (Vector(c)-Vector(t)).length
        for o, b_, d in mo: o.location = b_+d*f
    return n, an
fz = -T/2
def S2a(): return _macro((-1.75, -.62, 1.75), (-.55, -.95, 2.12), (-.95, fz, 1.6), (.25, fz, 1.88), 22, 60, 1.2, (-2.6, 1.6), amb=.03, bp=9, power=.8, roll=(-.25, -.12))
def S2b(): return _macro((1.35, -.95, .9), (.55, -1.35, 1.25), (.35, fz, 1.30), (-.2, fz, 1.42), 23, 60, 1.0, (2.6, -1.8), amb=.03, bp=11, power=.8, roll=(.2, .05))
def S4a(): return _macro((-1.25, -1.05, .30), (-.95, -1.2, .52), (-.52, fz, .50), (-.46, fz, .56), 15, 62, 1.4, (-2.4, .8), roll=(.16, .05))
def S4b(): return _macro((1.05, -1.0, 1.05), (.62, -1.2, .66), (.44, fz, .52), (.42, fz, .56), 15, 62, 1.4, (2.2, -.6), roll=(-.2, -.04))
def S4c(): return _macro((.9, -.75, 1.6), (-.1, -1.05, 1.32), (.3, fz, 1.17), (-.12, fz, 1.15), 15, 58, 1.0, (-2, 1.6), roll=(-.12, .06))
def S4d(): return _macro((-1.9, -1.15, 2.1), (-1.15, -1.7, 1.75), (-.55, 0, 1.45), (-.25, 0, 1.25), 15, 50, 1.6, (-2, 2), roll=(.2, .02))
def S3():
    cam = setup(); floor(); p = plate(); mo = motes(90, 11); n, nm = neon(); L = lights(); w = emi('onde', ICE, 0); ring = torus('onde', 1, .008, w)
    def an(f):
        t = f; k = eo((t+5)/38, 4); yaw = lerp(-math.pi*3.1, .30, k)+.0035*(t-30)*(t > 30); h = 1.7*(1-eo((t+5)/14, 3)); stand(p, 0, 0, h+.0*t, yaw, 0, .35*(1-k))
        value(nm).default_value = 14*eo((t-2)/7)*(1 if t not in (4, 5, 8) else .25)+40*math.exp(-max(0, t-9)/5)*(t >= 9)
        r = .9+6*eo((t-2)/30, 3); ring.hide_render = f < (2 if A.shot == 'S3' else 15) or f > 40; ring.scale = (r, r, 1); ring.location = (0, 0, .015); value(w).default_value = 50*math.exp(-max(0, t-2)/7)*(t >= 2)
        z = eo((t+4)/42, 4); c = v3((1.5, -3.0, .35), (-.55, -6.1, 1.05), z); c = (c[0]+.008*t, c[1]+.004*t, c[2]); sh = .10*math.exp(-t/6); c = (c[0]+sh*math.sin(t*2.7), c[1], c[2]+sh*math.cos(t*3.3))
        out = ei(seg(t, 51, 61), 2); c = v3(c, (.55, -1.6, .8), out); tg = v3((0, 0, 1.0), (0, 0, 1.38), z); tg = v3(tg, (.45, 0, .55), out); look(cam, c, tg, .05*(1-z)+.25*out); cam.data.dof.focus_distance = (Vector(c)-Vector((0, 0, 1))).length
        for i, (o, b, d) in enumerate(mo): v = Vector((b.x, b.y, 0)); v.normalize(); o.location = b+d*t+v*1.4*eo((t-1)/30)
    return 60, an
def phone(ui_offset):
    root = add('tel', None); W, Hh = 1.18, 2.49
    curve_mesh('chassis', [rrect(W-.04, Hh-.04, .17)], .035, .02, mat('titane', (.06, .09, .10), .25, 1.), root); decal('verre', W-.035, Hh-.035, .165, .0565, mat('verre', (.002, .003, .004), .04, 0, 1.), root)
    img = bpy.data.images.load(f'{os.path.abspath(A.ui)}/e0000.png'); img.source = 'SEQUENCE'
    m = bpy.data.materials.new('ecran'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .06
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.image_user.frame_duration = 136; t.image_user.frame_start = 0; t.image_user.use_auto_refresh = True; t.image_user.frame_offset = -1; t.extension = 'EXTEND'
    nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.65
    decal('ecran', W-.09, Hh-.09, .14, .058, m, root); return root
def S5():
    cam = setup(); floor(); p = plate(); stand(p, 0, 0, 0, 0); mo = motes(80, 21); n, nm = neon(); L = lights(.75); L['key'].location = (-3.4, -3.2, 4.8); ph = phone(0); W = []
    for i in range(4): m = emi(f'w{i}', (.05, .7, .8), 0); o = torus(f'w{i}', 1, .0055, m, None, 128); W.append((o, m))
    gl = bpy.data.lights.new('gl', 'POINT'); gl.color = CY; gl.shadow_soft_size = .1; go = add('gl', gl); C = Vector((-.12, -.16, .92))
    def pose(loc, rx, ry, rz): return Vector(loc), Euler((rx, ry, rz)).to_quaternion()
    A0 = pose((1.9, -3.3, -.7), 1.0, .5, .7); A1 = pose((.26, -.78, .02), 1.12, .10, .10); A2 = pose((.0, -2.2, 1.22), math.pi/2, 0, 0)
    def an(f):
        t = f-30  # contact à f=30
        k = eio(seg(f, 0, 30)); bump = .10*math.exp(-max(0, t)/4)*math.sin(max(0, t)*.9); a = A0[0].lerp(A1[0], k); q = A0[1].slerp(A1[1], k); a = a+Vector((0, -bump, 0)); g = eio(seg(t, 5, 31)); a = a.lerp(A2[0], g); q = q.slerp(A2[1], g)
        ph.location = a; q2 = q @ Euler((.018*math.sin(f*.06)*g, .05*math.sin(f*.05+1)*g, 0)).to_quaternion(); ph.rotation_quaternion = q2
        for i, (o, m) in enumerate(W): u = (t-i*4)/20; r = .12+1.9*eo(u, 2.2); o.scale = (r, r, r); o.location = C; o.rotation_quaternion = UP; value(m).default_value = 26*(1-u)**2*(0 <= u < 1) if 0 <= u < 1 else 0; o.hide_render = not (-.06 <= u < 1)
        go.location = C+Vector((0, -.25, 0)); gl.energy = 90*math.exp(-max(0, t)/7) if t >= 0 else 0; value(nm).default_value = 12+34*math.exp(-max(0, t)/7)*(t >= 0)
        z = eio(seg(t, 4, 32)); c = v3((-1.15+.012*f, -5.5+.02*f, 1.75), (.0, -7.3, 1.42), z); d = eio(seg(t, 26, 90))*.35; c = (c[0]+.12*math.sin(f*.03)*z, c[1]+d, c[2]); sh = .05*math.exp(-max(0, t)/5)*(t >= 0); c = (c[0]+sh*math.sin(t*2.9), c[1], c[2]+sh*math.cos(t*3.1))
        out = ei(seg(f, 97, 106), 2); c = v3(c, (0, -3.0, 1.2), out); tg = v3((.05, 0, 1.02), (0, -2.2, 1.50), z); look(cam, c, tg, lerp(-.05, 0, z)); cam.data.dof.focus_distance = lerp((Vector(c)-Vector((0, -.2, 1))).length, (Vector(c)-Vector((0, -2.2, 1.2))).length, z)
        for o, b, dd in mo: o.location = b+dd*f
    return 105, an
def S6():
    cam = setup(); floor(); mo = motes(90, 31); n, nm = neon(2.0, 1.6, 1.35, 10); L = lights(.6); D = []
    chrome = mat('chrome', (.62, .95, 1), .16, .0, 1., em=(.1, .7, .8), es=.12); bar = area('b', (-4, -3, 2), (0, 0, 1), .35, 4, 260, (1, 1, 1))
    for s, x, t0 in (('2', -1.22, 0), ('0', .02, 7.5), ('€', 1.27, 15)): o = text(s, 2.15, .18, .028, chrome); D.append((o, x, t0))
    w = emi('onde', ICE, 0); ring = torus('onde', 1, .010, w)
    def an(f):
        last = 0
        for o, x, t0 in D:
            u = f-t0+2.5; k = eo(u/9, 3); h = 1.15*math.exp(-max(0, u-5)/5)*0; y = lerp(-5.0, 0, k); o.location = (x, y, lerp(1.9, .84, k)); a = 1-eo(u/16, 3); o.rotation_quaternion = Euler((math.pi/2+.9*a, 0, .8*a+.10*math.sin(f*.045+x))).to_quaternion(); o.hide_render = u < -1
            if f >= t0: last = t0
        i = math.exp(-(f-last)/5); r = .6+6*eo((f-15)/28, 3); ring.hide_render = f < (2 if A.shot == 'S3' else 15) or f > 40; ring.scale = (r, r, 1); ring.location = (0, 0, .015); value(w).default_value = 50*math.exp(-max(0, f-15)/7)*(f >= 15); value(nm).default_value = 9+30*i
        x = lerp(-4.5, 4.5, eio(seg(f, 22, 56))); bar.location = (x, -2.6, 2.2); bar.rotation_quaternion = (Vector((x*.3, 0, .7))-bar.location).to_track_quat('-Z', 'Y')
        z = eo((f+3)/80, 2.2); c = v3((-1.7, -8.0, .5), (.8, -9.7, 1.35), z); sh = .07*i; c = (c[0]+sh*math.sin(f*2.7), c[1], c[2]+sh*math.cos(f*3.1)); out = ei(seg(f, 66, 76), 2); c = v3(c, (0.02, -1.2, .84), out); look(cam, c, v3((0, 0, 1.25), (0.02, 0, .84), out), lerp(-.06, .0, z)); cam.data.dof.aperture_fstop = 1.8; cam.data.dof.focus_distance = max(.5, (Vector(c)-Vector((0, 0, .7))).length)
        for o, b, d in mo: o.location = b+d*f
    return 75, an
def S7():
    cam = setup(); floor(); p = plate(); mo = motes(110, 41); n, nm = neon(1.62, 1.1, 1.25, 11); L = lights(.8)
    def an(f):
        k = eo((f+3)/34, 4); stand(p, 0, 0, .16*(1-eo((f+3)/20))+.16+.035*math.sin(f*.055), lerp(-2.4, -.26, k)+.0036*f, 0, 0); value(nm).default_value = 11+25*math.exp(-f/8)
        c = v3((0, -7.0, 1.5), (0, -9.6, 1.5), eo((f+3)/40, 4)); c = (c[0]+.25*math.sin(f*.018), c[1]+.003*f, c[2]); look(cam, c, (0, 0, 1.28), 0); cam.data.dof.aperture_fstop = 1.6; cam.data.dof.focus_distance = (Vector(c)-Vector((0, 0, 1))).length
        for o, b, d in mo: o.location = b+d*f
    return 105, an

n, an = globals()[A.shot]()
# le flou de mouvement lit les images voisines : on cuit les clés, puis on rend
import time
for f in range(-2, n+2):
    an(f)
    for o in col.objects:
        if o.name == 'sol': continue
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); o.keyframe_insert('scale', frame=f); o.keyframe_insert('hide_render', frame=f)
        if o.type == 'LIGHT': o.data.keyframe_insert('energy', frame=f)
        if o.type == 'CAMERA': o.data.dof.keyframe_insert('focus_distance', frame=f)
    for m in bpy.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'EMISSION' and m.name != 'mote': nd.inputs[1].keyframe_insert('default_value', frame=f)
            if nd.type == 'BSDF_PRINCIPLED' and m.name.startswith('et'): nd.inputs['Emission Strength'].keyframe_insert('default_value', frame=f); nd.inputs['Base Color'].keyframe_insert('default_value', frame=f)
def lin(idb):
    if idb.animation_data and idb.animation_data.action:
        for la in idb.animation_data.action.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        q = None
                        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.data_path == 'hide_render' else 'LINEAR'
for o in col.objects: lin(o); (o.data and o.data.id_type in ('LIGHT', 'CAMERA') and lin(o.data))
for m in bpy.data.materials: lin(m.node_tree)
sc.frame_start = 0; sc.frame_end = n-1
fr = [int(x) for x in A.frames.split(',')] if A.frames else range(n)
for f in fr:
    p = f'{A.out}/{A.shot}_{f:04d}.png'
    if os.path.exists(p) and not A.frames: continue
    t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(f'{A.shot} {f} {time.time()-t:.1f}s', flush=True)
