"""Migrate the packaged Phase 03 shell with Blender 4.5 in background mode.

From the repository root run Blender with
-b blender/systems/BodyReference.blend --python-exit-code 1 -P blender/scripts/retire_front_closure.py
The original design is in exterior.py. This migration preserves all later edits.
"""
import hashlib
import json
from pathlib import Path
import shutil
import struct

import bpy

root = Path.cwd()
body = root / 'blender/systems/BodyReference.blend'
glb = root / 'dist/assets/structure.glb'
tmp = root / '.work/sheetAudit'
retired = {'ref.apron0', 'ref.shield00', 'ref.shield01'}
assert bpy.app.background and Path(bpy.data.filepath) == body


def inventory(path):
    """Compare GLB content by occurrence, independent of buffer reindexing."""
    raw = path.read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    binary = memoryview(raw)[28+size:]

    def digest(index):
        view = doc['bufferViews'][index]
        start = view.get('byteOffset', 0)
        return hashlib.sha256(binary[start:start+view['byteLength']]).digest()

    for item in doc['accessors'] + doc['images']:
        item['bufferView'] = digest(item['bufferView'])
    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            primitive['indices'] = doc['accessors'][primitive['indices']]
            for key, index in primitive['attributes'].items():
                primitive['attributes'][key] = doc['accessors'][index]
    nodes = {}
    for node in doc['nodes']:
        node['mesh'] = doc['meshes'][node['mesh']]
        nodes[node['extras']['occurrence']] = node
    assert len(nodes) == len(doc['nodes']) == len(doc['scenes'][0]['nodes'])
    return nodes, [doc[k] for k in ('images', 'materials', 'samplers', 'textures')]


def check_shell(expected):
    objects = bpy.data.collections['02 | Body reference'].all_objects
    assert len(objects) == len(bpy.data.objects) == len(expected)
    assert set(expected) == {o['occurrence'] for o in objects}
    assert all(o.name == o['occurrence'] for o in objects)
    assert all(im.packed_file for im in bpy.data.images if im.source == 'FILE')
    assert all(o.hide_render and o.hide_get() for o in objects if o['layer'] == 'datum')


original, appearance = inventory(glb)
check_shell(original)
if retired.intersection(original):
    assert retired.issubset(original) and len(original) == 644
    tmp.mkdir(parents=True, exist_ok=True)
    for path in (glb, body):
        if not (tmp / path.name).exists():
            shutil.copyfile(path, tmp / path.name)
    for name in sorted(retired):
        ob = bpy.data.objects[name]
        assert ob['layer'] == 'shell' and ob.data.users == 1
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        del original[name]
    check_shell(original)
    # Reuse the original viewer's display names, then restore the package names.
    for ob in bpy.context.scene.objects:
        ob.name = original[ob['occurrence']]['name']
        if ob['layer'] == 'datum':
            ob.hide_set(False)
        ob.select_set(True)
    export = tmp / 'installed.glb'
    bpy.ops.export_scene.gltf(filepath=str(export), use_selection=True,
        use_active_scene=True, export_extras=True, export_yup=True, export_format='GLB')
    for ob in bpy.context.scene.objects:
        ob.name = ob['occurrence']
        ob.select_set(False)
        if ob['layer'] == 'datum':
            ob.hide_set(True)
    assert inventory(export) == (original, appearance)
    staged = tmp / 'installed.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(staged), copy=True, compress=True, relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(staged))
    check_shell(original)
    shutil.copyfile(staged, body)
    shutil.copyfile(export, glb)
assert len(original) == 641 and retired.isdisjoint(original)
print('PASS 641 retained body occurrences, unchanged primitive and texture bytes')
