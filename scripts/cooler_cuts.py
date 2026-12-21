"""Create local cut faces at the two cooler inspection stations."""
from pathlib import Path
from manifold3d import CrossSection as CS,triangulate
import json
import numpy as np
from saddle import PAD,GAL,WALL,LAND,C,load,solid

def build():
    a=load('dist/assets',['ez36','ez36-oil','ez36-galleries'])
    tags={PAD:'pad',WALL:'casting',LAND:'land',GAL:'runner',C+'heat.exchanger':'body',
          C+'cooler.connector':'union',C+'cooler.o.ring':'seal'}
    tags.update({C+'oil.cooler.plate.'+str(i):'body' for i in range(8)})
    for k,(_,_,d) in a.items():
        if d.get('part') in ('Bearing supply','Pump to cooler','Filtered return','Supply to cooler','Oil stack'):
            tags[k]='oil'
        if d.get('part')=='Water stack':tags[k]='coolant'
    out={}
    for y in (152,159):
        meshes=[]
        for k,tag in tags.items():
            m=solid(*a[k][:2]).rotate([-90,0,0]).slice(y)
            section=(m^CS.square([140,110]).translate([-231,-220])).simplify(.002)
            if section.area()<.001:continue
            loops=section.to_polygons()
            xy=np.concatenate(loops)
            faces=triangulate(loops)
            u,v,w=xy[faces].transpose(1,0,2)
            d,e=v-u,w-u
            area=(d[:,0]*e[:,1]-d[:,1]*e[:,0]).sum()/2
            assert abs(area-section.area())<.001
            meshes.append(dict(id=k,tag=tag,xy=np.rint(1000*xy).astype(int).ravel().tolist(),
                               triangles=faces.ravel().tolist()))
        out[y]=meshes
        print(y,len(meshes),[m['id'] for m in meshes if m['tag']=='oil'])
    Path('dist/cooler-cuts.json').write_text(json.dumps(out,separators=(',',':'))+'\n',newline='\n')
if __name__=='__main__':build()
