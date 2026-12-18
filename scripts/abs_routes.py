"""BR-7/8, VDC-3/5 routing in the linked vehicle frame. Coordinates are estimates in mm."""
from linked_sweep import *
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from itertools import combinations
out=Path('.work/abs')
out.mkdir(exist_ok=True)
report=json.loads(Path('linked-report.json').read_text())
def pathline(a):
    p=np.array(a,float)
    if len(p)==2:return p
    q=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        e=min(norm(a-b)*.43,norm(c-b)*.43,37)
        u=b+unit(a-b)*e
        v=b+unit(c-b)*e
        q.extend((1-t)**2*u+2*t*(1-t)*b+t*t*v for t in np.linspace(0,1,9))
    return np.array([*q,p[-1]])
def arc(a,b,guide,length,n=24):
    # Solve the amplitude of a smooth perpendicular bow for a fixed polyline length.
    axis=unit(b-a)
    h=unit(guide-axis*(axis@guide))
    t=np.linspace(0,1,n+1)[:,None]
    def bow(k):return a+t*(b-a)+4*t*(1-t)*h*k
    def d(k):return norm(np.diff(bow(k),axis=0),axis=1).sum()-length
    assert d(0)<0,(a,b,d(0))
    return bow(brentq(d,0,length))
# Local control study expressed in vehicle coordinates
master=V(308,447,719)
# Phase 05 packaging estimate. Keep clear of both EZ36 heads and land the shoes on the RH rail.
block=V(-390,-595,658)
# Top row from the motor side. Two inlets alternate in depth with the front outlets.
ports=dict(secondary=(-45,-9,50),FL=(-15,5,50),FR=(15,5,50),primary=(45,-9,50),RR=(-27,-24,30),RL=(27,-24,30))
ports={k:block+p for k,p in ports.items()}
feed={'primary':master+V(32.5,-208,0),'secondary':master+V(32.5,-268,0)}
apron=V(522,-64,611)
back=V(549,2980,526)
def pipes():
    a=ports
    ps={}
    for i,name in enumerate(['primary','secondary']):
        x,y,z=a[name];u,v,w=feed[name]
        px=-290-i*19
        ps[name]=[a[name],[x,y,772+i*16],[x,-498,773+i*16],[px,-390,801+i*15],[px,-152,860+i*15],[px,311-i*19,860+i*15],[182,311-i*19,860+i*15],[350+i*15,311-i*19,860+i*15],[359+i*12,v,842],[359+i*12,v,w],feed[name]]
    ps['FL']=[a['FL'],[-405,-590,734],[-360,-480,764],[-252,-440,781],[-252,-134,782],[-252,272,818],[198,272,818],[381,272,817],[381,-176,749],[403,-60,612],apron]
    ps['FR']=[a['FR'],[-375,-590,717],[-376,-460,728],[-387,-144,758],[-403,-60,612],apron*[-1,1,1]]
    for i,key in enumerate(['RR','RL']):
        x,y,z=a[key]
        b=-66+15*i
        px=-315+16*i
        end=back*[1 if i else -1,1,1]
        ps[key]=[a[key],[x,-720+18*i,z],[x,-720+18*i,737+i*12],[px,-720+18*i,737+i*12],[px,-485,742+i*15],[px,-39,741+i*13],[px,368,615+i*14],[b,460,550],[b,565,531],[b,2080,531],[b,2280,504],[b,2874,514+i*10],[end[0]*.65,2874,514+i*10],[end[0]*.78,2925,510+i*10],[end[0]*.96,2955,491+i*10],end]
    return {k:pathline(v) for k,v in ps.items()}
def matrix(sample):
    return {'fixed':I,**{k:np.vstack((np.array(a).reshape((3,4)),[0,0,0,1])) for k,a in sample['transforms'].items()}}
def spans(ax,side,M):
    front=ax=='front'
    sign=1 if side=='LH' else -1
    def p(x,y,z,role='hub'):return at(M[role],V(x*sign,y,z))
    H=lambda x,y,z:V(x*sign,y,z)
    if front:
        j=p(620,-20,501)
        q=p(598,62,485)
        return {
        'hose.lower':(5.1,pathline([p(695,-130,337),p(661,-133,342),p(621,-127,425),p(614,-90,484),j])),
        'hose.upper':(5.1,arc(j,apron*[sign,1,1],H(.31,-.1,1),221)),
        'lead.lower':(2.6,pathline([p(685,-38,350.9),p(641,-39,346),p(589,-18,370),p(575,45,412),q])),
        'lead.upper':(2.6,arc(q,H(505,118,621),H(-.12,1,.44),224))}
    j=p(622,2978,432)
    u=p(639,2660,482,'arm0')
    v=p(557,2663,492,'arm0')
    return {
    'hose.lower':(5.1,pathline([p(677,2871,352),p(659,2884,353),p(645,2944,373),j])),
    'hose.upper':(5.1,arc(j,back*[sign,1,1],H(-.05,1,.08),181)),
    'lead.lower':(2.6,arc(p(685,2704,363.55),u,H(-1,-.8,.2),196)),
    'lead.arm':(2.6,pathline([u,p(592,2653,494,'arm0'),v])),
    'lead.upper':(2.6,arc(v,H(571,2515,571),H(.5,-.1,.8),230))}
def tube(p,r,n=12):
    d=np.diff(p,axis=0)
    d/=norm(d,axis=1)[:,None]
    t=np.vstack([d[0],d[:-1]+d[1:],d[-1]])
    t/=norm(t,axis=1)[:,None]
    u=np.empty_like(p)
    u[0]=unit(np.cross(t[0],np.eye(3)[np.argmin(abs(t[0]))]))
    for i in range(1,len(u)):
        a=u[i-1]
        u[i]=a-(a@t[i])/(1+t[i-1]@t[i])*(t[i-1]+t[i])
    v=np.cross(t,u)
    theta=(np.arange(n)*2*np.pi/n)[None,:,None]
    verts=(p[:,None,:]+r*(np.cos(theta)*u[:,None,:]+np.sin(theta)*v[:,None,:])).reshape((-1,3))
    i=np.arange(n*(len(p)-1))
    j=i+1-(i%n==n-1)*n
    k=np.arange(1,n-1)
    faces=np.vstack([np.stack([i,j,i+n],1),np.stack([j,j+n,i+n],1),np.stack([k*0,k+1,k],1),np.stack([k*0,k,k+1],1)+i.size])
    return verts,faces

def neutral():
    d=dict(master=master,block=block,pipes=pipes(),spans={})
    for ax in ['front','rear']:
        for side in ['LH','RH']:
            d['spans'][ax[0].upper()+side[0]]=spans(ax,side,{'hub':I,'arm0':I})
    return d
def encode(o):
    return np.round(o,5).tolist()
if __name__=='__main__':(out/'neutral.json').write_text(json.dumps(neutral(),default=encode,separators=(',',':')))
