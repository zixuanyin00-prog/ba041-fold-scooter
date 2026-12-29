"""Four cameras and a seamless daylight stage for BA-041."""
from parts import *
from motion import RANGES,state,smooth,soft,clamp
from finish import color
def studio(m,p):
    c=m.group("B   /   Daylight stage")
    # A wide midnight cyclorama and a pair of curved runway lights.
    prof=[(-20.,0.),(1.08,0.)]+[(1.08+2.04*sin(i*pi/64),2.04*(1-cos(i*pi/64))) for i in range(1,33)]+[(3.12,7.)]
    verts=[(x,y,z) for y,z in prof for x in (-23.,23.)]
    o=m.part("Cyclorama • continuous arc",verts,[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)],p['floor'],smooth=True)
    for y,r,mat in [(.661,.004,p["alloy"]),(.686,.011,p["orange"]),(.704,.0025,p["metal"])]:
        m.block("Track • inlay",(3,y,.000008),(30,r,.000016),mat)
    for k in range(-9,23):
        x=.54*k
        for j in range(3):
            m.block("Track • vanes",(x+j*.024,.596,.000018),(.008,.059,.000036),p['marker'],rot=(0,0,-.54))
    for k in range(-10,15):
        x=1.06*k
        m.block("Track • joint",(x,.54,.00001),(.0015,1,.00002),p['dark'])
    # Leave the upper sweep uninterrupted for the silhouette.
    def softbox(name,loc,aim,watts,w,h,rgb,spread=172):
        d=B.data.lights.new(name,'AREA');d.shape='RECTANGLE'
        d.energy=watts;d.size=w;d.size_y=h;d.color=rgb;d.spread=radians(spread)
        o=m.place(name,d,loc)
        o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
        return o
    softbox('Light • silk',(1.6,-1.20,3.5),(1.5,0,.48),193,6.7,1.0,(1,.956,.9))
    softbox('Light • key',(-1.58,-1.45,2.26),(0,0,.54),112,1.3,1.10,(1,.87,.73),122)
    softbox('Light • tall strip',(1.38,-1.48,1.25),(.28,0,.5),46,.28,2.35,(.80,.91,1.0))
    softbox('Light • shoulder',(.15,1.32,1.72),(.22,0,.54),147,3.4,.38,(.69,.86,1),102)
    softbox('Light • last rim',(4.4,1.32,1.96),(3.0,0,.62),161,3.35,.4,(.70,.88,1),103)
    softbox('Light • chase strip',(4.8,-1.6,1.0),(3,0,.44),85,.52,2.0,(.89,.946,1))
    softbox('Light • north wall',(-.86,1.65,2.2),(-.7,3.0,.4),58,3.9,.9,(.63,.83,1),112)
    softbox('Light • horizon',(3.4,1.4,2.4),(3.25,3.0,.4),79,4.25,.85,(.59,.81,1),126)
    d=B.data.lights.new("Light • high window",'SUN');d.energy=.91;d.angle=.079
    sun=m.place("Light • high window",d,(3.5,1.8,4.4));sun.rotation_euler=V((-.93,-.65,-1.4)).to_track_quat('-Z','Y').to_euler()
    return c

# columns are frame, target X/Y/Z, horizontal field at focus plane, azimuth, elevation, lens in mm
KEYS=[
[(1,-.024,0,.543,2.475,-26,12,58),(12,.002,0,.525,2.29,-19,11,58),(34,.241,0,.278,.890,-4,8,58),(44,.281,0,.243,.770,4,9,59),
(69,.063,0,.525,2.321,16,12,57),(77,-.016,0,.494,2.19,21,13,55),(94,-.044,0,.323,1.84,29,16,54),(110,-.045,0,.232,1.55,35,17,55),(120,-.045,0,.213,1.49,38,17,56)],
[(121,-.058,0,.208,1.39,-48,6.8,60),(157,-.032,0,.225,1.49,-23,7,57),(173,-.037,0,.245,1.62,-16,8,56),(192,-.063,0,.352,1.85,-7,10,57),(203,-.04,0,.477,2.175,-2,11,57),(219,.0,0,.545,2.39,10,12,60),(240,.028,0,.543,2.36,22,12,62)],
[(241,.370,-.034,.249,.302,32,15,76),(262,.368,-.043,.254,.272,19,10,79),(279,.36,-.040,.257,.257,7,7,82),(288,.357,-.04,.254,.26,1,6,78)],
[(289,.012,0,.55,2.45,35,11,58),(329,.072,0,.54,2.32,18,9,56),(366,.15,0,.534,2.356,5,6,56),(397,.19,0,.527,2.44,-5,5,60),(432,.19,0,.512,2.48,-13,5,62)]]
def interpolate(keys,f):
    if f<=keys[0][0]:return keys[0][1:]
    if f>=keys[-1][0]:return keys[-1][1:]
    i=next(i for i in range(len(keys)-1) if keys[i][0]<=f<=keys[i+1][0])
    a=keys[i];b=keys[i+1];l=keys[max(i-1,0)];r=keys[min(i+2,len(keys)-1)]
    dt=b[0]-a[0];u=(f-a[0])/dt
    def herm(k):
        da=(b[k]-l[k])/(b[0]-l[0]);db=(r[k]-a[k])/(r[0]-a[0])
        return a[k]+(b[k]-a[k])*u*u*(3-2*u)+dt*u*(1-u)*(da*(1-u)-db*u)
    return [herm(k) for k in range(1,len(a))]
def cam_pose(idx,f):
    x,y,z,w,az,el,lens=interpolate(KEYS[idx],f)
    if idx==3:
        # Pan with the motor to 3m, ease the dolly to rest. Target stays behind.
        d=state(f)['travel']
        t=clamp((d-2.37)/1.76)
        follow=d if d<2.37 else (2.37+1.76*(t-t**3+.5*t**4))
        x+=follow
    target=V((x,y,z));a=radians(az);e=radians(el)
    dist=lens/36*w
    pt=target+dist*V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    return pt,(target-pt).to_track_quat('-Z','Y').to_euler(),lens,dist
def make_cam(sc,idx):
    name,first,last=RANGES[idx]
    cam=B.data.cameras.new(name)
    obj=B.data.objects.new("CAM • "+name,cam);sc.collection.objects.link(obj)
    sc.camera=obj
    cam.clip_start=.004;cam.clip_end=80;cam.display_size=.115
    cam.dof.use_dof=True;cam.dof.aperture_fstop=(9.,10.,16.,10.)[idx];cam.dof.aperture_blades=8
    for f in range(first,last+1):
        pt,ang,lens,focus=cam_pose(idx,f)
        obj.location=pt;obj.rotation_euler=ang;cam.lens=lens
        cam.dof.focus_distance=focus
        for key in ['location','rotation_euler']:obj.keyframe_insert(data_path=key,frame=f)
        for key in ['lens','dof.focus_distance']:cam.keyframe_insert(data_path=key,frame=f)
    sc.frame_set(first)
    for text,f in [('Open latch',27),('Fold 75 degrees',49),('Folded',117),('Lift',165),('Upright',237),('Close lever',247),('Seated',277),('Pilot green',280),('Start',289),('Track',327),('Release camera',363),('Clean frame',420)]:
        if first<=f<=last: sc.timeline_markers.new(text,frame=f)
    for screen in B.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.overlay.show_overlays=False
                v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
                v.clip_start=.004;v.clip_end=140
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=10
    return obj
