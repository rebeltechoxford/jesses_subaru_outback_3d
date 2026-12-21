"""ME-04411, ME-00474 and AC-3. Model coordinates are crank-local millimetres."""
from water import C,M,load,solid,merge,serialize,bore,json,np,Path,trimesh,X,Y,Z
from manifold3d import CrossSection as CS
from math import atan2,acos,hypot,cos,sin,tau,ceil

ROOT=Path('.work/access06')
WHEELS=[(-164.087,164.087,58.114),(41,114,-38.743),(-25.069,189.156,29.65),
        (142.437,165.226,55.),(0,0,71.5),(-85,72.928,-38.743)]
NAMES=['steering.pump','idler','alternator','ac.clutch','crank','tensioner']
ALT,AC,STEEL,CUT,BLACK,BRITE='Cast aluminium','Cover alloy','Ground steel','Milled deck','Sump enamel','Bright steel'
B=C+'serpentine.belt'
def lathe(x,z,points,n=144):
    # points are (radius, axial position relative to belt center).
    section=CS([np.array(points)])
    if section.is_empty():section=CS([np.array(points[::-1])])
    return section.revolve(n).rotate([-90,0,0]).translate((x,-268,z))

def profile():
    p=[(-10.6,-1.10)]
    for j in range(6):
        u=(j-2.5)*3.5
        p.extend([(u-1.3,-1.10),(u-.38,-2.9),(u+.38,-2.9),(u+1.3,-1.10)])
    return p+[(10.6,-1.10),(10.6,1.82),(10.27,2.15),(-10.27,2.15),(-10.6,1.82)]

def loop():
    angles=[]
    for i,(x,z,r) in enumerate(WHEELS):
        a,b,t=WHEELS[(i+1)%6]
        angles.append(atan2(b-z,a-x)+acos((r-t)/hypot(a-x,b-z)))
    rings=[]
    for i,(x,z,r) in enumerate(WHEELS):
        delta=angles[i]-angles[i-1]
        if r>0:
            while delta>0:delta-=tau
        else:
            while delta<0:delta+=tau
        for angle in np.linspace(angles[i-1],angles[i-1]+delta,ceil(abs(delta)*34)+1):
            rings.append([[x+(r+d)*cos(angle),-268+y,z+(r+d)*sin(angle)] for y,d in profile()])
    m,n=len(rings),len(profile())
    f=[]
    for i in range(m):
        for j in range(n):
            a,b=i*n,(i+1)%m*n
            k=(j+1)%n
            f.extend([[a+j,a+k,b+k],[a+j,b+k,b+j]])
    v=np.array(rings).reshape(-1,3)
    mesh=trimesh.Trimesh(v,f,process=False)
    if mesh.volume<0:mesh.invert()
    assert mesh.is_volume
    return solid(mesh.vertices,mesh.faces),rings

def drive(a):
    out={}
    def add(k,m,finish,label=None,dz=-140):
        out[C+k]=(m,label or k.replace('.',' ').capitalize(),finish,[0,dz,0])
    for i,(x,z,r) in enumerate(WHEELS):
        key=NAMES[i]+'.'
        def spin(points,n=208):return lathe(x,z,points,n)
        inner=abs(r)-7.8
        if r>0:
            path=[(r+.5,-11.2),(r-1.124,-10.6)]
            for j in range(6):
                u=(j-2.5)*3.5
                path.extend([(r-1.124,u-1.4),(r-3.06,u-.44),(r-3.06,u+.44),(r-1.124,u+1.4)])
            path.extend([(r-1.124,10.6),(r+.5,11.2),(r+.5,12.15),(r+.1,12.55)])
        else:path=[(-r-2.17,-11.2),(-r-2.17,11.6),(-r-2.62,12.05)]
        mat=BRITE if i==2 else BLACK
        add(key+'rim',spin([(inner,-11.2)]+path+[(inner,path[-1][1])],208),mat,
            ['Steering pulley · six grooves','Smooth idler','Alternator · six grooves','Compressor · six grooves','Crank pulley · six grooves','Tensioner roller'][i])
        crest=abs(r)+(.5 if r>0 else -2.17)
        add(key+'lip',spin([(inner,-12.5),(crest-.4,-12.5),(crest,-12.1),(crest,-11.2),(inner,-11.2)],208),mat)
        hub=[25.,19.76,15.,18.,25.,19.76][i]
        # Keep the crank snout datum. Bored bearing sleeves meet the shaft.
        if i not in (0,4):
            add(key+'hub',spin([(8,-14.5),(hub-.6,-14.5),(hub,-13.9),(hub,13.9),
                                (hub-.6,14.5),(8,14.5)],208),CUT if i==2 else STEEL)
        def drill(m,num,rad,rr,theta):
            return m-merge([bore([x+rad*cos(t),-287,z+rad*sin(t)],
                 [x+rad*cos(t),-252,z+rad*sin(t)],rr,32) for t in np.arange(num)*tau/num+theta])
        if i==2:
            web=spin([(hub,-6),(hub+1,-6),(inner,-1),(inner,6),(hub,2)])
        elif i==3:
            # Direct drive damper. Domed center and stamped perimeter.
            web=spin([(hub,-12),(26,-12),(33,-10),(40,-8.8),(43,-10),(inner,-10),
                      (inner,1),(hub,1)])
            add('ac.coupler',spin([(12,-16.5),(24,-16.5),(30,-13.8),(38,-12.7),
                (42,-12.7),(42,-11.2),(38,-11.2),(30,-12.5),(24,-14.5),(12,-14.5)]),BLACK,
                'Compressor drive limiter',-185)
            tooth=spin([(42,-12.7),(44,-12.7),(44,-10),(42,-10)])
            tooth=drill(tooth,20,43,1.24,.0)
            # Split reliefs are anchored by an annular return.
            tooth+=spin([(42,-11.2),(44,-11.2),(44,-10),(42,-10)])
            add('ac.coupler.ring',tooth,STEEL,'Limiter retaining ring',-164)
        elif i in [1,5]:
            web=spin([(hub,-4),(hub+3,-4),(inner-2,1),(inner,1),(inner,6),
                      (inner-3,6),(hub+1,1),(hub,1)])
            add(key+'dust',spin([(10.65,-15.45),(19.8,-15.45),(21,-14.8),(22,-11.8),
                    (22,-10.5),(20.2,-10.5),(20.2,-14.5),(17,-14.5),(10.65,-14.5)]),
                    'Pressed steel',dz=-163)
            add(key+'seal',spin([(10,-14.5),(17,-14.5),(17,-13.98),(10,-13.98)]),
                'Black elastomer',dz=-147)
            m,label,finish,shift=out[C+key+'hub']
            out[C+key+'hub']=(m-out[C+key+'seal'][0],label,finish,shift)
        else:
            web=drill(spin([(hub,-.5),(inner,-.5),(inner,7.5),(hub,7.5)]),4,
                      35 if i==0 else 41,8 if i==0 else 9,.72)
        if i in (0,4):
            web-=solid(*a[C+key+'hub'][:2])
        if i==4:web-=solid(*a[C+'damper.plate'][:2])
        add(key+'pulley',web,mat)
        if i in [1,5]:
            dx,dz=(6.815,-7.926) if i==1 else (-10.933,0)
            for part in ['nut.seat','nut.hex','shaft']:
                v,f,d=a[C+key+part]
                m=solid(v+[dx,0,dz],f)
                if part=='nut.hex':m=m.trim_by_plane([-0.,-1.,0.],284.10)
                if part=='shaft':m=m.trim_by_plane([0,-1,0],242.5)
                add(key+part,m,d['finish'][7:],d['part'])
    # Forked arm spans from the eccentric axle to the spring pivot.
    for j,(k,e,h) in enumerate([('idler.carrier',[41,114],[88,58]),
                                ('tension.arm',[-85,72.928],[-92,104])]):
        def pin(c,r,front,back):
            return bore([c[0],front,c[1]],[c[0],back,c[1]],r,64)
        arm=(pin(h,15,-252,-242.5)+pin(e,13,-252,-242.5)).hull()
        arm+=pin(h,12,-244,-241)
        arm-=pin(h,8.7,-253,-238)+pin(e,7.999,-253,-240)
        add(k,arm,ALT)
    belt,rings=loop()
    add('serpentine.belt',belt,'Black elastomer','6PK serpentine belt',-186)
    return out,rings

def generate():
    import alternator,compressor
    a=load(ROOT/'old',['ez36'])
    data,rings=drive(a)
    g=alternator.make(a)
    c=compressor.make(a)
    data.update(g)
    data.update(c)
    old=tuple(C+t for t in ['generator.','stator.','vent.spoke.','insulator.boot','compressor.','ac.port','ac.stub','alternator.lead','alternator.band'])
    retire=[k for k in a if k.startswith(old) and k not in data]
    layout={}
    for k,(m,label,mat,move) in data.items():
        if k!=B:m=m.simplify(.00009)
        assert len(m.decompose())==1 and m.volume()>0,k
        mesh=serialize(m)
        solid(*mesh)
        unit='alternator' if k in g or k.startswith(C+'alternator.') else 'compressor' if k in c or k.startswith(C+'ac.') else 'belt'
        layout[k]=dict(mesh=mesh,label=label,mat=mat,move=move,unit=unit,rotor=k in alternator.SPIN,
                       group='accessories' if k in g or k in c else 'drive')
    # Match the top and ribs of the stationary and animated belt to the same UV seam.
    v=np.array(rings)
    center=v.mean(1)
    length=np.cumsum(np.linalg.norm(np.roll(center,1,axis=0)-center,axis=1))
    u=(length-length[0])/length[-1]*5
    coords=np.column_stack((np.repeat(u,len(profile())),np.tile([(y+10.6)/21.2 for y,r in profile()],len(rings))))
    from scipy.spatial import cKDTree
    err,idx=cKDTree(v.reshape(-1,3)).query(layout[B]['mesh'][0])
    assert max(err)<.00001
    count=len(a)-len(retire)+len(data.keys()-a.keys())
    print('new',count,'retired',len(retire),'alternator',len(g),'compressor',len(c),'updated',len(data))
    (ROOT/'layout.json').write_text(json.dumps(dict(parts=layout,count=count,drop=retire,beltUV=coords[idx].tolist()),separators=(',',':')))
if __name__=='__main__':generate()
