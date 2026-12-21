"""Check the as-exported negative spaces and trim display fills at the outlets."""
import csv
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from case_joint import cut_case
from passages import pitch, merge, head_blank, M, bore, load, root, serialize, solid
data=json.loads((root/'passages.json').read_text())
base=load(root,['unported'])
current=load('dist/assets',['ez36'])
section=load('dist/assets',['ez36-case'])
original={k:solid(*base[k][:2]) for k in data['solids']}
cut_case(original,pitch,root,load,solid,bore,merge)
for bank in ('LH','RH'):original[f'ez.{bank}.cylinder.head']=head_blank(bank)
carved={k:solid(*current[k][:2]) for k in original}
from rear_joint import seat
from pan_mounts import case_support
for bank in ('LH','RH'):
    key=f'ez.{bank}.crankcase'
    original[key]=case_support(bank,original[key]-seat())
    carved[key]+=solid(*current[f'ez.{bank}.journal.insert'][:2])
cores={k:solid(*obj) for k,obj in data['cores'].items()}
from hot_outlets import throat
cores['coolant']+=throat('LH')+throat('RH')
report={'method':'Compare uncut solids with the installed GLB. Ports are classified where each cutter exits the eight original solids. Dimensions are estimated. No hydraulic or thermal solver.',
        'cores':{},'castings':{},'sharedMM3':{},'units':'mm'}
for a,b in combinations(cores,2):
    shared=(cores[a]^cores[b]).volume()
    assert shared<1.e-7
    report['sharedMM3'][a+'-'+b]=round(shared,6)
for n,m in carved.items():
    delta=original[n].volume()-m.volume()
    assert delta>0
    row=report['castings'][n]={'removedMM3':round(delta,3)}
    if n.endswith(('crankcase','deck')):
        casekey='case06.'+n.split('.')[1]+('.casting' if n.endswith('crankcase') else '.deck')
        study=solid(*section[casekey][:2])
        if n.endswith('crankcase'):
            study+=solid(*section[casekey.replace('.casting','.journal.insert')][:2])
        assert abs(study.volume()-m.volume())<.05
        row['caseMatched']=True

rows=[]
wet={}
for kind,m in cores.items():
    outside=m
    expected,actual=0,0
    for n,a in original.items():
        outside=outside-a
        expected+=(m^a).volume()
        actual+=(m^carved[n]).volume()
    openings=[]
    for c in outside.decompose():
        if c.volume()<.05:continue
        x,y,z=np.mean(np.array(c.bounding_box()).reshape(2,3),axis=0)
        port=None
        if kind=='coolant':
            if z < -105:port='Block inlet'
            if z > 93:port='Head outlet' if abs(x)>200 else 'Heater supply'
        elif kind=='pressure':
            if z < -105:port='Pan oil supply'
            if abs(x)<20 and -33<z<-27:port='Main bearing saddle'
            if abs(x)>285:port='Cam feed' if abs(z)>50 else 'Oil control feed'
        elif kind=='return':
            if abs(x)>285:port='Lower cam recess'
            if z < -105:port='Pan drain'
        assert port,(kind,x,y,z)
        openings.append(port)
        rows.append([kind,port,'LH' if x>0 else 'RH',round(x,3),round(y,3),round(z,3)])
    pieces=len(m.decompose())
    assert pieces=={'return':2,'pressure':7,'coolant':1}[kind]
    assert len(openings)==dict(pressure=35,coolant=5,**{'return':4})[kind]
    if kind=='pressure':
        assert openings.count('Main bearing saddle')==7 and openings.count('Cam feed')==16
        assert openings.count('Oil control feed')==4
    # Remove extensions used to cut clean through the terminal faces.
    view=m ^ M.cube([700,400,200]).translate([-350,-200,-106])
    if kind=='coolant':
        # The sloping LH roof reaches above the old 94 mm heater cutoff.
        view+=m ^ M.cube([20,20,6]).translate([200,-164,93])
        # The two head passages finish at different heights. Trim each
        # display core to the casting, just inside the fitted outlet.
        for bank in ('LH','RH'):
            face=original['ez.'+bank+'.cylinder.head']
            excess=throat(bank)-face
            view-=excess.translate([0,0,-.012])
    # Follow the actual stepped cam recess. OCV feeds cross its front edge.
    for sign in [-1,1]:
        for vertical in [-1,1]:
            view=view-M.cube([60,350,62],True).translate([sign*316,1,vertical*56])
    if kind=='pressure':
        view=(view-bore((0,-184,0),(0,184,0),34.04,128)).simplify(.0001)
    assert len(view.decompose())==pieces
    wet[kind]=serialize(view)
    print(kind,len(openings),pieces,expected,actual,flush=True)
    # Quantify numerical residue from triangulation and GLB quantization.
    assert actual<.0001*expected
    report['cores'][kind]=dict(outletsAndInlets=len(openings),connectedVolumes=pieces,
        expectedCutMM3=round(expected,3),numericalResidualMM3=round(actual,5))
error=sum(v['removedMM3'] for v in report['castings'].values())-sum(v['expectedCutMM3'] for v in report['cores'].values())
print('net cut discrepancy',error)
assert abs(error)<30
report['netCutDiscrepancyMM3']=round(error,4)
(root/'wet.json').write_text(json.dumps(wet,separators=(',',':')))
with Path('dist/passage-ports.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['circuit','interface','side','cutter_exit_center_x','cutter_exit_center_y','cutter_exit_center_z'])
    writer.writerows(sorted(rows))
Path('dist/passage-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
