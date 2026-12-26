import bpy,math
from mathutils import Vector
def nt(m):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');return t,o
def pr(t,o,**k):
    b=t.nodes.new('ShaderNodeBsdfPrincipled')
    for a,v in k.items():
        a=a.replace('_',' ');b.inputs[a].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 else v
    t.links.new(b.outputs[0],o.inputs[0]);return b
def setup(paint=(0.0,0.30,0.38),rim=(0.42,0.30,0.16),lights=1.0,tail=1.0,glow=0.0):
    M=bpy.data.materials
    t,o=nt(M['auto_15']) # paint
    b=pr(t,o,Base_Color=paint,Metallic=.55,Roughness=.32,Coat_Weight=1.0,Coat_Roughness=.015,Coat_IOR=1.6)
    v=t.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=1400;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],v.inputs['Vector'])
    bm=t.nodes.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.06;bm.inputs['Distance'].default_value=.0006
    t.links.new(v.outputs['Color'],bm.inputs['Height']);t.links.new(bm.outputs[0],b.inputs['Normal'])
    # carbon twill
    t,o=nt(M['auto_2']);b=pr(t,o,Base_Color=(.012,.012,.013),Roughness=.38,Coat_Weight=1.0,Coat_Roughness=.03,Specular_IOR_Level=.6)
    tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Object'],sp.inputs[0])
    def mth(op,a,c=None):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: t.links.new(x,n.inputs[i])
        return n.outputs[0]
    K=1/.0021
    u=mth('MULTIPLY',mth('ADD',sp.outputs[0],mth('MULTIPLY',sp.outputs[2],.35)),K);w=mth('MULTIPLY',mth('ADD',sp.outputs[1],mth('MULTIPLY',sp.outputs[2],.6)),K)
    d=mth('FRACT',mth('DIVIDE',mth('ADD',mth('FLOOR',u),mth('FLOOR',w)),4.0)); tw=mth('LESS_THAN',d,.49)
    mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';t.links.new(tw,mx.inputs[0]);mx.inputs[6].default_value=(.006,.006,.007,1);mx.inputs[7].default_value=(.034,.035,.038,1)
    cd=t.nodes.new('ShaderNodeCameraData')
    fd=t.nodes.new('ShaderNodeMapRange');fd.inputs[1].default_value=1.6;fd.inputs[2].default_value=5.0;fd.inputs[3].default_value=1;fd.inputs[4].default_value=.12;t.links.new(cd.outputs['View Distance'],fd.inputs[0])
    av=t.nodes.new('ShaderNodeMix');av.data_type='RGBA';t.links.new(fd.outputs[0],av.inputs[0]);av.inputs[6].default_value=(.018,.0185,.02,1);t.links.new(mx.outputs[2],av.inputs[7])
    t.links.new(av.outputs[2],b.inputs['Base Color'])
    r=mth('ADD',mth('MULTIPLY',mth('MULTIPLY',tw,.16),fd.outputs[0]),.30);t.links.new(r,b.inputs['Roughness'])
    # dark trims
    for n,c,r in(('auto_1',(.012,.012,.013),.45),('auto_12',(.02,.02,.021),.7),('auto_3',(.015,.015,.015),.5),('Matte_Black1',(.01,.01,.01),.4),('material_4',(.02,.02,.02),.35),('auto_9',(.01,.01,.01),.6),('auto_10',(.01,.01,.01),.6),('auto_11',(.01,.01,.01),.6),('auto_23',(.01,.01,.01),.3)):
        t,o=nt(M[n]);pr(t,o,Base_Color=c,Roughness=r)
    # tyre
    t,o=nt(M['material_30']);pr(t,o,Base_Color=(.016,.016,.017),Roughness=.72,Specular_IOR_Level=.35)
    # rims
    t,o=nt(M['Color_M07']);pr(t,o,Base_Color=rim,Metallic=.9,Roughness=.30,Coat_Weight=.4,Coat_Roughness=.1)
    # discs
    for n in('Brake_Discs1','material_5'):
        t,o=nt(M[n]);b=pr(t,o,Base_Color=(.16,.16,.165),Metallic=.7,Roughness=.38);b.name='P'
        if n=='Brake_Discs1':
            b.inputs['Emission Color'].default_value=(1,.10,.008,1)
            tc=t.nodes.new('ShaderNodeTexCoord');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Object'],sx.inputs[0])
            h=t.nodes.new('ShaderNodeMath');h.operation='POWER';h.inputs[1].default_value=2;t.links.new(sx.outputs[1],h.inputs[0])
            h2=t.nodes.new('ShaderNodeMath');h2.operation='POWER';h2.inputs[1].default_value=2;t.links.new(sx.outputs[2],h2.inputs[0])
            h3=t.nodes.new('ShaderNodeMath');t.links.new(h.outputs[0],h3.inputs[0]);t.links.new(h2.outputs[0],h3.inputs[1])
            h4=t.nodes.new('ShaderNodeMath');h4.operation='SQRT';t.links.new(h3.outputs[0],h4.inputs[0])
            mr=t.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.10;mr.inputs[2].default_value=.175;mr.inputs[3].default_value=.0;t.links.new(h4.outputs[0],mr.inputs[0])
            g=t.nodes.new('ShaderNodeMath');g.name='GLOW';g.operation='MULTIPLY';g.inputs[1].default_value=glow;t.links.new(mr.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Emission Strength'])
    t,o=nt(M['Color_003']);pr(t,o,Base_Color=(.7,.7,.7),Metallic=1.0,Roughness=.25)
    t,o=nt(M['Calipers1']);pr(t,o,Base_Color=(.85,.50,.01),Roughness=.25,Coat_Weight=1.0)
    # glass
    def glass(n,tint,extra=0.0):
        t,o=nt(M[n]);tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*tint,1)
        g=t.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.0
        f=t.nodes.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.12
        m=t.nodes.new('ShaderNodeMixShader');t.links.new(f.outputs['Fresnel'],m.inputs[0]);t.links.new(tr.outputs[0],m.inputs[1]);t.links.new(g.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0])
    glass('auto_14',(.16,.18,.18));glass('auto_21',(.2,.21,.21));glass('Translucent_Glass_Gray_2',(.93,.95,.96))
    # housings / reflectors / light bars: split by position
    t,o=nt(M['auto_17']);b=pr(t,o,Base_Color=(.10,.10,.105),Metallic=.8,Roughness=.28)
    tc=t.nodes.new('ShaderNodeNewGeometry');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Position'],sp.inputs[0])
    gt=t.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=1.5;t.links.new(sp.outputs[1],gt.inputs[0])
    ml=t.nodes.new('ShaderNodeMath');ml.name='TAIL';ml.operation='MULTIPLY';ml.inputs[1].default_value=tail*5;t.links.new(gt.outputs[0],ml.inputs[0])
    b.inputs['Emission Color'].default_value=(1,.004,.004,1);t.links.new(ml.outputs[0],b.inputs['Emission Strength'])
    t,o=nt(M['auto_22']);b=pr(t,o,Base_Color=(.25,.0,.004),Roughness=.08,Coat_Weight=1.0,Coat_Roughness=.0)
    b.name='P';b.inputs['Emission Color'].default_value=(1,.0,.002,1);b.inputs['Emission Strength'].default_value=tail*.35
    t,o=nt(M['material_8']);pr(t,o,Base_Color=(.6,.6,.6),Metallic=1.0,Roughness=.15)
    for n in('auto','auto_13','auto_6','auto_7','auto_8'):
        t2=M[n].node_tree;b=next(x for x in t2.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.4
