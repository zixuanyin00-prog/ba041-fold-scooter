"""Verify actual 16-bit frames, the edit, the clips and the render comparisons.
Run from the project root with Python 3, NumPy, Pillow, OpenCV and FFmpeg.
Use --timeline-dir for the decoded Blender VSE samples from check_edit.py.
"""
import argparse,csv,hashlib,io,json,math,shlex,subprocess,sys,wave
from pathlib import Path
import cv2,numpy as np
from PIL import Image, __version__ as PIL_VERSION
cv2.setNumThreads(2)
SHOTS=[('01_Fold',1,60,120),('02_Rise',121,180,240),('03_Lock',241,264,288),('04_Run',289,360,432)]
C=Path('08_preview');W=Path('06_audio/BA041_foley.wav')
MASTER=Path('07_output/BA041_Fold_Release.mp4')

def run(c):
    print('$',shlex.join([str(x) for x in c]),flush=True)
    x=subprocess.run(c,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    print(x.stdout.rstrip() if x.stdout else '(empty stdout/stderr)',flush=True)
    print('exit',x.returncode,flush=True)
    x.check_returncode()
    return x.stdout

def probe(path,n,res):
    js=run(['ffprobe','-v','error','-count_frames','-show_entries',
        'stream=codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt,color_space,channels,sample_rate,duration:format=duration,size',
        '-of','compact',path])
    streams=[]
    for row in js.splitlines():
        if row.startswith(('stream|','format|')):
            streams.append(dict(pair.split('=',1) for pair in row.split('|')[1:]))
    v,a,f=streams
    assert (int(v['nb_read_frames']),int(v['width']),int(v['height']))==(n,*res)
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='24/1'
    assert v['color_space']=='bt709'
    assert a['codec_name']=='aac' and int(a['channels'])==2 and int(a['sample_rate'])==48000
    for x in (v,a,f):assert abs(float(x['duration'])-n/24)<.0001
    assert int(f['size'])==path.stat().st_size
    run(['ffmpeg','-v','error','-xerror','-threads','3','-i',path,'-f','null','-'])

def snd():
    with wave.open(str(W),'rb') as wf:
        assert wf.getparams()[:4]==(2,3,48000,864000)
        data=np.frombuffer(wf.readframes(864000),np.uint8).reshape(-1,3).astype(np.int32)
        i=data[:,0]+256*data[:,1]+65536*data[:,2]
        pcm=(((i+8388608)%16777216)-8388608).astype(np.float32).reshape(-1,2)/8388608.
    assert (np.abs(pcm).max()<1.) and (np.abs(pcm).max()>.25)
    cmd=['ffmpeg','-v','error','-i',str(MASTER),'-map','0:a:0','-t','18','-f','f32le','-']
    print('$',shlex.join(cmd),'(PCM captured for comparison)')
    a=np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,2)
    assert a.shape==pcm.shape
    coef=[round(float(np.corrcoef(a[:,j],pcm[:,j])[0,1]),6) for j in range(2)]
    assert min(coef)>.97
    print('WAV: 48000 Hz x 24 bit x 2 channels x 864000 samples/channel. Peak %.3f dBFS.'%(20*math.log10(float(np.max(np.abs(pcm))))))
    print('Source vs decoded AAC, zero-lag correlation by channel:',coef)
def compare(u,v):
    assert u.dtype==v.dtype==np.uint16 and u.shape==v.shape==(1080,1920,3)
    x=cv2.absdiff(u,v)
    mae=float(np.mean(x))
    mse=float(np.mean(x.astype(np.float32)**2))
    return round(mae/257,6),round(math.sqrt(mse)/257,6),int(x.max()),round(10*math.log10(65535.**2/max(mse,1.e-15)),3)

def source(name,i,depth):
    p=Path('04_render')/name/('BA041_%04d.png'%i)
    raw=p.read_bytes()
    assert raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[24:26]==bytes((16,2))
    im=Image.open(io.BytesIO(raw))
    assert im.size==(1920,1080) and im.mode=='RGB' and 'File' not in im.info
    assert im.info['Scene']==name and int(im.info['Frame'])==i
    assert int(im.info['cycles.ViewLayer.samples'])==depth
    im.verify()
    u=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_UNCHANGED)
    assert u.shape==(1080,1920,3) and u.dtype==np.uint16
    assert (u.min()<u.max()) and (u[::16,::16,:]%257).any()
    return u,hashlib.sha256(u).hexdigest()

def audit(args):
    print('Python',sys.version.split()[0],'NumPy',np.__version__,'OpenCV',cv2.__version__,'Pillow',PIL_VERSION,flush=True)
    for tool in ('ffmpeg','ffprobe'):
        print('$',tool,'-version (first line)')
        print(subprocess.check_output([tool,'-version']).decode().splitlines()[0])
    tab=list(csv.DictReader(Path('shotlist.csv').open(encoding='utf-8-sig')))
    assert len(tab)==4
    rows=[];seen=set()
    selected=SHOTS if not args.shot else [SHOTS[args.shot-1]]
    dec=None
    if not args.shot:
        probe(MASTER,432,(1920,1080))
        probe(C/'BA041_Review_v1.mp4',432,(768,432))
        probe(C/'inspection/BA041_OneTake.mp4',432,(960,540))
        snd()
        assert {x.name for x in Path('04_render').iterdir()}=={s[0] for s in SHOTS}
        decode=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(MASTER),'-map','0:v:0',
                '-vf','scale=in_range=tv:out_range=full:in_color_matrix=bt709,format=bgr24','-threads','2','-f','rawvideo','-']
        print('$',shlex.join(decode),'(raw frames captured for comparison)',flush=True)
        dec=subprocess.Popen(decode,stdout=subprocess.PIPE)
    try:
        for name,a,m,b in selected:
            seq=Path('04_render')/name
            item=next(i for i in tab if i['scene']==name)
            assert [int(item[k]) for k in ('first','middle','last','frames','seconds')]==[a,m,b,b-a+1,(b-a+1)//24]
            assert sorted(p.name for p in seq.iterdir())==['BA041_%04d.png'%i for i in range(a,b+1)],name
            probe(C/'shots'/(name+'.mp4'),b-a+1,(960,540))
            for i in range(a,b+1):
                im,h=source(name,i,72 if name=='03_Lock' else 48)
                assert h not in seen,(name,i,'duplicate pixels')
                seen.add(h)
                if i==m:
                    fresh=cv2.imread(str(C/'rerender'/('BA041_%04d.png'%m)),cv2.IMREAD_UNCHANGED)
                    comparison=compare(im,fresh)
                    print('REOPEN',name,m,'MAE8 %.6f RMSE8 %.6f MAX16 %d PSNR_dB %.3f'%comparison,flush=True)
                    assert comparison[1]<1.
                if args.timeline_dir and i in [a,m,b]:
                    vse=cv2.imread(str(args.timeline_dir/('VSE_%04d.png'%i)),cv2.IMREAD_UNCHANGED)
                    cmp=compare(im,vse)
                    print('TIMELINE',name,i,'MAE8 %.6f RMSE8 %.6f MAX16 %d PSNR_dB %.3f'%cmp,flush=True)
                    assert cmp[1]<1.5
                mse='';psnr=''
                if dec:
                    raw=dec.stdout.read(1920*1080*3)
                    assert len(raw)==1920*1080*3
                    unpacked=np.frombuffer(raw,np.uint8).reshape((1080,1920,3))
                    u=cv2.convertScaleAbs(im,alpha=1/257.)
                    psnr=round(float(cv2.PSNR(u,unpacked)),4)
                    mse=round(float(cv2.absdiff(u,unpacked).mean()),5)
                    assert psnr>=27. and mse<5,(name,i,psnr,mse)
                rows.append((i,name,h,mse,psnr))
            print('OK',name,'first',a,'last',b,'count',b-a+1,'1920x1080 RGB16, CRC and decoded pixels checked.',flush=True)
        if dec:
            assert dec.stdout.read(1)==b'' and dec.wait()==0
            assert len(rows)==len(seen)==432
            print('All 432 decoded master frames compared to PNGs. Minimum PSNR %.3f dB. Maximum frame MAE %.4f / 255.'%
                (min(t[4] for t in rows),max(t[3] for t in rows)))
    finally:
        if dec and dec.poll() is None:
            dec.stdout.close();dec.terminate();dec.wait()
    if args.table:
        with args.table.open('w',newline='',encoding='utf8') as f:
            w=csv.writer(f);w.writerow(('frame','scene','decoded_bgr16_le_sha256','master_mae8','master_psnr_db'));w.writerows(rows)
    print('PASS:',len(rows),'unique source frames. No gaps, duplicates or unexpected filenames.')
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--timeline-dir',type=Path)
    cmd.add_argument('--table',type=Path)
    cmd.add_argument('--shot',type=int,choices=(1,2,3,4))
    audit(cmd.parse_args())
