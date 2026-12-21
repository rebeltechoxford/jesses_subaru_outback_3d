"""Original procedural markings for Phase 11. No owner pixels or serials."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

def atlas(directory):
    # Each tile has an unprinted border for side walls and UV bleed.
    tiles={}
    image=Image.new('RGB',(1024,1024),'#1c1c20')
    def tile(key,base):
        i=len(tiles)
        x,y=i%4*256,i//4*256
        tiles[key]=(x,y)
        draw=ImageDraw.Draw(image)
        draw.rectangle((x,y,x+255,y+255),base)
        def box(a,b,c,d,color,r=0):
            draw.rounded_rectangle((x+a,y+b,x+c,y+d),r,fill=color)
        def text(a,b,value,size,color='white',bold=True):
            font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size)
            draw.text((x+a,y+b),value,font=font,anchor='mm',fill=color)
        return box,text
    for amp,color in [(7.5,'#763c2c'),(10,'#cc2630'),(15,'#365daf'),(20,'#e4bd18'),(25,'#c6bfb2'),(30,'#288952')]:
        box,text=tile('B'+str(amp),color)
        for x in [26,202]:
            box(x,69,x+28,187,'#352e28',7)
            box(x+4,76,x+24,177,'#b8ac95',3)
            box(x+6,77,x+10,168,'#eee8d5',2)
        text(128,126,str(amp),82 if amp==7.5 else 101)
    for amp,edge,core in [(30,'#d45188','#853561'),(40,'#488984','#394763'),(50,'#cf3956','#932342'),(80,'#ba995d','#795733'),(120,'#eedbb3','#ae8d5f')]:
        box,text=tile('S'+str(amp),edge)
        box(19,19,237,237,'#dfc9ad',24)
        box(24,24,232,232,core,21)
        for x in [24,205]:
            for y in [24,205]:box(x,y,x+27,y+27,edge,5)
        box(78,49,174,67,'#af9687',3)
        box(78,189,174,207,'#af9687',3)
        text(128,125,str(amp),71 if amp==120 else 82)
    box,text=tile("Relay","#0076cd")
    text(128,64,'MITSUBA',35,'#428dd1')
    text(128,193,'12 V',26,'#4493d6')
    box(110,110,146,146,'#157ec6',18)
    box(113,113,143,143,'#0874c0',15)
    box,text=tile("Rear","#1b1c1f")
    box(17,18,239,237,'#ece8db',5)
    box(20,21,236,82,'#d51824')
    text(128,51,'Duralast',46)
    box(20,83,236,111,'#183b86')
    text(128,97,'PROVEN TOUGH',18)
    text(127,145,'26-DL',44,'#181818')
    text(128,185,'12 V    •    525 CCA',21,'#242529')
    text(128,214,'GROUP 26',17,'#474647')
    box,text=tile("Front","#202024")
    text(128,42,'DANGER',39)
    text(128,86,'POISON',37)
    for i in range(3):
        x=56+i*72
        box(x-23,117,x+23,163,'#dcdce3',23)
        box(x-19,121,x+19,159,'#202024',19)
        text(x,139,['!','+','!'][i],28)
    text(128,190,'SULFURIC ACID',24)
    text(128,220,'SHIELD EYES',19)
    image.save(directory/'legends.png')
    return tiles
