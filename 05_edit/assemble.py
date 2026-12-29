"""Conform the four unmodified RGB sequences to the VSE cut and mix in the project WAV.
From project root: python 05_edit/assemble.py --output ../BA041_new
Requires ffmpeg and ffprobe on PATH. Only the Python standard library is used here.
"""
import argparse
from pathlib import Path
import json, subprocess, wave, shlex, hashlib

SHOTS=[('01_Fold',1,120),('02_Rise',121,240),('03_Lock',241,288),('04_Run',289,432)]
WAVE=Path('06_audio/BA041_foley.wav')
FPS=24

def frame_file(i):
    name=next(n for n,a,b in SHOTS if a<=i<=b)
    return Path('04_render')/name/('BA041_%04d.png'%i)

def run(cmd):
    print(shlex.join(list(map(str,cmd))),flush=True)
    ret=subprocess.run(cmd,check=True,capture_output=True,text=True,encoding='utf-8')
    print(ret.stdout.strip(),flush=True)
    return ret.stdout

def encode(path,start,stop,master):
    width,height=(1920,1080) if master else (960,540)
    assert not path.exists(), 'Choose a fresh output directory: '+str(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial.mp4')
    # PNG is full-range RGB in display space. Only scale once, then form limited-range Rec.709 YUV.
    filt=f'scale={width}:{height}:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p'
    options=(['-crf','14','-preset','slow','-force_key_frames','0,5,10,12']
             if master else ['-crf','22','-preset','medium','-maxrate','1400k','-bufsize','2400k'])
    cmd=['ffmpeg','-nostdin','-n','-v','error','-f','image2pipe','-framerate','24','-c:v','png',
         '-threads','3','-i','pipe:0','-ss',str((start-1)//24),'-t',str((stop-start+1)//24),'-i',str(WAVE),
         '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-vf',filt,'-c:v','libx264','-threads:v','5',
         '-profile:v','high','-g','48','-pix_fmt','yuv420p','-color_range','tv','-color_primaries','bt709',
         '-color_trc','bt709','-colorspace','bt709',*options,'-c:a','aac','-ar','48000','-ac','2',
         '-b:a','256k' if master else '128k','-movflags','+faststart','-metadata','title=BA-041 / '+path.stem,str(tmp)]
    print('Frames %04d-%04d in numerical order, via standard input.'%(start,stop),flush=True)
    print(shlex.join(cmd),flush=True)
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(start,stop+1):
            proc.stdin.write(frame_file(i).read_bytes())
    finally:
        proc.stdin.close()
        rc=proc.wait()
    if rc!=0: raise RuntimeError('Encoder exit '+str(rc))
    raw=run(['ffprobe','-v','error','-count_frames','-show_entries',
        'stream=codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels,pix_fmt,duration:format=duration,size',
        '-of','json',str(tmp)])
    result=json.loads(raw)
    v,a=result['streams']
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert (v['width'],v['height'],v['r_frame_rate'])==(width,height,'24/1')
    assert int(v['nb_read_frames'])==stop-start+1
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
    for s in [a,v,result['format']]:
        assert abs(float(s['duration'])-(stop-start+1)/FPS)<.0001
    assert tmp.stat().st_size<100*1024*1024
    tmp.rename(path)
    print('Wrote',path.as_posix(),hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--only',choices=['all','master','01_Fold','02_Rise','03_Lock','04_Run','samples'],default='all')
    args=ap.parse_args()
    with wave.open(str(WAVE),'rb') as wf:
        assert wf.getparams()[:4]==(2,3,48000,864000)
    print('BA-041 / 01_Fold 1-120 | 02_Rise 121-240 | 03_Lock 241-288 | 04_Run 289-432 | 24 fps')
    if args.only in ('all','master'):
        encode(args.output/'07_output/BA041_Fold_Release.mp4',1,432,True)
    for name,a,b in SHOTS:
        if args.only in ('all','samples',name):
            encode(args.output/'08_preview/shots'/(name+'.mp4'),a,b,False)

if __name__=='__main__':main()
