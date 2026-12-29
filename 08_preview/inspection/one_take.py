"""Build a single continuous inspection camera on a copy of the master.
Run from the package root with the master project as the input file. No changes to that input.
"""
import sys
from pathlib import Path
import bpy as B
import numpy as np
sys.path.insert(0,str(Path('02_assets/source').resolve()))
import studio

KEYS=[
(1,.008,0,.55,2.55,31,10,63),
(48,.005,0,.548,2.43,5,7.4,60),
(70,.001,0,.542,2.43,-9,8,60),
(82,-.013,0,.46,2.31,-16,10,59),
(94,-.021,0,.324,1.97,-23,12.5,58),
(112,-.021,0,.222,1.62,-32,14.7,55),
(133,-.01,0,.219,1.49,-36,11,51),
(163,.005,0,.226,1.48,-21,6.3,54),
(178,-.02,0,.267,1.72,-9,7,58),
(191,-.027,0,.374,2.02,0,8,58),
(206,-.028,0,.51,2.395,9,10,57),
(221,.003,0,.54,2.45,18,13,58),
(250,.018,0,.532,2.44,30,13,60),
(278,.016,0,.536,2.44,33,8.5,63),
(309,.028,0,.541,2.42,23,6.7,62),
(348,.071,0,.53,2.39,5,6.3,60),
(379,.119,0,.535,2.42,-11,8.4,58),
(400,.122,0,.529,2.41,-17,9,56),
(432,.123,0,.52,2.40,-21,9,56)]
def audit(sc):
    # Conservative projected bounds of all rigid objects in their animated sockets.
    points={}
    for ob in sc.objects:
        if ob.type not in ('MESH','CURVE') or not ob.parent or not ob.parent.get('part'):continue
        parent=ob.parent
        local=np.array(parent.matrix_world.inverted()@ob.matrix_world)
        box=np.array(ob.bound_box)
        points.setdefault(parent,[]).append(box@local[:3,:3].T+local[:3,3])
    points={k:np.concatenate(v,axis=0) for k,v in points.items()}
    assert len(points)==6
    margin=(1e3,0);empty=[]
    for f in range(1,433):
        sc.frame_set(f)
        cam=sc.camera
        P=np.array(cam.calc_matrix_camera(B.context.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted())
        bounds=[]
        for joint,verts in points.items():
            mat=P@np.array(joint.matrix_world)
            b=verts@mat[:,:3].T+mat[:,3]
            assert (b[:,3]>.001).all()
            bounds.append(.5+.5*b[:,:2]/b[:,3,None])
        scr=np.concatenate(bounds,axis=0)
        if f<=385:margin=min(margin,(float(min(scr.min(),1.-scr.max())),f))
        if scr[:,0].min()>1.:empty.append(f)
    print('Inspection camera minimum margin before exit (frame 1-385):',round(margin[0],5),'at',margin[1])
    print('Whole product beyond right edge:',empty)
    assert margin[0]>.017 and empty and empty[-1]==432
    assert len(B.data.cameras)==1 and len(B.data.scenes)==1
    assert not B.utils.blend_paths(absolute=False,packed=False,local=False)
    print("PASS: one moving camera, 432 frames, shared mechanical action. No external media.")

def main(dest):
    assert Path(B.data.filepath).name=='BA041.blend' and dest!=Path(B.data.filepath)
    assert not dest.exists()
    sc=B.data.scenes['01_Fold'];B.context.window.scene=sc
    for s in list(B.data.scenes):
        if s!=sc:B.data.scenes.remove(s)
    for cam in list(B.data.cameras):B.data.cameras.remove(cam,do_unlink=True)
    sc.timeline_markers.clear()
    sc.name='Inspection';sc.frame_start=1;sc.frame_end=432
    sc['title']='One take / mechanical inspection'
    sc['shot_start']=1;sc['shot_end']=432
    sc['description']='Continuous technical view, not an additional shot in the edit'
    studio.RANGES[3]=('Inspection',1,432);studio.KEYS[3]=KEYS
    studio.make_cam(sc,3)
    sc.render.filepath='//review_frames/BA041_'
    sc.render.motion_blur_shutter=.27
    B.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    for text in list(B.data.texts):
        if 'BA-041' in text.name:B.data.texts.remove(text)
    notes=B.data.texts.new('READ ME | one take')
    notes.write('Uninterrupted technical inspection view. One camera, frames 1 to 432, the same animated assembly as the four-shot master. No extra shot in the commercial edit.\n')
    sc.frame_set(1);B.context.view_layer.update()
    audit(sc)
    sc.frame_set(1)
    B.context.preferences.filepaths.save_version=0
    dest.parent.mkdir(exist_ok=True,parents=True)
    B.ops.wm.save_as_mainfile(filepath=str(dest),compress=False,relative_remap=False)
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
