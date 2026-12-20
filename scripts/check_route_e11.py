"""Check the exported E11 harness against the installed vehicle, in crank mm.

Run check_systems.py first. Assembly reads the staged GLBs and byte-checks
them against the packaged viewer data. Engine motion is a sensitivity check.
"""
from itertools import combinations
from pathlib import Path
import json

import fcl
import numpy as np
from scipy.spatial import cKDTree

from check_installed_access import assembly, closest
from linked_sweep import build, rot
from passages import solid, bore
from route_e11 import COVER, TRUNK, FEED, envelope

PREFIX='p06.e11.'
TIP='ez.centre.pressure.terminal'


def mounted_screen(all_parts):
    parts={k[len(PREFIX):]:value[:2] for k,value in all_parts.items() if k.startswith(PREFIX)}
    assert set(parts)=={'wire','clip','terminal','sleeve','copper','wrap'},parts.keys()
    route=json.loads(Path('dist/e11-route.json').read_text())
    points=np.array(route['pointsMM'])
    normals=np.array(route['normals'])
    assert len(points)==len(normals)
    # Check actual mesh station positions rather than only the control file.
    for key,first,diam in [('wire',0,route['diameterMM']),
                           ('wrap',route['sleeveStartIndex'],route['sleeveDiameterMM'])]:
        rings=envelope(points[first:],normals[first:],diam/2)[0]
        nearest=cKDTree(parts[key][0]).query(rings)[0]
        assert nearest.max()<.001,(key,nearest.max())
    all_v=np.vstack([v for v,f in parts.values()])
    # Offset of ±3° about the Y axis plus one ±2 mm shift is below 26 mm
    # for these points. Include additional neighbors for distance reporting.
    assert np.linalg.norm(all_v[:,::2],axis=1).max()<450
    lo=all_v.min(0)-80
    hi=all_v.max(0)+80
    near={k:(v,f) for k,(v,f,m) in all_parts.items() if not k.startswith(PREFIX)
          and (v.max(0)>lo).all() and (v.min(0)<hi).all()}
    bodies={k:build({k:vf})[0] for k,vf in parts.items()}
    material={k:solid(*vf) for k,vf in parts.items()}
    # All internal pairs including contained shells. Submicron export rounding
    # on intended interfaces is accepted up to the oil-study volume tolerance.
    interior=[]
    for a,b in combinations(parts,2):
        volume=(material[a]^material[b]).volume()
        interior.append((volume,a,b))
        assert abs(volume)<.01,(a,b,volume)
    print('internal pairs',len(interior),'largest shared mm3',max(interior))
    for a,b in [('clip','wrap'),('wire','terminal'),('terminal','copper'),('wire','wrap')]:
        gap=max(0.,float(fcl.distance(bodies[a],bodies[b])))
        assert gap<.08,(a,b,gap)
    for a,b in [('wrap',FEED),('clip',COVER),('terminal',TIP)]:
        vol=(material[a]^solid(*near[b])).volume()
        gap=max(0.,float(fcl.distance(bodies[a],build({b:near[b]})[0])))
        print(a,b,round(vol,6),'mm3 shared',round(gap,6),'mm gap')
        assert abs(vol)<.01 and gap<.08,(a,b,vol,gap)
    assert fcl.distance(build({FEED:near[FEED]})[0],build({TRUNK:all_parts[TRUNK][:2]})[0])<.001
    # Assess the two external mounting faces separately. The pressure blade
    # must also clear the new tin receptacle.
    obstacles=build({k:v for k,v in near.items() if k not in (FEED,COVER)})
    for k,body in bodies.items():
        gap,obstacle=closest(body,obstacles)
        print(k,'nearest',gap,obstacle)
        assert gap>0,(k,obstacle)
        for name,mate in [(FEED,'wrap'),(COVER,'clip')]:
            if k!=mate:
                assert fcl.distance(body,build({name:near[name]})[0])>0,(k,name)
    installed=build(parts)
    # Preserve the earlier 49-state Cartesian sensitivity convention, with
    # all non-engine parts held at their registered positions.
    fixed=build({k:g for k,g in near.items() if not k.startswith(('ez.','vt.','ezi.','oil.','tm.','h6.'))})
    poses=[]
    for angle in range(-3,4):
        R=rot([0,1,0],np.deg2rad(angle))
        for shift in np.vstack([np.zeros(3),np.eye(3)*2,-np.eye(3)*2]):
            installed[0].setTransform(fcl.Transform(R,shift))
            poses.append((*closest(installed[0],fixed),angle,shift.tolist()))
    print('engine roll and shift',len(poses),min(poses))
    assert len(poses)==49 and min(poses)[0]>0
    installed[0].setTransform(fcl.Transform(np.eye(3),np.zeros(3)))
    return installed


def filter_sweep(parts,installed):
    access=json.loads(Path('dist/access06.json').read_text())['filter']
    moving={k:parts[k][:2] for k in access['ids']}
    assert len(moving)==14
    cup=bore([-300,-152,-171],[-269,-152,-171],43,96)-bore([-296,-152,-171],[-268,-152,-171],40.25,96)
    mesh=cup.to_mesh64()
    moving['cup']=mesh.vert_properties,mesh.tri_verts
    body=build(moving)[0]
    pivot=np.array(access['pivot'])
    poses=[]
    for x,z,deg,_,_ in access['poses']:
        R=rot([1,0,0],np.deg2rad(deg))
        body.setTransform(fcl.Transform(R,pivot+[-x,0,z]-R@pivot))
        poses.append((*closest(body,installed),x,z))
    print('installed filter and cup',len(poses),min(poses))
    assert len(poses)==601 and min(poses)[0]>8


if __name__=='__main__':
    vehicle=assembly()
    filter_sweep(vehicle,mounted_screen(vehicle))
