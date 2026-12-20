"""Clearance sensitivity, not a specification for installed engine roll."""
from installed_structure import current_structure
from check_abs import *
from math import radians
d=load('dist/assets',['ez36','ez36-internals','ez36-timing','ez36-valves','ez36-oil'])
r=json.loads(Path("engine-report.json").read_text())
origin=np.asarray(r['crankMM'])
mesh=build({n:(v,f) for n,(v,f,m) in d.items()})
out={}
for label,parts in [('structure',current_structure('dist/assets')),('abs',load('dist/assets',['abs']))]:
    fixed=build({n:(v-origin,f) for n,(v,f,m) in parts.items() if v[:,1].min()<=400})
    results=[]
    for angle in range(-3,4):
        mesh[0].setTransform(fcl.Transform(rot(Y,radians(angle)),np.zeros(3)))
        result=fcl.DistanceResult()
        gap=fcl.distance(mesh[0],fixed[0],fcl.DistanceRequest(enable_nearest_points=True),result)
        row=dict(degrees=angle,mm=round(max(0.,gap),4))
        if gap>0:
            row['engine']=mesh[2][np.searchsorted(mesh[1],result.b1,side='right')]
            row['fixed']=fixed[2][np.searchsorted(fixed[1],result.b2,side='right')]
            if angle==0:
                assert abs(gap-r[label]['mm'])<.001 and row['engine']==r[label]['source']
            assert abs(norm(result.nearest_points[0]-result.nearest_points[1])-gap)<.001
            row['localMM']=[v.round(4).tolist() for v in result.nearest_points]
        else:
            contact={}
            hits(mesh,fixed,contact,angle)
            row['contacts']=sorted(contact)
            assert row['contacts']
        results.append(row)
    print(label,[x['mm'] for x in results])
    out[label]=results
Path("dist/engine-roll.json").write_text(json.dumps(out,indent=2)+'\n',newline='\n')
