"""Cut the two 93 receiver paths into the existing open cradle pressings."""
import bmesh
from math import cos, sin, sqrt, tau
from mathutils import Vector


def machine_bow(objects):
    for name in ('structure.bow', 'structure.bow.rib0'):
        ob = next(o for o in objects if o.get('occurrence') == name)
        assert 'receiverBoreMM' not in ob
        mesh = ob.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        for sign, span in [(-1,422), (1,420)]:
            p = Vector((sign*(462.5-sqrt(span**2-49**2-58**2)), -605, 318))*.001
            # Intersect the upper sheet with a circumscribed 32-sided prism.
            # Bisect shared edges too so the bore cannot create T-junctions.
            faces = list(bm.faces)
            for i in range(33):
                t = (i+.23)*tau/32
                n = Vector((cos(t),sin(t),0)) if i else Vector((0,0,-1))
                c = p+n*.0056 if i else p
                geom = {v for f in faces for v in f.verts}
                geom.update(e for f in faces for e in f.edges)
                geom.update(faces)
                result = bmesh.ops.bisect_plane(bm,geom=list(geom),plane_co=c,plane_no=n,dist=1.e-7)
                faces = [f for f in result['geom'] if isinstance(f,bmesh.types.BMFace)
                         and n.dot(f.calc_center_median()-c)<0]
            assert faces
            bmesh.ops.delete(bm,geom=faces,context='FACES')
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=2.e-7)
        assert all(e.is_manifold or e.is_boundary for e in bm.edges)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        ob['receiverBoreMM'] = 11.2
        ob['basis'] = 'BS-86/87 point 93 and A410001281. Estimated passages for 901000354.'
