"""Re-register closed components of the Grab3D CC0 car-battery model.
See documentation/phase11.md. Coordinates are in installed vehicle millimetres.
"""
import hashlib
from pathlib import Path
import numpy as np
import trimesh
from passages import solid


def donor_components():
    src=Path(__file__).resolve().parents[1]/'sources/grab3d-car-battery.glb'
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='8b10920cd8eb7e9ae7e2d3df76d01f1595806bad462945a305f05b21bfdf9f45'
    battery=trimesh.load_scene(src).geometry['car-battery_body']
    battery.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=6)
    # Select by source dimensions. Never import the open fragments of the decals.
    items={}
    sources={'case':(278,160,175),'lid':(282,18,179),'foot':(278,13,9),
             'cap':(21,6.5,21),'cover':(224,6,42),'base':(42,8,42),
             'positive':(27.6,22,27.6),'negative':(26,22,26)}
    for g in battery.split(only_watertight=False,repair=False):
        for key,shape in sources.items():
            if key not in items and np.allclose(g.extents*1000,shape,atol=.002):
                assert g.is_volume
                # Local +X to aft, +Y up, +Z towards vehicle left.
                items[key]=solid((g.vertices-g.bounds.mean(axis=0))[:,[2,0,1]]/g.extents[[2,0,1]],g.faces)
    assert set(items)==set(sources)
    def fit(key,center,size):
        return items[key].scale(size).translate(center)
    return fit
