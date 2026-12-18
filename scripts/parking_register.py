"""Export model coordinate witnesses in mm. These are not factory locations."""
from parking_sweep import data,extra,build,csv,json,Path,fcl

import numpy as np
markers=[]
seats=[
    ('EPB','floor.seat.1','structure.ub.heelPan','PB-00173'),
    ('EPB','floor.seat.2','structure.ub.heelPan','PB-00173'),
    ('EPB','rear.floor.foot','structure.ub.heelPan','PB-00212'),
    ('LH','tunnel.clip.stud','epb.Fuel.shield.front.attachment','PB-00171'),
    ('LH','band.clip.stud','epb.LH.band.clip.seat','PB-00171')]
for side,r in [('LH',1),('RH',0)]:
    seats.extend([
        (side,'outer.stud','structure.ub.'+side+'.rearRail','PB-00171'),
        (side,'rail.foot','structure.rear.'+side+'.support.rib'+str(r),'PB-00171'),
        (side,'front.band.anchor','structure.ub.heelPan','FU-05004'),
        (side,'rear.band.ear','structure.rear.leading','FU-05004'),
        (side,'cable.gland','epb.'+side+'.cable.back.plate','PB-00127')])

with open('dist/epb-mounts.csv','w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['part','center_x_left_mm','center_y_aft_mm','center_z_up_mm','modeled_support','diagram_for_layout','confidence','witness_x_mm','witness_y_mm','witness_z_mm','contact_axis','mesh_check'])
    for channel,name,target,drawing in seats:
        n='epb.'+channel+'.'+name
        v,f,_=extra[n]
        ref=(extra if target in extra else data)[target]
        a,b=build({n:(v,f)})[0],build({target:ref[:2]})[0]
        r=fcl.CollisionResult()
        fcl.collide(a,b,fcl.CollisionRequest(num_max_contacts=30000,enable_contact=True),r)
        assert 0<len(r.contacts)<30000,(n,target)
        center=((v.min(0)+v.max(0))/2).round(3)
        point=min((c.pos for c in r.contacts),key=lambda p:np.linalg.norm(p-center)).round(3)
        axis='X' if name=='cable.gland' else 'Y' if name=='rear.band.ear' else 'Z'
        w.writerow([n,*center,target,drawing,'estimated',*point,axis,'contact'])
        markers.append(dict(source=n,target=target,diagram=drawing,center=center.tolist(),point=point.tolist(),axis=axis,
                            name=(channel+' ' if channel!='EPB' else '')+extra[n][2]['part']))
assert len(markers)==15
Path('epb-mounts.json').write_text(json.dumps(markers,separators=(',',':'))+'\n',newline='\n')
with open('dist/epb-fixed.csv','w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['group','from','to','modeled_mm','x1','y1','z1','x2','y2','z2'])
    log=json.loads(Path('epb-report.json').read_text())
    for group,rows in log['installation']['fixed'].items():
        for row in rows.values():
            w.writerow([group,row['source'],row['target'],row['mm'],*row['points'][0],*row['points'][1]])
