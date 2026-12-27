"""Public displays follow the door, counter and machine they describe."""
from .habitation import INK,PALE,GOLD,WOOD
from .hearthpieces import papers

CHALK="#f4f2da"
WATER="#78bec9"
FONT="#364b62"
GLASS="#8be3c9"
ORANGE="#dd7144"
WEST="#388885"
EAST="#bf7141"


def line_map(d,u,v,w,east=False):
    d.rectangle((u,v,u+w-1,v+13),fill=CHALK,outline=FONT)
    mid=u+w//2
    d.rectangle((mid-3,v+1,mid+3,v+12),fill=WATER)
    for j,off in enumerate([-5,6]):
        x=mid+off
        d.line((x,v+4,x,v+10),fill=FONT,width=2)
        d.line((x,v+4,mid,v+8),fill=FONT)
    d.line((u+2,v+8,u+w-3,v+8),fill=FONT,width=2)
    for pos,tint in [(u+5,WEST),(u+w-6,EAST)]:
        d.ellipse((pos-3,v+5,pos+3,v+11),fill=tint,outline=INK)
        if (pos>mid)==east:
            d.polygon([(pos-2,v+2),(pos+2,v+2),(pos,v+5)],fill=ORANGE)
            d.point((pos,v+8),fill=CHALK)


def train(d,u,v,w,col):
    d.rectangle((u,v,u+w-1,v+13),fill="#283a50",outline=INK)
    d.rounded_rectangle((u+1,v+2,u+w-2,v+10),4,fill="#bdcfde")
    d.line((u+3,v+8,u+w-4,v+8),fill=col,width=2)
    for x in range(u+4,u+w-5,6):
        d.rectangle((x,v+4,x+3,v+6),fill=FONT)
        d.line((x,v+4,x+1,v+4),fill=GLASS)
    for x in (u+5,u+w-6):
        d.rectangle((x,v+10,x+2,v+11),fill=GOLD)


def platform(d,south,theme):
    from .hearthpieces import route_tag
    from .workbench import mugs
    line_map(d,163 if south else 19,36,42,not south)
    if south:
        # An agitated sample and a still one from each side of the marsh.
        for j in range(2):
            x=135+j*13
            d.line((x,177,x-3,168,x+1,171,x+3,167,x+2,177),fill="#357555",width=2)
            d.line((x,175,x+1,170),fill="#c8ef92",width=2)
        mugs(d,209,195)
    else:
        train(d,179,36,42,WEST)
        mugs(d,64,195)
    route_tag(d,132 if south else 124,79,8 if south else 9,theme,(-1 if south else 1,0))


def consoles(d,west):
    u,v=(147,196) if west else (115,20)
    if west:
        train(d,u,v,42,GOLD)
        line_map(d,275,52,26)
        panel(d,99,84,58)
    else:
        line_map(d,u,v,42,True)
        panel(d,163,52,42,True)


def panel(d,u,v,w,amber=False):
    d.rectangle((u,v,u+w-1,v+14),fill=FONT,outline=INK)
    d.line((u+2,v+2,u+w-3,v+2),fill="#63839c")
    k=u+w//2
    for x,n in ((u+3,0),(k+1,1)):
        c=GOLD if amber!=bool(n) else GLASS
        for i in range(3):
            y=v+5+i*3
            d.line((x,y,x+w//2-8-(i+n)%2*3,y),fill=c)
        d.rectangle((x+w//2-6,v+5,x+w//2-5,v+7),fill=CHALK)
    d.line((k-2,v+5,k-2,v+12),fill=INK)


def lab(d):
    # Two independent traces lead down to the matching coil terminals.
    for left,c in [(True,"#fd8374"),(False,"#fbde7c")]:
        u=67 if left else 195
        d.rectangle((u,36,u+57,50),fill=FONT,outline=INK)
        for x in range(0,56,8):
            d.line((u+x,38,u+x,49),fill="#465b66")
        for j in range(3):
            x=u+2+j*18
            y=44+(1 if left else -1)
            d.line((x,y,x+4,y,x+6,y-5,x+10,y+3,x+12,y,x+16,y),fill=c,width=2)
        d.rectangle((u,53,u+57,58),fill=FONT)
        for i in range(5):
            x=u+4+11*i
            d.line((x,55,x+5,55),fill=c if i<3 else WATER,width=2)
    panel(d,195,180,42)
    panel(d,195,148,42,True)
    panel(d,99,180,26,True)
    papers(d,87,252,ORANGE,True)
    for y in range(231,311,12):
        for x in (146,189):
            d.line((x,y,x,y+6),fill=FONT,width=3)
            d.line((x+1,y,x+1,y+5),fill=GLASS)


def van(d,forest):
    d.rectangle((19,20,60,34),fill="#e8d69c",outline=WOOD)
    if forest:
        d.line((20,31,37,31,45,28,50,28,52,21),fill="#598ead",width=4)
        d.line((20,30,37,30,45,27,50,27,52,21),fill="#94dbd7")
        for a in (29,32):d.line((a,27,a,33),fill=WOOD,width=2)
        for a in (25,39,46):
            d.polygon([(a-3,26),(a,22),(a+3,26)],fill="#558452")
    else:
        for x in (26,46):
            d.ellipse((x-3,23,x+3,29),fill="#a67e56",outline=WOOD)
        d.line((50,26,50,30,56,30),fill=ORANGE,width=2)
        d.polygon([(55,27),(59,30),(55,33)],fill=ORANGE)
        d.line((28,31,39,31),fill=FONT)
    papers(d,128,10,ORANGE)


def parcel(d,u,v,tint):
    # A side label is legible even when a customer walks past the top.
    d.rectangle((u-7,v-9,u+7,v+5),fill="#ae6841",outline=INK)
    d.rectangle((u-7,v-10,u+7,v-4),fill="#edbf78",outline=WOOD)
    d.line((u,v-9,u,v-3),fill="#fff2b6",width=3)
    d.line((u-5,v-2,u+5,v-2),fill=tint,width=2)
    d.rectangle((u-4,v,u,v+2),fill=PALE)
    d.point((u-3,v+1),fill=WOOD)


def dispatch(d):
    panel(d,35,68,26,True)
    # Daily shipping list on the display next to the exit.
    d.rectangle((51,116,76,130),fill=PALE,outline=INK)
    for i in range(3):
        y=119+i*4
        d.line((54,y,66-i,y),fill=FONT)
        d.rectangle((69,y,73,y+1),fill=(ORANGE,WEST,WATER)[i])
    for x,y in [(2,2),(8,2),(2,6),(9,5)]:
        for j in range(3 if x==8 else 2):
            u=(x+j)*16+8
            parcel(d,u,16*y+9,(ORANGE,WEST)[int(x>6)])
            if y==2:parcel(d,u,16*y-6,WATER)
    papers(d,41,80,WEST)
    for j in (4,7):
        for i in range(3):
            x=16*j+13;y=52+i*11
            d.line((x,y,x,y+6),fill="#ba8e5c",width=2)
