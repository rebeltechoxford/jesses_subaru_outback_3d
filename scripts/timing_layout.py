"""Fit three pitch lines in the front X,Z plane. All dimensions in mm.
104-H6 pp.52-60 and ME-04428 establish routing. Tooth counts are study inputs.
"""
import numpy as np
from math import sin,cos,pi,radians,hypot
from pathlib import Path
import json
from scipy.optimize import brentq

def unit(t):return np.array([cos(t),sin(t)])
def pitchr(n,p):return n*p/(2*pi)
def loop(name,D,W=310,H=57,bend=198):
    main=name=='main'
    p=9.525 if main else 8.
    route=[];gears=[];spans=[]
    # Clockwise positive travel on all drivers. The LH return back-wraps the water pump.
    def wheel(k,x,z,n,a,b,reverse=False):
        a,b=map(radians,(a,b))
        c=np.array([x,z])
        r=pitchr(n,p)
        gears.append(dict(key=k,x=x,z=z,r=r,n=n,reverse=reverse))
        route.append((c+r*unit(a),c+r*unit(b),a,b,reverse,r,c))
    if main:
        wheel('crank',0,0,18,186,-7)
        wheel('idler',0,-D,36,3,-190)
        handles=[(50,48),(45,41)]
    elif name=='RH':
        wheel('intake',-W,H,40,180,43)
        wheel('idler',0,-D,40,96,-148)
        wheel('exhaust',-W,-H,40,284,180)
        handles=[(114,74),(90,99),(36,36)]
    else:
        wheel('intake',W,H,40,168,0)
        wheel('exhaust',W,-H,40,0,-94)
        wheel('water',99,-D-9,20,78,148,True)
        wheel('idler',0,-D,40,-38,-278)
        handles=[(36,36),(75,66),(10,11),(bend,100)]
    pts=[]
    for i,(a,b,ta,tb,rev,r,c) in enumerate(route):
        end,_,tc,_,nextrev,_,_=route[(i+1)%len(route)]
        l,h=handles[i]
        arc=np.linspace(ta,tb,420,endpoint=False)
        pts.extend(c+r*np.stack([np.cos(arc),np.sin(arc)],axis=1))
        v=b+unit(tb-pi/2)*l*(-1 if rev else 1)
        w=end-unit(tc-pi/2)*h*(-1 if nextrev else 1)
        start=len(pts)
        t=np.linspace(0,1,480,endpoint=False)[:,None]
        pts.extend(b*(1-t)**3+3*v*t*(1-t)**2+3*w*(1-t)*t*t+end*t**3)
        spans.append([start,len(pts)])
    pts=np.array(pts+[pts[0]])
    lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    length=lens[-1]
    def sample(s):return np.column_stack([np.interp(s,lens,xy) for xy in pts.T])
    for i,g in enumerate(gears):
        g.update(start=lens[i*900],end=lens[i*900+420],angle=route[i][2])
    return length,dict(key=name,pitch=p,gears=gears,spans=[[lens[i],lens[j]] for i,j in spans]),sample

def solve():
    D=brentq(lambda d:loop('main',d)[0]-60*9.525,120,190)
    print('D',D)
    W=brentq(lambda w:loop('RH',D,w)[0]-8*150,290,340)
    bend=brentq(lambda b:loop('LH',D,W,bend=b)[0]-8*154,150,235)
    routes=[]
    for name,N,plane in [('main',60,188),('LH',154,202),('RH',150,216)]:
        length,d,sample=loop(name,D,W,bend=bend)
        p=d['pitch']
        assert abs(length-p*N)<1e-6
        d.update(count=N,depth=plane,advance=18 if name=='main' else 20)
        gears={g['key']:g for g in d['gears']}
        def arc(g,deg):
            g=gears[g]
            return g['start']+g['r']*((g['angle']-radians(deg))%(2*pi))
        offset=(arc('idler',-90)-p*.5)%p
        d['offset']=offset
        marks={'idler':-90}
        if name=='main':marks['crank']=90
        if name=='RH':marks.update(intake=53,exhaust=-115)
        if name=='LH':marks.update(intake=13,exhaust=-12)
        for key,deg in marks.items():
            g=gears[key]
            idx=round((arc(key,deg)-offset)/p-.5)%N
            g['mark']=idx
        for g in d['gears']:
            g['phase']=g['angle']+(g['start']-offset)/g['r']*(-1 if g['reverse'] else 1)
            if 'mark' in g:
                g['dot']=g['angle']-(offset+(g['mark']+.5)*p-g['start'])/g['r']
        d['samples']=sample(np.arange(N*12)*(p/12)).round(5).tolist()
        routes.append(d)
        print(name,length,N,W,bend,[(g['key'],g.get('mark')) for g in d['gears']])
    # Eccentric 7/8 internal gear study. Use the swept envelope of a seven-lobe
    # conjugate profile in the 8-lobe frame to generate the mating ring cavity.
    e=2.45
    t=np.arange(7*180)*2*pi/(7*180)
    path=35*np.exp(1j*t)+e*np.exp(8j*t)
    normal=35*np.exp(1j*t)+8*e*np.exp(8j*t)
    inner=path-7.8*normal/abs(normal)
    assert np.min(np.diff(np.unwrap(np.angle(inner))))>0
    theta=np.arange(8*150)*2*pi/(8*150)
    boundary=np.zeros_like(theta)
    for a in np.arange(720)*2*pi/720:
        # inner center lies e to the right of the ring axis
        v=inner*np.exp(1j*a/7)+e*np.exp(-1j*a)
        boundary=np.maximum(boundary,np.interp(theta,np.angle(v),np.abs(v),period=2*pi))
    boundary=boundary.reshape(8,-1).max(axis=0)
    outer=(np.tile(boundary,8)+.13)*np.exp(1j*theta)
    def xy(a):return np.column_stack([a.real,a.imag]).round(6).tolist()
    print('rotor inner, outer',min(abs(inner)),max(abs(inner)),min(abs(outer)),max(abs(outer)))
    assert max(abs(outer))<37.8
    out=dict(routes=routes,idlerZ=-D,camStation=W,camHeight=57,pump=dict(e=e,inner=xy(inner[::3]),outer=xy(outer[::2]),diameter=76,width=30.2))
    Path('dist/timing-layout.json').write_text(json.dumps(out,separators=(',',':'))+'\n',newline='\n')

if __name__=='__main__':solve()
