"""Neutral export check. Small gaps allow neighboring solids to form one proximity group."""
import trimesh as t,numpy as np,itertools as it,fcl,networkx as nx
s=t.load_scene('dist/assets/brake-control.glb')
g=nx.Graph()
objs={}
for name,m in s.geometry.items():
    m.apply_scale(1000)
    m.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=4)
    assert m.is_volume and m.nondegenerate_faces().all(),name
    k=name[3:].split('.')[0]
    assert k not in objs
    b=fcl.BVHModel(); b.beginModel(len(m.vertices),len(m.faces)); b.addSubModel(m.vertices,m.faces); b.endModel()
    objs[k]=(m,fcl.CollisionObject(b))
    g.add_node(k)
for i,j in it.combinations(objs,2):
    a,x=objs[i];b,y=objs[j]
    if np.max(np.maximum(a.bounds[0]-b.bounds[1],b.bounds[0]-a.bounds[1]))>1:continue
    gap=fcl.distance(x,y)
    if gap<=.52:g.add_edge(i,j)
    if (('Pivot cheek' in i+j and 'Bulkhead' in i+j) or
        ('Clevis pin' in i+j and ('Clevis ear' in i+j or 'Formed pedal arm' in i+j))):
        assert gap>0,(i,j,gap)
assert len(g)==157 and nx.is_connected(g)
print(len(g),'closed meshes and one proximity group at 0.52 mm')
