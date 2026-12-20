"""Installed GOr E11 branch from the oil switch to the existing RH loom.
Engine-local XYZ in mm. WI-173, WI-247/248 and ME-04149 give topology,
not dimensions. Run after check_systems.py, check_extraction.py and check_e11.py.
"""
from pathlib import Path
import json

import fcl
import numpy as np
from scipy.interpolate import CubicSpline

from check_installed_access import assembly, closest
from linked_sweep import build, rot
from passages import M, bore, serialize


FEED = 'ez.RH.coil.feed'
TRUNK = 'ez.RH.harness.trunk'
COVER = 'ez.RH.valve.cover'
LEAD_RADIUS = 1.03
SLEEVE_RADIUS = 2.80
# Front wire exits the crimp horizontally. A wrapped branch crosses the
# rocker cover and turns up between ignition stations 3 and 5 (ME-04149).
KNOTS = np.asarray([
    (-209,-166,-122.1), (-217,-166,-122.1), (-240,-166,-122.1),
    (-298,-164,-119), (-338,-145,-115), (-366,-126,-107),
    (-383,-110,-90), (-384,-69,-61), (-384,-36,-60),
    (-384,7,-62), (-384,28,-49), (-384,29,-42), (-384,29,-38), (-384,29,-34),
    (-384,29,-16), (-385,29,8), (-388,29,33), (-388,29,50.9058),
])


def normalized(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def route():
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(KNOTS,axis=0),axis=1))]
    curve = CubicSpline(t,KNOTS,bc_type=((1,[-1,0,0]),(1,[0,0,1])))
    ticks = np.linspace(0,t[-1],5001)
    first, second = curve(ticks,1), curve(ticks,2)
    radius = np.linalg.norm(first,axis=1)**3 / np.maximum(1e-12,np.linalg.norm(np.cross(first,second),axis=1))
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve(ticks),axis=0),axis=1))]
    n = round(length[-1]/2)
    samples = np.interp(np.linspace(0,length[-1],n+1),length,ticks)
    pts = curve(samples)
    pts[:4,1:] = KNOTS[0,1:]
    # Straight clip bore and parallel terminal junction.
    pts[np.abs(pts[:,2]+32)<7,:2] = [-384,29]
    pts[-3:,:2] = [-388,29]
    pts = pts.round(6)
    lead_end = int(np.argmin(abs(samples-t[5])))
    # Project the previous normal onto each new section plane.
    tangent = normalized(np.gradient(pts,axis=0))
    normals = [np.array([0,-1,0])]
    for v in tangent[1:]:
        normals.append(normalized(normals[-1]-v*(v@normals[-1])))
    normals = np.asarray(normals).round(9)
    ds = np.diff(pts,axis=0)
    sizes = np.linalg.norm(ds,axis=1)
    assert sizes.min()>1.95 and sizes.max()<2.05
    curvature = np.linalg.norm(np.diff(normalized(ds),axis=0),axis=1)/np.minimum(sizes[1:],sizes[:-1])
    minimum = min(radius.min(),1/curvature.max())
    assert minimum>10,minimum
    return pts, normals, lead_end, minimum


def clip(pts,normals):
    # Reconstructed collar and rocker foot. The 5.6 mm wrapped branch is
    # tangent to the collar's 32-sided aperture. No inferred fastener hole.
    foot=M.cube([2,13,13],True).translate([-375.2001,29,-32])
    web=M.cube([5,6,7],True).translate([-378.5,29,-32])
    ring=bore([-384,29,-36],[-384,29,-28],4.7,48)
    # Clock the bore to the same angular stations as the polygonal wrap.
    normal=normals[np.argmin(np.abs(pts[:,2]+32))]
    angle=np.degrees(np.arctan2(normal[1],normal[0]))
    hole=M.cylinder(10,SLEEVE_RADIUS,SLEEVE_RADIUS,32).rotate((0,0,angle)).translate([-384,29,-37])
    item=(foot+web+ring-hole).simplify(.0001)
    assert item.status().name=='NoError' and len(item.decompose())==1
    return serialize(item)


def envelope(pts,normals,r):
    """Solid envelope for installed clearance, including both end faces."""
    v=normalized(np.gradient(pts,axis=0))
    b=np.cross(v,normals)
    a=np.arange(32)[:,None]*(np.pi/16)
    rings=pts[:,None,:]+r*(normals[:,None,:]*np.cos(a)+b[:,None,:]*np.sin(a))
    faces=[]
    for i in range(len(pts)-1):
        for j in range(32):
            x,y=i*32+j,i*32+(j+1)%32
            faces.extend([[x,y,y+32],[x,y+32,x+32]])
    end=(len(pts)-1)*32
    for j in range(1,31):
        faces.extend([[0,j+1,j],[end,end+j,end+j+1]])
    return rings.reshape((-1,3)),np.asarray(faces)


def verify(pts,normals,idx,bracket):
    parts={k:item for k,item in assembly().items() if not k.startswith('p06.e11.')}
    bare=envelope(pts,normals,LEAD_RADIUS)
    sleeve=envelope(pts[idx:],normals[idx:],SLEEVE_RADIUS)
    lead=build({'bare':bare,'wrap':sleeve})[0]
    clip_body=build({'clip':tuple(np.asarray(m) for m in bracket)})[0]
    bounds=np.vstack([bare[0],sleeve[0],bracket[0]])
    low,high=bounds.min(0)-40,bounds.max(0)+40
    candidates={k:(v,f) for k,(v,f,_) in parts.items()
                if (v.max(0)>low).all() and (v.min(0)<high).all()}
    def clearance(obj,exclude):
        return closest(obj,build({k:vf for k,vf in candidates.items() if k!=exclude}))
    free=clearance(lead,FEED)
    clip_gap=clearance(clip_body,COVER)
    print('nonmating clearances',free,clip_gap,flush=True)
    assert min(free[0],clip_gap[0])>1
    mate={}
    for key,obj,other in [
        ('clipToCover',clip_body,build({COVER:parts[COVER][:2]})[0]),
        ('wireToClip',lead,clip_body),
        ('wireToFeed',lead,build({FEED:parts[FEED][:2]})[0]),
        ('feedToTrunk',build({FEED:parts[FEED][:2]})[0],build({TRUNK:parts[TRUNK][:2]})[0])]:
        mate[key]=round(max(0.,float(fcl.distance(obj,other))),5)
        assert mate[key]<.03,(key,mate[key])
    print(mate,flush=True)
    plug=json.loads(Path('dist/e11.json').read_text())['meshes']
    shell=build({k:tuple(np.asarray(a) for a in plug[k]) for k in ['Natural sleeve','Tin receptacle']})
    near=closest(lead,build({'Natural sleeve':tuple(np.asarray(a) for a in plug['Natural sleeve'])}))
    assert near[0]>.45,near
    assert closest(lead,shell)[0]<.001
    # Both filter body and tool cup move with E11 still connected.
    moving={k:(v,f) for k,(v,f,m) in parts.items()
            if m.get('groupID')=='filter' or m.get('section')=='cartridge'}
    assert len(moving)==14
    tool=bore([-300,-152,-171],[-269,-152,-171],43,96)-bore([-296,-152,-171],[-268,-152,-171],40.25,96)
    moving['cup']=tuple(np.asarray(a) for a in serialize(tool))
    assembly_test=build(moving)[0]
    path=json.loads(Path('dist/access06.json').read_text())['filter']
    pivot=np.asarray(path['pivot'])
    installed=build({'bare':bare,'wrap':sleeve,'clip':tuple(np.asarray(a) for a in bracket),
                     **{k:tuple(np.asarray(a) for a in plug[k]) for k in ['Natural sleeve','Tin receptacle']}})
    gaps=[]
    for x,z,deg,_,_ in path['poses']:
        R=rot([1,0,0],np.deg2rad(deg))
        assembly_test.setTransform(fcl.Transform(R,pivot+[-x,0,z]-R@pivot))
        gaps.append(closest(assembly_test,installed))
    print('Filter/cup',len(gaps),min(gaps),flush=True)
    assert len(gaps)==601 and min(gaps)[0]>1
    return dict(leadGapMM=free[0],leadNeighbor=free[1],clipGapMM=clip_gap[0],clipNeighbor=clip_gap[1],
                seatGapsMM=mate,filterPoses=len(gaps),filterGapMM=min(gaps)[0],filterNeighbor=min(gaps)[1])


if __name__=='__main__':
    pts,normals,idx,radius=route()
    bracket=clip(pts,normals)
    checks=verify(pts,normals,idx,bracket)
    report=dict(pointsMM=pts.tolist(),normals=normals.tolist(),diameterMM=2*LEAD_RADIUS,
                sleeveStartIndex=idx,sleeveDiameterMM=2*SLEEVE_RADIUS,clipMesh=bracket,
                lengthMM=round(float(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()),4),
                minimumRadiusMM=round(float(radius),4),checks=checks)
    print(len(pts),'rings, start sleeve',idx,'radius',radius,'length',report['lengthMM'])
    Path('dist/e11-route.json').write_text(json.dumps(report,separators=(',',':'))+'\n',newline='\n')
