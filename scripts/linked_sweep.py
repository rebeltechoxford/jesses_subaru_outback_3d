"""Phase 03 linkage in vehicle coordinates (+X left, +Y aft, +Z up), mm."""
import numpy as np
from numpy.linalg import norm
from scipy.spatial.transform import Rotation
from scipy.optimize import root
import json,sys
from pathlib import Path
V=lambda *xyz: np.array(xyz,dtype=float)
X,Y,Z=np.eye(3)
I=np.eye(4)
def unit(v):return v/norm(v)
def rot(axis,angle):return Rotation.from_rotvec(unit(axis)*angle).as_matrix()
def swing(a,b):
    n=np.cross(unit(a),unit(b))
    return rot(n,np.arctan2(norm(n),unit(a)@unit(b))) if norm(n)>1.e-12 else np.eye(3)
def move(p,r,q=None):
    m=I.copy()
    m[:3,:3]=r
    m[:3,3]=(p if q is None else q)-r@p
    return m
def at(m,p):return m[:3,:3]@p+m[:3,3]
def aim(a,b,p,q):return move(a,swing(b-a,q-p),p)
def yaw(m):return np.rad2deg(np.arctan2(-m[0,1],m[1,1]))
top=V(594,76,944)
low=top+669*V(np.tan(np.deg2rad(12+20/60)),-np.tan(np.deg2rad(5+5/60)),-1)
bot=V(642,21,381)
hub=V(775,0,350.9)
outer=V(705,155,365)
# Fit the steering arm offset and half-stroke to PS-2 using the rack saddle datum.
def front_pose(lift,r,y):
    start=V(380,y,377)
    anchor=start+X*r
    a0=V(465,-54,264)
    def fn(u,details=False):
        a,b,c=u
        A=move(a0,rot(V(4,358,3),a))
        q=at(A,low)
        t=top+c*unit(top-bot)
        K=move(low,rot(top-q,b)@swing(t-low,top-q),q)
        if details:return A,K,c
        return [norm(t-low)-norm(top-q),norm(at(K,outer)-anchor)-norm(outer-start),at(K,hub)[2]-hub[2]-lift]
    res=root(fn,[-lift/275,-r/124,-lift])
    assert norm(res.fun)<1e-5
    A,K,c=fn(res.x,True)
    return A,K,c,anchor
def calibration(u):
    r,x=u
    outer[0]=x;y=168
    return [yaw(front_pose(0,s*r,y)[1])-a for s,a in [(-1,38.4),(1,-34.1)]]
stroke,outerX=root(calibration,[74,713]).x
outer[0]=outerX
station=168
Rhub=hub+2740*Y
pins=np.array([[387,2740,512],[387,2510,307],[387,2950,320],[560,2464,264]])
tips=np.array([[724,2731,461],[696,2640,323],[704,2785,242],[676,2708,282]])
def rear_pose(lift):
    def fn(u,details=False):
        K=move(Rhub,Rotation.from_rotvec(u[:3]).as_matrix(),Rhub+V(u[3],u[4],lift))
        moved=np.array([at(K,x) for x in tips])
        if details:return K,moved
        return [*(np.linalg.norm(moved-pins,axis=1)-np.linalg.norm(tips-pins,axis=1)),moved[0,1]-tips[0,1]]
    res=root(fn,np.zeros(5))
    assert norm(res.fun)<1.e-5,(lift,res)
    K,moved=fn(res.x,True)
    arms=[aim(a,b,a,c) for a,b,c in zip(pins,tips,moved)]
    # Two inboard bushings constrain the upper wishbone to the pivot axis.
    d,e=tips[0]-pins[0],moved[0]-pins[0]
    arms[0]=move(pins[0],rot(Y,np.arctan2(np.cross(d,e)[1],d@e-d[1]*e[1])))
    return K,arms
def stabilizer(front,arm):
    axle=V(0,292,252) if front else V(0,3130,318)
    p=V(568,82,331.514) if front else V(632,2850,365.98678)
    q=V(574,77,269) if front else V(609,2850,262)
    def fn(a):return norm(at(move(axle,rot(X,a)),p)-at(arm,q))-norm(p-q)
    angle=root(lambda a:fn(a[0]),[-(at(arm,q)-q)[2]/210]).x[0]
    assert abs(fn(angle))<1.e-5 and abs(angle)<.5
    bar=move(axle,rot(X,angle))
    link=aim(p,q,at(bar,p),at(arm,q))
    assert norm(at(link,p)-at(bar,p))+norm(at(link,q)-at(arm,q))<1e-5
    return bar,link

P=V(380,station,377)
def solve(front,z,tick=0):
    if front:
        A,K,c,u=front_pose(z,-stroke*tick/32,station)
        D=K
        M=move(P,np.eye(3),u)
        T=aim(P,outer,u,at(K,outer))
        H,B=top,bot
        arms=[A]
        extra=dict(rack=M,tie=T,arm=A)
        errors=[norm(at(T,P)-u),norm(at(T,outer)-at(K,outer)),norm(at(K,low)-at(A,low))]
    else:
        K,arms=rear_pose(z)
        A=arms[2]
        H,B=V(534.75,2881,670),V(519,2840,251)
        d=at(A,B)
        c=norm(H-d)-norm(H-B)
        D=aim(B,H,d,H)
        extra={'arm'+str(i):r for i,r in enumerate(arms)}
        errors=[norm(at(r,p)-p)+norm(at(r,q)-at(K,q)) for p,q,r in zip(pins,tips,arms)]
    bar,link=stabilizer(front,A)
    axis=unit(H-B)
    U=move(H,D[:3,:3])
    L=norm(H-B)
    rise=L-44-L*(.595 if front else .334)
    stretch=move(H-axis*44,np.eye(3)+np.outer(axis,axis)*c/rise)
    C=U@stretch
    errors.extend([norm(at(D,H+c*axis)-H),abs(at(K,hub if front else Rhub)[2]-350.9-z)])
    assert max(errors)<.00001
    return dict(fixed=I,hub=K,body=D,shaft=U,spring=C,bar=bar,link=link,**extra),c,max(errors)
def roles(ax,n,g):
    if g=='wheel':return 'hub'
    if g in ('knuckle','bearing','hub','rotor','shield','parking','caliper','pads','sensor'):return 'hub'
    if g=='mount':return 'shaft' if n.startswith('pistonNut') else 'fixed'
    if g=='damper':
        if n=='eye.sleeve':return 'arm2'
        if n in ('piston','dustSeat','seat1','isolator1') or n.startswith('gaiter'):return 'shaft'
        return 'body'
    if g=='spring':return 'spring'
    if g=='tie':
        if n.startswith('tie'):return 'hub'
        return 'rack' if n in ('rack','collar') else 'tie'
    if g=='arm':return 'fixed' if n.startswith(('frontEar','forwardBolt','trailingSeat','trailingBolt')) or n.endswith('sleeve') else 'arm'
    if g=='joint':return 'arm'
    if g=='rearLinks':
        if n.startswith('control'):
            if '.bolt' in n or n.endswith('pivotPin') or '.inner.sleeve' in n:return 'fixed'
            if n.endswith(('.ball','.outer.sleeve')) or '.stud' in n:return 'hub'
            return 'arm'+n[7]
        return 'arm2'
    if g=='stabilizer':
        if n.startswith(('linkTab','linkFix1')):return 'arm' if ax=='front' else 'arm2'
        if n.startswith(('dropLink','linkEye','linkFix0')):return 'link'
        if n=='antiroll':return 'bar'
        return 'fixed'
    raise ValueError((ax,n,g))
import struct,trimesh,fcl
def load(folder, files=('suspension','structure','frames','motion'), *, include_mirrors=False):
    out={}
    for filename in files:

        data=(Path(folder)/(filename+'.glb')).read_bytes()
        size=struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:20+size])
        def array(idx):
            ac=doc['accessors'][idx]
            buf=doc['bufferViews'][ac['bufferView']]
            dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']]
            dim={'VEC3':3,'SCALAR':1}[ac['type']]
            return np.ndarray((ac['count'],dim),dt,data,28+size+buf.get('byteOffset',0)+ac.get('byteOffset',0),(buf.get('byteStride',np.dtype(dt).itemsize*dim),np.dtype(dt).itemsize))
        for idx in doc['scenes'][doc['scene']]['nodes']:
            node=doc['nodes'][idx]
            key=node.get('extras',{}).get('occurrence')
            meta=node['extras']
            if filename=='structure' and meta.get('layer') not in ('wheel','shell'):
                if not include_mirrors or meta.get('layer')!='mirror':continue
            if filename=='structure' and meta.get('layer')=='wheel' and key.split('.')[-1] in ['rotor','shadow','wear0','wear1','wear2','wear3','wear4','caliper']:continue
            assert 'matrix' not in node and not node.get('children')
            ps=doc['meshes'][node['mesh']]['primitives']
            assert len(ps)==1
            p=ps[0]
            vs=array(p['attributes']['POSITION']).astype(float)*node.get('scale',[1,1,1])
            if 'rotation' in node:
                x,y,z,w=node['rotation']
                vs=vs@trimesh.transformations.quaternion_matrix([w,x,y,z])[:3,:3].T
            vs=np.ascontiguousarray((vs+node.get('translation',[0,0,0]))*1000)
            fs=array(p['indices']).reshape(-1,3).astype(np.uint64)
            out[key]=(vs[:,[0,2,1]]*[1,-1,1],fs,meta)
    return out

def groups(data,ax,side):
    allsets={}
    for key,(vs,fs,m) in data.items():
        if key.startswith('running.') or m.get('layer')=='wheel':
            _,a,which,n=key.split('.',3)
            if a!=ax or which not in (side,'pair'):continue
            if which=='pair' and n=='antiroll':
                fs=fs[np.mean(vs[fs,0],axis=1)*(1 if side=='LH' else -1)>0]
            g=roles(ax,n,m.get('part') if key.startswith('running.') else 'wheel')
            if g=='hub' and n=='tire':g='tire'
            if g=='hub' and n=='barrel':g='barrel'
        else:
            if vs[:,1].min()>(950 if ax=='front' else 3700) or vs[:,1].max()<(-1000 if ax=='front' else 1850):continue
            g='structure'
        allsets.setdefault(g,{})[key]=(vs,fs)
    return allsets
def build(items):
    b=fcl.BVHModel()
    lens=[len(f) for v,f in items.values()]
    b.beginModel(sum(lens),sum(len(v) for v,f in items.values()))
    vs=[];fs=[];n=0
    for v,f in items.values():
        vs.append(v);fs.append(f+n);n+=len(v)
    b.addSubModel(np.concatenate(vs),np.concatenate(fs).astype(np.int32))
    b.endModel()
    return fcl.CollisionObject(b),np.cumsum(lens),list(items)
def check(ax,side,allsets,poses,values):
    import itertools
    solids={k:build(s) for k,s in allsets.items()}
    pairs=[(a,b) for a,b in itertools.combinations(solids,2) if not {a,b}<={'tire','barrel','hub'} and {a,b}!={'structure','fixed'}]
    result={}
    req=fcl.CollisionRequest(num_max_contacts=15000,enable_contact=True)
    def name(k,i):return solids[k][2][np.searchsorted(solids[k][1],i,side='right')]
    for idx,(z,t,M) in enumerate(poses):
        M.update(structure=I,tire=M['hub'],barrel=M['hub'])
        for g,(o,_,_) in solids.items():
            if g=='spring':
                solids[g]=build({k:(v@M[g][:3,:3].T+M[g][:3,3],f) for k,(v,f) in allsets[g].items()})
            else:o.setTransform(fcl.Transform(M[g][:3,:3].copy(),M[g][:3,3].copy()))
        dr=fcl.DistanceResult()
        gap=fcl.distance(solids['tire'][0],solids['structure'][0],fcl.DistanceRequest(enable_nearest_points=True),dr)
        values[idx].update(obstacle=name('structure',dr.b2),gap=round(float(gap),4),points=np.round(dr.nearest_points,3).tolist())
        for a,b in pairs:
            res=fcl.CollisionResult()
            if fcl.collide(solids[a][0],solids[b][0],req,res):
                assert len(res.contacts)<15000
                hits={(name(a,c.b1),name(b,c.b2)) for c in res.contacts}
                for x,y in hits:
                    result.setdefault((a,b,x,y),[]).append((z,t))
    return result
def mirror(M,side):
    if side=='LH':return M
    F=np.diag([-1.,1.,1.,1.])
    return {g:F@v@F for g,v in M.items()}
def run():
    # One shared rack, mirrored corner frames. Travel input is hub height.
    # All left/right combinations are separable outside the center section.
    side=sys.argv[1]
    assert side in ('LH','RH')
    sign=1 if side=='LH' else -1
    data=load('dist/assets')
    report={}
    for ax in ['front','rear']:
        front=ax=='front'
        sub=groups(data,ax,side)
        mapping={n:g if g not in ('barrel','tire') else 'hub' for g,s in sub.items() for n in s if g!='structure'}
        poses=[];values=[]
        for z in ([-25,0,25,50] if front else list(range(-25,51,5))):
            for tick in (range(-32,33) if front else [0]):
                mats,c,error=solve(front,z,tick*sign)
                mats=mirror(mats,side)
                if front:assert abs(mats['rack'][0,3]+stroke*tick/32)<1.e-6
                poses.append((z,tick,mats))
                vals={n:r[:3].round(10).flatten().tolist() for n,r in mats.items() if n!='fixed'}
                values.append(dict(z=z,tick=tick,yaw=round(yaw(mats['hub']),4),extension=round(c,4),error=error,transforms=vals))
        print('Checking',ax,side,len(poses),flush=True)
        hits=check(ax,side,sub,poses,values)
        logs=[]
        for (a,b,x,y),rows in hits.items():
            print(ax,x.split(side+'.')[-1],y.split(side+'.')[-1],len(rows),rows[0],flush=True)
            logs.append([x,y,len(rows)])
        report[ax]=dict(groups=mapping,samples=values,contacts=logs)
        print('Tire min',min(x['gap'] for x in values),flush=True)
        Path('.work/motion/'+side+'.json').write_text(json.dumps(report))
if __name__=='__main__':run()
