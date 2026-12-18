"""Measure intersection volume from the three static viewer GLBs in mm.
Use Python 3.14, numpy, manifold3d 4.0.0 and trimesh 5.2.1.
"""
from pathlib import Path
import csv, json, struct, sys
import numpy as np
from manifold3d import Mesh64, Manifold, Error, ManifoldError
import trimesh
def load(folder, names):
    out={}
    for filename in ['suspension','structure','frames']:
        data=(Path(folder)/(filename+'.glb')).read_bytes()
        size=struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:20+size])
        def array(idx):
            ac=doc['accessors'][idx]
            buf=doc['bufferViews'][ac['bufferView']]
            dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']]
            dim={'VEC3':3,'SCALAR':1}[ac['type']]
            return np.ndarray((ac['count'],dim),dt,data,28+size+buf.get('byteOffset',0)+ac.get('byteOffset',0),(buf.get('byteStride',np.dtype(dt).itemsize*dim),np.dtype(dt).itemsize))
        for idx in doc['scenes'][doc['scene']]['nodes']:
            node=doc['nodes'][idx]
            key=node.get('extras',{}).get('occurrence')
            if key not in names:continue
            assert 'matrix' not in node and not node.get('children')
            ps=doc['meshes'][node['mesh']]['primitives']
            assert len(ps)==1
            p=ps[0]
            vs=array(p['attributes']['POSITION']).astype(float)*node.get('scale',[1,1,1])
            if 'rotation' in node:
                x,y,z,w=node['rotation']
                vs=vs@trimesh.transformations.quaternion_matrix([w,x,y,z])[:3,:3].T
            vs=np.ascontiguousarray((vs+node.get('translation',[0,0,0]))*1000)
            fs=array(p['indices']).reshape(-1,3).astype(np.uint64)
            capped=False
            try:m=Manifold(Mesh64(vs,fs).merge(.0001))
            except ManifoldError:
                # Adjacent frame pressings have separately modeled end plates.
                # Cap only these ends on disposable measurement geometry.
                assert key.startswith('structure.'),key
                tri=trimesh.Trimesh(vertices=vs,faces=fs,process=True)
                extra=[]
                for loop in tri.outline().discrete:
                    center=len(tri.vertices)+len(extra)
                    ids=[np.argmin(np.linalg.norm(tri.vertices-v,axis=1)) for v in loop]
                    if ids[0]!=ids[-1]:raise ValueError(key)
                    extra.append(np.mean(loop[:-1],axis=0))
                    fs2=[[center,i,j] for i,j in zip(ids,ids[1:])]
                    tri.faces=np.vstack([tri.faces,fs2])
                tri.vertices=np.vstack([tri.vertices,extra])
                tri.fix_normals()
                m=Manifold(Mesh64(np.array(tri.vertices),np.array(tri.faces,dtype=np.uint64)).merge(.0001))
                capped=True
            assert m.status()==Error.NoError and m.volume()>0,(key,m.status(),m.volume())
            out[key]=(m,capped)
    assert names==set(out), names-set(out)
    return out
def pairs(path):
    rows=csv.DictReader(Path(path).open(encoding='utf8'))
    return sorted({tuple(sorted((r['occurrence'],b))) for r in rows for b in r['surface_contacts'].split(' | ') if b})
def run(folder,source,out,extra=None):
    contacts=sorted(set(pairs(source)) | (set(pairs(extra)) if extra else set()))
    solids=load(folder,{s for pair in contacts for s in pair})
    rows=[]
    for a,b in contacts:
        (x,capx),(y,capy)=solids[a],solids[b]
        intersection=x^y
        vol=max(0,intersection.volume())
        assert intersection.status()==Error.NoError,(a,b)
        rows.append([a,b,round(vol,7),round(100*vol/min(x.volume(),y.volume()),6),capx or capy])
    Path(out).write_text(json.dumps(rows,indent=1)+'\n')
    print(len(rows),'pairs',sum(x[2]>.01 for x in rows),'over 0.01 mm3',sum(x[4] for x in rows),'pairs with frame end caps')
if __name__=='__main__':run(*sys.argv[1:])
