"""The service entrance, with three states registered to the same sill."""
from PIL import Image,ImageDraw
from .bungalows import FOLDER

INK="#393754"
DARK="#474864"
PIPE="#57607a"
BLUE="#7994a3"
SLATE="#98b3bf"
LIT="#dff1e0"
GOLD="#ffcb58"
ORANGE="#cd723f"
IVORY="#fff2bb"
RED="#c54e40"


def draw(clear,live):
    pic=Image.new("RGBA",(112,111))
    d=ImageDraw.Draw(pic)
    def rod(x,y,right,bottom):
        d.rectangle((x,y,right,bottom),fill=PIPE,outline=INK)
        if right-x>bottom-y:
            d.line((x+1,y+1,right-1,y+1),fill=SLATE)
            d.line((x+1,y+2,right-1,y+2),fill=LIT)
        else:
            d.line((x+1,y+1,x+1,bottom-1),fill=SLATE)
            d.line((x+2,y+1,x+2,bottom-1),fill=LIT)
    def fins(a,b):
        d.rectangle((a-7,b-4,a+7,b),fill=PIPE,outline=INK)
        d.rectangle((a-2,b-21,a+2,b-3),fill=GOLD,outline=INK)
        for i in range(3):
            v=b-8-i*5
            d.rectangle((a-5,v,a+5,v+3),fill=BLUE,outline=INK)
            d.line((a-4,v+1,a+4,v+1),fill=LIT)
    # Bolted foundation, three bays and a folded metal roof.
    d.rounded_rectangle((1,44,110,109),3,fill=INK)
    d.rectangle((2,46,109,104),fill="#8b878d")
    for a in (4,35,74,105):rod(a-2,43,a+2,106)
    for j in range(52,103,6):
        for a in (8,78):d.line((a,j,a+24,j),fill="#756e79")
    rod(2,101,109,106)
    for a in (3,32,74,103):d.rectangle((a,98,a+5,108),fill=SLATE,outline=DARK)
    d.polygon([(0,43),(9,16),(102,16),(111,43),(111,49),(0,49)],fill=DARK,outline=INK)
    d.polygon([(2,42),(10,18),(101,18),(109,42)],fill=BLUE,outline=SLATE)
    for a in range(11,103,10):
        j=a+(a-56)//6
        d.line((a,18,j,41),fill=PIPE,width=2)
        d.line((a,18,j+1,41),fill=LIT)
    rod(0,42,111,49)
    for a in (12,30,81,99):
        fins(a,25)
    for a in (7,76):
        # A row of inset panes above the louvres.
        d.rectangle((a,52,a+28,77),fill=BLUE,outline=INK)
        for i in range(3):
            u=a+2+i*9
            for j in (54,64):
                d.rectangle((u,j,u+7,j+10),fill=GOLD if live else "#43728a",outline=DARK)
                d.line((u+1,j+1,u+4,j+1),fill=IVORY if live else "#75bcc9")
                d.line((u+2,j+6,u+6,j+2),fill="#fff8be" if live else "#76a2b6",width=2)
        d.rectangle((a+1,80,a+27,96),fill=DARK,outline=INK)
        for j in range(81,95,3):
            d.line((a+2,j,a+26,j),fill=SLATE)
            d.line((a+2,j+1,a+26,j+1),fill=PIPE)
    # Generator head with a legible yellow bolt.
    d.rounded_rectangle((33,18,78,102),3,fill=PIPE,outline=INK)
    d.rectangle((35,19,76,101),fill="#747889",outline=SLATE)
    for a in (36,72):rod(a,20,a+4,94)
    d.ellipse((38,22,73,57),fill=ORANGE,outline=INK,width=2)
    d.ellipse((40,23,71,54),fill=GOLD,outline=IVORY)
    d.ellipse((43,26,68,51),fill="#355c67" if live else DARK,outline=INK)
    d.polygon([(57,28),(48,40),(55,40),(52,49),(64,36),(57,36),(61,28)],fill=GOLD)
    d.line((50,39,58,29),fill=IVORY)
    # Inset double doors line up with the single centred warp and mat.
    d.rectangle((38,64,73,110),fill=DARK,outline=INK)
    d.rectangle((40,66,71,109),fill=SLATE,outline=INK)
    for a in (43,56):
        d.rectangle((a,68,a+12,108),fill="#647e8f",outline=INK)
        d.rectangle((a+2,73,a+10,89),fill="#366882",outline=DARK)
        d.line((a+3,84,a+8,79),fill="#78baca",width=2)
        d.line((a+3,80,a+8,75),fill="#b9e5e0")
        d.rectangle((a+2,96,a+10,103),fill=PIPE,outline=SLATE)
    d.line((51,92,60,92),fill=IVORY,width=2)
    d.rectangle((30,57,81,66),fill=DARK,outline=INK)
    for i in range(6):
        a=32+i*8
        d.polygon([(a,64),(a+4,59),(a+8,59),(a+4,64)],fill=GOLD)
    glow="#6beea5" if clear else "#ff5b4b"
    d.rectangle((46,58,65,65),fill=INK)
    d.rectangle((48,60,63,63),fill=glow)
    d.line((49,60,62,60),fill=IVORY)
    d.rectangle((68,83,77,100),fill=PIPE,outline=INK)
    d.rectangle((70,85,75,90),fill=glow,outline=DARK)
    d.line((70,94,75,94),fill=INK,width=2)
    d.line((72,94,74,94),fill=IVORY)
    for j in (107,109):
        d.line((43,j,68,j),fill=SLATE)
    return pic


def create():
    for state,access,live in [("station",False,False),("access",True,False),("online",True,True)]:
        draw(access,live).save(FOLDER/("k_service_"+state+".png"))
