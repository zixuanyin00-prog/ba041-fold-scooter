"""Offline integrity and inventory check. Python 3.10+, standard library only.
From the root of a complete BA041-FINAL-01 checkout run python 08_preview/checks/verify.py.
"""
from pathlib import Path, PurePosixPath
import csv, hashlib, json, struct, sys, wave
root=Path.cwd().resolve()
record=json.loads((root/'manifest.json').read_text(encoding='utf8'))
def require(test, description):
    if not test:raise SystemExit('FAIL: '+description)
def digest(path):
    x=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):x.update(chunk)
    return x.hexdigest()
def verify():
    print('BA-041 / offline verification / Python',sys.version.split()[0])
    require(record['version']=='BA041-FINAL-01','manifest revision')
    files=record['files']
    ids=set()
    total=0
    for r in files:
        key=r['path'];rel=PurePosixPath(key)
        require(not rel.is_absolute() and '..' not in rel.parts and key not in ids and '\\' not in key, 'invalid or duplicate path')
        ids.add(key)
        p=(root/rel).resolve()
        require(p.is_relative_to(root) and p.is_file(),key+' missing')
        require(r['bytes']==p.stat().st_size and digest(p)==r['sha256'],key+' content')
        total+=p.stat().st_size
    require(total==record['payload_bytes'] and len(ids)==record['payload_files'],'file count or size')
    print('PASS: %d listed files, %d bytes, all SHA-256 values matched.'%(len(ids),total))
    inventory={p.relative_to(root).as_posix() for p in root.rglob('*') if
               not set(p.relative_to(root).parts).intersection({'.git','__pycache__'}) and p.is_file() and
               p.name not in ('Thumbs.db','.DS_Store','desktop.ini')}
    additional=inventory-ids-{'manifest.json'}
    if additional:print('Additional local files not in this delivery:',len(additional))
    require({'01_project/BA041.blend','05_edit/BA041_Edit.blend','06_audio/BA041_foley.wav',
            '07_output/BA041_Fold_Release.mp4','08_preview/ContactSheet.jpg','08_preview/Rerender.jpg',
            '08_preview/Versions.jpg','08_preview/inspection/BA041_OneTake.mp4','RIGHTS.md',
            'third_party_bom.csv','shotlist.csv','03_cache/motion.csv'}<=ids,'required assets')
    for fname in (record['project']['file'],record['edit']['file'],record['inspection']['project']):
        require((root/fname).read_bytes()[:7]==b'BLENDER','Blender file '+fname)
    with wave.open(str(root/record['audio']['file']),'rb') as f:
        require(f.getparams()[:4]==(2,3,48000,864000),'PCM format or sample count')
    shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf-8-sig')))
    motion=list(csv.DictReader((root/'03_cache/motion.csv').open(encoding='utf-8-sig')))
    require(len(shots)==4 and len(motion)==432,'shot or frame table length')
    require([int(m['frame']) for m in motion]==list(range(1,433)),'motion order')
    require(not list(csv.DictReader((root/'third_party_bom.csv').open(encoding='utf-8-sig'))),'third-party asset count')
    nextframe=1
    for shot in shots:
        a,m,b=[int(shot[k]) for k in ('first','middle','last')]
        scene=shot['scene']
        require(a==nextframe and b>=a and m==(a+b)//2 and int(shot['frames'])==b-a+1,'shot bounds')
        for i in range(a,b+1):
            require(motion[i-1]['scene']==scene,'motion scene '+str(i))
            p=shot['sequence']%i
            require(p in ids and p=='04_render/'+scene+'/BA041_%04d.png'%i,'frame '+str(i))
            with (root/p).open('rb') as f:head=f.read(26)
            require(head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',head[16:])==(1920,1080,16,2),'PNG format '+p)
        require(shot['proxy'] in ids and shot['recheck'] in ids and '08_preview/contacts/'+scene+'.jpg' in ids,'preview '+scene)
        print('PASS:',scene,'f%d-%d | %d RGB16 PNG | contact sheet, proxy and rerender'%(a,b,b-a+1))
        nextframe=b+1
    require(nextframe==433 and len([s for s in ids if s.startswith('04_render/') and s.endswith('.png')])==432,'total')
    print('PASS: 432 frames / 24 fps = 18.000 s. No missing or altered listed files.')
if __name__=='__main__':verify()
