"""Stone and stucco on the cliff. Timber and glass along the bay."""
from PIL import Image,ImageDraw

from .bungalows import EDGE,IVORY,GOLD,ROOFS,FOLDER,window,hip,gable,brickwork
from .tiles import speckle


def french(d,x,b,awning="#527d83"):
    d.rectangle((x-10,b-25,x+10,b-1),fill=IVORY,outline=EDGE)
    d.rectangle((x-8,b-22,x+8,b-1),fill="#694a47",outline="#997457")
    for a in (x-7,x+1):
        d.rectangle((a,b-20,a+6,b-3),fill="#42607e",outline=EDGE)
        d.rectangle((a+1,b-17,a+5,b-7),fill="#7ca4af")
        d.line((a+1,b-12,a+5,b-16),fill="#bee4da",width=2)
        d.point((a+3,b-5),fill=GOLD)
    d.rectangle((x-10,b-2,x+10,b),fill="#9a7c64",outline=EDGE)
    d.line((x-9,b-1,x+9,b-1),fill=IVORY)
    d.polygon([(x-9,b-28),(x+9,b-28),(x+13,b-22),(x-13,b-22)],fill=awning,outline=EDGE)
    for j in range(-2,3):
        a=x+j*5
        d.line((a-1,b-25,a+1,b-25),fill="#e6dec5")
        d.rectangle((a-2,b-22,a+2,b-19),fill=awning if j%2==0 else IVORY,outline=EDGE)


def estate():
    """Wrap a projecting conservatory and a portico around a recessed front."""
    p=Image.new("RGBA",(208,143))
    d=ImageDraw.Draw(p)
    d.rounded_rectangle((1,123,207,142),5,fill=(55,39,54,80))
    for l,r in [(7,200),(1,46),(161,206),(70,137)]:
        center=l==70
        wing=r-l<=46
        a=44 if center else 61 if wing else 52
        b=140 if center else 135 if wing else 128
        brickwork(p,(l+3,a,r-3,b),"#ecd8af")
        hip(p,l+1,a-(37 if center else 33),r-1,a,ROOFS["blue" if wing else "slate"],metal=wing)
        if not center:
            for x in range(l+10,r-16,18):
                window(p,x,a+10,10,15)
                window(p,x,b-24,10,15,flowers=wing)
                if wing:continue
                d.rectangle((x-3,a+30,x+13,a+36),fill="#ded3bb",outline=EDGE)
                for v in range(x-1,x+12,4):d.line((v,a+32,v,a+34),fill="#776769")
        else:
            gable(p,104,50,33,ROOFS["blue"],height=25)
            for x in (81,97,113):window(p,x,58,12,21)
            d.rectangle((72,83,136,88),fill="#b59072",outline=EDGE)
            d.line((73,84,135,84),fill=IVORY)
            for x in (77,123):window(p,x,105,9,17)
            french(d,104,b)
        for x in (l+5,r-8):
            d.rectangle((x,a+7,x+3,b-4),fill="#bc9f82",outline="#775c53")
            d.line((x+1,a+8,x+1,b-5),fill=IVORY)
        if not center and wing:gable(p,(l+r)//2,a,18,ROOFS["blue"])
    for x in (88,116):
        d.rectangle((x-2,95,x+2,138),fill="#ceb296",outline="#775c53")
        d.line((x-1,96,x-1,137),fill=IVORY,width=2)
        for v in (96,132):d.rectangle((x-3,v,x+3,v+5),fill=IVORY,outline=EDGE)
    gable(p,104,98,22,ROOFS["blue"],height=11)
    return p


def tube():
    """The roof echoes a glass tunnel, then turns into the entry arch."""
    p=Image.new("RGBA",(140,107))
    d=ImageDraw.Draw(p)
    steel="#425a7c"
    d.rounded_rectangle((1,87,139,106),5,fill=(33,39,58,85))
    for l,r in [(3,52),(87,136)]:
        d.rectangle((l+1,38,r-1,96),fill="#839cae",outline=EDGE)
        hip(p,l,16,r,43,ROOFS["teal"],True)
        for x in range(l+7,r-9,12):
            window(p,x,56,10,22)
        d.rectangle((l+1,81,r-1,88),fill="#c2d6d1",outline=steel)
        d.line((l+2,82,r-2,82),fill="#f1f7df")
    for i in range(5):
        y=2+11*i
        d.rounded_rectangle((35,y,105,y+58),radius=31,fill="#4285a9",outline=steel,width=2)
        for j,c in enumerate(("#bbd7dd","#daf5e8","#63aec3","#296092","#4598b6")):
            d.arc((36+j,y+j+1,104-j,y+65-j),180,359,fill=c,width=2)
        d.arc((42,y+7,98,y+56),217,245,fill="#c2f9ee",width=3)
        if i<4:continue
        for step,c in [(2,"#708796"),(5,"#c3d4cf"),(8,"#4785a5"),(12,"#74c1cb"),(16,steel)]:
            d.rounded_rectangle((35+step,y+step,105-step,105+step),radius=31-step,fill=c,outline=steel)
        for x in (54,63,72,81):
            d.rectangle((x,72,x+5,97),fill="#73afbe",outline="#253f60")
            d.line((x+1,84,x+4,78),fill="#bcebe8")
        for x in (41,91):
            d.rounded_rectangle((x,80,x+8,104),2,fill="#7cadbc",outline=steel)
            d.rectangle((x+2,84,x+6,88),fill=GOLD,outline=EDGE)
        d.rectangle((54,99,86,105),fill="#8fa0a4",outline=EDGE)
        d.line((55,101,85,101),fill=IVORY)
        d.line((55,104,85,104),fill=steel)
    # Teal wave emblem, visible at phone scale.
    d.ellipse((58,40,82,64),fill="#3176a0",outline=EDGE)
    d.arc((59,41,81,63),0,360,fill="#fff0b7",width=2)
    d.arc((62,46,78,62),176,320,fill=IVORY,width=2)
    d.line([(62,53),(66,55),(73,51),(78,53)],fill="#7be3e3",width=3)
    return p


def bungalow(tone,front,dormer):
    """A wraparound wooden balcony on piles. Only the houses have a doorway."""
    p=Image.new("RGBA",(64,74))
    d=ImageDraw.Draw(p)
    ink,shade,body,lit,ridge=ROOFS[tone]
    d.rounded_rectangle((2,65,63,73),4,fill=(47,38,59,83))
    for x in (7,18,42,53):
        d.rectangle((x-2,53,x+3,71),outline=EDGE,fill="#886354")
        d.line((x,55,x,70),fill="#dfa361")
    d.rectangle((6,26,57,60),fill="#ecc484",outline=EDGE)
    for y in range(33,58,5):
        d.line((7,y,56,y),fill="#b28158")
        d.line((7,y+1,56,y+1),fill="#ffe0a8")
    for x in (8,52):d.rectangle((x,30,x+3,62),fill="#af815c",outline="#725042")
    if front:
        window(p,11,39,9,12)
        window(p,44,39,9,12)
    else:
        for x in (13,27,41):window(p,x,38,10,14)
    hip(p,1,6,62,31,ROOFS[tone])
    if dormer:gable(p,32,29,16,ROOFS[tone])
    for y in (57,61):
        d.rectangle((2,y,61,y+4),fill="#c68b55",outline=EDGE)
        d.line((4,y+1,59,y+1),fill=IVORY)
    for x in range(4,60,6):
        if front and abs(x-31)<12:continue
        d.rectangle((x,53,x+3,63),outline=EDGE,fill="#dda870")
    for l,r in ([(2,22),(41,61)] if front else [(2,61)]):
        d.rectangle((l,53,r,56),fill="#d19f6f",outline=EDGE)
        d.line((l+1,54,r-1,54),fill=IVORY)
    if front:
        french(d,32,64,body)
        for y in (65,68,71):
            d.line((22,y,42,y),fill="#855d45",width=3)
            d.line((22,y-1,42,y-1),fill="#f0be7e")
    return p


def shade(tone):
    # Alternating canvas panels. The shade and folded sun lounger share a base.
    p=Image.new("RGBA",(38,43))
    d=ImageDraw.Draw(p)
    ink,low,base,lit,high=ROOFS[tone]
    d.ellipse((5,27,37,42),fill=(114,73,69,98))
    for x in (5,24):
        d.polygon([(x,40),(x+7,40),(x+9,23),(x+3,23)],fill=IVORY,outline=EDGE)
        d.line((x+4,36,x+5,27),fill=base,width=3)
        d.line((x+4,30,x+6,30),fill=IVORY)
    d.rectangle((17,9,20,36),fill="#d4a272",outline="#694655")
    tips=[(0,14),(4,7),(12,3),(25,3),(33,7),(37,14),(32,20),(23,23),(14,23),(5,20)]
    for i,(x,y) in enumerate(tips):
        a,b=tips[(i+1)%10]
        d.polygon([(19,9),(x,y),(a,b)],fill=(base if y>=14 else lit) if i%2 else IVORY,outline=low if i%2 else "#b3957f")
        if y>=14:
            d.line((x,y+2,a,b+2),fill=ink,width=2)
            d.line((x,y+1,a,b+1),fill=low if i%2 else "#e7cf9f")
    d.ellipse((16,6,21,10),fill=GOLD,outline=ink)
    return p


def create():
    estate().save(FOLDER/"town_estate.png")
    tube().save(FOLDER/"town_tube.png")
    wave_hall().save(FOLDER/"town_wave_hall.png")
    shore_stop().save(FOLDER/"town_shore_stop.png")
    for tone in ("teal","rust","rose","blue","rye"):
        bungalow(tone,True,tone in ("teal","rose","blue")).save(FOLDER/("town_pier_"+tone+".png"))
        shade(tone).save(FOLDER/("town_parasol_"+tone+".png"))
    bungalow("rye",False,False).save(FOLDER/"town_deckhouse.png")


def wave_hall():
    """A barrel vault with a slatted deck and two low observation wings."""
    pic=Image.new("RGBA",(138,116))
    d=ImageDraw.Draw(pic)
    steel="#376083"
    shade="#30507a"
    ridge="#5eb9bf"
    glass="#9fdbc9"
    d.rounded_rectangle((15,93,123,115),7,fill=(38,59,86,91))
    d.rectangle((16,49,122,102),fill="#e4be8b",outline=EDGE)
    d.rectangle((15,96,123,107),fill="#967353",outline=EDGE)
    for x in range(17,122,7):
        d.line((x,97,x,106),fill="#704f49")
        d.line((x+1,97,x+1,106),fill="#dab774")
    for x in (18,110):
        window(pic,x,69,10,20)
        d.line((x-1,92,x+10,92),fill=IVORY,width=2)
    # Slotted steel sunshades, curving behind the centre ridge.
    for j in range(2):
        x=14+74*j
        d.rounded_rectangle((x,37,x+36,66),7,fill=shade,outline=EDGE)
        d.rounded_rectangle((x+2,33,x+34,61),5,fill=ridge,outline=EDGE)
        for a in range(6):
            d.line((x+5,36+a*4,x+31,36+a*4),fill=steel)
            d.line((x+5,37+a*4,x+31,37+a*4),fill="#caecdf")
        for k in (3,30):
            d.rectangle((x+k,34,x+k+3,62),fill="#76a8b2",outline=EDGE)
    for k in range(39):
        d.rounded_rectangle((30,3+k,108,73+k),32,fill=glass,outline=EDGE)
    for k in (1,13,25,37):
        d.arc((32,k+4,106,k+66),180,360,fill=steel,width=4)
        d.arc((32,k+4,106,k+66),180,360,fill=IVORY,width=2)
    for x in (37,48,63,75,90,101):
        y=9+(69-x)**2//56
        d.line((x,y,x,y+41),fill=steel,width=2)
        d.line((x-1,y,x-1,y+40),fill=IVORY)
    d.rounded_rectangle((29,42,109,109),34,fill="#82b2bc",outline=EDGE,width=2)
    d.rectangle((30,75,108,104),fill="#82b2bc",outline=EDGE)
    d.arc((33,45,105,114),180,360,fill=IVORY,width=4)
    d.arc((38,51,100,116),180,360,fill=steel,width=5)
    d.rectangle((43,79,95,107),fill="#51768b",outline=EDGE)
    d.ellipse((45,57,93,107),fill=shade,outline=EDGE)
    for x in (31,96):
        d.rectangle((x,77,x+11,104),fill=IVORY,outline=EDGE)
        d.rectangle((x+3,80,x+8,101),fill=ridge,outline=steel)
        for y in (75,103):d.rectangle((x-2,y,x+13,y+4),fill=glass,outline=EDGE)
    for a,b in ((51,107),(48,110),(45,113)):
        d.rectangle((a,b,138-a,b+2),fill="#b4ced0",outline=EDGE)
        d.line((a+1,b+1,137-a,b+1),fill=IVORY)
    for x in (54,69):
        d.rectangle((x,82,x+14,106),fill=steel,outline=EDGE)
        d.rectangle((x+2,84,x+12,100),fill="#85d0d7",outline="#356982")
        d.line((x+4,92,x+10,86),fill="#bdf6e0",width=2)
        d.line((x+5,95,x+10,90),fill="#bdf6e0")
    d.polygon([(48,71),(90,71),(96,83),(42,83)],fill="#438395",outline=EDGE)
    d.line((43,82,95,82),fill=IVORY,width=2)
    d.ellipse((55,49,83,77),fill=steel,outline=EDGE,width=2)
    d.ellipse((57,51,81,75),fill="#337da1",outline=GOLD,width=2)
    d.polygon([(68,54),(61,63),(62,68),(67,71),(73,70),(76,64)],
              fill="#8adfdd",outline=EDGE)
    d.line((63,64,66,60),fill=IVORY,width=2)
    d.line((63,68,68,69,72,67),fill="#3d8cc0",width=2)
    return pic


def shore_stop():
    """The west mouth of the glazed connection is a lateral threshold."""
    pic=Image.new("RGBA",(100,88))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((2,68,99,87),5,fill=(43,49,71,87))
    d.rectangle((19,32,93,80),fill="#7799aa",outline=EDGE)
    for x in (43,61,79):window(pic,x,54,12,17)
    d.rounded_rectangle((16,5,96,50),8,fill="#38979c",outline=EDGE)
    for y in range(9,47,5):
        d.line((18,y,94,y),fill="#356488")
        d.line((18,y+1,94,y+1),fill="#83d0c4")
    for x in (21,37,53,69,85):d.rectangle((x,6,x+4,48),fill=IVORY,outline=EDGE)
    d.rectangle((18,48,96,52),fill="#5788a3",outline=EDGE)
    d.rectangle((4,47,33,77),fill="#14253d",outline=EDGE)
    d.polygon([(2,47),(16,28),(34,37),(34,78),(25,77),(25,48),(11,43),(5,49)],fill="#7ac7cb",outline=EDGE)
    d.line((5,45,17,32,31,39),fill=IVORY,width=2)
    for x in (0,6,12):d.line((x,62-x//2,x,84-x//2),fill="#91aaa9",width=5)
    d.line((1,63,13,57,22,57),fill="#73c2be",width=3)
    d.line((1,84,13,78,22,78),fill="#73c2be",width=3)
    d.ellipse((9,19,35,45),fill="#375c88",outline=EDGE)
    d.ellipse((11,21,33,43),outline=IVORY,width=2)
    for y in (30,35):d.line((14,y,18,y-2,25,y+1,30,y-1),fill="#9ce2d8",width=2)
    return pic
