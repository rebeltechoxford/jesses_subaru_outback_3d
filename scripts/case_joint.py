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
    cutters={'RH':[], 'LH':[]}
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
