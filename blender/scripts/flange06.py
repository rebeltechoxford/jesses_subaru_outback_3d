"""H6 exhaust interface, mm. See documentation/phase06-exhaust-seat.md.

Local lateral coordinates increase outboard and longitudinal coordinates aft.
EX-02573 numbers 1–3 (LH), 8–10 (RH) lie outboard and 4–5 (LH), 6–7 (RH) inboard. Port index is zero based.
"""
from math import hypot

STUD_Y={(0,1):-104, (1,1):-43, (2,1):104, (1,-1):-52, (2,-1):52}

def perimeter():
    # Fit the scallops of the photographed 44011AG040 gasket to the model's
    # existing 82 mm port pitch. End ears round over the front and rear studs.
    points=[(31,-115.5)]
    def curve(b,c,d,n=8):
        a=points[-1]
        for i in range(1,n+1):
            t=i/n
            u=1-t
            points.append(tuple(u**3*j+3*u*u*t*k+3*u*t*t*l+t**3*m for j,k,l,m in zip(a,b,c,d)))
    curve((37.35,-115.5),(42.5,-110.35),(42.5,-104))
    curve((42.5,-95),(35,-89),(35,-74))
    curve((35,-60),(42.5,-52),(42.5,-43))
    curve((42.5,-31),(28.5,-19),(28.5,0),12)
    curve((28.5,14),(20,26),(20,39))
    curve((20,54),(42.5,87),(42.5,104),12)
    curve((42.5,110.35),(37.35,115.5),(31,115.5))
    curve((22,115.5),(11,111.5),(0,111.5))
    curve((-17,111.5),(-25,100),(-31,84))
    curve((-36,71),(-42.5,61),(-42.5,52))
    curve((-42.5,38),(-28.5,21),(-28.5,0),12)
    curve((-28.5,-21),(-42.5,-38),(-42.5,-52),12)
    curve((-42.5,-60),(-37,-68),(-31,-83))
    curve((-25,-99),(-17,-111.5),(0,-111.5))
    curve((11,-111.5),(22,-115.5),(31,-115.5))
    return points[:-1]

def bank_flange(loft,bank,name,z,thickness,finish,y=0):
    """Create a paired unbored casting, flange or gasket with rounded lands."""
    assert bank in ('RH','LH')
    path=perimeter()
    def unit(dx,dy):
        return dx/hypot(dx,dy),dy/hypot(dx,dy)
    def rim(height,inset):
        row=[]
        for i,(u,v) in enumerate(path):
            a,b=path[i-1]
            c,d=path[(i+1)%len(path)]
            tx,ty=unit(u-a,v-b)
            sx,sy=unit(c-u,d-v)
            w=inset/(1+tx*sx+ty*sy)
            row.append((-254-u+w*(ty+sy),y+v+w*(tx+sx),z+height))
        # Reflect across the engine center plane while preserving winding.
        return row if bank=="RH" else [(-x,y,z) for x,y,z in reversed(row)]
    h=thickness/2
    r=min(thickness*.1,1.25)
    rows=[rim(q,e) for q,e in [(-h,r),(-h+.29*r,.29*r),(-h+r,0),(h-r,0),(h-.29*r,.29*r),(h,r)]]
    obj=loft(name,rows,finish)
    obj['basis']='EX-02573 and EX-02586, gasket 44011AG040. Five stud positions. Fitted port pitch, thickness and contour.'
    return obj

def thread_mesh(add, label, x, y, bottom, first=0, last=272, cutter=False):
    """800910680. One right-hand M10 x 1.25 lead in both coordinate frames.

    first and last count eighths of a turn from the same end of the stud.
    Give the cutter 0.065 mm radial relief. The end chamfer, crest/root
    flats, tap depth and relief are estimates, not a thread gauge.
    """
    from math import sin, cos, tau
    n=24
    # Run the edges along the actual helix. Fixed-height rings put crests
    # out of phase during partial turns even when the 45 degree test passes.
    low,high=first/8,last/8
    verts,faces=[],[]
    vertex={}
    def index(i,k):
        if i==n:i,k=0,k+4
        a=tau*i/n
        t=k//4+i/n+(.09,.43,.57,.91)[k%4]
        r=5.0 if k%4 in (1,2) else 4.26
        if t<=low:t,r=low,5.
        if t>=high:t,r=high,5.
        key=i,t
        if key not in vertex:
            if cutter:r+=.065
            else:r=min(r,4.0+min(t-low,high-t)*1.25*.83)
            vertex[key]=len(verts)
            verts.append((x+r*cos(a),y+r*sin(a),bottom+t*1.25))
        return vertex[key]
    start=int(low)*4-12
    end=int(high)*4+12
    for i in range(n):
        for k in range(start,end):
            p,q=index(i,k),index(i+1,k)
            u,v=index(i,k+1),index(i+1,k+1)
            if q!=v:faces.append((p,q,v))
            if p!=u:faces.append((p,v,u))
    faces.extend([[index(i,start) for i in reversed(range(n))],
                  [index(i,end) for i in range(n)]])
    o=add(label,verts,faces,'plate' if cutter else 'zinc')
    if not cutter:
        o['catalogue']='800910680'
        o['supersedes']='800910390'
        o['threadPitchMM']=1.25
        o['lengthMM']=42.5
        o['basis']='36D parts list, EX-02573. Replacement stud dimensions, estimated engagement and crest profile.'
    return o
