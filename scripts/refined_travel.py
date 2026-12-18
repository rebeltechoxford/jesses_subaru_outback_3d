"""Phase 03 independent finer grid. Run LH and RH, then merge."""
from abs_routes import *
from parking_routes import path as bowden
import csv
dirpath=Path('.work/motion')
files={k:dirpath/('refined-'+k+'.json') for k in ['LH','RH']}
def joint_check():
    # Model coordinate constraints from the CSV, independent of GLB metadata.
    with open('dist/joint-register.csv') as f:
        records=list(csv.reader(f))[1:]
    assert len(records)==30
    return records

def test(side):
    data=load('dist/assets')
    sign=1 if side=='LH' else -1
    rows=[]
    for ax in ['rear','front']:
        front=ax=='front'
        sub=groups(data,ax,side)
        rims=[build(sub[k])[0] for k in ['tire','barrel']]
        allowed={(a,b) for a,b,n in report[side][ax]['contacts']}
        poses=[];values=[]
        for h in (range(-25,51,5) if front else np.arange(-25,50.1,2.5)):
            z=float(h)
            for idx in (range(-64,65) if front else [0]):
                tick=idx/2
                mats,c,err=solve(front,z,tick*sign)
                M=mirror(mats,side)
                if front:assert abs(M['rack'][0,3]+stroke*tick/32)<1.e-6
                checks=[]
                for s,a,occ,label,x,y,w,*_ in joints:
                    if s!=side or a!=ax:continue
                    p=V(float(x),float(y),float(w))
                    if label=='Steering arm bore':p+=26*Z  # PS-2 register distinguishes the bore and ball.
                    if front:
                        pair={'Front ball':('arm','hub'),'Rack end':('tie','rack'),'Steering arm bore':('tie','hub')}.get(label,('arm','fixed'))
                    elif 'eye' in occ:pair=('arm2','body')
                    else:pair=('arm'+occ.split('control')[1][0],'fixed' if '.inner.' in occ else 'hub')
                    checks.append(norm(at(M[pair[0]],p)-at(M[pair[1]],p)))
                assert len(checks)==(5 if front else 10)
                assert max(checks)<.002,(side,ax,z,checks)
                for rim in rims:rim.setTransform(fcl.Transform(M['hub'][:3,:3].copy(),M['hub'][:3,3].copy()))
                routes=spans(ax,side,M)
                ab={}
                for key in ['lead','hose']:
                    body=build({n:tube(p,r) for n,(r,p) in routes.items() if n.startswith(key)})[0]
                    ab[key]=round(min(fcl.distance(body,rim) for rim in rims),4)
                    assert ab[key]>0
                if not front:
                    _,flex=bowden(side,M)
                    ab['parking']=round(min(fcl.distance(build({'span':tube(flex,5.25)})[0],rim) for rim in rims),4)
                    assert ab['parking']>0
                poses.append((z,tick,M))
                values.append(dict(side=side,axle=ax,z=z,input=idx*9,yaw=round(yaw(M['hub']),5),joint_error=round(float(max(checks)),7),**ab))
            print(side,ax,z,len(poses),flush=True)
        contacts=check(ax,side,sub,poses,values)
        unknown={(a,b) for _,_,a,b in contacts}-allowed
        assert not unknown,(ax,z,unknown)
        assert min(x['gap'] for x in values)>0
        rows.extend(values)
        print(side,ax,z,len(rows),min(x['gap'] for x in values),flush=True)
    files[side].write_text(json.dumps(rows))

def combine():
    entries=[r for f in files.values() for r in json.loads(f.read_text())]
    assert len(entries)==4190
    with open('dist/phase03-refined.csv','w',newline='') as out:
        keys='side axle z input yaw joint_error gap obstacle lead hose parking'.split()
        w=csv.writer(out,lineterminator='\n')
        w.writerow('side axle hub_mm steering_deg yaw_deg max_joint_error_mm tire_structure_mm nearest_structure lead_wheel_mm hose_wheel_mm parking_wheel_mm'.split())
        for s in entries:w.writerow([s.get(k,'') for k in keys])
    for side in files:
        for ax in ['front','rear']:
            sub=[r for r in entries if r['side']==side and r['axle']==ax]
            m=min(sub,key=lambda r:r['gap'])
            print(side,ax,m['gap'],m['input'],m['z'],m['obstacle'],[min(r[k] for r in sub) for k in ['hose','lead']],max(r['joint_error'] for r in sub))
if __name__=='__main__':
    joints=joint_check()
    if sys.argv[1]=='merge':combine()
    else:test(sys.argv[1])
