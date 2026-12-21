"""Check the 3.6R generator in crank-local mm. --export uses the packed installed assembly."""
import argparse
from itertools import combinations
from math import radians
import fcl
import numpy as np
from alternator import make, A, C, SPIN, O, turn, solid
from check_installed_access import assembly
from linked_sweep import build, rot

def check(export=False):
    installed=assembly()
    expected=make(installed)
    assert len(expected)==60 and SPIN<=expected.keys()
    if export:
        assert {k for k in installed if k.startswith(A)}==set(expected)
        generated={k:installed[k][:2] for k in expected}
    else:
        generated={}
        for k,(m,*_) in expected.items():
            mesh=m.simplify(.00012).to_mesh64()
            generated[k]=(mesh.vert_properties,mesh.tri_verts)
    # The preview can also run on the previous export. The pulley and
    # forward shaft remain, but superseded shell and lead proxies do not.
    parts=dict(generated)
    retired=(C+'stator.',C+'vent.spoke.',C+'alternator.band.',C+'generator.')
    for k,(v,f,_) in installed.items():
        if k in generated:continue
        if not export and (k.startswith(retired) or k in (C+'alternator.lead',C+'insulator.boot')):continue
        if (v.min(0)<[44,-138,256]).all() and (v.max(0)>[-94,-235,122]).all():
            parts[k]=(v,f)
    bounds={k:(v.min(0),v.max(0)) for k,(v,f) in parts.items()}
    solids={}
    def shape(k):
        if k not in solids:solids[k]=solid(*parts[k])
        return solids[k]
    for k in generated:
        m=shape(k)
        assert len(m.decompose())==1 and m.volume()>0,k
    adjacency={k:set() for k in parts}
    peak=0.
    count=0
    for k,j in combinations(parts,2):
        if k not in generated and j not in generated:continue
        lo,hi=bounds[k]
        low,high=bounds[j]
        if (low>hi+.03).any() or (lo>high+.03).any():continue
        count+=1
        if j.startswith(('ref.','structure.')):
            assert fcl.distance(build({k:parts[k]})[0],build({j:parts[j]})[0])>.03,(k,j)
            continue
        m,n=shape(k),shape(j)
        if m.min_gap(n,1)<.03:
            adjacency[k].add(j)
            adjacency[j].add(k)
            overlap=abs((m^n).volume())
            assert overlap<.01,(k,j,overlap)
            peak=max(peak,overlap)
    shaft=C+'alternator.shaft'
    checks={A+'socket':['p11.wiring.b471.generator.plug'],
            A+'post':['p11.wiring.b515.stud'],
            A+'cover.front':[C+'upper.ear.0',C+'upper.ear.1',C+'bracket.eye.4'],
            A+'rotor.shaft':[shaft,A+'bearing.front',A+'bearing.rear'],
            A+'sleeve':[A+'bearing.rear'],
            **{A+'slip.'+str(i):[A+'brush.'+str(i)] for i in range(2)}}
    for k,connections in checks.items():
        for j in connections:assert j in adjacency[k],(k,j)
    for i in range(24):
        assert A+'stack' in adjacency[A+'coil.'+str(i)],i
    seen={shaft}
    todo=[shaft]
    while todo:
        for j in adjacency[todo.pop()] - seen:
            if j in generated:seen.add(j);todo.append(j)
    assert not generated.keys()-seen,generated.keys()-seen
    # Both brush tracks and the sleeve end have intended contact. Check
    # these separately at eight increments over one 96-facet repeat.
    contact=[(A+'sleeve',A+'bearing.rear')]+[(A+'slip.'+str(i),A+'brush.'+str(i)) for i in range(2)]
    for k,j in contact:
        for angle in np.arange(8)*.5:
            m=turn(shape(k).translate(-O),angle).translate(O)
            assert abs((m^shape(j)).volume())<.001,(k,j,angle)
    # Keep all other moving/static pairs, including the bearing journals.
    def obj(ids):return build({k:parts[k] for k in sorted(ids)})[0]
    bearing=A+'bearing.rear'
    brushes={A+'brush.0',A+'brush.1'}
    fixed=parts.keys()-SPIN-{shaft,bearing}-brushes
    groups=[(obj(SPIN),obj(fixed)),(obj(SPIN-{A+'sleeve'}),obj({bearing})),
            (obj(SPIN-{A+'slip.0',A+'slip.1'}),obj(brushes))]
    gap=1e6
    for angle in range(361):
        r=rot(np.array([0.,1.,0.]),radians(angle))
        t=fcl.Transform(r,O-r@O)
        for moving,static in groups:
            moving.setTransform(t)
            mm=fcl.distance(moving,static)
            assert mm>.012,(angle,mm)
            gap=min(gap,mm)
    print('Generator', 'export' if export else 'source',len(generated),'connected parts,',count,
          'pairs, peak',round(peak,6),'mm3, 361 angles, running gap',round(gap,6),'mm')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--export',action='store_true')
    check(parser.parse_args().export)
