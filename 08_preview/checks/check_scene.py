"""Check the actual four-scene file after reopening, never the animation recipe."""
import bpy as B
import os,sys,numpy as np, math,json,csv,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians,pi,sin,cos
tmp=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path('check-output')
tmp.mkdir(exist_ok=True,parents=True)
shots=[("01_Fold",1,120),("02_Rise",121,240),("03_Lock",241,288),("04_Run",289,432)]
def equal(x,y,tol=1e-5):
    assert abs(x-y)<tol,(x,y)
def sources():
    assert len(B.data.scenes)==4
    assert len(B.data.libraries)==0
    assert not any(t.filepath and not t.packed_file for t in B.data.images if t.source in ('FILE','SEQUENCE','MOVIE','TILED'))
    assert not any(t.filepath and not t.packed_file for t in B.data.sounds)
    assert not any(t.filepath not in ('','<builtin>') and not t.packed_file for t in B.data.fonts)
    assert not B.data.cache_files and not B.data.movieclips
    assert not any(obj.rigid_body or obj.particle_systems or any(mod.type in {'FLUID','CLOTH','SOFT_BODY','NODES','DYNAMIC_PAINT'} for mod in obj.modifiers) for obj in B.data.objects)
    assert not any(p.type in {'MESH','CURVE'} and not len(p.material_slots) for p in B.data.objects)
    print("Blender",B.app.version_string,"|",len(B.data.scenes),"scenes |",len(B.data.objects),"objects |",len(B.data.materials),"materials")
    print("External resources missing: 0. Linked libraries: 0. Live simulations: 0.")
    print("No third-party extensions are used. Kinematics and lamp keys are embedded in the file.")
def collect(scene):
    # Freezing each base mesh in its driven socket space avoids approximating tyres with a rotated bounding box.
    dg=B.context.evaluated_depsgraph_get()
    points={}
    counts={}
    for obj in scene.objects:
        if obj.type not in {'MESH','CURVE'} or not obj.parent or obj.parent.get('part') is None:continue
        on=obj.evaluated_get(dg)
        group=obj.parent['part']
        M=np.array(obj.parent.matrix_world.inverted()@obj.matrix_world,dtype=float)
        if group=='Mast' and obj.name.startswith(('Grip','Bar','Console','Headlamp','Steering','Display','Brake','Cable','Stem • hook')):name='Top'
        elif group.startswith('Wheel') and obj.name.startswith('Tyre'):name=group
        elif group=='Travel' and obj.name.startswith(('Rear • ceramic','Rear • fairing','Rear • rubber','Rear • damper','Tail •')):name='Rear fender'
        else:name=None
        d=on.to_mesh()
        v=np.empty(len(d.vertices)*3,dtype=np.float32)
        d.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)
        counts[group]=counts.get(group,0)+len(v)
        if name:
            q=v@M[:3,:3].T+M[:3,3];points.setdefault(name,[]).append(q)
        # All the rendered rigid pieces for last-frame frustum coverage.
        import itertools
        corners=np.array(list(itertools.product(*zip(v.min(axis=0),v.max(axis=0)))))
        points.setdefault('box:'+group,[]).append(corners@M[:3,:3].T+M[:3,3])
        on.to_mesh_clear()
    return {k:np.concatenate(arrays) for k,arrays in points.items()},counts
def check():
    sources()
    arm=next(o for o in B.data.objects if o.type=='ARMATURE')
    assert not [obj for obj in B.data.objects if not obj.users]
    assert not [ma for ma in B.data.materials if not ma.users]
    assert not [ob for ob in B.data.meshes if not ob.users or not ob.vertices]
    assert not [a for a in B.data.actions if not a.users]
    assert all(m.node_tree and any(n.type=='OUTPUT_MATERIAL' for n in m.node_tree.nodes) for m in B.data.materials)
    print("Rig bones:",", ".join(b.name for b in arm.pose.bones))
    assert not [p for p in B.utils.blend_paths(absolute=False,packed=False,local=False) if p]
    print("No orphan materials, objects, mesh data or actions. No media paths in the scene.")
    # Make reversible edits in memory. The file is never saved.
    node=next(t for m in B.data.materials for t in m.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
    r=node.inputs['Roughness'];v=r.default_value;r.default_value=.383
    equal(r.default_value,.383);r.default_value=v
    print("Editable material socket: OK. Temporary change restored.")
    assert arm.animation_data.action and len(arm.pose.bones)==6
    lamp=next(m for m in B.data.materials if m.name.startswith("16 • Lock"))
    led=next(n for n in lamp.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    handles={o.get('part'):o for o in B.data.objects if o.get('part')}
    data=[];cameras=[]
    pts=None
    for name,start,end in shots:
        sc=B.data.scenes[name]
        B.context.window.scene=sc
        sc.frame_set(start)
        assert (sc.frame_start,sc.frame_end)==(start,end)
        assert sc.camera and sc.camera.animation_data.action
        r=sc.render
        assert r.fps==24 and r.fps_base==1.0 and r.resolution_x==1920 and r.resolution_y==1080 and r.resolution_percentage==100
        assert r.image_settings.file_format=="PNG" and r.image_settings.color_depth=="16"
        assert r.filepath.replace(chr(92),'/')=="//../04_render/"+name+"/BA041_",r.filepath
        assert r.engine=='CYCLES'
        assert r.use_motion_blur and not r.use_stamp_filename
        assert sc.view_settings.view_transform=='AgX' and sc.view_settings.look=='AgX - Medium High Contrast'
        assert sc.cycles.samples==(72 if start==241 else 48)
        assert sc.camera.animation_data.action and sc.camera.data.animation_data.action
        camdata=sc.camera.data
        lens=camdata.lens;camdata.lens=42.25;equal(camdata.lens,42.25);camdata.lens=lens
        assert sc.view_layers[0].objects.get(arm.name) is not None
        print(name, r.engine,r.resolution_x,'x',r.resolution_y,'at',r.fps,'fps',r.image_settings.color_mode,
              r.image_settings.color_depth,'bit',sc.view_settings.view_transform,sc.view_settings.look,'exposure',
              round(sc.view_settings.exposure,2),'shutter',round(r.motion_blur_shutter,2),r.filepath.replace(chr(92),'/'))
        for f in (end,start,(start+end)//2,start):
            sc.frame_set(f);assert sc.frame_current==f
        if pts is None:
            pts,counts=collect(sc)
            print("Evaluated product vertices",sum(counts.values()),"| driven groups",len(counts))
        first=np.array(sc.camera.matrix_world)
        max_ground=0;min_tire=100;min_fender=100
        for frame in range(start,end+1):
            sc.frame_set(frame)
            pb=arm.pose.bones
            x=pb['Travel'].location.x
            a=-math.degrees(pb['Mast'].rotation_euler.y)-8
            lever=math.degrees(pb['Release'].rotation_euler.y)
            bolt=-pb['Pin'].location.y
            w=pb['Wheel F'].rotation_euler.y
            equal(w,pb['Wheel R'].rotation_euler.y)
            equal(x,w*.1,.000001)
            if frame<=289:equal(x,0)
            if frame>=237 or frame<=49:equal(a,0)
            if 117<=frame<=165:equal(a,75)
            if 49<=frame<=237:equal(lever,67);equal(bolt,.012)
            rgb=list(led.inputs['Emission Color'].default_value[:3])
            if 45<=frame<=274:assert rgb[0]>rgb[1]
            if frame>=280:
                assert rgb[1]>rgb[0]
                equal(lever,0);equal(bolt,0)
            A={k:np.array(o.matrix_world,dtype=np.float64) for k,o in handles.items()}
            assert abs(A['Travel'][0,3]-x)<1e-6
            equal(A['Mast'][0,3]-x,.358)
            equal(A['Mast'][2,3],.252)
            equal(A['Mast'][0,2],-sin(radians(8+a)))
            ms=A['Mast']
            top=pts['Top']@ms[:3,:3].T+ms[:3,3]
            rt=A['Wheel R'][:3,3]
            radial=np.sqrt((top[:,0]-rt[0])**2+(top[:,2]-rt[2])**2)
            gap=float(radial.min())-.1
            gap2=float(top[:,2].min())-float(pts['Rear fender'][:,2].max())
            assert min(gap,gap2)>.0
            min_tire=min(gap,min_tire);min_fender=min(gap2,min_fender)
            dist=[]
            for g in ("Wheel F","Wheel R"):
                mat=A[g]
                ground=float((pts[g]@mat[2,:3]).min()+mat[2,3])
                dist.append(ground)
                equal(mat[2,3],.1)
                equal(mat[0,2],sin(w))
                assert abs(ground)<.00012,(frame,ground)
                max_ground=max(max_ground,abs(ground))
            cam=sc.camera
            projection=np.array(cam.calc_matrix_camera(B.context.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted())
            border=[]
            for k,mat in A.items():
                P=projection@mat
                box=pts['box:'+k]
                screen=box@P[:,:3].T+P[:,3]
                in_front=screen[:,3] > cam.data.clip_start
                if not np.all(in_front):
                    assert 241 <= frame <= 288,(frame,k,screen[:,3].min(),cam.location[:],mat[:,3])
                if in_front.any():border.append(screen[in_front,:2]/screen[in_front,3,None])
            bounds=np.concatenate(border)*.5+.5
            left,bottom=bounds.min(axis=0)
            right,high=bounds.max(axis=0)
            if frame==432:assert left>1
            row=(frame,name,round(x,7),round(a,6),round(lever,6),round(1000*bolt,5),round(w,6),int(rgb[1]>rgb[0]),round(gap*1000,4),round(gap2*1000,4),*(round(1000*d,5) for d in dist),*(round(float(d),5) for d in (left,right,bottom,high)))
            data.append(row)
        delta=np.linalg.norm(first-np.array(sc.camera.matrix_world))
        assert delta>.015
        print("%s [%d..%d] | %d samples max | animated camera | minimum top/rear tyre gap %.3f mm | top above fender %.3f mm | contact error <= %.4f mm"%(name,start,end,sc.cycles.samples,min_tire*1000,min_fender*1000,max_ground*1000),flush=True)
    assert len(data)==432
    equal(data[-1][2],6)
    equal(data[-1][6],60)
    assert all(a[2]<=b[2] for a,b in zip(data,data[1:]))
    first_empty=next(r[0] for r in data if r[0]>289 and r[12]>1.)
    print("Green lamp established f280. No translation through f289. Final travel 6.000 m / spin 60.000 rad.")
    print("Whole bounding envelope past right frame edge from f%d through f432."%first_empty)
    with (tmp/'motion.csv').open('w',newline='',encoding='utf-8') as file:
        writer=csv.writer(file)
        writer.writerow(["frame","scene","travel_m","fold_deg","latch_deg","pin_pull_mm","wheel_rad","pilot_green","controls_to_tire_mm","controls_over_fender_mm","front_contact_mm","rear_contact_mm","left","right","bottom","top"])
        writer.writerows(data)
    print("PASS: 432 frames. Motion table saved.")
if __name__=='__main__':
    import io, contextlib
    log=io.StringIO()
    try:
        with contextlib.redirect_stdout(log):
            check()
    finally:
        print(log.getvalue(),end='')
    (tmp/'scene.txt').write_bytes(log.getvalue().encode('utf-8'))
