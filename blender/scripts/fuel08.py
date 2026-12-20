"""Phase 08 generator, millimetres in the vehicle frame.
First run under system Python with scripts and .work/motion/lib on PYTHONPATH.
Then run this same file as a background Blender script to package PBR meshes.
"""
import json,sys
from pathlib import Path
from math import pi,cos,sin,tau
root=Path(__file__).resolve().parents[2]
tmp=root/'.work/fuel08'
tmp.mkdir(exist_ok=True)
data=tmp/'geometry.json'
if 'bpy' in sys.modules:
    import bpy,bmesh
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='BR | Phase 08 fuel, induction and emissions'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    mats={}
    names={'Blow':'Moulded intake','Alloy':'Cast aluminium','Zinc':'Plated hardware','Steel':'Pressed steel','Rubber':'Black elastomer','Socket':'Connector polymer','Collar':'Bright steel'}
    with bpy.data.libraries.load(str(root/'blender/systems/EngineExterior.blend')) as (src,out):
        out.materials=['EZ36 / '+v for v in names.values()]
    for k,m in zip(names,out.materials):
        assert m
        mats[k]=m
    for label,col,metal,rough in [('Pale nylon',(.77,.7,.53),0,.44),('Cellulose',(.72,.44,.16),0,.84),('Clip',(.16,.43,.31),.08,.32),('Safety tab',(.83,.18,.04),.05,.4),('Vapor',(.095,.125,.13),.15,.57)]:
        mat=bpy.data.materials.new(label)
        mat.diffuse_color=(*col,1)
        mat.use_nodes=True
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(*col,1)
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        mats[label]=mat
    for sid,it in json.loads(data.read_text()).items():
        v,f=it.pop('mesh')
        mesh=bpy.data.meshes.new(sid)
        mesh.from_pydata([Vector(x)*.001 for x in v],[],f)
        mesh.update()
        bm=bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,sid
        for face in bm.faces:face.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.49
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        k=it['finish']
        if k in names:
            uv=mesh.uv_layers.new(name='Grain')
            for face in mesh.polygons:
                ax=max(range(3),key=lambda i:abs(face.normal[i]))
                for i in face.loop_indices:
                    p=mesh.vertices[mesh.loops[i].vertex_index].co
                    uv.data[i].uv=(p[(ax+1)%3]/.055,p[(ax+2)%3]/.055)
        mesh.materials.append(mats[k])
        obj=bpy.data.objects.new(sid,mesh)
        scene.collection.objects.link(obj)
        for key,val in it.items():obj[key]=val
    bpy.ops.export_scene.gltf(filepath=str(tmp/'fuel08.glb'),export_extras=True,export_yup=True,export_format='GLB')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'blender/systems/Fuel08.blend'),compress=True)
else:
    import numpy as np
    from passages import M,bore,solid,load,serialize,merge
    from manifold3d import CrossSection
    parts={}
    def add(name,m,finish='Blow',tag=None):
        sid='p08.'+group+'.'+(tag or name.lower().replace(' ','.'))
        assert sid not in parts
        m=m.simplify(.001)
        assert m.volume()>.01 and m.status().name=='NoError',sid
        parts[sid]=dict(occurrence=sid,part=name,groupID=group,channel='centre',confidence='E',
                        finish=finish,drawing=source,basis='H6DO layout reconstruction. Dimensions and placement estimated.',mesh=serialize(m))
    def block(p,s,r=0):
        m=M.cube(np.array(s)-2*r,True)
        if r:m=m.minkowski_sum(M.sphere(r,12))
        return m.translate(p)
    def cyl(p,a,r,h,ri=0,n=32):
        p=np.array(p)
        m=bore(p-h*a/2,p+h*a/2,r,n)
        if ri:m=m-bore(p-(h+2)*a/2,p+(h+2)*a/2,ri,n)
        return m
    X,Y,Z=np.eye(3)
    def tube(pts,r,n=12):
        p=np.array(pts,dtype=float)
        return merge([bore(a,b,r,n) for a,b in zip(p,p[1:])]+[M.sphere(r,n).translate(c) for c in p[1:-1]])
    def line(label,pts,r=4,finish='Rubber'):
        add(label,tube(pts,r),finish)
    group='fuel'
    source='FU-05148 · FU-05056'
    tank=solid(*load('dist/assets',['epb'])['epb.Fuel.saddle.tank.envelope'][:2])
    # Clearance corridors agreed with the transmission overlay. Keep outer
    # saddle and all EPB anchors except the narrow raised tunnel.
    relief=block((0,2320,363),(144,1000,226),9)+block((0,2695,389),(144,304,202),8)
    inner=block((-248,2298,376),(215,275,246),18)+block((248,2250,376),(223,308,246),19)
    for x,y,r in [(-250,2236,54),(252,2190,39)]:
        inner+=cyl((x,y,505),Z,r,46)
    inner+=block((0,2225,482),(365,48,10),3)
    vessel=tank-relief-inner
    print('tank notch volume L',(tank^relief).volume()/1e6)
    add('Saddle tank and pump wells',vessel,'Steel','tank')
    source='FU(H6DO)-16, -73 and -74'
    def pump(z):return np.array([-250,2236,z])
    add('Pump reservoir cup',cyl(pump(320),Z,49,124)-cyl(pump(323),Z,46,124),'Pale nylon')
    for j in range(10):
        a=j*tau/10
        add('Cup flute '+str(j),cyl(pump(323)+49*np.array([cos(a),sin(a),0]),Z,1.9,103,0,12),'Pale nylon')
    add('Pump pickup strainer',block(pump(269),(68,42,15),5),'Cellulose')
    add('Motor foot isolator',cyl(pump(284),Z,22,15,11),'Rubber')
    add('Fuel pump motor',cyl(pump(341.5),Z,19,100),'Collar')
    add('Motor inlet',cyl(pump(284),Z,10.8,15,6),'Pale nylon')
    add('Pump discharge',cyl(pump(404),Z,6,25,3),'Collar')
    add('Motor upper spacer',cyl(pump(395),Z,13,7,6.1),'Clip')
    add('Fuel filter housing',cyl(pump(461),Z,27,95)-cyl(pump(460),Z,24,89),'Pale nylon')
    add('Fuel filter medium',cyl(pump(460),Z,23,88,8),'Cellulose')
    for k in (-1,1):
        p=pump(0)+k*36*X
        add('Module guide '+str(k),cyl(p+432*Z,Z,4,153),'Collar')
        add('Spring seat '+str(k),cyl(p+362*Z,Z,9,14,4.1),'Pale nylon')
        add('Spring support '+str(k),block(p+k*8*X+353*Z,(15,9,6),1),'Pale nylon')
        line('Pump spring '+str(k),[p+[6.5*cos(a),6.5*sin(a),370+137*a/(tau*11)] for a in np.linspace(0,tau*11,177)],1.15,'Steel')
    add('Pump electrical connection',block((-250,2212,399),(14,11,29),1.5),'Socket')
    for i in range(2):line('Pump motor lead '+str(i),[(-253+6*i,2212,413),(-253+6*i,2203,428),(-253+6*i,2203,509)],1.3,['Safety tab','Rubber'][i])
    add('Fuel temperature sensor',cyl((-250,2208,334),Z,4.2,38),'Clip')
    line('Temperature probe lead',[(-250,2208,353),(-250,2210,385)],1.5)
    source='FU(H6DO)-69, -71'
    for tag,x,y,z,k in [('Main',-250,2236,509,-1),('Auxiliary',252,2190,510,1)]:
        if k==1:add('Auxiliary hanger',block((x,y,448),(10,20,124),2),'Steel')
        a=x-55 if k<0 else x+10
        add(tag+' level sender',block((a,y,365),(15,35,59),3),'Pale nylon')
        add(tag+' float pivot',cyl((a,y,365),X,9,18),'Socket')
        line(tag+' float arm',[(a+k*9,y,365),(a+k*23,y+27,347),(a+k*23,y+83,323)],1.7,'Collar')
        add(tag+' float',cyl((a+k*23,y+83,323),X,16,40,2),'Socket')
        line(tag+' sender leads',[(a,y,394),(x+k*31,y+18,458),(x+k*27,y+16,z)],2.3)
    line('Saddle transfer',[(-250,2277,275),(-220,2284,371),(-194,2250,482),(-161,2225,482),(168,2225,482),(240,2220,461),(246,2218,263)],3.8,'Pale nylon')
    add('Secondary strainer',block((246,2218,260),(36,39,9),3),'Cellulose')
    source='FU-05076 · FU-05081'
    add('Delivery outlet',cyl((-209,2222,519.9),Z,5.2,4.5,3),'Pale nylon')
    add('Module plug',block((-270,2241,521),(15,14,7),1),'Socket')
    add('Service clip',block((-270,2234,522),(11,4,4),1),'Safety tab')
    def service(offset):
        return [(x+offset,y,z) for x,y,z in [[178,2160,520],[233.106,2107.515,453.242],[478.541,1934.81,332.105],[556.582,1850.875,322.54],[569.599,1877.163,372.962],[561,623,369],[454.252,497.15,365.714],[353.823,449.938,465.627],[366,354,663]]+[[395,221,783]]]
    line('Feed from pump',[[-206.968,2221.537,521.78],[-163,2180,521],[58,2163,531],[159,2120,526]]+service(-6),3.8,'Steel')
    for i in range(6):
        y=751+190*i;z=369+4*(y-623)/1254
        add('Feed clip '+str(i),block((559+(.00685*(y-623)),y,z),(32,13,13),2)-cyl((553+(.00685*(y-623)),y,z),Y,4.3,15)-cyl((565+(.00685*(y-623)),y,z),Y,4.3,15),'Clip')
        add('Clip stem '+str(i),cyl((559+(.00685*(y-623)),y,z+15),Z,2.7,18),'Socket')
    add('Fuel pulsation damper',cyl((389,221,783),Z,18,23),'Zinc')
    add('Damper seam',cyl((389,221,783),Z,20,3,18),'Collar')
    add('Damper bracket',block((389,221,770),(52,27,3),1),'Steel')
    line('Feed hose',[(389,203,783),(397,138,782),(356,79,752),(285,1,725),(268,-48,710),(267,-104,710),(277,-120,714)],5)
    source='FU-04653 · FU-05016'
    line('Fuel crossover',[(-277,-412,716)]+[[-281,-419,717],[-209.021,-420.251,791.027],[-175.735,-400.049,838.065],[99.264,-389.807,805.993],[171.591,-412.193,836.518],[186.526,-428.554,799.879],[274,-423,715]]+[(277,-412,716)],4.2,'Steel')
    for k in (-1,1):
        add('Rail cap '+str(k),cyl((k*277,-121,714),Y,6.8,2,4),'Collar')
        for j in range(3):
            y=-267+(j-1)*98.4+24.6*k
            p=np.array([277*k,y,716]);vec=np.array([-15*k,0,-28])/np.hypot(15,28)
            for label,t,finish in [('Upper seal',11,'Clip'),('Nozzle seat',24,'Rubber')]:
                add(label+' '+str((2*j+1)+(k==1)),cyl(p+vec*t,vec,7,3,5.05),finish)
    source='FU(H6DO)-15'
    neck=[[-363,2261,474],[-324,2475,490],[-313.748,2671.712,534.504],[-288.679,2770.081,535.5],[-315.894,2917.315,538.723],[-331.373,2946.516,505.853],[-324.159,2958.24,521.846],[-335.537,3146.555,497.318],[-330.725,3098.826,420.286],[-369.56,3200.187,444.875],[-427,3262,465],[-604.661,3277.21,472.951],[-657.342,3280.312,429.847],[-745.727,3286.707,566.881],[-726,3284,605],[-799.084,3229.055,670.441],[-803,3215,870]]+ [(-809,3172,924),(-849,3090,960),(-864,3085,968)]
    line('Filler neck',neck,16,'Steel')
    line('Filler vent',[(x+18,y+14,z-13) for x,y,z in neck],5,'Vapor')
    add('Filler cap',cyl((-860,3085,968),X,33,15),'Socket')
    add('Cap grip',block((-871,3085,968),(8,44,10),2),'Rubber')
    # The original cabin trim is an open sheet. Close its perimeter before
    # cutting only the local filler and vent paths through the RH quarter.
    import trimesh
    panel=trimesh.Trimesh(*load('dist/assets',['structure'])['ref.RH.liner'][:2])
    v,f=panel.vertices,panel.faces
    n=len(v)
    edges=panel.edges[trimesh.grouping.group_rows(panel.edges_sorted,require_count=1)]
    walls=[face for a,b in edges for face in [(b,a,a+n),(a+n,b+n,b)]]
    liner=solid(np.vstack((v,v-X*1.6)),np.vstack((f,f[:,::-1]+n,walls)))
    passages=tube(neck,19)+tube([(x+18,y+14,z-13) for x,y,z in neck],8)
    group='cabin'
    add('RH quarter trim with filler relief',liner-passages,'Socket')
    group='intake'
    source='IN-02774'
    c=np.array([-447,-424,884])
    # Clamshell, panel and accordion pleats.
    for s,label in [(-1,'Front lower'),(1,'Rear upper')]:
        p=c+41*s*Y
        half=block(p,(169,56,128),11)-block(p-7*s*Y,(160,60,119),8)
        half-=cyl(c+s*69*Y,Y,32,40)
        add(label+' air cleaner shell',half)
        add(label+' sealing lip',block(c+s*17*Y,(176,8,135),3)-block(c+s*17*Y,(156,18,116),4),'Socket')
        for i in range(7):
            add(label+' stiffener '+str(i),block(p+[(i-3)*21,0,64],(3,33,6),1),'Socket')
    add('Panel perimeter seal',block(c,(169,26,129),4)-block(c,(152,36,112),2),'Rubber')
    folds=[(-76+i*3.8,10 if i%2 else -10) for i in range(41)]
    paper=CrossSection([folds+[(x,y+.52) for x,y in reversed(folds)]]).extrude(112).translate(c-[0,0,56])
    add('Filter pleats',paper,'Cellulose')
    for i in [-1,1]:
        add('Spring latch '+str(i),block(c+[i*53,0,70],(14,46,3),1),'Zinc')
        for y in [-1,1]:add('Latch lock '+str(i)+str(y),block(c+[i*53,y*21,65],(15,5,8),1),'Steel')
    add('Air flow meter tube',cyl(c+Y*94,Y,36,50,32),'Blow')
    add('Air flow meter',block(c+[0,95,42],(35,28,17),3),'Socket')
    add('Meter connector',block(c+[24,95,43],(17,21,14),1),'Vapor')
    for i in [-1,1]:add('Meter screw '+str(i),cyl(c+[13*i,95,52],Z,3,3,0,6),'Zinc')
    # Phase 06 case clearance. Match the revised throttle center at 590 + 242 mm.
    # Avoid a 0.00002 mm overlap when converting the engine and vehicle
    # float32 coordinates independently at the nominal -26.5 mm plane.
    bell=[[-447,-305,884],[-446,-250,885],[-328,-140,914],[-271.206,-119.676,924.795],[-118,-42,897],[-52,5,886],[-22,34,873],[0,37,852],[0,30,832],[0,10,832]]+[[0,-26.49995,832]]
    outer=tube(bell,38,28)
    add('Intake boot',outer-tube([(-447,-306,884)]+bell[1:-1]+[(0,-28,832)],34,28))
    for j in range(7):add('Bellows fold '+str(j),cyl(c+[0,123+j*5,0],Y,40,2.8,37.9),'Rubber')
    for i,p in enumerate([(-447,-299,884),(0,-16,832)]):
        clamp=cyl(p,Y,40.5,9,40) if not i else cyl(p,Y,40.5,9)-outer
        add('Boot clamp '+str(i),clamp,'Collar')
        drive=cyl(np.array(p)+[0,0,42],X,4,24)
        add('Worm drive '+str(i),drive if not i else drive-cyl(p,Y,40.5,9),'Zinc')
    add('Boot resonator',(block((58,29,832),(44,76,94),9)+cyl((38,31,824),X,13,16,9))-outer)
    add('Intake snorkel',block((-447,-556,884),(115,121,58),12)-block((-447,-556,884),(107,126,50),10))
    add('Snorkel lip',block((-447,-617,884),(125,9,64),3)-block((-447,-617,884),(109,15,52),5),'Rubber')
    add('Intake silencer',block((-503,-550,803),(60,55,95),12))
    add('Silencer neck',cyl((-503,-550,854),Z,18,15,13))
    group='emissions'
    source='EC(H6DO)-6 · FU-05076'
    p=np.array([731,3298,503])
    add('Activated charcoal canister',block(p,(107,139,158),11))
    for j in [-1,1]:
        add('Canister band '+str(j),block(p+Z*j*40,(111,143,10),3)-block(p+Z*j*40,(107,139,36),11),'Steel')
    add('Canister carrier',block(p+[56,0,10],(5,145,165),2),'Steel')
    for j in [-1,1]:
        for i in [-1,1]:add('Canister bolt '+str(i)+str(j),cyl(p+[62,j*58,67*i],X,7,8,0,6),'Zinc')
    add('Drain filter',cyl(p+Z*100,Z,25,42),'Socket')
    add('Drain valve',cyl(p+[0,35,85],X,12,55),'Alloy')
    line('Canister drain',[p+[0,35,90],p+[0,54,98],p+[0,54,133],p+[0,0,133],p+[0,0,121]],6)
    vapor=[[731,3216,557],[704.745,3168.618,517.869],[705.946,3187.522,552.733],[561.9,3173.76,504.04],[400.33,3192.908,437.679],[385.704,3182.729,447.546],[283.737,3040.602,389.075],[286.334,3025.82,301.135],[283.153,2904.151,328.303],[227,2766,455],[190,2490,523]]
    line('Canister vent',[(730,3228,548)]+vapor,4.5)
    line('Canister charge',[(750,3228,554)]+[(x+5,y,z-10) for x,y,z in vapor]+[(191,2395,542),(190,2278,528)]+service(6),3.9,'Vapor')
    add('Vapor pressure sensor',block((189,2464,545),(32,24,19),3),'Socket')
    source='EC(H6DO)-10, -19 · FU-04653'
    line('Purge vapor hose',[(401,221,783),(334,88,777),(211,12,769),(129,-21,789),(121,-42,787)],4)
    add('Purge control solenoid valve',cyl((104,-42,789),X,13,40),'Socket')
    add('Purge terminal',block((105,-28,789),(16,17,14),2),'Vapor')
    # Seat the four revised connections on the actual installed housings.
    # These remain closed envelopes without internal gas passages.
    engine=load(root/'dist/assets',['ez36'])
    def installed(label):
        return solid(*engine['ez.'+label][:2]).translate([0,-267,590])
    plenum=installed('centre.intake.plenum')
    purge=tube([(86,-42,789),(68,-59,781),(47,-84,772),(43,-107,777),(43,-120,801)],4)
    add('Purge manifold hose',purge-plenum-solid(*parts['p08.emissions.purge.control.solenoid.valve']['mesh']),'Rubber')
    add('PCV valve',cyl((-325,-160,703),Z,8,34),'Zinc')
    add('PCV hex',cyl((-325,-160,700),Z,12,7,8,6),'Steel')
    add('PCV hose',tube([(-325,-160,720),(-325,-160,771),(-279,-132,817),(-144,-117,802),(-71,-126,790)],6)-plenum,'Rubber')
    add('Blow by hose',tube([(319,-170,686),(319,-154,743),(272,-87,785),(159,17,813),(112,72,795),(64,84,789),(24,75,796),(16,53,808)],8)-outer-installed('LH.cylinder.head'),'Rubber')
    add('EGR valve',cyl((141,-76,781),Y,23,54),'Alloy')
    add('EGR actuator',cyl((141,-31,781),Y,22,36),'Socket')
    line('EGR pipe',[(141,-81,761),(157,-88,754),(187,-86,741),(199,-83,701),(226,-84,675),(237,-108,674)],10,'Steel')
    inlet=tube([(127,-81,767),(108,-85,755),(85,-105,746),(62,-118,747),(49,-137,768)],10)
    add('EGR inlet',inlet-plenum-solid(*parts['p08.emissions.egr.valve']['mesh']),'Steel')
    line('Manifold vacuum',[(81,-203,819),(107,-193,854),(268,-124,842),(339,13,812),(332,105,806)],5)
    data.write_text(json.dumps(parts,separators=(',',':')))
    print(len(parts),'parts')
