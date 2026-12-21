"""ME-03438/40 projected bolt pattern. Pixel picks are estimates, not drill data."""
from pathlib import Path
from math import hypot
import csv
import json
import numpy as np
from manifold3d import CrossSection
from passages import load, solid

# 2010 US H6 PDF p214, 4 px/pt, crop (340,220)-(545,418) pt.
# Looking down on the pan. Numbering is transferred from the opposite
# view on p215. This is an image comparison only.
picks=[(650,492),(365,681),(166,492),(486,681),
       (708,301),(195,681),(96,302),(618,681),
       (752,97),(132,732),(53,122),(688,731)]
p=Path('dist')
a=load(p/'assets',['ez36','ez36-oil'])
pitch=json.loads(Path('crank-reference.json').read_text())['values']['pinPitchMM']['value']
scale=5*pitch/(653-203)
# The six projected ports have five pitches. Use two independent lateral
# datums to assess sensitivity to the model's narrower bank offset.
def plan(x,y,datum):
    return ((datum-x)*scale,-2*pitch+(y-203)*scale)
def mesh(k):return solid(*a[k][:2])
centers={}
for k,(verts,_,_) in a.items():
    if k.startswith('ez.centre.flange.') and k.endswith('.hex'):
        centers[k]=(verts.min(0)+verts.max(0))[:2]/2
assert len(centers)==14
case=mesh('ez.LH.crankcase')+mesh('ez.RH.crankcase')
block=case.slice(-105.95)
land=mesh('ez.centre.upper.pan.flange').slice(-106.75)
bead=mesh('oil.panSeal').slice(-106.35)
rows=[]
for i,(u,v) in enumerate(picks,1):
    for datum,label in [(408,'outline'),(314+44/scale,'feed')]:
        x,y=plan(u,v,datum)
        nearest=min(centers,key=lambda k:hypot(*(centers[k]-[x,y])))
        # Illustrative 8 mm disk, not a dimension sourced for the bolt.
        pad=CrossSection.circle(4,64).translate([x,y])
        rows.append(dict(site=i,datum=label,u=u,v=v,xMM=round(x,2),yMM=round(y,2),
            nearest=nearest,distanceMM=round(hypot(*(centers[nearest]-[x,y])),2),
            blockSupportPct=round(100*(pad^block).area()/pad.area(),2),
            flangeSupportPct=round(100*(pad^land).area()/pad.area(),2),
            onSealMM2=round((pad^bead).area(),3)))
for key in ['outline','feed']:
    items=[row for row in rows if row['datum']==key]
    print(key,'supported',[r['site'] for r in items if min(r['blockSupportPct'],r['flangeSupportPct'])>99.99],
          'on bead',[r['site'] for r in items if r['onSealMM2']>.001],
          'nearest range', min(r['distanceMM'] for r in items),max(r['distanceMM'] for r in items))
with Path('documentation/phase06-evidence/pan-pattern.csv').open('w',newline='') as stream:
    w=csv.DictWriter(stream,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
