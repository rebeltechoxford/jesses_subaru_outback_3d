"""Sample the exported wiper lips against actual glass triangles in their sweep planes."""
from pathlib import Path
from passages import load
from scipy.spatial import cKDTree
import numpy as np
import subprocess,json
# Drive the actual viewer routine on exported vertices. Independently project
# the returned coordinates against the GLB triangles with NumPy below.
js="""
import {BufferGeometry,Float32BufferAttribute} from 'three'
import {makeSweep} from './wipers.mjs'
import {readFileSync} from 'node:fs'
const {rear,items}=JSON.parse(readFileSync(0,'utf8'));
const ms=items.map(([v,f,userData])=>{
  const geometry=new BufferGeometry()
  geometry.setAttribute("position",new Float32BufferAttribute(v.flatMap(([x,y,z])=>[x/1000,z/1000,-y/1000]),3))
  geometry.setIndex(f.flat())
  return {geometry,userData}
})
const run=makeSweep(ms,rear)
const out=new Float32Array(ms[1].geometry.attributes.position.count*3*361)
for(let i=0;i<=360;i++){
  run(i)
  const a=ms[1].geometry.attributes.position.array
  out.set(a,i*a.length)
}
process.stdout.write(Buffer.from(out.buffer))
"""

parts=load('.work/electric11',['electric11'])
shell=load('dist/assets',['structure'])
phase=np.radians(np.arange(361))
cx,cy=-177+44*np.cos(phase+np.radians(344)),44*np.sin(phase+np.radians(344))
d=np.hypot(cx,cy)
t=np.arctan2(cy,cx)%(2*np.pi)+np.arccos((d*d+65**2-169**2)/(130*d))
assert np.max(abs(np.hypot(cx-65*np.cos(t),cy-65*np.sin(t))-169))<1e-6
for rear in (False,True):
    v,f,_=shell['ref.hatch.glass' if rear else 'ref.windshield']
    o=[0,3575,1236] if rear else [0,400,1105]
    u=np.array([0,-.77,.638] if rear else [0,.835,.55])
    u/=np.linalg.norm(u)
    n=np.cross([1,0,0],u)*(-1 if rear else 1)
    R=np.column_stack(([1,0,0],u,n))
    tri=((v-o)@R)[f]
    # Test only projected triangles with nonzero area.
    mat=(tri[:,1:,:2]-tri[:,:1,:2]).transpose(0,2,1)
    keep=abs(np.linalg.det(mat))>1e-5
    tri,inv=tri[keep],np.linalg.inv(mat[keep])
    tree=cKDTree(tri[:,:,:2].mean(1))
    a=-.45*np.pi*(1-np.cos(phase)) if rear else t-t[0]
    ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]
    for name in (['rear'] if rear else ['driver','passenger']):
        prefix='p11.electrical.'+name
        items=[]
        for verts,faces,info in [(v,f,{'occurrence':'ref.hatch.glass' if rear else 'ref.windshield'}),parts[prefix+'.rubber.edge'],parts[prefix+'.pivot.cap']]:
            items.append([verts.tolist(),faces.tolist(),{k:info[k] for k in ('part','sweep','occurrence','glassFit','blade') if k in info}])
        result=subprocess.check_output(['node','--input-type=module','-e',js],input=json.dumps(dict(rear=rear,items=items)).encode())
        p=np.frombuffer(result,dtype=np.float32).reshape(361,-1,3)
        pts=(p[:,:,[0,2,1]]*[1000,-1000,1000]-o)@R
        X,Y,Z=np.moveaxis(pts,2,0)
        q=np.stack((X,Y),axis=-1).reshape(-1,2)
        result=np.full(len(q),np.nan)
        for lo in range(0,len(q),2048):
            points=q[lo:lo+2048]
            _,idx=tree.query(points,k=12)
            base=tri[idx,0]
            uv=np.einsum('...ij,...j->...i',inv[idx],points[:,None,:]-base[:,:,:2])
            i,j=np.where((uv.min(-1)>=-1e-7)&(uv.sum(-1)<=1.0000001))
            result[lo+i]=base[i,j,2]+(uv[i,j]*(tri[idx[i,j],1:,2]-base[i,j,2,None])).sum(-1)
        gap=Z-result.reshape(Z.shape)
        assert np.isfinite(gap).all(),name
        assert np.max(abs(gap.min(axis=1)-.05))<.002,name
        assert np.max(abs(pts[0]-pts[-1]))<.001,name
        print(name,'projected outside',np.isnan(gap).sum(),'of',gap.size,
              'lip low point range (mm)',np.round([np.nanmin(gap),np.nanmax(np.nanmin(gap,axis=1))],3),
              'sweep (deg)',round(np.degrees(np.ptp(a)),2))
