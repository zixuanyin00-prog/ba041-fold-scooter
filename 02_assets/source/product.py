"""BA-041 / single unbranded electric scooter, component-level model."""
from parts import *
from math import degrees
FRONT=.451
REAR=-.451
RAD=.100
PIVOT=(.358,0,.252)
LATCH=(.397,-.059,.216)
HEAD=.812
RAKE=8.0

def bolt(m,pt,r,metal,slot,side=-1,axis=Y):
    m.cyl("Screw • satin cap",pt,r,r*.36,metal,axis,r*.1,28)
    m.cyl("Screw • hex drive",V(pt)+V(axis)*r*side*.18,r*.53,r*.04,slot,axis,r*.006,6)
def pair(m,name,outline,inner,outer,mat,bev):
    for j in (-1,1):
        m.profile(name,outline,*sorted((j*inner,j*outer)),mat,bev)

def tyre(m,p):
    # Continuous rounded casing. Directional tread ribs follow the toroidal section.
    half=[(0,.0987),(.007,.0984),(.013,.09725),(.017,.0953),(.020,.0922),(.0225,.088),(.02385,.083),(.024,.078),(.0236,.0735),(.021,.069),(.0185,.066)]
    m.spin("Tyre • pneumatic casing",BASE,[(-u,r) for u,r in half[1:][::-1]]+half,p['rubber'],n=160)
    # A continuous central land defines the exact rolling radius, independently of the 56 grooves.
    m.spin("Tyre • continuous centre land",BASE,[(-.00165,.0980),(-.00154,.09952),(-.0012,.09991),(-.00074,.100),(.00074,.100),(.00120,.09991),(.00154,.09952),(.00165,.0980)],p["tread"],n=384)
    vs=[];fs=[]
    for j in range(56):
        for side in (-1,1):
            a=j*T/56+(side>0)*.001
            offset=len(vs);K=7
            for k in range(K):
                y,r=half[k]
                # slightly opened centre rib and swept edge
                sweep=(k/6)**1.25*.112
                for h in [-.00085,.0013*(1-.5*(k/6)**2)]:
                    for arc in (.008,.104):
                        ang=a+arc+sweep
                        vs.append(((r+h)*cos(ang),(y+.00035)*side,(r+h)*sin(ang)))
            for k in range(K-1):
                i=offset+k*4
                fs.extend([(i+2,i+3,i+7,i+6),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3),(i,i+4,i+5,i+1)])
            i=offset+(K-1)*4
            fs.extend([(offset,offset+1,offset+3,offset+2),(i,i+2,i+3,i+1)])
            if side==1:
                for l in range(len(fs)-26,len(fs)):fs[l]=fs[l][::-1]
    tread=m.part("Tyre • 112 swept tread blocks",vs,fs,p['tread'],bev=.00022,segments=2)
    # close shells face outward
    import bmesh
    bm=bmesh.new();bm.from_mesh(tread.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(tread.data);bm.free()
    for j in (-1,1):
        for R in [.073,.075,.084]:
            m.ring("Sidewall • bead",(0,j*(.0237 if R<.083 else .02365),0),R,.00049,p['tread'],n=112,k=6)
        for i in range(4):
            start=i*90+13
            m.arc("Moulded witness", (0,j*.024,0),.0812,.0789,.00052,start,start+12,p['grip'],.00013,10)
        m.ring("Rim • polish lip",(0,j*.0234,0),.06695,.00082,p['cut'])
        m.ring("Rim • safety pinstripe",(0,j*.0232,0),.0644,.00077,p['orange'])
    m.band("Wheel • cast rim",BASE,.0708,.061,.0458,p['alloy'],n=112,ch=.0012)
    m.band("Rim • shoulder",BASE,.0618,.0585,.041,p['dark'],n=96)

def wheel(m,p,front):
    tyre(m,p)
    m.cyl("Wheel • hub barrel",BASE,.027 if front else .050,.044,p['alloy'],bev=.0022,n=72)
    if not front:
        m.cyl("Rear • motor envelope",BASE,.049,.048,p['dark'],bev=.002,n=96)
        for j in (-1,1):
            m.cyl("Rear • motor face",(0,j*.024,0),.044,.002,p['alloy'],bev=.0006,n=88)
            m.ring("Rear • motor endbell",(0,j*.0254,0),.039,.00064,p['cut'])
            m.ring("Rear • recessed line",(0,j*.0253,0),.031,.00077,p['black'])
            for k in range(8):
                a=T*k/8
                bolt(m,(.034*cos(a),j*.0253,.034*sin(a)),.00195,p['metal'],p['black'],j)
    # Directional cast webs are continuous from hub to rim.
    for j in range(7 if front else 14):
        a=T*j/(7 if front else 14)
        spine=[(.020,-.008),(.034,-.006),(.058,.001),(.063,.008),(.062,.015),(.052,.010),(.033,.005),(.021,.006)] if front else [(.045,-.006),(.063,-.002),(.064,.006),(.047,.003)]
        m.profile("Wheel • swept spoke",spine,-.014,.014,p['alloy'],.0016,rot=(0,a,0))
        if front:
            m.profile("Web • machine face",[(.029,-.0028),(.050,.0016),(.058,.0054),(.057,.0076),(.049,.005),(.028,.001)],-.0145,-.0138,p['metal'],.00023,rot=(0,a,0))
    m.cyl("Wheel • bearing",BASE,.018,.062,p['dark'],bev=.0016)
    if front:
        y=-.0267
        m.band("Front • ventilated steel rotor",(0,y,0),.046,.0365,.0024,p['metal'],n=100)
        m.band("Front • road side hub",(0,y+.00045,0),.022,.008,.0024,p['alloy'])
        for k in range(6):
            a=T*k/6
            m.profile("Rotor • bridge",[(.016,-.006),(.038,-.003),(.039,.006),(.017,.004)],y-.0007,y+.00115,p['alloy'],.00045,rot=(0,a,0))
            bolt(m,(.018*cos(a),y-.0015,.018*sin(a)),.0024,p['cut'],p['black'])
        for k in range(30):
            a=T*k/30
            r=.041+(.0016 if k%2 else -.0016)
            m.cyl("Rotor • drilling", (r*cos(a),y-.00122,r*sin(a)),.00142,.00018,p['dark'],Y,.00006,14)
    # indexed inserts to make wheel spin legible
    for j in (-1,1):
        m.arc("Rim • index",(0,j*.02326,0),.068,.0632,.00062,-10,12,p['orange'],.00019,12)
        m.cyl("Valve • stem",(.046,.005*j,.030),.0028,.014,p['black'],(.8,0,.6),n=14)

def body(m,p):
    m.slab("Deck • undertray",(-.015,0,.084),(.563,.129,.034),.048,p['dark'],.006)
    m.slab("Deck • perimeter shell",(-.015,0,.110),(.628,.155,.051),.057,p['shell'],.008)
    m.slab("Deck • gasket",(-.016,0,.136),(.594,.144,.0075),.045,p['black'],.002)
    m.slab("Deck • grip bed",(-.016,0,.140),(.587,.139,.007),.044,p['grip'],.0019)
    for j in (-1,1):
        m.slab("Rail • reveal",(-.017,j*.0772,.109),(.505,.017,.0025),.008,p['dark'],.00075,"XZ")
        m.slab("Rail • safety accent",(.158,j*.0786,.109),(.115,.005,.001),.00244,p['amber'],.00025,"XZ")
        m.slab("Rail • machined edge",(-.059,j*.07848,.109),(.272,.0028,.00085),.0013,p['metal'],.00015,"XZ")
        for x in [-.244,.214]:
            bolt(m,(x,j*.0788,.109),.0033,p['metal'],p['black'],j)
        for k in range(3):
            m.slab("Deck • rear reflector",(-.205+.012*k,j*.0788,.109),(.005,.011,.00125),.0017,p['orange'],.00029,"XZ",(0,.42,0),steps=4)
    for i in range(40):
        x=-.28+.0132*i
        for sign in (1,-1):
            m.slab("Grip • diagonal fin",(x+.014,sign*.034,.1437),(.0062,.058,.0021),.0028,p['dark'],.00065,rot=(0,0,sign*.32),steps=4)
    m.slab("Deck • flush spine",(-.015,0,.144),(.531,.005,.0016),.0024,p['black'],.0004)
    # Rear stay and fender
    pair(m,"Rear • cast yoke",[(-.473,.096),(-.466,.080),(-.445,.078),(-.342,.087),(-.284,.089),(-.269,.129),(-.313,.134),(-.448,.120),(-.464,.115)],.031,.058,p['shell'],.006)
    for j in (-1,1):
        m.slab("Rear • stay inlay",(-.374,j*.0582,.106),(.097,.008,.0014),.0038,p['alloy'],.00059,"XZ",(0,-.082,0))
        m.cyl("Rear • dust cap",(REAR,j*.059,.100),.0146,.0045,p['dark'],bev=.0013)
        bolt(m,(REAR,j*.062,.100),.008,p['cut'],p['black'],j)
        m.beam("Rear • fender bracket",(-.432,j*.028,.121),(-.475,j*.026,.210),.008,.005,p['alloy'],.0017)
    m.arc("Rear • ceramic mudguard",(REAR,0,.100),.120,.109,.062,17,156,p['dark'],.0029)
    m.arc("Rear • fairing",(REAR,0,.100),.124,.1175,.057,30,148,p['shell'],.0018)
    m.arc("Tail • stop light surround",(REAR,0,.100),.1255,.114,.058,138,159,p['black'],.0026,20)
    m.arc("Tail • stop light",(REAR,0,.100),.1261,.1245,.046,143,154,p['red'],.0005,12)
    m.profile("Rear • mudguard base",[(-.353,.124),(-.332,.158),(-.286,.148),(-.268,.137),(-.275,.126)],-.029,.029,p['dark'],.004)
    # Front bridge and steering race
    m.profile("Neck • cast backbone",[(.187,.097),(.260,.087),(.287,.094),(.303,.110),(.327,.192),(.382,.202),(.392,.228),(.354,.251),(.303,.226),(.265,.163),(.219,.132)],-.042,.042,p['shell'],.009,seg=6)
    for j in (-1,1):
        m.profile("Neck • satin web",[(.251,.125),(.279,.124),(.299,.163),(.308,.199),(.290,.189)],*sorted([j*.0414,j*.0437]),p['alloy'],.0007)
        m.rod("Front • fork leg",(.444,j*.042,.099),(.405,j*.042,.230),.015,p['dark'],.0017)
        m.beam("Front • telescopic boot",(.450,j*.043,.086),(.431,j*.043,.163),.039,.027,p['alloy'],.006)
        m.beam("Front • reflector",(.445,j*.057,.117),(.435,j*.057,.150),.009,.0028,p['amber'],.00135)
        m.cyl("Fork • axle boss",(FRONT,j*.043,.100),.0177,.029,p['dark'],bev=.0023)
        bolt(m,(FRONT,j*.058,.100),.009,p['cut'],p['black'],j)
        m.rod("Axle • spacer",(.451,j*.027,.1),(.451,j*.046,.1),.012,p['metal'])
    m.block("Brake • calliper",(.412,-.029,.120),(.019,.013,.028),p["orange"],.0044,(0,.41,0))
    m.arc("Front • mudguard",(FRONT,0,.100),.112,.106,.059,49,145,p['dark'],.0018)
    m.profile("Fork • shoulder",[(.385,.224),(.409,.212),(.431,.223),(.424,.250),(.388,.261),(.357,.259),(.349,.212)],-.054,.054,p['alloy'],.006)
    m.rod("Steering • race",(.402,0,.221),(.392,0,.26),.036,p['dark'],.0022)
    m.rod("Steering • turned race",(.399,0,.24),(.398,0,.245),.0368,p['cut'],.00086)

def pivot(m,p):
    # Fixed cheeks are deep enough to contain the moving stem boss.
    px,_,pz=PIVOT
    for j in (-1,1):
        m.cyl("Hinge • fixed cheek",(px,j*.036,pz),.041,.019,p["dark"],bev=.0023,n=80)
        m.band("Hinge • bezel",(px,j*.045,pz),.035,.0246,.0035,p["alloy"])
        m.ring("Hinge • bright edge",(px,j*.047,pz),.0344,.00065,p["cut"])
        m.cyl("Hinge • inner grease seal",(px,j*.046,pz),.0254,.0023,p["black"],bev=.00055)
        m.cyl("Hinge • spindle head",(px,j*.0475,pz),.019,.0036,p["metal"],bev=.0013)
        m.cyl("Hinge • inset",(px,j*.0494,pz),.0138,.0009,p["alloy"],bev=.0003)
        bolt(m,(px,j*.0503,pz),.010,p["cut"],p["black"],j)
        # engraved arc with calibrated witness marks
        for k in range(11):
            ang=radians(98+7.5*k)
            length=.005 if k%5==0 else .0026
            m.block("Fold • index ticks",(px+.0296*cos(ang),j*.0468,pz+.0296*sin(ang)),(length,.00045,.001 if k%5==0 else .00056),p["ivory"] if k%5==0 else p["metal"],.00011,(0,-ang,0))
        for a in [39,216,273]:
            a=radians(a)
            bolt(m,(px+.0302*cos(a),j*.0469,pz+.0302*sin(a)),.003,p["metal"],p["black"],j)
    m.cyl("Hinge • through axle",PIVOT,.015,.094,p["metal"],bev=.001)
    m.profile("Hinge • catch support",[(.381,.212),(.394,.198),(.416,.218),(.417,.244),(.401,.257),(.386,.246)],-.052,.052,p["dark"],.0031)
    # Piloted carrier has a light seal and a narrow luminous slot below the pivot.
    m.slab("Pilot • cradle",(.337,-.0461,.211),(.059,.019,.012),.007,p['alloy'],.0021,"XZ",(0,.34,0))
    m.slab("Pilot • seal",(.337,-.0522,.211),(.043,.012,.0026),.0057,p['black'],.0009,"XZ",(0,.34,0))
    m.slab("Pilot • lens",(.337,-.05365,.211),(.034,.006,.0015),.0029,p['indicator'],.00056,"XZ",(0,.34,0))
    m.rod("Brake • lower cable",(.414,-.030,.134),(.399,-.026,.205),.0026,p['rubber'])
    # Vibration pads beneath the mast at maximum fold.
    m.slab("Rear • rubber rest",(-.461,0,.223),(.054,.042,.009),.009,p['dark'],.0019)
    for k in range(-2,3):
        m.block("Rear • dampers",(-.461+.008*k,0,.228),(.005,.031,.0022),p['grip'],.001)
    for j in (-1,1):
        m.cyl("Latch • cheek bushing",(.397,j*.052,.216),.0143,.010,p['alloy'],bev=.0014)

def lever(m,p):
    # All lever parts are local to an eccentric pivot. The nose swings clear of the tab first.
    m.cyl("Latch • boss",BASE,.0142,.016,p['orange'],bev=.0017)
    m.profile("Latch • release paddle",[(-.009,-.003),(-.008,.029),(-.016,.063),(-.013,.074),(-.001,.079),(.008,.072),(.014,.034),(.011,.003)],-.008,.006,p['orange'],.0031,seg=6)
    m.slab("Latch • pad",(-.001,-.008,.053),(.016,.033,.0028),.006,p["dark"],.0011,"XZ",(0,-.18,0))
    for k in range(5):
        m.block("Latch • thumb grooves",(-.002+.0009*(2-k),-.00963,.044+.0047*k),(.011,.001,.00145),p["grip"],.00038,(0,-.18,0))
    m.band("Latch • seat",(0,-.0087,0),.009,.005,.0014,p['alloy'])
    bolt(m,(0,-.0094,0),.0058,p['cut'],p['black'])
    m.block("Latch • nose",(-.013,.0125,.076),(.012,.017,.010),p["orange"],.0027)
    m.slab("Latch • face line",(.001,-.0079,.021),(.012,.0022,.00075),.0009,p["amber"],.00018,"XZ")
def mast(m,p):
    # Index on the coaxial spindle follows the folding angle.
    m.cyl("Hinge • rotor cap",(0,-.053,0),.012,.0032,p["alloy"],bev=.001)
    bolt(m,(0,-.055,0),.0078,p["cut"],p["black"])
    m.profile("Fold • moving needle",[(-.0035,.009),(0,.024),(.0035,.009)],-.055,-.052,p['orange'],.00052)
    m.cyl("Mast • knuckle",BASE,.0335,.052,p['alloy'],bev=.0026,n=72)
    m.profile("Mast • clevis",[(-.032,0),(.031,0),(.037,.036),(.024,.111),(-.026,.111),(-.034,.037)],-.0256,.0256,p['dark'],.0042)
    m.beam("Catch • return",(.029,-.033,.043),(.036,-.033,.034),.012,.009,p['alloy'],.0017)
    m.slab("Mast • strike plate",(.028,-.031,.051),(.027,.032,.012),.005,p['metal'],.0016,"XZ")
    m.slab("Mast • mortise",(.030,-.037,.045),(.016,.013,.0016),.003,p['black'],.00052,"XZ")
    m.cyl("Mast • lower collar",(0,0,.096),.0325,.026,p["alloy"],Z,.0023,80)
    m.cyl("Mast • accent collar",(0,0,.109),.0316,.0045,p["orange"],Z,.001,80)
    m.cyl("Mast • gasket",(0,0,.113),.0308,.004,p["black"],Z,.0007)
    # Section is a rounded square tube, not an extruded texture.
    m.slab("Mast • pearl spar",(0,0,.442),(.046,.048,.676),.0165,p["shell"],.0018,steps=12)
    m.slab("Mast • hidden loom",(-.023,0,.429),(.014,.601,.0032),.006,p['dark'],.0013,"YZ")
    for j in (-1,1):
        m.slab("Mast • satin groove",(0,j*.024,.449),(.004,.559,.00082),.0019,p['metal'],.00019,"XZ")
        for k in range(3):
            m.slab("Mast • signal slashes",(0,j*.0244,.154+k*.009),(.014,.0047,.00086),.0017,p["orange"],.0003,"XZ",(0,.45,0))
    m.cyl("Stem • upper gasket",(0,0,.758),.031,.014,p['dark'],Z,.002)
    m.band("Stem • upper bright ring",(0,0,.751),.0304,.027,.004,p['metal'],Z)
    m.slab("Console • nacelle",(.002,0,.791),(.088,.085,.068),.025,p["shell"],.007,rot=(0,.14,0))
    m.cyl("Steering • handlebar",(0,0,HEAD),.015,.500,p['alloy'],bev=.0018)
    m.slab("Display • rubber bezel",(-.008,0,.831),(.085,.066,.015),.018,p["black"],.0037)
    m.slab("Display • glass",(-.008,0,.839),(.078,.059,.003),.016,p["glass"],.0012)
    for i in range(5):
        m.slab("Display • charge bars",(.011,(i-2)*.007,.8406),(.010,.0048,.0003),.0013,p["screen"] if i<4 else p["alloy"],.00007)
    m.cyl("Console • power switch",(-.022,0,.8407),.008,.0007,p["dark"],Z,.00025)
    m.ring("Console • standby",(-.022,0,.8412),.0046,.00044,p["screen"],Z,n=40)
    m.slab("Headlamp • housing",(.045,0,.797),(.073,.030,.012),.012,p["black"],.0024,"YZ")
    m.slab("Headlamp • chrome",(.0512,0,.797),(.067,.023,.003),.0108,p["metal"],.0012,"YZ")
    m.slab("Headlamp • lens",(.0529,0,.797),(.061,.017,.002),.008,p["white"],.0009,"YZ")
    for j in (-1,1):
        m.cyl("Bar • ferrule",(0,j*.064,HEAD),.021,.040,p["dark"],bev=.002)
        m.cyl("Bar • control pod",(0,j*.095,HEAD),.0238,.029,p["alloy"],bev=.003)
        m.cyl("Bar • thumb collar",(0,j*.114,HEAD),.020,.012,p["orange"],bev=.002)
        m.block("Bar • thumb paddle",(-.02,j*.102,HEAD-.024),(.025,.022,.014),p["grip"],.0052,(0,.32,0))
        m.cyl("Grip • rubber core",(0,j*.184,HEAD),.0186,.132,p["rubber"],bev=.0028)
        for k in range(27):
            m.cyl("Grip • raised ribs",(0,j*(.126+.00452*k),HEAD),.0198,.0028,p["grip"],bev=.00085,n=40)
        m.cyl("Grip • cap",(0,j*.253,HEAD),.020,.010,p["dark"],bev=.0024)
        m.ring("Grip • signal end",(0,j*.258,HEAD),.0136,.0012,p["orange"],n=48)
        m.cyl("Grip • centre plug",(0,j*.258,HEAD),.009,.002,p["alloy"],bev=.00075)
        m.beam("Brake • bracket",(.001,j*.075,HEAD),(.031,j*.097,HEAD-.017),.019,.017,p["dark"],.0032)
        m.cyl("Brake • trunnion",(.030,j*.096,HEAD-.017),.010,.019,p["alloy"],Z,.0026)
        bolt(m,(.03,j*.096,HEAD-.0066),.0046,p["cut"],p["black"],1,Z)
        m.pipe("Brake • forged lever",[(.030,j*.096,HEAD-.018),(.053,j*.118,HEAD-.022),(.062,j*.159,HEAD-.022),(.059,j*.192,HEAD-.026),(.064,j*.206,HEAD-.025)],.005,p["alloy"],5,True)
        m.pipe("Brake • cable",[(.029,j*.080,HEAD-.019),(.060,j*.048,.733),(.039,j*.023,.672),(.014,j*.021,.639)],.0025,p["black"],4,True)
        m.rod("Cable • ferrule",(.018,j*.023,.645),(.012,j*.021,.632),.0038,p["metal"])
    # Coiled transit hook at the back of steering console
    m.pipe("Stem • hook",[(-.022,0,.714),(-.039,0,.704),(-.041,0,.690),(-.037,0,.684)],.0046,p['dark'],4,True)
