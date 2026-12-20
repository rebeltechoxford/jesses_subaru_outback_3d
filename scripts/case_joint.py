"""Crankcase joint in engine-local mm. See documentation/phase06-case-bolts.md."""


# Drawing-based estimates. M7 uses the reduced spacing in both elevations.
SEAT = 105.
RECESS = 9.5
CLEARANCE = 5.35
RECEIVER = 5.
DEPTH = 33.

def sites(pitch):
    for j in range(7):
        for level,sign in [('high',1),('low',-1)]:
            yield f'M{j+1}.{level}', (j-3)*pitch, sign*(49.3 if j==6 else 60.)

def cut_case(blanks, pitch, root, load, solid, bore, merge):
    from case_windows import open_bays
    base=load(root,['case-blank'])
    for side in ['LH','RH']:
        for target,source in [('crankcase','casting'),('deck','deck')]:
            blanks[f'ez.{side}.{target}']=solid(*base[f'case06.{side}.{source}'][:2])
    open_bays(blanks,pitch)
    upper_joint(blanks,bore,merge)
    from main_shell import pocket
    cutters={side:[pocket((n-4)*pitch,side) for n in range(1,8)] for side in ['LH','RH']}
    for name,y,z in sites(pitch):
        def axis(x0,x1,r):
            return bore((x0,y,z),(x1,y,z),r,64)
        cutters['RH'] += [axis(-206,-SEAT,RECESS),axis(-SEAT-1,1,CLEARANCE)]
        cutters['LH'].append(axis(-1,DEPTH,RECEIVER))
    for side,tools in cutters.items():
        cut=merge(tools)
        for part in (['crankcase','deck'] if side=='RH' else ['crankcase']):
            key=f'ez.{side}.{part}'
            shape=blanks[key]-cut
            assert len(shape.decompose())==1 and shape.volume()<blanks[key].volume(),key
            blanks[key]=shape

# Estimated upper bolt axes (Y aft, Z up) from ME-03432/33 and 104-H6
# photo 221. The front boss fits to the existing timing cover datum.
UPPER = [(-171.,115.3,9.15),(-74.2,108.4,10.5),(23.6,108.4,10.5),
         (121.7,113.3,10.5),(165.5,173.,10.5)]
UPPER_SEAT = 38.

def upper_joint(blanks,bore,merge):
    from manifold3d import CrossSection as C
    # One center web per half. The rear ramp supports the last boss
    # without extending into the bell flange, seats or the rear ribs.
    def rib(side,width,outline):
        region=C([outline])
        slab=region.extrude(width).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]])
        return slab if side=='LH' else slab.mirror([1,0,0])
    for side in ('LH','RH'):
        key=f'ez.{side}.crankcase'
        lh=side=='LH'
        end=34 if lh else -UPPER_SEAT
        lands=[rib(side,10.8,[(-178,102),(173,102),(173,172),(161,174),
                                (152,150),(135,126),(119,118),(98,118),
                                (-145,118),(-171,120),(-178,116)])]
        # ME-03431. Behind M7 the two seal tracks previously spanned
        # an open pocket. Carry the contact face to the seal shoulder,
        # retaining the bore, iron key, and the final transverse passage.
        for sign in (-1,1):
            # Extend only the outboard M7 pads toward web 6. Preserve
            # the narrower saddle at the thrust flange and return.
            lands.append(rib(side,10.8,[(140.05,41*sign),(142,41*sign),
                                         (142,94*sign),(140.05,94*sign)][::sign]))
            lands.append(rib(side,10.8,[(153.7,41*sign),(166,41*sign),
                                         (166,94*sign),(153.7,94*sign)][::sign]))
        cuts=[]
        for i,(y,z,r) in enumerate(UPPER):
            lands.append(bore((0,y,z),(end,y,z),r,64))
            if i==4:
                lands.append(rib(side,20.,[(145,104),(169,104),(169,173),
                                           (157,173),(150,146)]))
            elif i in (0,3):
                lands.append(rib(side,abs(end),[(y-r+1,103),(y+r-1,103),
                                                 (y+r-1,z),(y-r+1,z)]))
            if lh:
                cuts.append(bore((-1,y,z),(30,y,z),4.,48))
            else:
                cuts.extend([bore((end-1,y,z),(1,y,z),4.45,48),
                             bore((-142,y,z),(end,y,z),9.85,64)])
        result=(blanks[key]+merge(lands))-merge(cuts)
        assert len(result.decompose())==1
        blanks[key]=result
