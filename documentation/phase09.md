# Phase 09 · Exhaust and silencers

The Outback 3.6R exhaust preview keeps the existing headers, sensors, catalysts and front joints. The full model supersedes 20 older envelopes with 41 selectable parts. The dedicated early clearance studies still show the earlier geometry.

## Evidence

[Subaru EX-02587](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=238) and [EX-02541 and EX-02542](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=243) show the chamber, Y branch, two gasketed outlets, the pipe cushion and two supports per muffler. The [replacement system photograph](https://www.globalmuffler.ca/products/subaru-outback-3-6l-2010-2015-manifold-converters-resonator-y-pipe-and-both-side-mufflers) supports the rolled ends, bent hangers and offset outlets. It is an aftermarket comparison. Neither source locates the hidden baffles or supplies vehicle coordinates.

## Section check

Each silencer now has a hollow shell, two rolled edge bands and two perforated partitions. The chamber has a cavity around a core with 96 openings. Compare the two sides with Slice. Internal dimensions, hole pattern and acoustic behavior remain illustrative. The two banks use stamped shield maps. The pipes, folded ends, rubber cushions and plated supports use separate textured finishes.

The first export exposed tiny seam fragments and invalid chamber faces. Recuts produced 41 single closed volumes. The left and right casing volumes each use less than 15 percent of their original solid envelope. The exported surface screen recorded 42 internal and 48 external contacts, including the rolled edges, bridge, tabs, collars and floor attachments. These are inspection candidates. Interference depth, heat expansion, support stiffness, precise shell clearance, weld geometry and fitted fasteners remain open.

The first transfer clearance adjustment distorted both shields into the converters. Local relief at the transfer bridge and an offset hanger eliminated the modeled transmission contacts without moving the converted gases' path. The outer support rods were rerouted past the shield hems to the cargo floor. This is a proposed fit pending actual hanger and transmission station measurements. Do not use these modifications as repair instructions.

## Reproduction

With the project geometry packages and scripts on PYTHONPATH, run `python -B blender/scripts/exhaust09.py`, then `blender -b --factory-startup --python-exit-code 1 -P blender/scripts/exhaust09.py` and `python -B scripts/check_exhaust09.py`. Stage the other systems before the external contact check.
