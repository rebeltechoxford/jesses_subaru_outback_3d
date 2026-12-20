"""Check the installed GLB station identities, envelope and shell pairing at rest.
Run from project root with the existing Phase 06 motion dependencies.
"""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from linked_sweep import load

assets = Path("dist/assets")
pieces = load(assets, ["ez36-internals"])
offset = np.array(json.loads(Path("engine-report.json").read_text())["crankMM"])
ref = json.loads(Path("crank-reference.json").read_text())
assert len(pieces) == 179 and tuple(offset) == (0, -267, 590)
rows = {}
seen = set()


def inside_radius(vertices, faces, centre):
    # Distance of each projected triangle from the shaft axis. None should
    # contain the origin, so the minimum is on a projected edge.
    triangles = vertices[faces][:, :, [0, 2]] - centre[[0, 2]]
    a = triangles.reshape(-1, 2)
    b = np.roll(triangles, -1, axis=1).reshape(-1, 2)
    cross = (a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0]).reshape(-1, 3)
    assert not ((cross > 0).all(1) | (cross < 0).all(1)).any()
    d = b - a
    t = (-(a*d).sum(1) / np.maximum((d*d).sum(1), 1e-15)).clip(0, 1)
    return np.linalg.norm(a + t[:, None]*d, axis=1).min()


for i in range(13):
    pin = i % 2
    n = i // 2 + 1
    key = ("p" if pin else "m") + str(n)
    shaft = f"ezi.crank.pin.{n}" if pin else f"ezi.crank.journal.{n}"
    halves = ([f"ezi.cyl.{n}.rod.bearing.{side}" for side in ("rod", "cap")]
              if pin else [f"ezi.main.{n}.{side}" for side in ("LH", "RH")])
    v, _, data = pieces[shaft]
    assert data["body"] == "crank"
    lo, hi = v.min(0), v.max(0)
    centre = (hi + lo) / 2
    width = hi[1] - lo[1]
    assert abs(width - (18 if pin else 16)) < .0001
    assert abs(centre[1] - (i - 6)*24.6) < .0001
    phase = np.radians(ref["cylinders"][n - 1]["phaseDeg"]) if pin else 0.0
    target = pin * 45.5 * np.array([np.cos(phase), np.sin(phase)])
    assert np.linalg.norm(centre[[0, 2]] - target) < .0001
    # Convex projection removes oil ports. Measure both across corners
    # and twice the minimum axis-to-facet distance to expose tessellation.
    xy = (v - centre)[:, [0, 2]]
    hull = ConvexHull(xy)
    outer = np.linalg.norm(xy, axis=1).max()
    flat = (-hull.equations[:, 2]).min()
    assert abs(outer - (26 if pin else 32)) < .0001
    assert abs(flat - outer*np.cos(np.pi/96)) < .0001
    gaps = []
    for index, name in enumerate(halves):
        verts, faces, meta = pieces[name]
        assert meta["body"] == (f"rod.{n}" if pin else "mains")
        assert abs((verts[:, 1].min() + verts[:, 1].max())/2 - centre[1]) < .0001
        assert verts[:, 1].min() > lo[1] and verts[:, 1].max() < hi[1]
        # The rod half faces the wrist pin, the cap faces away.
        axis = np.array([1., 0.])
        if pin:
            wrist = pieces[f"ezi.cyl.{n}.pin"][0]
            axis = ((wrist.max(0)+wrist.min(0))/2-centre)[[0, 2]]
            axis /= np.linalg.norm(axis)
            # Plane is inclined relative to the rod. Test the half-space
            # and keep the wrist pin on the rod side, never on the cap side.
            angle = np.radians(meta["splitDeg"])
            assert abs(meta["splitDeg"] - (-17.5 if n%2 else 17.5)) < .001
            axis = axis*np.cos(angle)+np.array([-axis[1],axis[0]])*np.sin(angle)
        projection = (verts-centre)[:, [0, 2]] @ axis * (-1)**index
        assert projection.min() > -.0001 and projection.max() > 25, name
        gap = inside_radius(verts, faces, centre) - outer
        assert abs(gap - .010) < .0001, (name, gap)
        gaps.append(round(float(gap), 5))
    seen.update([shaft, *halves])
    rows[key] = dict(shaft=shaft, halves=halves, installedXYZ=(centre+offset).round(4).tolist(),
                     width=round(float(width), 3), envelopeOD=round(float(2*outer), 3),
                     acrossFlats=round(float(2*flat), 4), radialBounds=gaps)
assert len(seen) == 39
out = dict(units="mm", pose="cycle 0, vehicle coordinates, +Y aft",
           scope="GLB visualization only. Radial bounds compare faceted shell to circumscribed shaft. Never use for fit.",
           stations=rows)
Path("dist/journals.json").write_text(json.dumps(out, indent=2)+"\n", newline="\n")
print(len(rows), "stations,", len(seen), "unique surfaces and halves checked")
