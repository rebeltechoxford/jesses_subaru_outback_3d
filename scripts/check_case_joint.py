"""Independent head-off fit checks on the installed and inspection exports."""
from pathlib import Path
from itertools import combinations
import json, csv
from passages import root, load, solid, bore, merge

assets=Path("dist/assets")
engine=load(assets,["ez36"])
study=load(assets,["ez36-case"])
with open("documentation/phase06-case-bolts.csv") as f:
    drawing=list(csv.DictReader(f))
assert len(drawing)==14
cores={k:solid(*v) for k,v in json.loads((root/"passages.json").read_text())["cores"].items()}
case={k:solid(*v[:2]) for k,v in engine.items() if k.endswith((".crankcase",".deck"))}
section={k:solid(*v[:2]) for k,v in study.items() if k.endswith((".casting",".deck"))}
for side in ('LH','RH'):
    for collection,source,prefix,key in [(case,engine,'ez.','crankcase'),(section,study,'case06.','casting')]:
        k=prefix+side+'.'
        collection[k+key]+=solid(*source[k+'journal.insert'][:2])
hardware={k:solid(*v[:2]) for k,v in engine.items() if v[2].get("caseSeat")}
assert len(hardware)==40
rows=[]
for d in drawing:
    name=d["seat"]
    parts={k.split(".")[-1]:v for k,v in hardware.items() if engine[k][2]["caseSeat"]==name}
    assert set(parts)==({"bolt","washer","inlay"} if d["inlay"]=="yes" else {"bolt","washer"})
    # Independent nominal seat positions from M1–M7 in crank-local mm.
    y=float(d["modelYmm"])
    z=(49.3 if name.startswith("M7") else 60)*(-1 if name.endswith("low") else 1)
    for k,part in parts.items():
        b=part.bounding_box()
        assert abs((b[1]+b[4])/2-y)<.01 and abs((b[2]+b[5])/2-z)<.01
    def probe(x0,x1,r):
        return bore((x0,y,z),(x1,y,z),r,64)
    # Conservative full 18.5 OD swept up to the head shoulder. Inner
    # drive profile, wobble, handle and torque are outside this envelope.
    tool=probe(-207,-107.15,9.25)
    axis=probe(-207,32.95,4.98)
    # Clearance to the geometric boundary of the full proposed cuts.
    void=merge([probe(-205,-105,9.5),probe(-106,0,5.35),probe(0,33,5)])
    gaps={k:round(void.min_gap(v,500),5) for k,v in cores.items()}
    assert min(gaps.values())>0,(name,gaps)
    checks=[]
    for assembly in [case,section]:
        for k,m in assembly.items():
            hits=m.ray_cast((-205,y,z),(70,y,z))
            if ".LH." in k and k.endswith((".crankcase",".casting")):
                assert len(hits)==1 and abs(hits[0].position[0]-33)<.001,(name,k,hits)
            else:
                assert not hits,(name,k,hits)
            assert abs((axis^m).volume())<.0001
            checks.append(tool.min_gap(m,5))
    assert min(checks)>.22,(name,checks)
    assert parts["washer"].min_gap(case["ez.RH.crankcase"],1)<.001
    assert parts["bolt"].min_gap(parts["washer"],1)<.001
    overlaps=[]
    for (k,p),(l,q) in combinations({**case,**parts}.items(),2):
        if k not in parts and l not in parts:continue
        vol=abs((p^q).volume())
        overlaps.append(vol)
        assert vol<.01,(name,k,l,vol)
    print(name,gaps,round(min(checks),4),round(max(overlaps),6),flush=True)
    rows.append(dict(site=name,yMM=y,zMM=z,inlay=d["inlay"]=="yes",coreGapMM=gaps,
                     socketGapMM=round(min(checks),5),maxOverlapMM3=round(max(overlaps),6)))
report=dict(scope="Head-off 18.5 mm OD cylindrical probe. Estimated 12 mm hex and bolt sizes. No torque, drive engagement, compression or service validation.",
            seats=rows)
Path("dist/case-joint.json").write_text(json.dumps(report,indent=2)+"\n",newline="\n")
