"""Check hard lines and linked flex geometry against the actual model meshes."""
from abs_routes import *
from collections import defaultdict
def hits(a,b,result,key):
    req=fcl.CollisionRequest(num_max_contacts=30000,enable_contact=True)
    res=fcl.CollisionResult()
    if fcl.collide(a[0],b[0],req,res):
        assert len(res.contacts)<30000
        names={(a[2][np.searchsorted(a[1],i.b1,side='right')],b[2][np.searchsorted(b[1],i.b2,side='right')]) for i in res.contacts}
        for x,y in names:
            result.setdefault((x,y),[]).append(key)
def show(res):
    for (x,y),l in sorted(res.items()):print(x,y,len(l),l[0],flush=True)
def check(ax,side,data,extra,fast):
    sub=groups(data,ax,side)
    front=ax=='front'
    key=ax[0].upper()+side[0]
    sign=1 if side=='LH' else -1
    # Broad phase for the corner only. Static pipes are checked against the whole vehicle separately.
    near={}
    for id,(v,f) in sub['structure'].items():
        if max(v[:,0]*sign)>270 and v[:,2].max()>200 and v[:,2].min()<910:near[id]=(v,f)
    sub['structure']=near
    rigid={k:build(v) for k,v in sub.items()}
    routes=defaultdict(dict)
    for name,(v,f,m) in extra.items():
        if m['groupID']=='corner' and m['channel']!=key: continue
        if m['role']=='flex':continue
        routes[m['role']][name]=(v,f)
    meshes={g:build(v) for g,v in routes.items()}
    result={}
    p=V(sign*775,0 if front else 2740,350.9)
    rotations=[]
    for part,angles in [('sensor',range(0,360,3)),('spoke',range(0,72,6))]:
        parts={n:o for n,o in sub['hub'].items() if (data[n][2].get('part')=='sensor' if part=='sensor' else '.spoke' in n)}
        assert len(parts)==5
        obj=build(parts)
        rotations.extend((obj,angle,move(p,rot(X,np.deg2rad(angle)))) for angle in angles)
    pickup='abs.'+key+'.magnetic.pickup'
    encoder='running.'+ax+'.'+side+'.lip-1'
    # VDC-23/24 integrate the encoder with the bearing. The lip is a proxy.
    gap=fcl.distance(build({pickup:extra[pickup][:2]})[0],build({encoder:data[encoder][:2]})[0])
    assert abs(gap-1.10)<.002,(key,gap)
    samples=[]
    lengths={}
    for index,s in enumerate(report[side][ax]['samples']):
        z,t=s['z'],s['tick']
        if fast and (t%16 or z not in (-25,0,50)):continue
        M=matrix(s)
        M.update(structure=I,tire=M['hub'],barrel=M['hub'])
        a=spans(ax,side,M)
        for n,(r,line) in a.items():
            length=norm(np.diff(line,axis=0),axis=1).sum()
            assert abs(lengths.setdefault(n,length)-length)<.001
        hose=build({n:tube(p,r) for n,(r,p) in a.items() if n.startswith('hose')})
        wire=build({n:tube(p,r) for n,(r,p) in a.items() if n.startswith('lead')})
        hits(hose,wire,result,(z,t))
        for k,(o,_,_) in meshes.items():
            o.setTransform(fcl.Transform(M[k][:3,:3].copy(),M[k][:3,3].copy()))
        for k,(o,_,_) in rigid.items():
            if k=='spring':
                rigid[k]=build({n:(v@M[k][:3,:3].T+M[k][:3,3],f) for n,(v,f) in sub[k].items()})
            else:o.setTransform(fcl.Transform(M[k][:3,:3].copy(),M[k][:3,3].copy()))
            for g,obj in [*meshes.items(),('hose',hose),('wire',wire)]:
                if g=='fixed' and k=='structure':continue
                hits(obj,rigid[k],result,(z,t))
        for g,obj in meshes.items():
            for bundle in [hose,wire]:hits(bundle,obj,result,(z,t))
        for a0,b0 in combinations(meshes.values(),2):hits(a0,b0,result,(z,t))
        if not fast:
            for obj,angle,spin in rotations:
                T=M['hub']@spin
                obj[0].setTransform(fcl.Transform(T[:3,:3].copy(),T[:3,3].copy()))
                for m in [*meshes.values(),hose,wire]:
                    assert not fcl.collide(obj[0],m[0],fcl.CollisionRequest(),fcl.CollisionResult()),(key,z,t,angle)
        gaps=[min(fcl.distance(obj[0],rigid[k][0]) for k in ['tire','barrel']) for obj in [hose,wire]]
        samples.append([z,t,*np.round(gaps,3).tolist()])
        if index%65==0:print(key,index,flush=True)
    show(result)
    if not fast:
        log=dict(encoderProxyMM=round(gap,4),samples=samples,lengths=lengths,rotations=len(samples)*len(rotations),contacts=[[x,y,len(l),l[0]] for (x,y),l in sorted(result.items())])
        (out/(key+'.json')).write_text(json.dumps(log))
        print('FINISHED',key,len(samples),np.min(samples,axis=0)[2:],flush=True)
def static(data,extra):
    for k,(v,f,m) in extra.items():
        mesh=trimesh.Trimesh(v,f,process=False)
        mesh.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
        assert mesh.is_volume and mesh.nondegenerate_faces().all(),k
    ps={n:(v,f) for n,(v,f,m) in extra.items() if m['role']=='fixed'}
    solid=build({k:(v,f) for k,(v,f,m) in data.items() if not k.startswith('running.') and m.get('layer')!='wheel'})
    ctrl=load('dist/assets',['brake-control'])
    body=build({k:(v+master,f) for k,(v,f,m) in ctrl.items()})
    res={}
    hits(build(ps),solid,res,'structure')
    hits(build(ps),body,res,'master')
    hits(body,solid,res,'controls')
    for a,b in combinations(ports,2):
        hits(*[build({k:o for k,o in ps.items() if extra[k][2]['channel']==ch}) for ch in (a,b)],res,'cross')
    hits(build({k:o for k,o in ps.items() if k.endswith('brake.pipe')}),build({k:o for k,o in ps.items() if k.startswith('abs.VDC')}),res,'pump')
    show(res)
    (out/'static.json').write_text(json.dumps([[x,y,l[0]] for (x,y),l in sorted(res.items())]))
if __name__=='__main__':
    data=load('dist/assets')
    extra=load('dist/assets',['abs'])
    if sys.argv[1]=='static':static(data,extra)
    else:
        for ax in ['front','rear']:check(ax,sys.argv[1],data,extra,'quick' in sys.argv)
