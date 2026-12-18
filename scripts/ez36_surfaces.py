"""Generate deterministic EZ36 exterior PBR textures in millimetres. Visual estimates."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
out=Path('.work/thermal')
out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(3630)
def finish(name,n,size,base,rough,metal,relief):
    def noise(s):
        v=gaussian_filter(rng.normal(size=(n,n)),s,mode='wrap')
        return v/v.std()
    grain=noise(.56)
    cast=noise(2.4)
    broad=noise(24)
    value=4*broad+3*cast+5*grain
    r=rough+.024*cast+.035*grain+.018*broad
    height=(grain*.61+cast*.4)*relief
    if name=='Alloy':
        oxide=np.clip(noise(7)*.56+grain*.38+broad*.42-1.35,0,1)
        metal=metal-.38*oxide
        r+=.19*oxide
        value+=oxide*23-9*np.clip(-cast-1.8,0,1)
        height+=.013*oxide
    if name=='Plenum':
        value*=.38
        r+=.023*noise(8)
    if name=='Enamel':
        value*=.42
    if name=='Cut':
        lines=noise(.6).mean(axis=0)*130
        r+=lines*.008
        value=.5*value+lines
        height+=lines*.002
    if name in ('GoldPoly','OilMark','rubber','socket','red','gasket'):
        value*=.29
        r=rough+.012*cast+.024*grain+.009*broad
    if name in ('plate','liner','ferrule','zinc','copper'):
        roll=gaussian_filter(grain,(.3,10),mode='wrap')
        value=value*.38+roll*12
        height+=roll*.003
        r+=roll*.062
    rgb=np.array(base)+value[:,:,None]
    if name=='OilMark':
        # Reconstruct the printed cap artwork on a 36 mm local face, no photo pixels.
        from PIL import ImageDraw,ImageFont
        from math import sin,cos,pi
        mask=Image.new('L',(1024,1024))
        bold=ImageFont.truetype('arialbd.ttf',94)
        def legend(line,start,end):
            for a,c in zip(np.linspace(start,end,len(line)),line):
                tile=Image.new('L',(152,152))
                ImageDraw.Draw(tile).text((76,76),c,fill=255,font=bold,anchor='mm')
                tile=tile.rotate(-a,resample=Image.Resampling.BICUBIC)
                t=a*pi/180
                mask.paste(255,(int(436+427*sin(t)),int(436-427*cos(t))),tile)
        legend('ENGINE OIL',-67,67)
        for a,c in zip(np.linspace(-81,81,18),"SEE OWNER'S MANUAL"):
            tile=Image.new('L',(136,136))
            ImageDraw.Draw(tile).text((68,68),c,fill=255,font=ImageFont.truetype('arialbd.ttf',77),anchor='mm')
            tile=tile.rotate(a,resample=Image.Resampling.BICUBIC)
            t=a*pi/180
            mask.paste(255,(int(444+431*sin(t)),int(444+431*cos(t))),tile)
        d=ImageDraw.Draw(mask)
        d.text((512,713),'5W-30',anchor='mm',font=ImageFont.truetype('arialbd.ttf',104),fill=255)
        d.line([(298,402),(540,402),(747,307),(796,340),(739,341),(612,536),(373,536),(331,482),(298,482),(298,402)],fill=255,width=29,joint='curve')
        d.line([(304,405),(206,404),(220,475),(314,453)],fill=255,width=26,joint='curve')
        d.line([(422,410),(422,341)],fill=255,width=29)
        d.line([(353,341),(490,341)],fill=255,width=27)
        d.polygon([(797,374),(766,437),(831,437)],fill=255)
        d.ellipse((766,407,831,471),fill=255)
        ink=np.array(mask.resize((n,n),Image.Resampling.LANCZOS))/255
        rgb=rgb*(1-ink[:,:,None])+ink[:,:,None]*np.array([46,39,30])
        r+=.12*ink
        height+=.017*ink
    step=size/n
    def slope(i):return (np.roll(height,1,i)-np.roll(height,-1,i))/(2*step)
    normal=np.stack((slope(1),-slope(0),np.ones_like(r)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    orm=np.stack((np.ones_like(r),r,np.full_like(r,metal)),axis=2)
    for suffix,im in [('Color',rgb),('ORM',255*orm),('Normal',127.5*(1+normal))]:
        Image.fromarray(np.clip(im,0,255).round().astype('uint8')).save(out/(name+suffix+'.png'))

finish('Alloy',512,142,[164,162,154],.55,.69,.027)
finish('Plenum',512,108,[44,44,43],.39,.025,.011)
finish('Enamel',512,204,[39,41,44],.32,.16,.006)
finish('Cut',512,155,[195,193,187],.32,.87,.005)
finish('Cam',512,168,[190,186,171],.43,.66,.013)

finish('OilMark',512,36,[250,201,52],.43,.02,.0014)
finish('GoldPoly',512,56,[250,201,52],.44,.02,.0035)

finish('rubber',512,73,[32,32,31],.73,.01,.005)
finish('socket',512,62,[44,46,48],.48,.02,.004)
finish('red',512,56,[194,35,24],.42,.02,.004)
finish('gasket',512,74,[63,62,57],.61,.46,.005)
finish('plate',512,127,[149,146,138],.35,.84,.0031)
finish('zinc',512,62,[165,156,136],.4,.78,.003)
finish('copper',512,60,[160,83,49],.43,.72,.002)
finish('liner',512,105,[120,119,115],.37,.82,.002)
finish('ferrule',512,87,[172,169,164],.32,.88,.002)
