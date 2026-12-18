"""Exercise rotating valve and spokes at every solved suspension and steering pose."""
from linked_sweep import load,groups,build,move,rot,X,V,I,np,fcl,Path,json,sys
def main(side):
    source=load('dist/assets')
    report=json.loads(Path('linked-report.json').read_text())
    for axle in ['front','rear']:
        sub=groups(source,axle,side)
        ref=sub.pop('hub')
        sub.pop('barrel')
        sub.pop('tire')
        rigid={n:o for n,o in ref.items() if n.startswith('running.') and source[n][2]['part'] not in ('hub','bearing','rotor','sensor')}
        sub['hub']=rigid
        solids={g:build(parts)[0] for g,parts in sub.items()}
        p=V(775 if side=='LH' else -775,0 if axle=='front' else 2740,350.9)
        stages=[]
        for part,angles in [('sensor',range(0,360,3)),('spoke',range(0,72,6))]:
            mesh={n:o for n,o in ref.items() if (source[n][2].get('part')=='sensor' if part=='sensor' else '.spoke' in n)}
            assert len(mesh)==5
            obj=build(mesh)[0]
            for angle in angles:
                stages.append((obj,part,angle,move(p,rot(X,np.deg2rad(angle)))))
        req=fcl.CollisionRequest()
        count=0
        for i,s in enumerate(report[side][axle]['samples']):
            M={k:np.vstack((np.array(a).reshape((3,4)),[0,0,0,1])) for k,a in s['transforms'].items()}
            for k,o in solids.items():
                if k=='spring':
                    solids[k]=build({n:(v@M[k][:3,:3].T+M[k][:3,3],f) for n,(v,f) in sub[k].items()})[0]
                elif k in M:o.setTransform(fcl.Transform(M[k][:3,:3].copy(),M[k][:3,3].copy()))
            for obj,part,angle,spin in stages:
                t=M['hub']@spin
                obj.setTransform(fcl.Transform(t[:3,:3].copy(),t[:3,3].copy()))
                for k,o in solids.items():
                    assert not fcl.collide(obj,o,req,fcl.CollisionResult()),(side,axle,s['tick'],s['z'],part,angle,k)
                count+=1
            if i%65==0:print(axle,side,i,count,flush=True)
        print('PASS rotating samples',axle,side,count,flush=True)
if __name__=='__main__':main(sys.argv[1])
