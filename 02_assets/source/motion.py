"""Continuous, editable drive, wheel and lock controls. Blender 5.2."""
import bpy as B
from parts import *
from product import FRONT,REAR,PIVOT,LATCH,RAD,RAKE,HEAD
from finish import color
import product

RANGES=[("01_Fold",1,120),("02_Rise",121,240),("03_Lock",241,288),("04_Run",289,432)]
def clamp(x):return min(1,max(0,x))
def smooth(f,a,b):
    x=clamp((f-a)/(b-a))
    return x*x*(3-2*x)
def soft(f,a,b):
    x=clamp((f-a)/(b-a))
    return x*x*x*(10+x*(6*x-15))

def state(f):
    release=soft(f,27,45)-soft(f,247,275)
    pawl=smooth(f,34,46)-smooth(f,267,277)
    angle=75*(soft(f,49,117)-soft(f,165,237))
    pilot=smooth(f,274,280)+1-smooth(f,27,31)
    # Accelerate, hold speed. Do not ease to a stop on camera.
    u=clamp((f-289)/143)
    ease=.42
    distance=6*((u*u*u/ease**2-.5*u**4/ease**3) if u<ease else u-.5*ease)/(1-.5*ease)
    return dict(fold=angle,release=release,pawl=pawl,green=pilot,travel=distance,spin=distance/RAD)

def rig_object(m,collection):
    m.link=collection
    a=B.data.armatures.new("Motion • 6 axis rig")
    arm=m.place("BA041 • Kinematic rig",a)
    arm.show_in_front=False;arm.data.display_type="OCTAHEDRAL";arm.data.show_names=False
    B.context.view_layer.objects.active=arm
    arm.select_set(True);B.ops.object.mode_set(mode="EDIT")
    for name,org,dim in [('Travel',BASE,.132),('Mast',PIVOT,.072),('Release',LATCH,.018),('Pin',(.3865,-.032,.275),.035),
                         ('Wheel F',(FRONT,0,RAD),.073),('Wheel R',(REAR,0,RAD),.073)]:
        b=a.edit_bones.new(name);b.head=org;b.tail=V(org)+V((0,dim,0))
        b.roll=0
        if name!="Travel": b.parent=a.edit_bones["Travel"]
    B.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    anchors={}
    for b in arm.pose.bones:
        b.rotation_mode='XYZ'
        h=m.hub("Socket • "+b.name,BASE,size=.012)
        h['part']=b.name
        c=h.constraints.new("COPY_TRANSFORMS")
        c.target=arm;c.subtarget=b.name;c.name="Rigid part attachment"
        anchors[b.name]=h
    return arm,anchors

def animate(arm,p):
    pose=arm.pose.bones
    led=next(n for n in p['indicator'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    amber=color('FF5906');green=color('21FA8B')
    for f in range(1,433):
        st=state(f)
        if f in [1,432] or 289<=f<=432:
            pose['Travel'].location[0]=st['travel']
            pose['Travel'].keyframe_insert(data_path='location',index=0,frame=f,group='Travel')
            for b in ['Wheel F','Wheel R']:
                pose[b].rotation_euler.y=st['spin']
                pose[b].keyframe_insert(data_path='rotation_euler',index=1,frame=f,group=b)
        if f in [1,432] or 49<=f<=117 or 165<=f<=237:
            pose['Mast'].rotation_euler.y=-radians(RAKE+st['fold'])
            pose['Mast'].keyframe_insert(data_path='rotation_euler',index=1,frame=f,group='Mast')
        if f in [1,432] or 27<=f<=47 or 247<=f<=277:
            pose['Release'].rotation_euler.y=radians(67)*st['release']
            pose['Release'].keyframe_insert(data_path='rotation_euler',index=1,frame=f,group='Release')
            pose['Pin'].location.y=-.012*st['pawl']
            pose['Pin'].keyframe_insert(data_path='location',index=1,frame=f,group='Pin')
        if f in [1,432] or 27<=f<=31 or 274<=f<=280:
            for ch in ['Base Color','Emission Color']:
                node=led.inputs[ch];node.default_value=[x+(y-x)*st['green'] for x,y in zip(amber,green)]
                node.keyframe_insert(data_path='default_value',frame=f)
    for obj in (arm,p['indicator'].node_tree):
        for layer in obj.animation_data.action.layers:
            for strip in layer.strips:
                for chan in strip.channelbags:
                    for c in chan.fcurves:
                        for k in c.keyframe_points:k.interpolation='LINEAR'
    arm['instructions']="Root along +X, wheel angle in radians = travel / 0.100 m. Mast rotates on physical Y axis; Release and Pin move before the mast."
    arm['fps']=24;arm['total_distance_m']=6.;arm['tyre_radius_m']=RAD
    arm['lock_engaged_at_frame']=277
    return arm

def vehicle(m,p):
    main=m.group("A   /   Fold scooter")
    control=m.group("01    Rig and sockets",main)
    arm,anchors=rig_object(m,control)
    for i,(key,fn) in enumerate([('Travel',product.body),('Travel',product.pivot),('Release',product.lever),('Mast',product.mast),('Wheel F',lambda m,p:product.wheel(m,p,True)),('Wheel R',lambda m,p:product.wheel(m,p,False))]):
        m.group(f"0{i+2}    "+["Chassis and fork","Fixed clevis","Safety release","Folding assembly","Front wheel","Rear motor wheel"][i],main)
        m.parent=anchors[key]
        fn(m,p)
    m.group("08    Sliding catch",main)
    m.parent=anchors["Pin"]
    m.cyl("Pin • stainless",BASE,.0052,.023,p['cut'],Y,.0005)
    m.cyl("Pin • spring cap",(0,-.0115,0),.0045,.002,p['cut'],Y,.00062)
    m.parent=None
    animate(arm,p)
    return main
