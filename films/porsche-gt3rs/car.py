# builds obj/car.blend : clean normals, materials, headlights, wheel rigs
import bpy,sys,math
sys.path.insert(0,'.')
import mats
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='obj/car0.blend')
import bmesh
for o in bpy.data.objects:
    me=o.data
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=4e-5);bm.to_mesh(me);bm.free()
    a=me.attributes.get('custom_normal')
    if a: me.attributes.remove(a)
    me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(32))
mats.setup()
col=bpy.data.collections['CAR']
# calipers inside wheels -> yellow
o=bpy.data.objects['auto_15_Material2'];me=o.data;me.materials.append(bpy.data.materials['Calipers1']);n=0
for f in me.polygons:
    c=f.center
    for wy in(-1.2182,1.2367):
        if math.hypot(c.y-wy,c.z-.3422)<.235 and abs(c.x)>.5: f.material_index=1;n+=1
print('caliper faces',n)
# headlight LEDs
em=bpy.data.materials.new('LED');t,o=mats.nt(em);e=t.nodes.new('ShaderNodeEmission');e.name='E';e.inputs[0].default_value=(.80,.92,1,1);e.inputs[1].default_value=60;t.links.new(e.outputs[0],o.inputs[0])
P=[(.643,-1.757,.655),(.733,-1.712,.645),(.651,-1.650,.730),(.744,-1.618,.722)]
for s in(-1,1):
    for i,p in enumerate(P):
        bpy.ops.mesh.primitive_circle_add(vertices=24,radius=.0115,fill_type='NGON',location=(p[0]*s,p[1],p[2]),rotation=(math.radians(90),0,0))
        q=bpy.context.object;q.name=f'LED{s}{i}';q.data.materials.append(em)
        for c in list(q.users_collection): c.objects.unlink(q)
        col.objects.link(q)
for k in('FL','FR','RL','RR'):
    W=[o for o in bpy.data.objects if o.name.startswith('WH_'+k)]
    e=bpy.data.objects.new('AX_'+k,None);e.location=W[0].location;col.objects.link(e)
    for o in W: o.location=(0,0,0);o.parent=e
bpy.ops.wm.save_as_mainfile(filepath='obj/car.blend')
