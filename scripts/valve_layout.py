"""ME(H6DO)-2/3, ME-03338, ME-04445. All coordinates in crank-local mm.
Build the port and carrier negatives in double precision before Blender packaging.
"""
import json, math
from pathlib import Path
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, OpType

import sys
sys.path.insert(0,str(Path('blender/scripts').resolve()))
from flange06 import RH_STUD_Y
timing=json.loads(Path('dist/timing-layout.json').read_text())
crank=json.loads(Path('crank-reference.json').read_text())['values']
W,H=timing['camStation'],timing['camHeight']
pitch=crank['pinPitchMM']['value']
events={
 'intake':dict(start=370,end=614,range=50,length=103.5,lash=.2,height=45.95,stem=5.46,radius=16.35),
 'exhaust':dict(start=136,end=364,range=-40,length=103.2,lash=.35,height=44.7,stem=5.45,radius=14.65)}
for g in events.values():
    g['rise']=round(g['height']-36,3)
    g['lift']=round(g['rise']-g['lash'],3)
    g['mid']=(g['start']+g['end'])/2
    g['distance']=g['length']+2.65+g['lash']+18
    g['angle']=math.asin((H-18.5)/g['distance'])
    g['exponent']=1.62
    g['half']=(g['end']-g['start'])/4/math.sqrt(1-(g['lash']/g['rise'])**(1/g['exponent']))

layout=dict(events=events,camX=W,camZ=H,bucketOD=32.966,springSet=31,
 firing=crank['firingOrder']['value'],valves=[],banks={})
def hole(p,q,r,n=40,r2=None):
    p=np.array(p);delta=np.array(q)-p
    length=np.linalg.norm(delta);a=delta/length
    b=np.cross(a,[0,0,1] if abs(a[2])<.8 else [1,0,0])
    b/=np.linalg.norm(b)
    return M.cylinder(length,r,r if r2 is None else r2,n).transform(np.column_stack([b,np.cross(a,b),a,p]))
def prism(poly,start,length):
    return CS([np.array(poly,dtype=float)]).extrude(length).transform(np.array([[0,0,1,start],[1,0,0,0],[0,1,0,0]],float))
def serialize(obj):
    assert obj.status().name=='NoError' and obj.volume()>0
    mesh=obj.simplify(.012).to_mesh()
    return [mesh.vert_properties.tolist(),mesh.tri_verts.tolist()]
headform=[(-181,-74),(-161,-87),(-140,-87),(-128,-98),(131,-98),(146,-85),(179,-85),(185,-65),(185,86),(150,86),(138,99),(-145,99),(-165,89),(-181,89)]
shells={}
for bank,k in [('RH',-1),('LH',1)]:
    # 11039AC042 RH casting, ME-03445. The forward edge rises above
    # the first port shoulder. Keep the cap ledge outside the cam deck.
    contour=headform
    if bank=='RH':
        contour=[(-181,-74),(-173,-78),(-164,-82),(-151,-84),
                 (-139,-86),(-129,-89),(-121,-94),(-116,-98),*headform[4:]]
    head=prism(contour,203.2,124)
    depth=next(r['depth'] for r in timing['routes'] if r['key']==bank)
    stations=[(n,(n-3.5)*pitch) for n in range(1 if k==-1 else 2,7,2)]
    journals=[-167.8,stations[0][1]+pitch,stations[1][1]+pitch,167]
    layout['banks'][bank]=dict(k=k,depth=depth,journals=journals)
    cuts=[]
    for s in (1,-1):
        # Open longitudinal cam decks, front seal passages and cap feet.
        cuts.append(M.cube([60,350,62],True).translate([316,1,56*s]))
        cuts.append(hole([W,-188,H*s],[W,182,H*s],21.3))
    for y in [stations[0][1]-42,stations[0][1]+pitch,stations[1][1]+pitch,stations[2][1]+42]:
        for z in [-46.45,46.45]:
            cuts.append(hole([201,y,z],[289,y,z],5.55,28))
            cuts.append(hole([264,y,z],[288,y,z],9,36))
    for j,(n,y) in enumerate(stations):
        # Shallow chamber and plug well. Ports merge into the registered flanges.
        cuts.extend([hole([202,y,0],[214.6,y,0],45.9,80,28),
          hole([212,y,0],[333,y,0],7.3),hole([241,y,0],[330,y,0],12.65),
          hole([234,y,108],[234,y,65],23.95),hole([254,82*(j-1),-109],[254,82*(j-1),-67],18)])
        for hand in [-1,1]:
            if bank=='RH' and (j,hand) not in RH_STUD_Y:continue
            stud=RH_STUD_Y[j,hand] if bank=='RH' else 82*(j-1)+22*hand
            cuts.append(hole([254+31*hand,stud,-106],[254+31*hand,stud,-74],5.6,24))
        for typ,s in [('intake',1),('exhaust',-1)]:
            g=events[typ]
            A=np.array([math.cos(g['angle']),0,s*math.sin(g['angle'])])
            for hand in [-1,1]:
                yc=y+hand*19
                P=np.array([W,yc,H*s])-g['distance']*A
                def V(t):return P+t*A
                layout['valves'].append(dict(n=n,bank=bank,kind=typ,slot='A' if hand<0 else 'B',y=yc,
                    origin=(P*[k,1,1]).tolist(),axis=(A*[k,1,1]).tolist()))
                cuts.extend([hole(V(-13),V(8),g['radius']+1.45,56),
                  hole(V(7),V(30),g['radius']-2),hole(V(25),V(65),5.18),
                  hole(V(61.4),V(131),16.53,96)])
                dest=[234,y,75] if s==1 else [254,(j-1)*82,-77]
                cuts.append(hole(V(19),dest,11.55,36,13.6))
    if bank=='RH':
        # Shallow recessed squares leave a cast lattice outboard of the
        # machined exhaust face. Avoid the four exterior carrier lands.
        for start,stop in [(-108,-70),(-50,48),(70,123)]:
            for ys in range(start,stop-4,6):
                for xs in (301,307,313,319):
                    cuts.append(M.cube([4.4,4.4,2.4],True).translate([xs,ys,-98]))
    head=head-M.batch_boolean(cuts,OpType.Add)
    print(bank,head.status(),head.num_tri(),head.volume())
    shells[bank]=serialize(head)
Path('.work/station06/heads.json').write_text(json.dumps(shells,separators=(',',':')))
Path('dist/valvetrain.json').write_text(json.dumps(layout,indent=2)+'\n',newline='\n')
