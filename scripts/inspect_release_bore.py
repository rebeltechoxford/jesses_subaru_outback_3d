"""Independent air-path probe against the exported intake study. All dimensions in mm."""
from release_fit import load,Path,solid,duct,res,bell,body,M,np,bore,X
assembly=load(Path("dist/assets"),['release06'])
walls={k:solid(*assembly[k][:2]) for k in (duct,res,bell,body)}
# Follow a test path rounded to the nearest mm, ending short of the butterfly.
points=np.array([[-447,-37,294],[-447,17,294],[-328,127,344],[-271,147,353],
                 [-118,247,307],[-52,287,296],[-22,301,283],[0,304,262],
                 [0,297,242],[0,277,242],[0,240,242],[0,215,242]],float)
probes=[bore(a,b,32,72) for a,b in zip(points,points[1:])]
probes.extend(M.sphere(32,64).translate(t) for t in points[1:-1])
def intersections(offset):
    return {k:sum(abs((p.translate(offset)^wall).volume()) for p in probes) for k,wall in walls.items()}
passage=intersections(0*X)
control=intersections(4*X)
print("Nominal",passage,"Offset (sum of individual overlaps)",control,flush=True)
assert max(passage.values())<.001 and control[duct]>1000 and control[bell]>100
