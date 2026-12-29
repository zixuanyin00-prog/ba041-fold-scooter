"""Batch render any global frame range and resume validated images."""
from pathlib import Path
import bpy as B, sys, argparse,time
def devices(mode):
    if mode=='CPU':return 'CPU'
    pr=B.context.preferences.addons['cycles'].preferences
    for engine in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=engine;pr.get_devices()
            for d in pr.devices:d.use=d.type==engine
            if any(d.use for d in pr.devices):
                print("DEVICE",[(d.name,d.type) for d in pr.devices if d.use],flush=True)
                return 'GPU'
        except Exception as e:print(engine,str(e),flush=True)
    return 'CPU'

def parse_frames(seq):
    for block in seq.split(','):
        nums=[int(t) for t in block.split('-')]
        if len(nums)==1:yield nums[0]
        else:yield from range(nums[0],nums[1]+1,nums[2] if len(nums)==3 else 1)
def render_selected(where,seq,pct,spp,final,mode):
    chosen=devices(mode)
    scenes=sorted(B.data.scenes,key=lambda s:s.frame_start)
    ticks=time.perf_counter()
    for s in scenes:
        s.cycles.device=chosen
        if pct:s.render.resolution_percentage=pct
        if spp:
            s.cycles.samples=spp
            s.cycles.adaptive_min_samples=min(4,spp)
        if not final:
            s.cycles.denoiser='OPTIX' if chosen=='GPU' else 'OPENIMAGEDENOISE'
            s.render.image_settings.color_depth='8'
            s.render.use_motion_blur=False
            s.render.image_settings.compression=18
    for frame in parse_frames(seq):
        s=next(s for s in scenes if s.frame_start<=frame<=s.frame_end)
        f=where/s.name/('BA041_%04d.png'%frame) if final else where/('%04d.png'%frame)
        if f.is_file() and f.stat().st_size>1000:continue
        f.parent.mkdir(parents=True,exist_ok=True)
        t=time.perf_counter()
        B.context.window.scene=s
        s.frame_set(frame)
        s.render.filepath=str(f)
        B.ops.render.render(write_still=True,scene=s.name)
        print("RENDERED",frame,s.name,round(time.perf_counter()-t,2),'wall',round(time.perf_counter()-ticks,1),f.stat().st_size,flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True);ap.add_argument('--frames',default="1-432")
    ap.add_argument('--percent',type=int,default=0);ap.add_argument('--spp',type=int,default=0)
    ap.add_argument('--preview',action='store_true');ap.add_argument('--device',default='GPU')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    render_selected(Path(a.out).resolve(),a.frames,a.percent,a.spp,not a.preview,a.device)
