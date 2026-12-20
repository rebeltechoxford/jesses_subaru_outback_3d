"""E11 terminal sample in engine-local mm. WI-173 / WI-247.
Gauge, routing, latch and terminal profile unmeasured. This cropped study is
kept out of the installed inventory until a harness route can be established.
"""
import json
from pathlib import Path
import numpy as np
import fcl
from manifold3d import CrossSection
from passages import M, serialize, bore
from linked_sweep import build
from check_installed_access import assembly, closest

def box(a,b,w,h,r):
    section=CrossSection.square([w-2*r,h-2*r],True).offset(r,quality=24)
    return section.extrude(b-a).transform([[0,0,1,a],[1,0,0,-166],[0,1,0,-122.1]])

def rod(a,b,r):
    return bore([a,-166,-122.1],[b,-166,-122.1],r,48)

def make():
    # A natural-colored hollow molded sleeve, a tin female blade and a cut
    # sample of green insulation with an orange tracer over a copper core.
    outside=box(-207,-191,10.4,6.2,1.2)+box(-194,-192,11,6.8,1.3)
    outside+=box(-213,-206,6.2,5,1.25)
    shell=outside-box(-205,-190,8.4,3.6,.55)-rod(-214,-204,1.63)
    terminal=box(-205,-191.7,7.7,2.2,.48)-box(-203.5,-191,6.56,.91,.12)
    terminal+=rod(-209,-205,1.48)-rod(-210,-205,.47)
    shell+=box(-211,-208,6.8,5.45,1.4)-rod(-212,-207,1.63)
    copper=rod(-244,-205,.46)
    sleeve=rod(-242,-209,1.03)-rod(-243,-208,.46)
    # Match the diagram's color code. No stripe width implied.
    strip=M.cube([40,2,.52],True).translate([-225,-167.2,-121.92])
    parts={'Natural sleeve':shell,'Tin receptacle':terminal,'Copper':copper,
           'Green insulation':sleeve-strip,'Orange stripe':sleeve^strip}
    result={}
    for k,a in parts.items():
        assert a.status().name=='NoError' and len(a.decompose())==1 and a.volume()>0,k
        for n,b in parts.items():
            if k<n:assert (a^b).volume()<.001,(k,n)
        result[k]=serialize(a)
    return result

if __name__=='__main__':
    parts=assembly()
    tip='ez.centre.pressure.terminal'
    pieces=make()
    obj=build({k:tuple(np.array(a) for a in vf) for k,vf in pieces.items()})[0]
    terminal=build({tip:parts[tip][:2]})
    fixed=build({k:(v,f) for k,(v,f,_) in parts.items() if k!=tip and not k.startswith('p06.e11.') and
                (v.max(0)>[-290,-190,-145]).all() and (v.min(0)<[-165,-145,-95]).all()})
    gaps=[]
    for x in np.linspace(0,20,81):
        obj.setTransform(fcl.Transform(np.eye(3),np.asarray([-x,0,0.])))
        gap,k=closest(obj,fixed)
        blade=closest(obj,terminal)[0]
        assert min(gap,blade)>0,(x,gap,k,blade)
        gaps.append([round(float(x),2),gap,k,blade])
    print('E11 sleeve sample',len(gaps),'positions. Closest housing',min(gaps,key=lambda g:g[1]),'blade',min(g[3] for g in gaps))
    Path('dist/e11.json').write_text(json.dumps(dict(meshes=pieces,gaps=gaps),separators=(',',':'))+'\n',newline='\n')
