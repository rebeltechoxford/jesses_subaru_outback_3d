"""Audit embedded H6 front exhaust finishes and regenerate the part register."""
import csv
import json,struct,numpy as np,io
from PIL import Image
g=open('dist/assets/upstream.glb','rb').read()
size=struct.unpack_from('<I',g,12)[0]
doc=json.loads(g[20:20+size])
def buf(idx):
 v=doc['bufferViews'][idx]
 return g[28+size+v.get('byteOffset',0):28+size+v.get('byteOffset',0)+v['byteLength']]
def data(idx):
 a=doc['accessors'][idx]
 return np.frombuffer(buf(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape((a['count'],-1))
images={}
for i,im in enumerate(doc['images']):
    x=np.array(Image.open(io.BytesIO(buf(im['bufferView']))).convert('RGB'))
    assert x.shape==(512,512,3) and np.ptp(x)>0
    images[i]=x

def sample(ref):
    return images[doc['textures'][ref['index']]['source']]

rows=[]
for n in doc['nodes']:
    e=n['extras']
    p=doc['meshes'][n['mesh']]['primitives'][0]
    m=doc['materials'][p['material']]
    assert e['finish']==m['name']
    q=m['pbrMetallicRoughness']
    rough=q.get('roughnessFactor',1)
    metal=q.get('metallicFactor',1)
    maps=m.get('extras',{}).get('h6Surface','')
    tris=0
    if maps:
        sample(q['baseColorTexture'])
        normal=sample(m['normalTexture'])/127.5-1
        assert np.max(np.abs(np.linalg.norm(normal,axis=2)-1))<.012
        assert np.std(normal[:,:,:2])>.001
        packed=sample(q['metallicRoughnessTexture'])/255
        rough*=packed[:,:,1].mean()
        metal*=packed[:,:,2].mean()
        uv=data(p['attributes']['TEXCOORD_0']).astype(float)
        t=uv[data(p['indices']).reshape(-1,3)]
        a,b=t[:,1]-t[:,0],t[:,2]-t[:,0]
        assert np.all(abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-11),e['occurrence']
        tris=len(t)
    assert 0<=rough<=1 and 0<=metal<=1
    rows.append([e['occurrence'],e['channel'],e['part'],m['name'],maps or 'Uniform',
                 round(metal,4),round(rough,4),tris,'Estimated'])
assert len(rows)==len(set(r[0] for r in rows))==285
assert sum(r[7]>0 for r in rows)==63
with open('dist/upstream-materials.csv','w',encoding='utf8',newline='') as file:
    writer=csv.writer(file,lineterminator='\n')
    writer.writerow(['ID','Bank','Part','Finish','Map set','Metallic (mean)','Roughness (mean)','Textured triangles','Confidence'])
    writer.writerows(sorted(rows))
print(len(rows),'parts,',len(doc['materials']),'finishes,',sum(r[7] for r in rows),'textured triangles')
