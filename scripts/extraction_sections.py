"""Section faces for the extraction viewer, from the shipped EZ36 block.
Local 2D coordinates are engine X and Z in mm. Slices are display aids only.
"""
import json
from pathlib import Path

from manifold3d import triangulate
import numpy as np
from passages import load, solid

root = Path('dist')
items = load(root/'assets', ['ez36-case'])
shapes = {k:solid(v,f).rotate([90,0,0]) for k,(v,f,m) in items.items()}
out = {}
for n in range(1,7):
    bank = 'LH' if n%2==0 else 'RH'
    prefix = 'case06.'+bank+'.'
    liner = prefix+'liner.'+str(n)
    v = items[liner][0]
    y = round(float((v[:,1].min()+v[:,1].max())/2),4)
    cuts = []
    for offset in (0,16):
        faces = {}
        for k in (prefix+'casting', prefix+'deck', liner):
            # Rotating around X maps (x,y,z) into (x,-z,y).
            cross = shapes[k].slice(y+offset).simplify(.003)
            rings = cross.to_polygons()
            verts = np.concatenate(rings)
            verts[:,1] *= -1
            indices = np.array(triangulate(rings))
            a,b,c = verts[indices].transpose(1,0,2)
            u,v = b-a,c-a
            area = np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]).sum()/2
            assert abs(area-cross.area())<.00001 and area>0
            faces[k] = dict(points=verts.round(5).tolist(),indices=indices.ravel().tolist())
        cuts.append(dict(y=y+offset,faces=faces))
    out[str(n)] = cuts
(root/'extraction-sections.json').write_text(json.dumps(out,separators=(',',':'))+'\n',newline='\n')
print('Checked 36 filled cut faces on six bores')
