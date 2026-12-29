"""Run in Blender 5.2.3, not system Python. No external assets or add-ons."""
import bpy as B, sys, os, time, argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from parts import Build
from finish import palette,color
from motion import vehicle,RANGES
from studio import studio, make_cam
from render import devices, render_selected

def prepare(s,idx,world):
    name,start,end=RANGES[idx]
    s.name=name;s.world=world
    s.unit_settings.system="METRIC"
    s.frame_start=start;s.frame_end=end
    r=s.render;r.engine="CYCLES"
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.fps=24;r.fps_base=1.
    r.film_transparent=False;r.use_file_extension=True
    # Keep frame and shot metadata but no absolute working directory.
    r.use_stamp_filename=False;r.use_stamp_date=False;r.use_stamp_render_time=False
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="16";r.image_settings.compression=45
    r.filepath="//../04_render/"+name+"/BA041_"
    r.use_persistent_data=True
    r.use_motion_blur=True;r.motion_blur_shutter=(.29,.26,.20,.38)[idx]
    r.dither_intensity=0
    s.cycles.samples=48 if idx!=2 else 72;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.015
    s.cycles.adaptive_min_samples=8;s.cycles.max_bounces=5
    s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.sample_clamp_indirect=3.2
    s.cycles.use_denoising=True;s.cycles.denoiser="OPENIMAGEDENOISE"
    s.cycles.denoising_use_gpu=True;s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.use_animated_seed=False;s.cycles.seed=101
    s.cycles.device='CPU'
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast"
    s.view_settings.exposure=-.36
    s['shot_start']=start;s['shot_end']=end
    s['title']=['Fold','Rise','Interlock','Departure'][idx]
    s['description']="BA-041   /   24 fps   /   1920 x 1080   /   all assets local"
    make_cam(s,idx)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--dst',required=True)
    parser.add_argument('--test')
    parser.add_argument('--frames',default='')
    parser.add_argument('--percent',type=int,default=45)
    parser.add_argument('--spp',type=int,default=8)
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    B.ops.wm.read_factory_settings(use_empty=True)
    B.context.preferences.filepaths.save_version=0
    s=B.context.scene
    m=Build(s);p=palette()
    product=vehicle(m,p);stage=studio(m,p)
    world=B.data.worlds.new("Skylight • neutral")
    world.color=(.115,.135,.169)
    for i,(name,first,last) in enumerate(RANGES):
        sc=s if i==0 else B.data.scenes.new(name)
        if i>0:
            for c in (product,stage):sc.collection.children.link(c)
        prepare(sc,i,world)
    s.frame_set(1)
    doc=B.data.texts.new("README — BA-041")
    doc.write("BA-041  |  FOLD / RELEASE\nNative 5.2.3 LTS project. Four linked scenes, global frames 1-432 at 24 fps.\nUse the top scene selector, then Numpad 0 and Home. Toggle overlays to inspect the control rig.\nTravel X drives both wheels via baked editable rotation keys. Mast and release rotate about Y.\nRender settings use Cycles. CPU is saved for portability. To use a compatible GPU choose GPU Compute.\nThe render paths are relative to 01_project. No simulation plug-ins or linked libraries.\n")
    print("SCENE",len(B.data.objects),"objects",len(B.data.materials),"surfaces",len(B.data.scenes),"shots",flush=True)
    dst=Path(a.dst).resolve();dst.parent.mkdir(parents=True,exist_ok=True)
    B.ops.wm.save_as_mainfile(filepath=str(dst),compress=False,relative_remap=False)
    if a.test:
        render_selected(Path(a.test).resolve(),a.frames,a.percent,a.spp,False,"GPU")
if __name__=='__main__':main()
