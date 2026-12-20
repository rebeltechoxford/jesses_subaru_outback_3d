"""EZ36D reconstructed passage cores, millimetres in installed crank frame.
104-H6 fig 232 and photos 182–187, 210, 221–225, 234–238. All routes estimated.
Input is the uncut engine. Use --uncut in the case and exterior generators.
"""
from pathlib import Path
import json
import numpy as np
import trimesh
from manifold3d import Manifold as M, Mesh64, OpType
from linked_sweep import load
from case_joint import cut_case

root=Path('.work/station06')
config=json.loads(Path('dist/valvetrain.json').read_text())
ref=json.loads(Path('crank-reference.json').read_text())['values']
pitch=ref['pinPitchMM']['value']
# Estimated drain centerline. The previous lower cam pocket pickup at z=-78
# required a 51 mm climb. The deck ends at -74, so this revision uses a
# higher side opening in the same recess. Preserve both upper pan outlets.
# The actual pickup height, retained oil depth and installed tilt are unknown.
RETURN_RADIUS=3.05
RETURN_ROUTE=((289,158,-58),(266,158,-59.5),(216,155,-69.4),(190,155,-69.55),
              (176,165,-73),(153,167,-76),(102,167,-82),(102,167,-108))
def merge(parts):
    return M.batch_boolean(parts,OpType.Add)
def bore(a,b,r,n=20):
    v=np.subtract(b,a)
    return M.cylinder(float(np.linalg.norm(v)),r,r,n).transform(
        trimesh.geometry.align_vectors([0,0,1],v/np.linalg.norm(v))[:3]).translate(a)
def pipe(r,*coords):
    return merge([bore(a,b,r) for a,b in zip(coords,coords[1:])]+
       [M.sphere(r,20).translate(p) for p in coords[1:-1]])
def solid(v,f):
    g=trimesh.Trimesh(v,f,process=False)
    g.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
    assert g.is_volume
    obj=M(Mesh64(np.array(g.vertices,dtype='float64'),np.array(g.faces,dtype='uint64')))
    assert obj.status().name=='NoError',obj.status()
    return obj
def serialize(m):
    t=m.to_mesh64()
    return [np.round(t.vert_properties,6).tolist(),t.tri_verts.tolist()]

def layout():
    water=[pipe(7.4,(k*87,-73,-108),(k*87,-73,-94),(k*108,-73,-90),(k*108,-73,-77)) for k in (-1,1)]
    water.extend([
           pipe(4.3,(-108,-170,-77),(108,-170,-77)),
           pipe(4.1,(-100,147.6,72),(100,147.6,72)),
           pipe(4,(99,104,72),(99,104,98))])
    # ME-03422. Twin front transfer ports plus a gallery in the pan
    # serving the other six web stations. 104-H6 photo 210 and the pan
    # mating face place these on the LH side. Offset remains provisional.
    oil=[pipe(3,(-94,-164,-108),(-94,-164,-89),(-94,-177,-89),(94,-177,-89),(94,-164,-89),(94,-164,-108)),
         pipe(3.1,(44,-177,-89),(44,-177,-98.4),(44,-145,-98.4))]
    drains=[]
    for j in range(7):
        y=(j-3)*pitch
        if j:oil.append(pipe(2.35,(44,y,-108),(44,y,-96)))
        offset,r=(5.925,.43) if j==6 else (6.39,.81)
        oil.append(pipe(r,(44,y,-98.4),(26,y+offset,-76),(20,y+offset,-44),(12.65,y,-29.53)))
    for bank,k in [('RH',-1),('LH',1)]:
        stations=[(n-3.5)*pitch for n in range(1 if k<0 else 2,7,2)]
        def route(group,r,*ps):
            group.append(pipe(r,*[(k*x,y,z) for x,y,z in ps]))
        # Siamese liner envelopes. Subtract all three cores together so
        # adjacent barrels leave water bridges only at the shoulders.
        def barrels(x0,x1,r):
            return merge([bore((k*x0,y,0),(k*x1,y,0),r,112) for y in stations])
        water.append(barrels(134,181,53.85)-barrels(132,184,50.55))
        route(water,4.3,(108,-171,-77),(108,129,-77))
        route(water,4.1,(100,-129,72),(100,150,72))
        for s in [-1,1]:
            route(water,2.9,(209.9,stations[0]-39,62*s),(209.9,stations[-1]+39,62*s))
        for y in stations:
            for s in [-1,1]:
                x,z=(108,-77) if s<0 else (100,72)
                route(water,2.65,(x,y,z),(x,y,s*62),(210,y,s*62))
                route(water,2.35,(156,y,s*62),(156,y,s*51.9))
            # Two branches flanking each combustion chamber.
            for h in [-1,1]:
                route(water,2.45,*[(209.9,y+h*a,z) for a,z in
                   [(32,-62),(32,-44),(43,-20),(43,20),(32,44),(32,62)]])
        route(oil,2.15,(94,-177,-89),(94,-177,25),(277,-177,25))
        route(oil,2,(277,-177,-67),(277,-177,67))
        for s in [-1,1]:
            route(oil,2,(277,-177,s*67),(277,168,s*67))
            for y in config['banks'][bank]['journals']:
                route(oil,1.33,(277,y,s*67),(289,y,s*61))
            route(oil,1.45,(277,-176,s*67),(281,-177,s*41),(289,-173.5,s*41))
        route(drains,RETURN_RADIUS,*RETURN_ROUTE)
    return {'coolant':merge(water),'pressure':merge(oil),'return':merge(drains)}

def head_blank(bank):
    # Same generated pre-passage casting for the cutter and volume audit.
    vertices,triangles=json.loads((root/'heads.json').read_text())[bank]
    if bank=='LH':return solid(np.asarray(vertices),np.asarray(triangles))
    return solid(np.array(vertices)*[-1,1,1],np.asarray(triangles)[:,::-1])

if __name__=='__main__':
    cores={k:m.simplify(.008) for k,m in layout().items()}
    for k,a in cores.items():
        print(k,a.status(),a.num_tri(),[round(c.volume()) for c in a.decompose()],flush=True)
        for l,b in cores.items():
            if l>k:assert (a^b).volume()<1e-8,(k,l)
    castings=load(root,['unported'])
    targets=['ez.'+bank+'.'+part for bank in ('RH','LH') for part in ('crankcase','deck','head.gasket','cylinder.head')]
    blanks={k:solid(*castings[k][:2]) for k in targets}
    cut_case(blanks,pitch,root,load,solid,bore,merge)
    # The staged unported file predates the five-stud castings.
    # Use the newly generated head blank with the same passage negatives.
    for bank in ('LH','RH'):blanks[f'ez.{bank}.cylinder.head']=head_blank(bank)
    # Expose unintended breakthroughs separately from intended ports.
    for k,core in cores.items():
        outside=core
        for blank in blanks.values():outside=outside-blank
        for c in outside.decompose():
            if c.volume()>.05:print(k,round(c.volume(),2),np.round(c.bounding_box(),1),flush=True)
    cuts=merge(list(cores.values()))
    result={}
    for key,blank in blanks.items():
        carved=(blank-cuts).simplify(.003)
        print(key,carved.status(),carved.num_tri(),[round(c.volume(),2) for c in carved.decompose()][:7],flush=True)
        assert carved.status().name=='NoError'
        result[key]=serialize(carved)
    (root/'passages.json').write_text(json.dumps(dict(solids=result,cores={k:serialize(v) for k,v in cores.items()}),separators=(',',':')))
