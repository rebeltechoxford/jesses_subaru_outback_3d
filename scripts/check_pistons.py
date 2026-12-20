"""Audit every installed piston in its own pin frame, millimetres.
ME-02066 and ME-02067 are initial orientation figures, not running poses.
"""
import json
from itertools import combinations
from pathlib import Path
import numpy as np
from passages import load,solid,bore

assets=Path("dist/assets")
parts=load(assets,["ez36-internals"])
case=load(assets,["ez36"])
rows=[]
gaps={"top":(180,.225),"second":(0,.45),"oil.upper":(155,.35),"oil":(-25,.38),"oil.lower":(35,.35)}
for n in range(1,7):
    prefix=f"ezi.cyl.{n}."
    b=1 if n%2==0 else -1
    bank="LH" if b==1 else "RH"
    pin=parts[prefix+"pin"][0]
    wrist=(pin.min(0)+pin.max(0))/2
    assert abs(wrist[1]-(n-3.5)*49.2)<.0001 and abs(wrist[2])<.0001
    solids={}
    points={}
    for key,(v,f,m) in parts.items():
        if m["body"]!=f"piston.{n}":continue
        assert key.startswith(prefix) and m['channel']==bank and m['cylinder']==n
        ident=key[len(prefix):]
        points[ident]=(v-wrist)*[b,1,b]
        solids[ident]=solid(points[ident],f)
        assert len(solids[ident].decompose())==1
    assert len(solids)==14
    def overlap(a,c):return abs((a^c).volume())
    worst=max((overlap(solids[i],solids[j]),i,j) for i,j in combinations(solids,2))
    assert worst[0]<.001,worst
    for key in ('crown','boss.front','boss.rear','skirt.upper','skirt.lower'):
        assert solids['piston'].min_gap(solids['piston.'+key],1)<.0001
    for side in ('upper','lower'):
        vs=points['piston.skirt.'+side]
        assert vs[:,1].min()<-24 and vs[:,1].max()>24
    # Probe the two crown dots from the vehicle front, and reject a
    # mirrored casting that has them on the rear instead.
    crown=solids['piston.crown']
    def surface(y,z):return overlap(bore([30.69,y,z],[31.4,y,z],.45),crown)
    for z in [-7.2,7.2]:
        assert surface(-29,z)<.0001 and surface(29,z)>.1
    for y in [-20,20]:
        for z in [-31,31]:assert surface(y,z)<.0001
    assert surface(0,0)>.1
    for s in [-1,1]:
        for d in [-24,-12,0,12,24]:
            theta=np.radians(d)
            ray=np.array([0,np.sin(theta),s*np.cos(theta)])
            assert overlap(solids['piston'],bore([18,0,0]+ray*37,[18,0,0]+ray*44,.94))<.0001
    linerID=f"ez.{bank}.cylinder.liner.{(n+1)//2}"
    liner=case[linerID][0]
    radial=np.linalg.norm((liner-wrist)[:,1:],axis=1)
    linerR=radial.min()*np.cos(np.pi/192)
    assert abs(linerR-46)<.0001
    ringData={}
    for key,(deg,width) in gaps.items():
        tag='ring.'+key
        pts=points[tag]
        angle=np.radians(deg)
        normal=np.array([-np.sin(angle),np.cos(angle)])
        direct=np.array([np.cos(angle),np.sin(angle)])
        side=pts[:,1:]@normal
        along=pts[:,1:]@direct
        near=side[(along>42)&(abs(side)<.35)]
        assert len(near)>=8 and abs(near.min()+width/2)<.0001 and abs(near.max()-width/2)<.0001,(tag,near)
        # Test the actual void through the pack and solid witnesses on
        # both sides so a missing or continuous hoop fails independently.
        r=44
        def probe(offset):
            y,z=r*direct+offset*normal
            return overlap(solids[tag],bore([15,y,z],[29,y,z],.05))
        assert probe(0)<.00001 and min(probe(.46),probe(-.46))>.001
        clearance=linerR-np.linalg.norm(pts[:,1:],axis=1).max()
        assert clearance>.0099
        ringData[key]=dict(id=prefix+tag,deg=deg,gapMM=round(float(near.max()-near.min()),5),
            radialMM=round(float(clearance),5),axialMM=np.round([pts[:,0].min(),pts[:,0].max()],4).tolist())
    pinR=np.linalg.norm(points['pin'][:,[0,2]],axis=1).max()
    assert abs(pinR-11)<.0001
    clipData={}
    for sign,key in [(-1,'front'),(1,'rear')]:
        clip=solids['clip.'+key]
        pts=points['clip.'+key]
        a=np.sort(np.mod(np.arctan2(pts[:,2],pts[:,0]),2*np.pi))
        opening=np.degrees(np.max(np.diff(np.r_[a,a[0]+2*np.pi])))
        boss=solids['piston.boss.'+key]
        seat=clip.min_gap(boss,1)
        depth=sign*pts[:,1].mean()
        free=clip.min_gap(solids['pin'],1)
        assert 51.9<opening<52.1 and 30.62<depth<30.64 and .04<seat<.09 and .17<free<.20,(opening,depth,seat,free)
        assert overlap(clip,solids['pin'].translate([0,.6*sign,0]))>.1
        assert overlap(clip.translate([0,.65*sign,0]),boss)>.1
        clipData[key]=dict(openingDeg=round(float(opening),2),pinGapMM=round(free,5),seatGapMM=round(seat,5))
    rows.append(dict(cylinder=n,bank=bank,liner=linerID,front="-Y",rings=ringData,clips=clipData,
                     testedPairs=91,worstOverlapMM3=round(worst[0],8)))
    print(n,bank,worst,clipData,flush=True)
report=dict(scope="Modeled cold inspection only. Estimated machining, coating, expander, clips and clocking. No fit decision.",stations=rows)
Path('dist/pistons.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
