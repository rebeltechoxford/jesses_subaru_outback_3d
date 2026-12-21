"""Recheck exported, registered metal, hose and probe geometry. Millimetres."""
from check_water import a,keys,near,p,fcl,triangles,build,C,solid,load,pipe,np,Path,json
from hot_outlets import ports,axis,rubber,stem,supply
from check_atf import axes,crank,rot,radians
from check_installed_access import closest
G,O,B,D,plug,gasket=[C+x for x in ['water.gallery','water.outlet','hose.bead','coolant.sender','sender.plug','sender.gasket']]
E=C+'head.outlet.'
engine=[G,O,B,D,plug,gasket,E+'LH',E+'RH']
hoses=['p07.'+s+'.'+key for s in stem for key in ['upper','in.mouth','engineClamp','tankClamp']+[c+'.ear'+str(i) for i in (-1,1) for c in ['engineClamp','tankClamp']]]

from check_atf import moving
from scipy.spatial import cKDTree
from numpy.linalg import norm

def fit():
    assert len(a)==8641 and not set(a).intersection(['p07.header','p07.RH.header','p07.LH.header'])
    pairs=set()
    residual={}
    for k in engine+hoses:
        m=p(k)
        assert len(m.decompose())==1 and m.volume()>0
        for j in near(m):
            if j==k or (j,k) in pairs:continue
            pairs.add((k,j))
            if j.startswith(('ref.','structure.')):
                assert fcl.distance(triangles(k),triangles(j))>0
                continue
            v=abs((m^p(j)).volume())
            if v>.00001:residual[k+' / '+j]=round(v,7)
            assert v<.001,(k,j,v)
    joints=[(G,'ez.LH.crankcase'),(G,O),(O,B),(O,'p07.RH.heater'),(D,C+'e8.socket'),(D,gasket),(gasket,E+'LH')]
    for s in stem:
        t='p07.'+s+'.'
        joints.extend([(E+s,'ez.'+s+'.cylinder.head'),(E+s,t+'upper'),(t+'upper',t+'in.mouth')])
        for end in ('tankClamp','engineClamp'):
            joints.append((t+end,t+'upper'))
            joints.extend((t+end,t+end+'.ear'+str(i)) for i in [-1,1])
    gaps={k+' / '+j:round(p(k).min_gap(p(j),1),6) for k,j in joints}
    print('pairs',len(pairs),residual,'seats',len(gaps),max(gaps.values()),flush=True)
    assert max(gaps.values())<.05,gaps
    return dict(pairs=len(pairs),residualMM3=residual,seatsMM=gaps)

def probes():
    # Follow each neck and hose to the hollow radiator mouth. Stop short of
    # the existing tank wall. The rear heater branch uses the block port.
    paths={s:ports(s)[:-1]+axis(s)[:-1]+[axis(s)[-1]]+list(reversed(rubber(s)))[1:] for s in stem}
    paths['heater']=[[99,104,74]]+supply()
    fills=load('dist/assets',['ez36-passages','ez36-galleries'])
    out={}
    for s,line in paths.items():
        radius=1.6 if s in stem else 3.4
        m=pipe(radius,*line)
        blocked={}
        for k in near(m):
            if k.startswith(('structure.','ref.')):continue
            v=abs((m^p(k)).volume())
            if v>.0001:blocked[k]=v
        assert not blocked,blocked
        touch={}
        for k,(v,f,meta) in fills.items():
            volume=abs((m^solid(v,f)).volume())
            if volume>.001:touch[k]=round(volume,4)
        assert set(touch)=={'flow.coolant'} and touch['flow.coolant']>100,touch
        target=G if s=='heater' else 'ez.'+s+'.cylinder.head'
        off=abs((m.translate([7,0,0])^p(target)).volume())
        print(s,touch,off,flush=True)
        assert off>20
        out[s]=dict(radiusMM=radius,offsetOverlapMM3=round(off,5),jacketOverlapMM3=touch['flow.coolant'],points=np.round(line,5).tolist())
    return out

def roll(s):
    tag='p07.'+s+'.'
    group=[k for k in hoses if k.startswith(tag) and ('engineClamp' in k or k.endswith('upper'))]
    # Smoothly blend only the curved span. Preserve both straight sleeves.
    path=np.array(rubber(s))
    curve=path[1:-1]
    arc=np.r_[0.,np.cumsum(norm(np.diff(curve,axis=0),axis=1))]
    pos=np.linspace(0,arc[-1],3001)
    dense=np.column_stack([np.interp(pos,arc,q) for q in curve.T])
    tree=cKDTree(dense)
    def weight(v):
        u=pos[tree.query(v)[1]]/arc[-1]
        return (u*u*(3-2*u))[:,None]
    weights={k:weight(a[k][0]) if k.endswith('upper') else 1. for k in group}
    # Static and engine-linked targets within an expanded box. The same
    # 80 mm expansion exceeds the maximum of any tested vertex excursion.
    low=path.min(0)-80;high=path.max(0)+80
    avoid=set(group+[tag+'in.mouth',E+s]+[k for k in hoses if k.startswith(tag+'tankClamp')])
    targets=[k for k in keys if k not in avoid and (a[k][0].min(0)<high).all() and (a[k][0].max(0)>low).all()]
    rigid=[k for k in targets if k.startswith(('ez.','vt.','tm.','ezi.','oil.'))]
    fixed=build({k:a[k][:2] for k in targets if k not in rigid})
    engine=build({k:a[k][:2] for k in rigid})
    belt=build({C+'serpentine.belt':a[C+'serpentine.belt'][:2]})
    def length(q):return float(norm(np.diff(q,axis=0),axis=1).sum())
    rows=[]
    for name,(origin,u) in axes.items():
        center=origin-crank
        for deg in np.linspace(-3,3,25):
            R=rot(u,radians(deg))
            def morph(v,w):return v+w*(moving(v,center,R)-v)
            current={k:(morph(a[k][0],weights[k]),a[k][1]) for k in group}
            local={k:(moving(v,center,R.T),f) for k,(v,f) in current.items()}
            free=closest(build(current)[0],fixed)
            b=build(local)[0]
            relative=closest(b,engine)
            gap=closest(b,belt)
            q=morph(path,weight(path))
            assert norm(q-path,axis=1).max()<40
            dv=np.diff(q,axis=0)
            t=dv/norm(dv,axis=1)[:,None]
            bend=min(norm(dv[:-1]+dv[1:],axis=1)/np.maximum(1.e-10,2*norm(np.cross(t[:-1],t[1:]),axis=1)))
            rows.append(dict(axis=name,deg=float(deg),fixed=free,engine=relative,beltMM=gap[0],
                bendMM=round(float(bend),3),changeMM=round(length(q)-length(path),4)))
    for k in ('fixed','engine'):print(s,k,min((r[k],r['axis'],r['deg']) for r in rows),flush=True)
    print(s,'belt',min(r['beltMM'] for r in rows),'bend',min(r['bendMM'] for r in rows))
    assert all(min(r['fixed'][0],r['engine'][0])>0 and r['bendMM']>17.8 for r in rows)
    return dict(lengthMM=round(length(path),4),targets=len(targets),poses=rows)

if __name__=='__main__':
    report=fit()
    report.update(scope='Estimated geometry. Smooth flex between collars, no pressure, heat or durability validation.',
        probes=probes(),sides={s:roll(s) for s in stem})
    Path('dist/head-outlets.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
