"""FS-2 rear tire sensitivity at equal, symmetric half-toe. No physical load simulation."""
from linked_sweep import *
import csv
def run():
    data=load('dist/assets')
    rows=[]
    ui={}
    for side in ['LH','RH']:
        g=groups(data,'rear',side)
        frame=build(g['structure'])
        tire=build(g['tire'])[0]
        for h in np.arange(-25,50.1,2.5):
            M=solve(False,h)[0]['hub']
            for camber in (-105,-60,-15):
                for total in (-5,10,25):
                    # +X left, +Y aft. Negative camber leans the LH top inboard.
                    R=rot(Z,-np.deg2rad(total/120))@rot(Y,np.deg2rad(camber/60))
                    T=mirror({'t':M@move(Rhub,R)},side)['t']
                    tire.setTransform(fcl.Transform(T[:3,:3].copy(),T[:3,3].copy()))
                    r=fcl.DistanceResult()
                    d=fcl.distance(tire,frame[0],fcl.DistanceRequest(enable_nearest_points=True),r)
                    near=frame[2][np.searchsorted(frame[1],r.b2,side='right')]
                    if (camber,total) in [(-60,10),(-105,25)]:
                        ui[f'{side}.{int(h*2)}.{camber}']=dict(gap=round(d,4),yaw=round(yaw(T),5),obstacle=near,points=np.round(r.nearest_points,4).tolist(),tire=T[:3].flatten().round(10).tolist())
                    rows.append([side,h,camber,total,round(yaw(T),5),round(d,4),near])
    Path('rear-alignment.json').write_text(json.dumps(ui,separators=(',',':'))+'\n',newline='\n')
    for group in [rows,[s for s in rows if s[2:4]==[-60,10]]]:
        print(len(group),min(group,key=lambda s:s[5]),flush=True)
    with open('dist/rear-alignment.csv','w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('side travel_mm static_camber_arcmin static_total_toe_arcmin heading_deg tire_body_gap_mm nearest'.split())
        w.writerows(rows)
if __name__=='__main__':run()
