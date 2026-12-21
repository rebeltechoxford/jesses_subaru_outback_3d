"""Reconstruct the pump lobe to the cross-bank bridge. Estimated mm.
Subaru 104-H6 figs. 223-225, 232 and CO-02659 establish the endpoints,
not the casting cross-section. Baselines are PRE-outlet pump and water work.
"""
from water_pump import WALL, chamber, slab, pipe, json, Path, solid, serialize, load
from water import GAL
ROOT=Path('.work/outlet06')
ROUTE=[[83,-168,-146.88731],[83,-154,-146.88731],
       [73,-107,-142.35],[73,-73,-142.35]]
R=4.6

def branch(r):
    return pipe(r,*ROUTE)

def make():
    wall=solid(*json.loads(Path('.work/pump06/water.json').read_text())[WALL])
    sleeve=solid(*json.loads(Path('.work/water06/water.json').read_text())[GAL])
    jacket=next(solid(v,f) for v,f,t in load('dist/assets',['ez36-galleries']).values() if t['part']=='Jacket bridge')
    # Start the stock behind the volute so it cannot refill the impeller pocket.
    # Terminate in the sleeve wall ahead of the original 7.4 mm jacket core.
    stock=branch(7.25).trim_by_plane([0,1,0],-164).trim_by_plane([0,-1,0],80.55)
    cut=branch(R)
    return {WALL:(wall+(stock-sleeve-jacket))-cut,GAL:sleeve-cut}

if __name__=='__main__':
    (ROOT/'new').mkdir(exist_ok=True,parents=True)
    data={}
    for k,m in make().items():
        m=m.simplify(.00009)
        assert len(m.decompose())==1 and m.volume()>0,k
        data[k]=serialize(m)
        solid(*data[k])
        print(k,len(data[k][1]))
    (ROOT/'water.json').write_text(json.dumps(data,separators=(',',':')))
