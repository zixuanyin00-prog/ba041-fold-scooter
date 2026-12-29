"""Blender-native model builders. All linear dimensions are metres."""
from math import pi, sin, cos, atan2, radians, sqrt
from mathutils import Vector, Quaternion, Matrix, Euler
import bpy as B
T=2*pi
V=Vector
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
BASE=(0,0,0)
class Build:
    def __init__(self,scene):
        self.scene=scene
        self.link=scene.collection
        self.parent=None
        self.lib={}
    def group(self,name,upper=None):
        c=B.data.collections.new(name)
        (upper or self.scene.collection).children.link(c)
        self.link=c
        return c
    def place(self,name,data,pt=BASE,rot=None,mat=None,parent=None):
        o=B.data.objects.new(name,data)
        self.link.objects.link(o)
        o.parent=parent if parent is not None else self.parent
        o.location=pt
        if rot is not None:
            if isinstance(rot,Quaternion):o.rotation_euler=rot.to_euler()
            else:o.rotation_euler=rot
        if mat is not None:o.data.materials.append(mat)
        return o
    def hub(self,name,pt,rot=None,size=.03):
        o=self.place(name,None,pt,rot)
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=size
        return o
    def part(self,name,verts,faces,mat,pt=BASE,rot=None,bev=0,smooth=False,segments=3,weighted=True):
        mesh=B.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces);mesh.update()
        if smooth or bev:
            mesh.polygons.foreach_set("use_smooth",[True]*len(faces))
        o=self.place(name,mesh,pt,rot,mat)
        if bev>1e-6:
            b=o.modifiers.new("Edge radii","BEVEL")
            b.segments=segments;b.width=bev;b.limit_method='ANGLE';b.angle_limit=.54
            b.harden_normals=True
            if weighted:
                n=o.modifiers.new("Surface normals","WEIGHTED_NORMAL")
                n.keep_sharp=True;n.weight=35
        return o
    def repeat(self,o,name,pt,rot=None):
        cp=o.copy();cp.name=name
        self.link.objects.link(cp);cp.parent=self.parent;cp.location=pt
        if rot is not None:cp.rotation_euler=rot.to_euler() if isinstance(rot,Quaternion) else rot
        return cp
    def block(self,name,pt,dim,mat,bev=0,rot=None,seg=4):
        x,y,z=(v/2 for v in dim)
        vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        return self.part(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,pt,rot,bev,segments=seg)
    def beam(self,name,p,q,width,depth,mat,bev=0,roll=0):
        delta=V(q)-V(p)
        R=delta.to_track_quat('Z','Y') @ Quaternion(Z,roll)
        if abs(delta.y)<1e-7:R=Quaternion(Y,atan2(delta.x,delta.z)) @ Quaternion(Z,roll)
        return self.block(name,(V(q)+V(p))/2,(width,depth,delta.length),mat,bev,R)
    def profile(self,name,outline,minh,maxh,mat,bev=0,mode="XZ",pt=BASE,rot=None,seg=3):
        # outline in XZ, XY or YZ; keep the outside consistently wound
        n=len(outline)
        def coord(x,y,d):
            return (x,d,y) if mode=="XZ" else ((x,y,d) if mode=="XY" else (d,x,y))
        outline=list(outline)
        area=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(outline,outline[1:]+outline[:1]))
        if (area<0) != (mode=='XZ'):outline.reverse()
        verts=[coord(*p,d) for d in (minh,maxh) for p in outline]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        for i in range(n):faces.append((i,(i+1)%n,(i+1)%n+n,i+n))
        return self.part(name,verts,faces,mat,pt,rot,bev,segments=seg)
    def slab(self,name,pt,dimensions,radius,mat,bev=.001,mode="XY",rot=None,steps=9):
        w,d,t=dimensions
        r=min(radius,w/2-1e-6,d/2-1e-6)
        line=[]
        for j,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for i in range(steps+1):
                a=(j+i/steps)*pi/2
                line.append((x*(w*.5-r)+cos(a)*r,y*(d*.5-r)+sin(a)*r))
        return self.profile(name,line,-t/2,t/2,mat,bev,mode,pt,rot)
    def cyl(self,name,pt,radius,length,mat,axis=Y,bev=.0008,n=48,rot=None):
        R=rot if rot is not None else V(Z).rotation_difference(V(axis).normalized())
        pts=[(radius*cos(T*i/n),radius*sin(T*i/n),k*length/2) for k in [-1,1] for i in range(n)]
        fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        o=self.part(name,pts,fs,mat,pt,R,min(bev,radius*.4,length*.4))
        return o
    def rod(self,name,p,q,r,mat,bev=.0007,n=32):
        return self.cyl(name,(V(p)+V(q))/2,r,(V(q)-V(p)).length,mat,V(q)-V(p),bev,n)
    def spin(self,name,pt,coords,mat,axis=Y,n=96,closed=True):
        # CCW section: (axial location, radius). Build with axis along Y and then orient.
        sec=list(coords)
        if sum(u*v2-u2*v for (u,v),(u2,v2) in zip(sec,sec[1:]+sec[:1]))<0:sec.reverse()
        k=len(sec)
        vs=[(r*cos(j*T/n),u,r*sin(j*T/n)) for u,r in sec for j in range(n)]
        fs=[]
        for i in range(k if closed else k-1):
            a=i*n; b=((i+1)%k)*n
            for j in range(n):
                j1=(j+1)%n;fs.append((a+j,a+j1,b+j1,b+j))
        return self.part(name,vs,fs,mat,pt,V(Y).rotation_difference(V(axis).normalized()),smooth=True)
    def ring(self,name,pt,radius,tube,mat,axis=Y,n=72,k=10):
        return self.spin(name,pt,[(tube*cos(T*j/k),radius+tube*sin(T*j/k)) for j in range(k)],mat,axis,n)
    def band(self,name,pt,outer,inner,length,mat,axis=Y,n=80,ch=.0006):
        h=length/2;c=min(ch,h*.9,(outer-inner)*.45)
        return self.spin(name,pt,[(-h,inner+c),(-h+c,inner),(h-c,inner),(h,inner+c),(h,outer-c),(h-c,outer),(-h+c,outer),(-h,outer-c)],mat,axis,n)
    def pipe(self,name,points,r,mat,res=4,rounded=False):
        data=B.data.curves.new(name,'CURVE');data.dimensions='3D'
        data.resolution_u=12;data.bevel_depth=r;data.bevel_resolution=res;data.use_fill_caps=True
        s=data.splines.new('BEZIER' if rounded else 'POLY')
        if rounded:
            s.bezier_points.add(len(points)-1)
            for p,co in zip(s.bezier_points,points):
                p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
        else:
            s.points.add(len(points)-1)
            for p,co in zip(s.points,points):p.co=(*co,1)
        return self.place(name,data,mat=mat)
    def arc(self,name,pt,radius,inside,width,start,end,mat,bev=.001,steps=64):
        a,b=radians(start),radians(end)
        profile=[(R*cos(a+(b-a)*j/steps),R*sin(a+(b-a)*j/steps)) for R,r in [(radius,range(steps+1)),(inside,range(steps,-1,-1))] for j in r]
        return self.profile(name,profile,-width/2,width/2,mat,bev,pt=pt)
