"""Layout the contact sheets from the rendered frames. All marks are drawn as paths.
Usage from project root: python 08_preview/checks/sheets.py --output ../sheets
"""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,cv2
cv2.setNumThreads(2)
SHOTS=[('01_Fold',1,60,120),('02_Rise',121,180,240),('03_Lock',241,264,288),('04_Run',289,360,432)]
# Single-stroke block lettering. Each digit pair is a point in a 4 x 6 cell.
FONT={
'A':'060110304146 0343','B':'0600304142330344453606','C':'4130100105163645',
'D':'06002041452606','E':'40000646 0333','F':'400006 0333','G':'41301001051636454323',
'H':'0006 0343 4046','I':'0040 2026 0646','J':'4045361605','K':'0006 400446',
'L':'000646','M':'0600234046','N':'06004640','O':'103041453616050110',
'P':'06003041423303','Q':'103041453616050110 2446','R':'06003041423303 2346',
'S':'403010010213334445361606','T':'0040 2026','U':'000516364540','V':'002640',
'W':'0005234540','X':'0046 4006','Y':'002340 2326','Z':'00400646',
'0':'103041453616050110 0541','1':'022026 0646','2':'011030414223054645',
'3':'003041423323 3344453606','4':'400444 3436','5':'4000033344453606',
'6':'4030100105163645443303','7':'004026','8':'133342413010010213041536454433',
'9':'06453641401001021343','-':'0343','/':'4006','+':'0343 2125','.':'2526',':':'2122 2425',' ':''
}
FONT.update({'B':'06003041423303 3344453606','K':'0006 4004 1346',
             '2':'0110304142230646','4':'300444 3036','8':'13334241301001021304051636454433',
             '9':'4333130201103041453606','S':'403010010213334445361606'})
BG='#101820';PAPER='#f2f5f6';LIGHT='#adbecb';SIGNAL='#ff743f';RULE='#33434f'
def width(t,h):return int(h*(len(t)-.33))
def label(dst,xy,t,h,c=PAPER,align='left'):
    k=4
    size=(int(h*(len(t)+.21)),int(h*1.42))
    card=Image.new('RGBA',(size[0]*k,size[1]*k));d=ImageDraw.Draw(card)
    z=h*k/6;lw=max(3,round(h*.118*k))
    for i,g in enumerate(t):
        for path in FONT[g].split():
            pts=[(round((i*6+int(path[p])+.52)*z),round((int(path[p+1])+.69)*z)) for p in range(0,len(path),2)]
            d.line(pts,fill=c,width=lw,joint='curve')
            r=lw//2
            for x,y in pts:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    card=card.resize(size,Image.Resampling.LANCZOS)
    x,y=xy
    if align=='right':x-=width(t,h)+int(h*.2)
    dst.paste(card,(x,y),card)
def masthead(im,title,note):
    d=ImageDraw.Draw(im)
    for x in (50,68,86):d.polygon([(x,74),(x+9,74),(x+22,44),(x+13,44)],fill=SIGNAL)
    label(im,(130,38),'BA-041',33,PAPER)
    label(im,(363,48),'/   '+title,19,LIGHT)
    label(im,(im.width-46,51),note,15,PAPER,'right')
    d.line((48,106,im.width-48,106),fill=RULE,width=2)
def tail(im,copy):
    d=ImageDraw.Draw(im);y=im.height-81
    d.line((48,y,im.width-48,y),fill=RULE,width=2)
    label(im,(48,y+25),'RAILFRAME / STUDIO',14,LIGHT)
    label(im,(im.width-48,y+25),copy,14,LIGHT,'right')
def thumb(path,size):
    with Image.open(path) as im:return im.convert('RGB').resize(size,Image.Resampling.LANCZOS)
def out(im,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path,quality=94,subsampling=0,optimize=True)
    print(path.as_posix(),im.size)
def still(name,f):return Path('04_render')/name/('BA041_%04d.png'%f)
def contact(rows,filename):
    w,h,step=592,333,411
    im=Image.new('RGB',(1904,124+len(rows)*step+90),BG)
    masthead(im,'FOLD + RELEASE','FIRST  /  MID  /  LAST     24 FPS')
    for rn,(name,*frames) in enumerate(rows):
        y=127+rn*step
        label(im,(48,y+6),name[:2]+'  /  '+name[3:].upper(),18,SIGNAL)
        for idx,f in enumerate(frames):
            x=48+(w+16)*idx
            label(im,(x+w,y+8),'F %04d'%f,15,LIGHT,'right')
            im.paste(thumb(still(name,f),(w,h)),(x,y+45))
    tail(im,'1920 X 1080  /  PNG 16  /  24 FPS')
    out(im,filename)
def pairs(dest,firstcut):
    w,h,step=800,450,528
    im=Image.new('RGB',(1712,124+4*step+90),BG)
    masthead(im,'VERSION CHECK' if firstcut else 'RENDER CHECK','SAME FRAME  /  24 FPS')
    if firstcut:
        cap=cv2.VideoCapture('08_preview/BA041_Review_v1.mp4')
        assert cap.isOpened()
    for rn,(name,a,mid,b) in enumerate(SHOTS):
        y=127+rn*step
        label(im,(48,y+6),'%s / F %04d'%(name[:2],mid),18,SIGNAL)
        label(im,(48+w,y+8),'V1 REVIEW' if firstcut else 'MASTER',15,LIGHT,'right')
        label(im,(im.width-48,y+8),'FINAL' if firstcut else 'REOPEN + RENDER',15,LIGHT,'right')
        right=thumb(still(name,mid),(w,h))
        if firstcut:
            cap.set(cv2.CAP_PROP_POS_FRAMES,mid-1)
            good,data=cap.read()
            assert good and abs(cap.get(cv2.CAP_PROP_POS_FRAMES)-mid)<.1
            left=Image.fromarray(data[:,:,::-1]).resize((w,h),Image.Resampling.LANCZOS)
        else:
            left=right
            right=thumb(Path('08_preview/rerender')/('BA041_%04d.png'%mid),(w,h))
        im.paste(left,(48,y+45));im.paste(right,(48+w+16,y+45))
    if firstcut:cap.release()
    tail(im,'768 X 432  /  1920 X 1080' if firstcut else 'BLENDER 5.2.3  /  CYCLES')
    out(im,dest/('Versions.jpg' if firstcut else 'Rerender.jpg'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--shot',type=int,choices=[1,2,3,4])
    opts=p.parse_args()
    for nr,row in enumerate(SHOTS,1):
        if opts.shot and nr!=opts.shot:continue
        contact([row],opts.output/'contacts'/(row[0]+'.jpg'))
    if not opts.shot:
        contact(SHOTS,opts.output/'ContactSheet.jpg')
        pairs(opts.output,False);pairs(opts.output,True)
