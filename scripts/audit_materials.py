"""Audit the deployed GLBs, including PBR factors, packed maps, and texture areas."""
import csv,sys,gzip
systems='--systems' in sys.argv
import json,struct,collections,numpy as np,io
from PIL import Image
from pathlib import Path
rows=[]
seen=set()
triangles=mapped=images=0
assets=Path('dist/systems').glob('*.bin') if systems else Path('dist/assets').glob('*.glb')
for file in sorted(assets):
 g=gzip.decompress(file.read_bytes()) if systems else file.read_bytes()
 size=struct.unpack_from('<I',g,12)[0]
 doc=json.loads(g[20:20+size])
 def buf(idx):
  v=doc['bufferViews'][idx]
  return g[28+size+v.get('byteOffset',0):28+size+v.get('byteOffset',0)+v['byteLength']]
 def data(idx):
  a=doc['accessors'][idx]
  return np.frombuffer(buf(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape((a['count'],-1))
 def pixels(slot):
  assert slot.get('texCoord',0)==0
  image=doc['images'][doc['textures'][slot['index']]['source']]
  return np.asarray(Image.open(io.BytesIO(buf(image['bufferView']))).convert('RGB'),dtype=np.float32)/255
 seen.add(file.stem)
 images+=len(doc.get('images',[]))
 usage=collections.Counter()
 for mesh in doc['meshes']:
  for p in mesh['primitives']:
   usage[p['material']]+=1
   mat=doc['materials'][p['material']]
   q=mat.get('pbrMetallicRoughness',{})
   if 'normalTexture' not in mat:
    assert 'baseColorTexture' not in q and 'metallicRoughnessTexture' not in q
    continue
   uv=data(p['attributes']['TEXCOORD_0']).astype(float)
   t=uv[data(p['indices']).reshape(-1,3)]
   a,b=t[:,1]-t[:,0],t[:,2]-t[:,0]
   assert np.all(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-11),mesh['name']
   mapped+=1
   triangles+=len(t)
 for i,m in enumerate(doc['materials']):
  q=m.get('pbrMetallicRoughness',{})
  assert usage[i]>0
  assert all(0<=c<=1 for c in q.get('baseColorFactor',[1]*4))
  metal=q.get('metallicFactor',1)
  rough=q.get('roughnessFactor',1)
  assert 0<=metal<=1 and 0<=rough<=1
  width=0
  if 'normalTexture' in m:
   normal=pixels(m['normalTexture'])*2-1
   assert np.max(abs(np.linalg.norm(normal,axis=2)-1))<.012
   assert normal[:,:,:2].std()>.0001 and normal[:,:,2].min()>0
   packed=pixels(q['metallicRoughnessTexture'])
   width=normal.shape[0]
   assert normal.shape==packed.shape==(width,width,3) and width in (256,512,1024)
   assert packed[:,:,1].std()>.001
   if 'baseColorTexture' in q:
    base=pixels(q['baseColorTexture'])
    assert base.shape==normal.shape and np.ptp(base)>0
   rough*=float(packed[:,:,1].mean())
   metal*=float(packed[:,:,2].mean())
  rows.append([file.stem,m['name'],usage[i],width,'Map' if 'baseColorTexture' in q else 'Factor',round(metal,4),round(rough,4),'Estimated'])
# Include both the installed solids and the dedicated split-face study.
if systems:assert seen==set(json.loads(Path('dist/systems/index.json').read_text()))
else:assert len(seen)==22 and mapped==1936
with open('dist/systems/materials.csv' if systems else 'dist/materials.csv','w',encoding='utf-8',newline='') as out:
 writer=csv.writer(out,lineterminator='\n')
 writer.writerow(['Asset','Finish','Mesh primitives','Normal and packed map width (px)','Base color','Mean metallic','Mean roughness','Appearance'])
 writer.writerows(sorted(rows))
print(len(seen),'assets',len(rows),'material slots',images,'images',mapped,'mapped geometries',triangles,'mapped triangles')
