"""Compare the 2010 EZ36D block drawing with the installed model.

Run from the repository root after passages.py. This writes an engineering
inventory, never a tightening guide or a nominal fastener dimension.
"""
from pathlib import Path
import argparse
import csv
import json
import re
from passages import bore, load, pitch, root, solid

# ME-03430 and ME-03432 are both drawn with the front to the right.
# Each row below is stored from the front to the rear. ME-03431 is reversed.
ORDERS = {
    "high": ([4, 6, 12, 14, 9, 7, 1], [11, 9, 3, 1, 6, 8, 14]),
    "low": ([2, 8, 10, 13, 11, 5, 3], [13, 7, 5, 2, 4, 10, 12]),
}
for column in range(2):
    assert sorted(n for pair in ORDERS.values() for n in pair[column]) == list(range(1,15))

assets = Path("dist/assets")
installed = load(assets, ["ez36"])
section = load(assets, ["ez36-case"])
cores = {k: solid(*v) for k,v in json.loads((root/"passages.json").read_text())["cores"].items()}
# This script records the pre-cut geometry at 8254051. A fresh export
# uses different axes. Protect the source map used by check_case_joint.py.
if any(data.get("caseSeat") for _,_,data in installed.values()):
    raise SystemExit("For the revised block run scripts/check_case_joint.py. The historical audit requires the pre-cut export at 8254051.")
legacy = [name for name in installed if re.fullmatch(r"ez\.[LR]H\.main\.(boss\.\d+|cap\.\d+\.(seat|hex))",name)]
print("Legacy top hardware meshes",len(legacy))
for name in legacy:
    if name.endswith(".hex"):
        v = installed[name][0]
        print(name, "center of bounds", ((v.max(0)+v.min(0))/2).round(2))

def material_depth(s, y, z):
    hits = s.ray_cast((-205,y,z), (-0.001,y,z))
    assert len(hits)%2 == 0, (y,z,hits)
    coords = [h.position[0] for h in hits]
    return sum(b-a for a,b in zip(coords[::2],coords[1::2]))

# Negative X is vehicle RH. Test one bank from outside the headless
# deck, stopping short of the split. No inference of actual tool diameter.
bank = {}
for tag, objects, casting, deck in [
    ("installed",installed,"ez.RH.crankcase","ez.RH.deck"),
    ("section",section,"case06.RH.casting","case06.RH.deck")
]:
    bank[tag] = [solid(*objects[k][:2]) for k in [casting,deck]]
# Centre spacing of circle pairs in page points, taken from the vector
# paths on US H6 PDF pp. 209 and 210. Do not use as manufacturing data.
# Each view has its own six-pitch scale. Half the pair spacing is a
# less sensitive estimate than assuming a crank axis pixel location.
scale30 = 6*pitch/(365.20-180.15)
scale31 = 6*pitch/(411.65-221.11)
spans30 = [307.48-231.72,308.04-231.16]*3+[301.03-239.03]
spans31 = [260.46-183.18]*6+[252.75-189.41]
sleeves = {k:solid(*obj[:2]) for k,obj in installed.items() if ".cylinder.liner." in k}
# The five upper centres from ME-03432, with arrows confirmed against
# ME-03433. The last one projects above the earlier case envelope.
upper = [(384.71,437.62),(319.18,445.63),(257.88,445.63),(196.36,442.52),(168.39,405.14)]
for i,(u,v) in enumerate(upper,1):
    print("Approximate upper",i,"Y and Z",round((272.675-u)*scale30,1),round((513.56-v)*scale30,1))

def check_manual(filename):
    import pymupdf
    with pymupdf.open(filename) as doc:
        for page, stages in [(209,[0]),(210,[1]),(211,[1,1])]:
            words = doc[page-1].get_text("words")
            marks = sorted((w[1],w[0],int(w[4][1:-1])) for w in words
                           if re.fullmatch(r"\(\d+\)",w[4]))
            assert len(marks)==len(stages)*14
            for i,stage in enumerate(stages):
                for offset,key in [(0,"high"),(7,"low")]:
                    start = 14*i+offset
                    front_first = sorted(marks[start:start+7],key=lambda t:-t[1])
                    assert [m[2] for m in front_first]==ORDERS[key][stage]
        def centres(page, widths, limit):
            result = []
            for item in doc[page-1].get_drawings():
                rect = item["rect"]
                if (rect.y0 < limit and abs(rect.width-rect.height)<.05 and
                        any(abs(rect.width-w)<.02 for w in widths)):
                    result.append((round((rect.x0+rect.x1)/2,2),round((rect.y0+rect.y1)/2,2)))
            return sorted(result)
        for p,widths,spans,extent in [(209,[13.54,12.11],spans30,185.05),(210,[9],spans31,190.54)]:
            points = centres(p,widths,340)
            assert len(points)==14 and abs(points[-1][0]-points[0][0]-extent)<.02
            pairs = list(zip(points[::2],points[1::2]))
            if p==209:
                pairs.reverse()
            for (a,b),span in zip(pairs,spans):
                assert abs(a[0]-b[0])<.02 and abs(b[1]-a[1]-span)<.02
        assert centres(210,[5.62,5.66],450)==upper[::-1]
        print("Verified 56 callouts, 28 row centres and five upper centres")

parser = argparse.ArgumentParser()
parser.add_argument("--manual",help="Optional 2010 US H6 service PDF for source checks")
manual = parser.parse_args().manual
if manual:
    check_manual(manual)

rows = []
for j in range(7):
    y = round((j-3)*pitch,4)
    for level, (release,fit) in ORDERS.items():
        z = 59 if level=="high" else -59
        row = dict(seat=f"M{j+1}.{level}", ME03430=release[j], ME03432=fit[j],
                   inlay="yes" if j<6 else "no", modelYmm=y, modelZmm=z)
        direction = 1 if level=="high" else -1
        row["estimatedZ30mm"] = round(direction*spans30[j]*scale30/2,2)
        row["estimatedZ31mm"] = round(direction*spans31[j]*scale31/2,2)
        assert abs(row["estimatedZ30mm"]-row["estimatedZ31mm"])<1.6
        for tag, parts in bank.items():
            depths = [round(material_depth(p,y,z),4) for p in parts]
            if tag=="installed":
                row["castingOnAxisMM"],row["deckOnAxisMM"] = depths
            else:
                assert depths == [row["castingOnAxisMM"],row["deckOnAxisMM"]]
        # Is there a continuous 10 mm diameter void up to the split
        # at the old shank and a wet core in the old recess extension?
        shank = bore((-104,y,z),(-0.01,y,z),5,48)
        recess = bore((-205,y,z),(-105,y,z),8.4,48)
        row["RHShankProbeOverlapMM3"] = round((shank ^ bank["installed"][0]).volume(),5)
        for k,core in cores.items():
            row[k+"RecessGapMM"] = round(recess.min_gap(core,500),4)
        # Alternative axes from the two drawings. Screen the proposed
        # recess against the liner and coolant before changing any solids.
        z2 = (row["estimatedZ30mm"]+row["estimatedZ31mm"])/2
        for side,k in (("RH",-1),("LH",1)):
            trial = bore((k*186,y,z2),(k*105,y,z2),8.4,48)
            row[side+"TrialCoolantGapMM"] = round(trial.min_gap(cores["coolant"],500),4)
            liners = [s for name,s in sleeves.items() if "."+side+"." in name]
            assert len(liners)==3
            row[side+"TrialLinerGapMM"] = round(min(trial.min_gap(s,500) for s in liners),4)
            row[side+"TrialLinerOverlapMM3"] = round(sum((trial^s).volume() for s in liners),4)
        rows.append(row)
assert sum(r["inlay"]=="yes" for r in rows)==12
with Path("documentation/phase06-case-bolts.csv").open("w",newline="",encoding="utf8") as f:
    writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
print("RH exits obstructed",sum(r["castingOnAxisMM"]+r["deckOnAxisMM"]>0 for r in rows),"/ 14")
