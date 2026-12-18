"""Freeze the same sampled centerlines used by check_abs for the browser."""
from abs_routes import *
index=dict(block=block,master=master,ports=ports,feed=feed,corners={})
offset=0
with open('dist/assets/abs-travel.bin','wb') as file:
    for ax in ['front','rear']:
        for side in ['LH','RH']:
            samples=report[side][ax]['samples']
            key=ax[0].upper()+side[0]
            paths={}
            for n,(r,line) in spans(ax,side,matrix(samples[0])).items():
                paths[n]=[offset,len(line),r]
                offset+=len(line)*3*len(samples)
                for sample in samples:
                    a=spans(ax,side,matrix(sample))[n][1]
                    assert a.shape==line.shape
                    file.write(a.astype('<f4').tobytes())
            index['corners'][key]=paths
    assert file.tell()==offset*4
Path('abs-index.json').write_text(json.dumps(index,default=encode,indent=2)+'\n',newline='\n')
print(offset,'centerline coordinates')
# Freeze the evidence and fail on new interference across subsystems.
evidence={'interfaces':json.loads((out/'static.json').read_text())}
assert len(evidence['interfaces'])==22
for a,b,k in evidence['interfaces']:
    assert (k=='pump' and b.endswith('hydraulic.valve.block')) or (k=='structure' and b.endswith(('inner','longeron','apronWall'))),(a,b)
rows=['corner,hub_travel_mm,steering_wheel_deg,hose_to_tire_or_barrel_mm,lead_to_tire_or_barrel_mm']
for key in index['corners']:
    d=evidence[key]=json.loads((out/(key+'.json')).read_text())
    ax='front' if key[0]=='F' else 'rear'
    assert len(d['samples'])==(260 if ax=='front' else 16)
    for sample,(z,t,h,w) in zip(report[key[1]+'H'][ax]['samples'],d['samples']):
        assert (z,t)==(sample['z'],sample['tick']) and min(h,w)>0
        rows.append(f'{key},{z},{18*t},{h:.3f},{w:.3f}')
    for a,b,n,_ in d['contacts']:
        if b.startswith('running.'):
            assert a.startswith('abs.'+key+'.') and (b.endswith(('pot0','pot1','damper.body','knuckle','spine','control0')) or (a.endswith('arm.tab.screw.0') and b.endswith('control0.start'))) and n==len(d['samples'])
        else:
            assert b.startswith('abs.'+key+'.') and a.startswith(('hose.','lead.')),(a,b)
    assert d['rotations']==len(d['samples'])*132
Path('abs-report.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n',newline='\n')
Path('dist/abs-sweep.csv').write_bytes(('\n'.join(rows)+'\n',newline='\n').encode())
print(len(rows)-1,'corner samples')
