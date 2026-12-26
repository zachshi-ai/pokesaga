"""Small inventory drawings for stock without an entry in the shared icon sheet."""
from math import sin,cos,tau
from PIL import Image,ImageDraw
from .habitation import INK,PALE,GOLD,WOOD
from .plan import ROOT,write_image

FILE="assets/street_layers/furnishings/galar_stock.png"


def icons():
    image=Image.new("RGBA",(24*11,24))
    for i in range(11):
        frame=Image.new("RGBA",(24,24))
        d=ImageDraw.Draw(frame)
        if i in [0,1]:
            for r,color in [(10,INK),(9,"#82633f"),(8,"#e6c578"),(6,INK),(5,None)]:
                d.ellipse((11-r,11-r,11+r,11+r),color if color else (0,0,0,0))
            for j in range(10):
                u=11+round(cos(j*tau/10)*8)
                v=11+round(sin(j*tau/10)*8)
                d.ellipse((u-2,v-2,u+3,v+2),"#c09a55" if not i else "#6eaa6b",INK)
                d.line((u-1,v-1,u+1,v-1),PALE)
            for a in ([12] if not i else [5,12,19]):
                d.polygon(((a-3,6),(a,0),(a+3,6),(a,9)),"#e9748a" if not i else "#bc8bcd",INK)
                d.point((a,3),PALE)
        if i==2:
            d.ellipse((14,7,22,17),"#de9270",INK)
            d.ellipse((16,9,20,14),(0,0,0,0),INK)
            d.polygon(((1,6),(6,8),(10,13),(6,17),(1,8)),"#d28264",INK)
            d.ellipse((5,6,18,20),"#ca7a67",INK)
            d.rectangle((8,3,15,6),GOLD,INK)
            d.ellipse((10,1,13,3),GOLD,INK)
            d.line((9,8,12,12,9,15,12,19),INK)
            d.line((15,9,16,13),PALE,2)
        if i==3:
            d.polygon(((4,4),(19,4),(21,8),(21,20),(3,20),(3,8)),"#8d91a5",INK)
            d.rectangle((6,6,17,13),PALE,INK)
            d.ellipse((9,7,14,12),"#b99c7d",WOOD)
            for j in range(6,20,3):d.rectangle((j,16,j+1,19),GOLD)
        if i==4:
            d.polygon(((1,4),(8,6),(12,1),(16,6),(22,4),(20,14),(12,22),(4,14)),"#4c8a57",INK)
            d.line((3,6,9,9,12,4,15,9,21,6),fill="#afdc5d",width=2)
            for x in (5,14):
                d.ellipse((x,10,x+5,14),PALE,INK)
                d.rectangle((x+2,11,x+3,13),INK)
            d.polygon(((9,17),(12,15),(15,17),(12,19)),GOLD)
        if i>=5:
            c=("#db865c","#6aa7bf","#bb7bc7","#75ad63","#dd5673","#dba14c")[i-5]
            d.rounded_rectangle((3,6,20,21),4,c,INK)
            d.rectangle((6,2,17,6),INK)
            d.rectangle((7,3,16,4),GOLD)
            d.rectangle((5,8,18,18),PALE,WOOD)
            d.polygon(((11,9),(16,13),(13,13),(13,16),(10,16),(10,13),(7,13)),c,INK)
            d.point((7,7),"white")
            d.line((6,19,17,19),c)
        image.paste(frame,(24*i,0))
    return image


if __name__=="__main__":
    write_image(ROOT/FILE,icons())
