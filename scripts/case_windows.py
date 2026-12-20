"""EZ36D lower bay openings. Dimensions inferred in crank-local mm."""
from functools import lru_cache
from manifold3d import Manifold as M, CrossSection, OpType

# ME-03422, 104-H6 photo 210. Alternating long and short ends.
LONG, SHORT, WIDTH, FILLET = 94., 81., 26., 5.
# Existing coolant center is provisional. Keep both O-rings supported,
# even where this shortens the opening at cylinder 2.
TRANSFER = 87., -73.
LAND = 23.5

# Estimated mating flange outline shared with oil_layout.py (ME-03438).
PAN_OUTLINE=[(-156,-181),(158,-181),(164,-135),(128,-91),(118,93),
             (135,136),(157,159),(166,181),(-165,181),(-155,151),
             (-119,95),(-118,-76),(-158,-124)]


def pan_lips(side, base):
    # Match the outboard pan lands, retaining the existing central block.
    # Corner rounding and upper shoulder size are illustrative.
    region=CrossSection([PAN_OUTLINE])
    ends=CrossSection.square([60,361],center=True).translate([150 if side=='LH' else -150,0])
    lands=(region ^ ends).offset(-1.5).offset(1.5,quality=28)
    # Slightly inset the upper shoulder at the exposed perimeter.
    upper=lands.offset(-1.2,quality=28)
    lips=lands.extrude(6.8)+upper.extrude(8.0)
    return lips.translate([0,0,base])


def profile(n, pitch):
    y = (n - 3.5)*pitch
    x0, x1 = (-SHORT, LONG) if n % 2 else (-LONG, SHORT)
    window = CrossSection.square([x1-x0-2*FILLET, WIDTH-2*FILLET],center=True)
    window = window.offset(FILLET,quality=48).translate([(x0+x1)/2, y])
    for sign in [-1, 1]:
        window -= CrossSection.circle(LAND,96).translate([sign*TRANSFER[0],TRANSFER[1]])
    return window


@lru_cache
def windows(pitch):
    # Open the bottom and relieve the old chamfer into the existing
    # cavity. Keep the cylinder walls, long water rail and saddle webs.
    return M.batch_boolean([profile(n,pitch).extrude(44).translate([0,0,-112])
                            for n in range(1, 7)], OpType.Add)


def open_bays(blanks,pitch):
    cutter=windows(pitch)
    for side in ["LH","RH"]:
        key="ez."+side+".crankcase"
        before=blanks[key]
        after=(before+pan_lips(side,before.bounding_box()[2]))-cutter
        assert after.status().name=="NoError"
        assert len(after.decompose())==1
        assert after.volume() < before.volume()-95000
        blanks[key]=after
