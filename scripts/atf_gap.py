"""Sample the second forward bracket against the installed chain cover."""
import fcl
from check_atf import P,axes,nearest,rot,radians,build,load,crank,Path,json,np
bracket=P+'Rail.bracket.1'
fixed=build({bracket:load('.work/drive10',['drive10'])[bracket][:2]})
cover='ez.centre.timing.cover'
v,f,_=load('dist/assets',['ez36'])[cover]
moving=build({cover:(v+crank,f)})
data=dict(bracket=bracket,cover=cover,axes={})
for label,(c,u) in axes.items():
    frames=[]
    for theta in np.linspace(-3,3,25):
        R=rot(u,radians(theta))
        moving[0].setTransform(fcl.Transform(R,c-R@c))
        q=nearest(fixed,moving)
        assert q['mm']>0 and abs(np.linalg.norm(np.diff(q['localMM'],axis=0))-q['mm'])<.001
        frames.append(dict(deg=theta,points=q['localMM'],gap=q['mm']))
    data['axes'][label]=dict(origin=c.tolist(),axis=u.tolist(),frames=frames)
    print(label,frames[-1])
Path('dist/atf-gap.json').write_text(json.dumps(data,separators=(',',':'))+'\n',newline='\n')
