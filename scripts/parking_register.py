"""Export model coordinate witnesses in mm. These are not factory locations."""
from parking_sweep import data,extra,build,csv,json,Path,fcl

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
    w.writerow(['part','center_x_left_mm','center_y_aft_mm','center_z_up_mm','modeled_support','diagram_for_layout','confidence'])
    for channel,name,target,drawing in seats:
        n='epb.'+channel+'.'+name
        v,f,_=extra[n]
        ref=(extra if target in extra else data)[target]
        gap=fcl.distance(build({n:(v,f)})[0],build({target:ref[:2]})[0])
        assert gap<.01,(n,target,gap)
        w.writerow([n,*((v.min(0)+v.max(0))/2).round(3),target,drawing,'estimated'])
with open('dist/epb-fixed.csv','w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['group','from','to','modeled_mm','x1','y1','z1','x2','y2','z2'])
    log=json.loads(Path('epb-report.json').read_text())
    for group,rows in log['installation']['fixed'].items():
        for row in rows.values():
            w.writerow([group,row['source'],row['target'],row['mm'],*row['points'][0],*row['points'][1]])
