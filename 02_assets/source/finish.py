"""Studio finishes, using only built-in functions and object-space grain."""
import bpy as B
from math import pi
from mathutils import Vector

def color(h):
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return (*[d/12.92 if d<.04045 else ((d+.055)/1.055)**2.4 for d in rgb],1)
def surface(label,rgb,metal=.0,rough=.36,coat=0,grain=0,relief=.00008,glow=0):
    m=B.data.materials.new(label)
    m.diffuse_color=color(rgb);m.metallic=metal;m.roughness=rough
    m.use_nodes=True
    tree=m.node_tree;n=tree.nodes
    bs=next(nd for nd in n if nd.type=='BSDF_PRINCIPLED')
    bs.location=(0,230)
    next(nd for nd in n if nd.type=='OUTPUT_MATERIAL').location=(350,200)
    bs.inputs['Base Color'].default_value=color(rgb)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    bs.inputs['Coat Weight'].default_value=coat;bs.inputs['Coat Roughness'].default_value=.18
    if glow:
        bs.inputs['Emission Color'].default_value=color(rgb)
        bs.inputs['Emission Strength'].default_value=glow
    if grain:
        def node(t,x,y):
            item=n.new(t);item.location=(x,y);return item
        tex=node('ShaderNodeTexCoord',-840,40)
        noise=node('ShaderNodeTexNoise',-600,40);noise.label='Fine grain / metres'
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=2.
        noise.inputs['Roughness'].default_value=.6
        b=node('ShaderNodeBump',-265,-75);b.label='Surface grain'
        b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=relief
        link=tree.links.new
        link(tex.outputs['Object'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],b.inputs['Height']);link(b.outputs['Normal'],bs.inputs['Normal'])
    return m

def palette():
    return dict(
        shell=surface("01 • Ceramic pearl | warm fog","E6E6DF",.34,.245,.52,650,.000026),
        ivory=surface("02 • Enamel | porcelain","F4F4EE",.19,.26,.45),
        metal=surface("03 • Satin silver | extrusion","ABB3B5",.83,.3,.16,680,.00005),
        cut=surface("04 • Diamond cut | highlights","D7DFE2",.94,.19,.15),
        alloy=surface("05 • Anodised graphite","414950",.78,.285,.15,690,.000055),
        dark=surface("06 • Shadow grey | powder coat","222930",.41,.35,.15,780,.00010),
        black=surface("07 • Deep ink | recess","0B1014",.10,.43),
        rubber=surface("08 • Tyre | vulcanised","1A1E22",.025,.57,.0,1400,.00013),
        tread=surface("09 • Chevron tread","202426",0,.55,.0,1200,.00015),
        grip=surface("10 • Elastomer | moulded","30373A",.02,.54,0,1050,.00019),
        orange=surface("11 • Signal orange | hard anodised","FA4700",.36,.265,.32,720,.000038),
        amber=surface("12 • Safety inlay","FF6A0D",.15,.29,.22,glow=.26),
        red=surface("13 • Stop lens","FB2112",.14,.24,.72,glow=2.2),
        glass=surface("14 • Smoked instrument glass","101921",.22,.14,.61),
        white=surface("15 • Daytime light","E5F8FF",.1,.19,.4,glow=3.2),
        indicator=surface("16 • Lock pilot | keyed orange to green","FF5208",.09,.22,.3,glow=1.65),
        screen=surface("17 • Ice display","AEF6FF",.05,.26,.38,glow=1.35),
        floor=surface("Studio • Limestone","35414E",.20,.30,.082,100,.000096),
        cove=surface("Studio • Cyclorama","B7C1C5",.08,.58),
        wall=surface("Studio • Rib panels","374858",.29,.358),
        marker=surface("Studio • Inlaid mineral","83919A",.34,.33),
    )
