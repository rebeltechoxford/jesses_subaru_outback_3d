"""Closed inspection sections from installed solids. Stage and verify exports."""
from pathlib import Path
import sys,json
from passages import load,solid,serialize,bore
root=Path('dist/assets')
check='--verify' in sys.argv
data=load(root,['ez36','ez36-passages']+(['ez36-seats'] if check else []))
rows=json.loads(Path('dist/main-shells.json').read_text())['stations']
sections=[]
peak=0
for row in rows:
    n,side,y=row['main'],row['bank'],row['yMM']
    for flow in [False,True]:
        if flow and side!='LH':continue
        source='flow.pressure' if flow else row['installedSeat']
        name=('feed.' if flow else 'seat.')+row['id']
        radius=46 if flow else 42.6
        limit=bore((0,y-9.5,0),(0,y+9.5,0),radius,128)
        obj=(solid(*data[source][:2])^limit).simplify(.0001)
        assert len(obj.decompose())==1 and obj.volume()>5
        if check:
            v,f,d=data[name]
            exported=solid(v,f)
            assert d['parentPart']==source and d['shellID']==row['id']
            delta=abs((exported-obj).volume())+abs((obj-exported).volume())
            peak=max(peak,delta)
            print(name,round(delta,6))
            assert delta<.06
        else:
            sections.append(dict(source=source,name=name,side=side,shellID=row['id'],
                material='Oil guide' if flow else 'Ground steel' if n==7 else 'Cast aluminium',
                label=('Pressure passage' if flow else 'M7 iron seat' if n==7 else 'Saddle section'),
                mesh=serialize(obj)))
if check:
    print('Maximum volume discrepancy',peak)
else:
    assert len(sections)==21
    Path('.work/shell06/sections.json').write_text(json.dumps(sections,separators=(',',':')))
    print('Sections',len(sections))
