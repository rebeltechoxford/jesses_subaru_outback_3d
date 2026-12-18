"""Extra check for fully buried parts missed by surface crossings."""
import sys,json
from pathlib import Path
import numpy as np
from contact_volume import load
def check():
    report=json.loads(Path('.work/viewer-contacts.json').read_text())
    solids=load('dist/assets',set(report))
    names=list(solids)
    bounds=np.array([solids[n][0].bounding_box() for n in names])
    count=0
    buried=[]
    for a,box in zip(names,bounds):
        x=solids[a][0]
        if a.startswith('running.'):
            assert len(x.decompose())==1,a
        candidates=np.all(bounds[:,:3] <= box[:3]+.001,axis=1)&np.all(bounds[:,3:] >= box[3:]-.001,axis=1)
        for i in np.flatnonzero(candidates):
            b=names[i]
            if a==b or b in report[a]['intersects']:continue
            count+=1
            v=(x ^ solids[b][0]).volume()
            if v>.01:buried.append([a,b,round(v,3)])
    print(count,'candidates',len(buried),'buried',buried[:20])
    assert not buried,buried
if __name__=='__main__':check()
