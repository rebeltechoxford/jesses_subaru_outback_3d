"""Local EZ36D rod solids (mm). See documentation/phase06-rods.md."""
from math import cos, pi
from pathlib import Path
import json
import numpy as np
from manifold3d import CrossSection
from passages import M, merge, serialize

ROOT = Path('.work/rod06')
REF = json.loads(Path('crank-reference.json').read_text())['values']
L = REF['rodLengthMM']['value']
ANGLE = 17.5
SEAT = 13.5
SPREAD = 33.6


def along_x(x1, x2, z, r, end=None):
    return M.cylinder(x2-x1, r, r if end is None else end, 48).rotate([0,90,0]).translate([x1,0,z])


def ring(x, r, w):
    return M.cylinder(w,r,r,96,center=True).rotate([90,0,0]).translate([x,0,0])


def slab(points, w):
    return CrossSection([np.array(points)]).extrude(w).translate([0,0,-w/2]).rotate([90,0,0])


def fastener(z):
    # Six external lobes with a tapered lead and round integral flange.
    ang=np.arange(72)*2*pi/72
    r=4.55+.61*np.cos(6*ang)
    star=CrossSection([np.column_stack((r*np.cos(ang),r*np.sin(ang)))])
    end=-SEAT-7.4
    head=star.extrude(6.0).rotate([0,90,0]).translate([end,0,z])
    head ^= along_x(end,end+6.1,z,4.24,12)
    return merge([head,along_x(-SEAT-1.9,-SEAT-.55,z,5.46,6.45),
                  along_x(-SEAT-.55,-SEAT,z,6.45),
                  along_x(-SEAT,14,z,3.95),along_x(14,14.7,z,3.95,3.25)])


def local():
    # Work in the frame normal to the fracture face. It is a paired, planar
    # representation. The irregular, unique fracture texture is unknown.
    outer = ring(0,32.4,17.8)
    screws = {}
    for k,z in enumerate((-SPREAD,SPREAD)):
        screws['.bolt.'+str(k)] = fastener(z)
        # Forged shoulders and seat. The cap has a through hole. The
        # threaded rod-side bore is represented at its major envelope.
        boss=along_x(-SEAT,16.2,z,6.7)
        shoulder=M.cube([SEAT+16.2,13.2,abs(z)-24]).translate([-SEAT,-6.6,min(z,24)])
        outer += boss + shoulder
        outer -= along_x(-40,-SEAT,z,8.05)
    outer -= ring(0,27.5,24)
    rod,cap=outer.split_by_plane([1,0,0],0)
    for z in [-SPREAD,SPREAD]:
        rod -= along_x(-1,15.3,z,4.01)
        cap -= along_x(-20,1,z,4.28)
    return {'':rod,'.cap':cap,**screws}


def build():
    base=local()
    layout={}
    for b in (-1,1):
        solids={k:m.rotate([0,-b*ANGLE,0]) for k,m in base.items()}
        # Rounded I-beam web recesses. Keep the same small-end centre.
        beam=slab([(26,-18),(44,-11),(90,-8),(110,-10),(L-11,-12),
                   (L-11,12),(110,10),(90,8),(44,11),(26,18)],12)
        pocket=slab([(34,-8),(53,-6),(94,-4),(105,-5),(105,5),(94,4),(53,6),(34,8)],8)
        for side in [-1,1]:
            beam -= pocket.translate([0,side*6,0])
        # Leave the same physical part partitioned at its two round ends.
        beam -= ring(L,16,22) + ring(0,32.4,22) + solids['']
        solids['.shank']=beam
        for suffix,body in solids.items():
            m=body.simplify(.0001)
            assert m.status().name=='NoError' and len(m.decompose())==1 and m.volume()>0,suffix
            for other in solids:
                if other!=suffix:
                    assert (m^solids[other]).volume()<.001,(suffix,other,(m^solids[other]).volume())
            layout[str(b)+suffix]=serialize(m)
    ROOT.mkdir(parents=True,exist_ok=True)
    (ROOT/'rods.json').write_text(json.dumps(dict(angle=ANGLE,seat=SEAT,spread=SPREAD,parts=layout)))
    print('Validated',len(layout),'rod templates')


if __name__=='__main__':
    build()
