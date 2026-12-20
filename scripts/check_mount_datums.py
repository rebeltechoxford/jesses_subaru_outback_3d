"""Check transverse closure of BS-86/87 against BS-63/64 and the installed meshes."""
import json
from math import sqrt, dist
from pathlib import Path

from linked_sweep import load

root = Path('dist')
frame = load(root/'assets',['frames'])
bracket = load(root/'assets',['front-mount'])

# Each row spans two outer points and two inboard nut seats. Express all
# coordinates as differences so moving the whole powertrain cannot hide a mismatch.
def run(width, fore, height, diagonals):
    def inner(w,dy,dz,ds):
        return w-sum(sqrt(d*d-dy*dy-dz*dz) for d in ds)
    return dict(width=width,fore=fore,height=height,diagonals=diagonals,
        spacing=inner(width,fore,height,diagonals),
        # Sensitivity to rounding each published input to its nearest mm.
        # Height differences combine two independently rounded levels.
        low=inner(width-.5,fore-.5,height-1,[d+.5 for d in diagonals]),
        high=inner(width+.5,fore+.5,height+1,[d-.5 for d in diagonals]))

front = run(925,49,103-45,[422,420])
rear = run(504,1375,45-36,[1391,1406])
assert rear['high'] < front['low']
data = dict(front=front,rear=rear,points={},inferred={},gaps={})
for i,side in enumerate(('RH','LH')):
    def anchor(suffix):
        return frame['structure.ub.'+side+'.'+suffix+'.flange'][2]['anchorMM']
    a,b = anchor('front'),anchor('at')
    part = bracket['fit.'+side+'.saddle.boss.0']
    c = part[2]['anchorMM']
    assert abs(dist(a,c)-front['diagonals'][i])<.001
    assert abs(a[1]-c[1]-49)<.001 and abs(b[1]-c[1]-1376)<.001
    assert abs(a[2]-c[2]-58)<.001 and abs(c[2]-b[2]-9)<.001
    data['points'][side] = dict(p72=a,p78=b,p93=c)
    d = rear['diagonals'][i]
    x = b[0]+(1 if i==0 else -1)*sqrt(d*d-rear['fore']**2-rear['height']**2)
    data['inferred'][side] = [x,b[1]-rear['fore'],c[2]]
    data['gaps'][side] = dict(actual=dist(b,c),difference=dist(b,c)-d,
        requiredFore=sqrt(d*d-(b[0]-c[0])**2-(b[2]-c[2])**2))
for key,width in [('p72',925),('p78',504),('p93',front['spacing'])]:
    assert abs(dist(*(p[key] for p in data['points'].values()))-width)<.001
assert abs(dist(*data['inferred'].values())-rear['spacing'])<.001
print(front,rear,data['gaps'])
(root/'mount-datums.json').write_text(json.dumps(data,indent=2)+'\n',newline='\n')
template=Path('scripts/mount-datums.html').read_text(encoding='utf8')
assert template.count('DATUM_REPORT')==1
(root/'systems/mount-datums.html').write_text(template.replace('DATUM_REPORT',json.dumps(data)),encoding='utf8',newline='\n')
