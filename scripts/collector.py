"""IN-02774 items 13–15. Engine-local mm. Fit hypotheses, not service dimensions."""
from throttle import *
from water import ring
I='p08.intake.'
stay=C+'throttle.stay'
blow='p08.emissions.blow.by.hose'
loc='trial.collector.'
sleeve=I+'lug.sleeve'
bolts=[C+'stay.fastener.'+str(i) for i in range(2)]
tabs=[C+'plenum.tab.'+str(i) for i in range(2)]
runners=['ez.'+k+'.intake.runner.2' for k in ['RH','LH']]
def vertical(x,a,b,r,n=64):
    return bore([x,174,a],[x,174,b],r,n)
def side(a,b,r):
    return bore([a,268,242],[b,268,242],r,64)
def cap(center,dims,r):
    return M.cube(np.array(dims)-2*r,True).minkowski_sum(M.sphere(r,20)).translate(center)
def rounded(route):
    points=[np.asarray(t,float) for t in route]
    result=[route[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        p=b+(a-b)*min(.39,23/np.linalg.norm(a-b))
        q=b+(c-b)*min(.39,23/np.linalg.norm(c-b))
        result.extend(((1-t)**2*p+2*t*(1-t)*b+t*t*q).tolist() for t in np.linspace(0,1,6))
    return [*result,route[-1]]
def hose(tube,prior=False):
    # Keep the LH head datum. A short, straight cuff lets the port face outboard.
    route=[[44,268,242],[105,268,242],[130,272,238],[159,284,223],[272,180,195],[319,113,153],[319,98,99.04]]
    if not prior:route=rounded([[44,268,242],[94,268,242],[120,285,215],[159,294,204],[217,250,215],[272,180,206],[319,113,153],[319,98,99.04]])
    air=[[42,268,242],*route[1:-1],[319,97.7,98]]
    return tube(route,8)-tube(air,5.5)-box([319,98,89],[40,50,20.1])
def build_collector(add,boot,tube,inside):
    base=load('dist/assets',['ez36'])
    def stock(k):return solid(*base[k][:2])
    # Keep the purge pipe support land at the LH end.
    bridge=stock(stay)-box([131,183,248],[16,2.04,16])
    for i,x in enumerate([-125,125]):
        # Form the support over a bored tower, relieved to the runner wall.
        post=vertical(x,231,244.96,8.9)
        tab=(stock(tabs[i])+post)-box([x,174,262],[35,50,34.08])
        tab=max((tab-stock(runners[i])).decompose(),key=lambda m:m.volume())
        tab-=vertical(x,232,254,3.08)
        bridge-=vertical(x,244,254,3.42)
        add(tabs[i],'Manifold mounting boss '+str(i+1),'Cast aluminium',tab,'support')
        z=253.04 if i else 261.12
        washer=ring([x,174,z],[x,174,z+1.45],7.6,3.22,64)
        fastener=vertical(x,233.2,z+1.52,2.98)+vertical(x,z+1.49,z+7.62,5.77,6)
        fastener+=vertical(x,z+1.49,z+2.19,6.93)
        fastener-=vertical(x,z+7.32,z+8.1,3.91)
        for tail,label,m in [('seat','Washer',washer),('hex','Flange bolt',fastener)]:
            add(bolts[i]+'.'+tail,label+(' · LH' if i else ' · boot B'),'Plated hardware',m,'support' if i else 'fastener')
    add(stay,'Collector cover bracket','Pressed steel',bridge,'support')
    # Sleeve is part of the loose boot, bolt B retains both the ear and bracket.
    add(sleeve,'Boot mounting sleeve','Bright steel',ring([-125,174,253.04],[-125,174,261.08],5.4,3.35,64),'boot')
    lug=vertical(-125,253.10,261,9.45,8)+box([-125,193,257.05],[18,39,7.90])
    lug-=vertical(-125,252,263,5.46)
    for x in [-131,-125,-119]:
        lug+=M.hull_points([(x+u,y,z) for u in [-.95,.95] for y,z in [(185,260),(208,260),(208,276),(185,262)]])
    # Molded pocket below the inside bend, cored back into the main volume.
    shell=cap([-125,225,278],[59,65,57],15)
    core=cap([-125,225,278],[53,59,51],12)
    boot=(boot+shell+lug)-inside-core
    # Beaded LH spigot passes through the wall between the band and side box.
    boot+=side(35,66,4.98)+side(62,65,5.31)+side(37,41,7.6)
    boot-=side(26,68,3.79)
    add(blow,'LH blow-by hose','Black elastomer',hose(tube),'breather')
    return boot
