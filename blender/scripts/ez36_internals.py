"""Phase 06 · EZ36D crank, rods and pistons as an isolated internal study.

Run from the project root:
  python -B scripts/rod_layout.py
  python -B scripts/piston_layout.py
  blender -b --factory-startup --python blender/scripts/ez36_internals.py

See crank-reference.json and scripts/rod_layout.py. Each rigid body (crank, rod n,
piston n, main bearings) is built in its own local frame and placed at cycle
0 degrees, so the viewer and the sweep can drive the exported objects directly.
Shafts use inscribed polygons and bores circumscribed ones, so tessellation
cannot create a contact between parts that turn against each other.
"""
import bpy, bmesh, json, math
from math import cos, sin, tau, radians
from pathlib import Path
from mathutils import Matrix, Vector as V

ROOT = Path(__file__).resolve().parents[2]
REF = json.loads((ROOT / 'crank-reference.json').read_text(encoding='utf-8'))
val = {k: v['value'] for k, v in REF['values'].items()}
r, L, Hc = val['throwMM'], val['rodLengthMM'], val['compressionHeightMM']
pitch = val['pinPitchMM']
wM, wP = val['mainWidthMM'], val['pinWidthMM']
RJ, RP = val['mainJournalDiaMM'] / 2, val['crankpinDiaMM'] / 2
RPIN = val['pistonPinDiaMM'] / 2
RB = val['boreMM'] / 2
CW = val['counterweightRadiusMM']

title = 'BR | EZ36 internals'
for s in list(bpy.data.scenes):
    if s.name == title: bpy.data.scenes.remove(s)
S = bpy.data.scenes.new(title)
bpy.context.window.scene = S
S.unit_settings.system = 'METRIC'
S.unit_settings.length_unit = 'MILLIMETERS'
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

mats = {}
for key, label, rgb, metal, rough in [
    ('crank', 'Forged crank steel', (.42, .43, .45), 1, .45),
    ('ground', 'Ground journal', (.80, .81, .82), 1, .16),
    ('rod', 'Forged rod steel', (.30, .31, .33), 1, .5),
    ('shell', 'Bearing alloy', (.74, .63, .42), 1, .3),
    ('piston', 'Cast piston alloy', (.70, .71, .72), .85, .4),
    ('ring', 'Ring and pin steel', (.22, .22, .24), 1, .32),
    ('bolt', 'Black oxide bolt', (.07, .07, .08), .9, .45),
]:
    m = bpy.data.materials.new('EZ36 internals / ' + label)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*rgb, 1)
    mats[key] = m

# Estimated satin lining, separate from the rod shells and bronze bushings.
m=bpy.data.materials.new('EZ36 internals / Main bearing lining')
m.use_nodes=True
nodes=m.node_tree.nodes
link=m.node_tree.links.new
shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
def shell_texture(label,y):
    t=nodes.new('ShaderNodeTexImage')
    t.location=(-770,y)
    t.image=bpy.data.images.load(str(ROOT/'.work/shell06'/(label+'.png')))
    if label!='Color':t.image.colorspace_settings.name='Non-Color'
    t.image.pack()
    return t.outputs[0]

sep=nodes.new('ShaderNodeSeparateColor')
sep.location=(-375,20)
normal=nodes.new('ShaderNodeNormalMap')
normal.location=(-375,-230)
link(shell_texture('Color',340),shader.inputs['Base Color'])
link(shell_texture('ORM',25),sep.inputs[0])
link(sep.outputs[1],shader.inputs['Roughness'])
link(sep.outputs[2],shader.inputs['Metallic'])
link(shell_texture('Normal',-290),normal.inputs['Color'])
link(normal.outputs[0],shader.inputs['Normal'])
mats['main']=m

def shell_uv(mesh,side):
    # Circumferential UV on the curved faces. Project the flange ends,
    # relief edges and hole walls on their own dominant planes.
    uv=mesh.uv_layers.new(name='Bearing')
    sign=1 if side=='LH' else -1
    for t in mesh.polygons:
        pts=[mesh.vertices[mesh.loops[i].vertex_index].co for i in t.loop_indices]
        radial=V((t.center.x,0,t.center.z)).normalized()
        axis=max(range(3),key=lambda i:abs(t.normal[i]))
        for i,p in zip(t.loop_indices,pts):
            if abs(t.normal.dot(radial))>.90:
                uv.data[i].uv=(math.atan2(sign*p.z,sign*p.x)*.033/.018,p.y/.018)
            else:
                uv.data[i].uv=(p[(axis+1)%3]/.018,p[(axis+2)%3]/.018)

for key,label in [('alloy','Machined piston alloy'),('graphite','Dark skirt coating'),
                  ('spring','Oxide spring steel'),('rail','Polished ring steel')]:
    m=bpy.data.materials.new('EZ36 internals / '+label)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    sep=nodes.new('ShaderNodeSeparateColor')
    normal=nodes.new('ShaderNodeNormalMap')
    sep.location=(-360,160)
    normal.location=(-360,-210)
    for suffix,slot,y in [('Color',shader.inputs['Base Color'],390),('Normal',normal.inputs['Color'],-290),('ORM',sep.inputs[0],35)]:
        t=nodes.new('ShaderNodeTexImage')
        t.location=(-750,y)
        t.image=bpy.data.images.load(str(ROOT/'.work/rings06'/(key+suffix+'.png')))
        if suffix!='Color':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        link(t.outputs[0],slot)
    link(normal.outputs[0],shader.inputs['Normal'])
    link(sep.outputs[1],shader.inputs['Roughness'])
    link(sep.outputs[2],shader.inputs['Metallic'])
    mats[key]=m

def piston_uv(mesh):
    uv=mesh.uv_layers.new(name='Piston')
    for t in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(t.normal[i]))
        for i in t.loop_indices:
            p=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(p[(axis+1)%3]/.015,p[(axis+2)%3]/.015)

parts = []
body = None  # dict describing the current rigid body


rod_geo=json.loads((ROOT/'.work/rod06/rods.json').read_text())
recut=json.loads((ROOT/'.work/oil06/layout.json').read_text())['changes']

def add(name, pts, faces, mat, **props):
    mesh = bpy.data.meshes.new(name)
    if props['occurrence'] in recut:
        points,faces=recut[props['occurrence']]
        assert not body['rotY']
        pts=[V(p)-V(body['origin']) for p in points]
        if body['id']=='mains':
            props['basis']+=' Nominal 2 mm modeled wall. ME-101 locking lip. Lip side, seat, edge relief and oil opening geometry estimated.'
            mat='main'
            props['shellType']=17 if props['station']==7 else 15 if props['station']%2 else 16
        else:
            props['basis']+=' Oil passages, grooves and port placement estimated.'
        props['confidence']='E'
    mesh.from_pydata([V(p) * .001 for p in pts], [], faces)
    mesh.materials.append(mats[mat])
    o = bpy.data.objects.new(name, mesh)
    S.collection.objects.link(o)
    o.location = V(body['origin']) * .001
    o.rotation_mode = 'XYZ'
    o.rotation_euler = (0, radians(body['rotY']), 0)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = e.calc_face_angle(0) < .64
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume() > 0, name
    bm.to_mesh(mesh)
    bm.free()
    if body['id'].startswith('piston.'):
        mesh.update()
        piston_uv(mesh)
    if mat=='main':
        mesh.update()
        shell_uv(mesh,props['occurrence'].split('.')[-1])
    o['phase06'] = True
    o['body'] = body['id']
    o['part'] = body['part']
    o['feature'] = props.pop('feature')
    o['occurrence'] = props.pop('occurrence')
    o['groupID'] = 'internal'
    o['channel'] = body['channel']
    o['drawing'] = 'ME-03958'
    o['finish'] = mats[mat].name
    o['confidence'] = props.pop('confidence', 'E')
    o['basis'] = props.pop('basis')
    o['moveMM'] = [0, 0, 0]
    for k, v in props.items(): o[k] = v
    parts.append(o)
    return o


def loft(name, rows, mat, loop=False, **props):
    n = len(rows[0])
    faces = [] if loop else [list(reversed(range(n))), list(range((len(rows) - 1) * n, len(rows) * n))]
    for j in range(len(rows) if loop else len(rows) - 1):
        k = (j + 1) % len(rows)
        for i in range(n):
            q = (i + 1) % n
            faces.append((j * n + i, j * n + q, k * n + q, k * n + i))
    return add(name, [p for row in rows for p in row], faces, mat, **props)


def frame(axis):
    a = V(axis).normalized()
    u = (Z if abs(a.z) < .9 else X).cross(a).normalized()
    return a, u, a.cross(u)


def tube(name, c, axis, t0, t1, rout, rin, mat, n=96, **props):
    """Closed annulus. Outer polygon inscribed, inner polygon circumscribed."""
    a, u, v = frame(axis)
    ring = lambda t, rad: [V(c) + a * t + rad * (u * cos(tau * i / n) + v * sin(tau * i / n)) for i in range(n)]
    rin_c = rin / cos(math.pi / n)
    return loft(name, [ring(t0, rout), ring(t1, rout), ring(t1, rin_c), ring(t0, rin_c)], mat, loop=True, **props)


def shaft(name, c, axis, profile, mat, n=96, **props):
    """Solid of revolution from (t, radius) rows, vertices on the nominal radius."""
    a, u, v = frame(axis)
    return loft(name, [[V(c) + a * t + rad * (u * cos(tau * i / n) + v * sin(tau * i / n)) for i in range(n)] for t, rad in profile], mat, **props)


def prism(name, outline, y0, y1, mat, **props):
    """Outline in the X-Z plane (x, z), extruded along Y."""
    return loft(name, [[V((x, y, z)) for x, z in outline] for y in (y0, y1)], mat, **props)


def arc_band(name, rin, rout, y0, y1, a0, a1, mat, n=48, center=(0, 0), **props):
    """Half shell or half eye in the X-Z plane between angles a0..a1 (deg)."""
    cx, cz = center
    rin_c = rin / cos(math.pi / (n * 360 / abs(a1 - a0)))
    ang = [radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    outline = [(cx + rout * cos(t), cz + rout * sin(t)) for t in ang] + [(cx + rin_c * cos(t), cz + rin_c * sin(t)) for t in reversed(ang)]
    return prism(name, outline, y0, y1, mat, **props)


def hull(points):
    pts = sorted(set(points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, hi = half(pts), half(reversed(pts))
    return lo[:-1] + hi[:-1]


def setbody(id, part, channel, origin=(0, 0, 0), rotY=0):
    global body
    body = dict(id=id, part=part, channel=channel, origin=origin, rotY=rotY)


src = lambda key: REF['values'][key]['source']
cyls = REF['cylinders']
pinY = {c['n']: -2.5 * pitch + (c['n'] - 1) * pitch for c in cyls}
mainY = [(j - 4) * pitch for j in range(1, 8)]

# ---- Crankshaft, one forged part shown as journals, pins, webs and ends
setbody('crank', 'Crankshaft', 'centre')
for j, y in enumerate(mainY, 1):
    tube('Main journal %d' % j, (0, y - wM / 2, 0), Y, 0, wM, RJ, 0.001, 'ground', n=96,
         occurrence='ezi.crank.journal.%d' % j, feature='Main journal #%d' % j, station=j,
         confidence='A', basis='Ø64 per ' + src('mainJournalDiaMM') + '. Width estimated. Position: ' + src('pinPitchMM'))
for c in cyls:
    n, phi = c['n'], radians(c['phaseDeg'])
    pc = V((r * cos(phi), pinY[n], r * sin(phi)))
    tube('Crankpin %d' % n, pc - Y * wP / 2, Y, 0, wP, RP, 0.001, 'ground', n=96,
         occurrence='ezi.crank.pin.%d' % n, feature='Crankpin #%d' % n, station=n, cylinder=n,
         confidence='A', basis='Ø52 per ' + src('crankpinDiaMM') + '. Phase from firing order and boxer opposition (D). Width estimated.')
    opp = phi + math.pi
    outline = [(pc.x + 31 * cos(t), pc.z + 31 * sin(t)) for t in [tau * i / 64 for i in range(64)]]
    outline += [(37 * cos(t), 37 * sin(t)) for t in [tau * i / 64 for i in range(64)]]
    outline += [(CW * cos(opp + radians(a)), CW * sin(opp + radians(a))) for a in range(-55, 56, 5)]
    shape = hull([(round(x, 4), round(z, 4)) for x, z in outline])
    for side, (y0, y1) in [('front', (pinY[n] - pitch / 2 + wM / 2, pinY[n] - wP / 2)), ('rear', (pinY[n] + wP / 2, pinY[n] + pitch / 2 - wM / 2))]:
        prism('Web %d %s' % (n, side), shape, y0, y1, 'crank', occurrence='ezi.crank.web.%d.%s' % (n, side),
              feature='Web and counterweight · pin %d %s' % (n, side), station=n,
              basis='Shape, thickness and counterweight estimated. ' + src('counterweightRadiusMM'))
front = mainY[0] - wM / 2
shaft('Crank nose', (0, 0, 0), Y, [(front, 0.001), (front, 30), (-182, 30), (-182, 14.9), (-214, 14.9), (-214, 0.001)], 'crank',
      occurrence='ezi.crank.nose', feature='Nose to oil seal (sprocket seat)', basis='Joins the Phase 05 crank snout at y = -214. Estimated 29.8 mm shaft fits the study sprocket bore.')
rear = mainY[-1] + wM / 2
shaft('Crank tail', (0, 0, 0), Y, [(rear, 0.001), (rear, 37.99), (177, 37.99), (177, 0.001)], 'crank',
      occurrence='ezi.crank.tail', feature='Rear shaft to outlet', basis='Joins the installed crank outlet at y = 177. The exterior owns the seal land and signal disc.')

# ---- Main bearing shells. LH and RH halves because the case splits at x = 0.
for j, y in enumerate(mainY, 1):
    setbody('mains', 'Main bearings', 'centre', origin=(0, y, 0))
    for side, (a0, a1) in [('LH', (-90, 90)), ('RH', (90, 270))]:
        if j == val['thrust']:
            # ME-03958 item 17. One continuous flanged volume per half.
            # Leave 0.04 mm at each thrust face, 0.02 mm at the saddle.
            ri = (RJ + .01) / cos(math.pi / 96)
            ro = RJ + val['mainShellMM']
            end = wM / 2 - .04
            profile = [(-end,ri),(end,ri),(end,37.7),(6.52,37.7),(6.52,ro),
                       (-6.52,ro),(-6.52,37.7),(-end,37.7)]
            angles = [radians(a0 + i * (a1-a0)/48) for i in range(49)]
            loft('Thrust shell %d %s' % (j, side),
                 [[V((r*cos(t),ax,r*sin(t))) for ax,r in profile] for t in angles], 'shell',
                 occurrence='ezi.main.%d.%s' % (j,side), feature='Rear thrust bearing #%d %s half' % (j,side),
                 station=j, confidence='D', basis=src('thrust'))
            continue
        arc_band('Main shell %d %s' % (j, side), RJ + .01, RJ + val['mainShellMM'], -(wM - 1) / 2, (wM - 1) / 2, a0, a1, 'shell',
                 occurrence='ezi.main.%d.%s' % (j, side), feature='Main bearing #%d %s half' % (j, side), station=j,
                 confidence='A', basis='Thickness per ' + src('mainShellMM') + '. Type %s in ME-03958. Width estimated. Halves follow the x = 0 case split.' % ('17' if j == 7 else '15' if j % 2 else '16'))


def rod_state(c, theta):
    b = 1 if c['bank'] == 'LH' else -1
    phi = radians(c['phaseDeg'] - theta)
    P = V((r * cos(phi), pinY[c['n']], r * sin(phi)))
    s = b * P.x + math.sqrt(L * L - P.z * P.z)
    W = V((b * s, pinY[c['n']], 0))
    d = W - P
    return P, W, math.degrees(math.atan2(-d.z, d.x)), b


# ---- Rods, caps, bolts and shells per station. Local: +X toward small end.
for c in cyls:
    n = c['n']
    P, W, psi, b = rod_state(c, 0)
    trace = n == 1
    setbody('rod.%d' % n, 'Connecting rod #%d' % n, c['bank'], origin=tuple(P), rotY=psi)
    hw = (wP - .2) / 2
    note = 'Rod length %s mm (%s). ' % (L, REF['values']['rodLengthMM']['confidence'])
    for suffix, feature in (('', 'Rod big end'), ('.shank', 'Rod I-beam'), ('.cap', 'Fracture-split cap'),
                            ('.bolt.0', 'E12 cap bolt A'), ('.bolt.1', 'E12 cap bolt B')):
        pts, faces = rod_geo['parts'][str(b)+suffix]
        bolt = suffix.startswith('.bolt')
        info = ('12109AA070 · E12 per ME-98. Lobe profile and shank estimated. Threads omitted.' if bolt else
                note + '104-H6 photos 211–214. Split inclination, fracture face and forged profile estimated.')
        add('Rod %d %s' % (n,feature), pts, faces, 'bolt' if bolt else 'rod',
            occurrence='ezi.cyl.%d.rod' % n+suffix, feature=feature, cylinder=n, trace=trace,
            lengthMM=L, basis=info, splitDeg=b*rod_geo['angle'])
    tube('Rod %d small end' % n, (L, -8.5, 0), Y, 0, 17, 16, 12.5, 'rod', n=48, occurrence='ezi.cyl.%d.rod.eye' % n,
         feature='Rod small end', cylinder=n, trace=trace, basis=note + 'Eye estimated.')
    tube('Rod %d bushing' % n, (L, -8.5, 0), Y, 0, 17, 12.5, RPIN + .011, 'shell', n=48, occurrence='ezi.cyl.%d.rod.bush' % n,
         feature='Small end bushing', cylinder=n, trace=trace, confidence='A',
         basis='Bore for the Ø22 pin per ' + src('pistonPinDiaMM') + '. Pin to bushing 0–0.022 mm (ME-4).')
    slope=b*rod_geo['angle']
    for half, (a0, a1) in [('rod', (-90, 90)), ('cap', (90, 270))]:
        arc_band('Rod %d shell %s' % (n, half), RP + .01, RP + val['rodShellMM'], -(wP - 2.5) / 2, (wP - 2.5) / 2, a0+slope, a1+slope, 'shell',
                 occurrence='ezi.cyl.%d.rod.bearing.%s' % (n, half), feature='Rod bearing %s half' % half, cylinder=n, trace=trace,
                 confidence='E', splitDeg=slope, basis='Nominal thickness based on ' + src('rodShellMM') + '. Width and split estimated.')

# ---- Pistons, pins, clips and rings. Local +X points to the crown.
# Looking straight at the crown with local Z up, vehicle front is left
# (-Y) on both banks. Do not mirror the Y coordinates for the RH bank.
cast=json.loads((ROOT/'.work/rings06/piston.json').read_text())
labels={'piston':'Ring lands and oil drains','piston.crown':'Crown, reliefs and two front marks',
        'piston.boss.front':'Front pin boss and snap ring groove',
        'piston.boss.rear':'Rear pin boss and snap ring groove',
        'piston.skirt.lower':'Coated lower slipper skirt','piston.skirt.upper':'Coated upper slipper skirt'}
for c in cyls:
    n=c['n']
    P,W,psi,b=rod_state(c,0)
    setbody('piston.%d'%n,'Piston #%d'%n,c['bank'],origin=tuple(W),rotY=0 if b>0 else 180)
    def info(key,feature,basis,**kwargs):
        return dict(occurrence=f'ezi.cyl.{n}.'+key,feature=feature,cylinder=n,trace=n==1,basis=basis,**kwargs)
    for key,(pts,faces) in cast.items():
        basis='ME-03609 and 12006AD651 photos. Crown height, reliefs, ports, skirt finish and profile estimated.'
        if '.boss.' in key:basis='Pin bore from ME-4. Retainer groove per ME-00175. Position and profile estimated.'
        add(f'Piston {n} {key}',pts,faces,'graphite' if '.skirt.' in key else 'alloy',
            **info(key,labels[key],basis))
    tube(f'Piston {n} pin',(0,-30,0),Y,0,60,RPIN,6.5,'rail',n=96,
         **info('pin','Floating wrist pin','Ø22 per ME-4. Hollow bore and 60 mm length estimated.'))
    for side,y in [('front',-30.63),('rear',30.63)]:
        # Split wire ring inside each grooved boss. Open-end angle unverified.
        rows=[]
        for i in range(113):
            t=radians(26+i*308/112)
            rows.append([V(((11.19+.49*cos(a))*cos(t),y+.49*sin(a),(11.19+.49*cos(a))*sin(t)))
                         for a in [j*tau/12 for j in range(12)]])
        loft(f'Piston {n} clip {side}',rows,'spring',
             **info('clip.'+side,side.title()+' wire snap ring','ME-03958 item 7 and 12006AD651 photos. Section, gap and clocking estimated.'))
    # Positive angle runs counterclockwise in the ME-105 crown view,
    # measured from rear (+Y). Values are the illustrated initial poses.
    for key,label,angle,gap,low,high,finish in [
        ('top','Top compression ring',180,.225,26.83,28.17,'rail'),
        ('second','Second compression ring',0,.45,22.325,23.675,'spring'),
        ('oil.upper','Upper oil rail',155,.35,18.96,19.345,'rail'),
        ('oil','Oil expander',-25,.38,17.05,18.95,'spring'),
        ('oil.lower','Lower oil rail',35,.35,16.655,17.04,'rail')]:
        inner=42.38 if key in ('top','second') else 42.62
        outer=45.99
        if key=='top':
            profile=[(low,inner),(low,outer-.18),(low+.16,outer),(high-.16,outer),(high,outer-.18),(high,inner)]
        elif key=='second':
            profile=[(low,inner),(low,outer-1),(low+.27,outer-.76),(low+.27,outer),(high,outer-.08),(high,inner)]
        else:
            profile=[(low,inner),(low,outer-.07),(low+.06,outer),(high-.06,outer),(high,outer-.07),(high,inner)]
        count=480 if key=='oil' else 192
        rows=[]
        for i in range(count+1):
            s=i/count
            if key=='oil':
                # Formed spacer, 60 estimated corrugations. The rail faces
                # are separate meshes. The factory does not give a butt gap.
                a=max(-1,min(1,1.55*sin(60*tau*s)))
                mid=18+.82*a
                profile=[(mid-.13,42.55),(mid-.13,44.97),(mid+.13,44.97),(mid+.13,42.55)]
            row=[]
            for x,rho in profile:
                # Planar gap faces, instead of a widening radial wedge.
                half=math.asin(gap/(2*rho))
                t=radians(angle)+half+s*(tau-2*half)
                row.append(V((x,rho*cos(t),rho*sin(t))))
            rows.append(row)
        basis='ME-105 illustrated orientation. ME-112 section and clearance. Width, radial profile and finish estimated.'
        if key=='oil':basis='ME-02067 and ME-00591. Corrugation geometry, count and expander end spacing estimated.'
        loft(f'Piston {n} {label}',rows,finish,**info('ring.'+key,label,basis,clockDeg=angle,modelGapMM=gap))

assert len(parts) == len({o['occurrence'] for o in parts})
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
out = ROOT / 'dist/assets/ez36-internals.glb'
bpy.ops.export_scene.gltf(filepath=str(out), use_selection=True, use_active_scene=True, export_extras=True, export_yup=True, export_format='GLB')
for s in list(bpy.data.scenes):
    if s != S: bpy.data.scenes.remove(s)
for ob in list(bpy.data.objects):
    if not ob.get('phase06'): bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'blender/systems/EngineInternals.blend'), compress=True)
print('Exported EZ36 internals', len(parts), out.stat().st_size)
