"""Reconstruct the missing front casting returns behind the EZ36 timing drive.
Run after the Blender engine export, before npm run build. Engine-local mm.
ME-03499 and 104-H6 photo 146 identify the mating regions. Depth estimated.
"""
import json
from pathlib import Path
import struct

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold as M
from linked_sweep import load
from passages import solid, merge, bore

ROOT=Path('dist/assets')
ENGINE=ROOT/'ez36.glb'
CENTRE='ez.centre.'
TAG='chainLand'


def make(parts):
    # Use the shipped outline, preserving the existing 0.2 mm RTV datum.
    cover=solid(*parts[CENTRE+'timing.cover'][:2])
    loops=cover.rotate((-90,0,0)).slice(182).to_polygons()
    assert len(loops)==2
    loop=max(loops,key=lambda v:np.ptp(v[:,0]))
    assert np.isclose(np.ptp(loop[:,0]),798)
    edge=CrossSection([loop]).simplify(.002)
    # XZ section in engine frame. Cast return behind the liquid seal.
    # Round the back of the cast return. A shared miter at each corner
    # keeps the perimeter registered to the existing chain case.
    from manifold3d import triangulate
    poly=np.round(edge.to_polygons()[0],3)
    u=poly-np.roll(poly,1,axis=0)
    u/=np.linalg.norm(u,axis=1)[:,None]
    v=np.roll(u,-1,axis=0)
    miter=(u+v)/(1+(u*v).sum(axis=1))[:,None]
    sections=[]
    for y,d in [(-181.,0.),(-178.6,0.),(-177.8,.21436),(-177.21436,.8),(-177.,1.6)]:
        x,z=(poly+d*np.column_stack((-miter[:,1],miter[:,0]))).T
        sections.append(np.column_stack((x,np.full(len(x),y),z)))
    n=len(poly)
    faces=list(triangulate([poly]).astype(int))
    faces+=list(triangulate([poly]).astype(int)[:,::-1]+(len(sections)-1)*n)
    for j in range(len(sections)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.extend([[a,b+n,b],[a,a+n,b+n]])
    body=solid(np.concatenate(sections),np.array(faces))
    openings=[bore([x,-183,z],[x,-173,z],r,96) for x,z,r in
              [(0,0,34.5),(0,-153.89,18.5)]+
              [(x,z,21.5) for x in (-329.457,329.457) for z in (-57,57)]]
    body-=merge(openings)
    if CENTRE+'water.pump.body' in parts:
        from water_pump import cuts
        # Keep a small lip at the rear transition so already bored pan
        # faces do not create coincident slivers after GLB quantization.
        body-=cuts(.04)
    for k,(v,f,d) in parts.items():
        if TAG in d or v[:,1].min()>=-177 or v[:,1].max()<=-180.9999 or v[:,2].min()>108.1:
            continue
        vv=v.copy()
        for j,value in [(1,-181.),(2,-106.),(2,-196.),(2,-197.),(2,-117.),(2,-118.),(0,0.),(0,202.),(0,-202.)]:
            mask=abs(vv[:,j]-value)<.00005
            vv[mask,j]=value
        m=solid(vv,f)
        if (body^m).volume()>.00001:
            body-=m
    # Recess the RH underside around the installed oil filter and tool.
    # The conical transition follows the slope of the existing mating edge.
    # Leave the complete gasket footprint supported at y=-181.
    relief=merge([bore([-430,-152,-171],[-269,-152,-171],45.59,192),
                  M.cylinder(24.,45.59,43.14,192).rotate((0,90,0)).translate((-269,-152,-171)),
                  bore([-245,-152,-171],[-214,-152,-171],43.14,192)])
    body-=relief
    def window(x0,x1,z0,z1):
        return M.cube([x1-x0,20,z1-z0]).translate((x0,-190,z0))
    for bank,a,b in [('RH',-410,-202),('LH',202,410)]:
        yield 'ez.'+bank+'.cylinder.head',body^window(a,b,-240,150)
    for bank,a,b in [('RH',-202,0),('LH',0,202)]:
        yield 'ez.'+bank+'.crankcase',body^window(a,b,-106,150)
    yield CENTRE+'upper.oil.pan',body^window(-202,202,-240,-106)

def export(source, output):
    data=source.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    binary=bytearray(data[28+size:])
    scene=doc['scenes'][doc['scene']]
    # Refresh the auxiliary casting regions only, preserving authored meshes.
    if 'chainLandSource' in scene.get('extras',{}):
        bookmark=scene['extras']['chainLandSource']
        for i in scene['nodes'][bookmark['count']:]:
            assert doc['nodes'][i]['extras'][TAG]
        del scene['nodes'][bookmark['count']:]
        for name in ['nodes','meshes','bufferViews','accessors']:
            del doc[name][bookmark[name]:]
        del binary[bookmark['binary']:]
    else:
        bookmark={k:len(doc[k]) for k in ['nodes','meshes','bufferViews','accessors']}
        bookmark.update(count=len(scene['nodes']),binary=len(binary))
        scene.setdefault('extras',{})['chainLandSource']=bookmark
    parents={n['extras']['occurrence']:n for n in doc['nodes']}
    def attr(values,fmt):
        integer=fmt=='SCALAR'
        a=np.asarray(values,dtype='<u4' if integer else '<f4')
        ac=dict(componentType=5125 if integer else 5126,count=len(a),type=fmt,
                bufferView=len(doc['bufferViews']))
        if fmt=='VEC3':
            ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['accessors'].append(ac)
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=a.nbytes,
                                       target=34963 if integer else 34962))
        binary.extend(a.tobytes())
        return len(doc['accessors'])-1

    parts=load(source.parent,[source.stem])
    for parent,m in make(parts):
        # Retain only metal reaching the cover plane. Internal channels
        # behind that plane are voids, never part of the new cast return.
        pieces=[s.simplify(.00009) for s in m.decompose() if s.bounding_box()[1]<-180.999]
        s=merge(pieces).to_mesh64()
        xyz=(s.vert_properties*.001).astype('float32').astype(float)*1000
        # Exact boolean seams can collapse onto a line at glTF precision.
        # Retriangulate across the longest edge without moving the samples.
        xyz,key=np.unique(xyz,axis=0,return_inverse=True)
        faces=key[s.tri_verts]
        faces=faces[(np.diff(np.sort(faces),axis=1)>0).all(1)]
        for attempt in range(40):
            g=trimesh.Trimesh(xyz,faces,process=False)
            bad=np.flatnonzero(~g.nondegenerate_faces())
            if not len(bad):break
            i=bad[0]
            tri=faces[i]
            edge=np.argmax(np.linalg.norm(xyz[tri]-xyz[np.roll(tri,-1)],axis=1))
            a,b,c=np.roll(tri,-edge)
            j,=np.flatnonzero((faces==a).any(1)&(faces==b).any(1)&(np.arange(len(faces))!=i))
            d,=set(faces[j])-{a,b}
            faces[i],faces[j]=[a,d,c],[d,b,c]
        assert abs(g.volume-sum(q.volume() for q in pieces))<.5
        assert g.is_volume and g.nondegenerate_faces().all()
        tri=g.triangles
        # Flat normals and face-local UVs avoid stretching the rough cast
        # grain around the bevels and across the short side walls.
        x=tri[:,1]-tri[:,0]
        x/=np.linalg.norm(x,axis=1)[:,None]
        y=np.cross(g.face_normals,x)
        uv=(tri-tri[:,:1])@np.stack([x,y],axis=-1)/75
        def gltf(v):
            return v.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
        pos=gltf(tri)*.001
        attrs={'POSITION':attr(pos,'VEC3'),
               'NORMAL':attr(gltf(np.repeat(g.face_normals,3,axis=0)),'VEC3'),
               'TEXCOORD_0':attr(uv.reshape(-1,2),'VEC2')}
        ref=parents[parent]
        mat=doc['meshes'][ref['mesh']]['primitives'][0]['material']
        prim=dict(attributes=attrs,material=mat,indices=attr(np.arange(len(pos)),'SCALAR'))
        info=ref['extras'].copy()
        name=info['part']+' · chain case mating land'
        info.update(part=name,drawing='ME-03499 / 104-H6 fig. 146',
                    basis='Front casting return. Inferred depth and profile. Shown separately for inspection.',
                    occurrence=parent+'.chain.land',chainLand=parent)
        scene['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(dict(extras=info,mesh=len(doc['meshes']),name=name))
        doc['meshes'].append(dict(name=name,primitives=[prim]))
        print(parent,len(tri),round(g.volume,1))
    doc['buffers'][0]['byteLength']=len(binary)
    header=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    header+=b' '*(-len(header)%4)
    output.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+
                       header+struct.pack('<I4s',len(binary),b'BIN\0')+binary)


if __name__=='__main__':
    export(ENGINE, ENGINE)
