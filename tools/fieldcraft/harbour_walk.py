"""Arrival views and deck markings. Keep the transport triggers on the
thresholds and direct arrivals on the near side of each junction."""
from PIL import ImageDraw
from .relic import start
from .railway import number
from .east_unova import anchor_mark
from .tiles import speckle

INK="#24304b"
RAIL="#415675"
IRON="#7589a0"
FOG="#b7d2d6"
PEARL="#f4f4de"
GOLD="#ffd176"
TEAL="#5be3cf"

VIEWS={
    "castelia":((63,65),1.54,[[63,65,14,11,49,1.3],[22,36,11,13,19,1.3],
                [47,73,14,11,42,1.25],[72,60,14,14,13,1.33]]),
    "castelia_sewers":(None,1.55,[[86,19,15,12,36,1.18],[51,9,14,10,41,1.34]]),
    "driftveil_bridge":((48,47),1.48,[[46,47,12,10,11,1.28],[209,47,12,10,11,1.28],
                   [127,47,18,12,0,1.25]]),
    "skyarrow_bridge":(None,1.43,[[113,19,17,12,0,1.28],[110,273,22,17,12,1.18],
                   [115,189,11,13,15,1.27],[115,86,11,13,14,1.27]]),
    "marine_tube":((18,11),1.32,[[15,101,14,16,17,1.19]]),
    "tubeline_bridge":((12,36),1.28,[[15,36,12,9,0,1.2],[15,154,12,9,0,1.2]]),
    "village":((13,31),1.45,[[15,31,15,11,46,1.22],[85,31,15,11,46,1.22],
                 [52,30,20,7,42,1.06]])}


def prepare(p):
    key=p.id.split("_",1)[1]
    if key.startswith("frigate_"):
        shift=14 if key=="frigate_giant" else 0
        start(p,(12+shift,29))
        p.art["field_framing"]={"zoom":1.45,"views":[[12+shift,30,14,15,0,1.15],
            [18+shift,9,15,10,18,1.24],[18+shift,47,14,13,12,1.25]]}
        p.depth.append(lambda pic:boarding(pic,shift,key))
        return
    if key not in VIEWS:return
    spot,zoom,views=VIEWS[key]
    if spot:start(p,spot)
    p.art["field_framing"]={"zoom":zoom,"views":views}
    if key=="tubeline_bridge":p.depth.append(platform_numbers)
    if key=="driftveil_bridge":p.depth.append(lambda pic:distance(pic,p.region=="b2"))
    if key=="village":p.depth.append(village)
    if key=="castelia":p.depth.append(lambda pic:curbs(pic,p))


def boarding(pic,shift,key):
    # Match the metal skin to the dry mask: wide walk on deck, one
    # opening on the near rail, sealed eastern side of the gun turret.
    d=ImageDraw.Draw(pic)
    offset=shift*16
    ink={"frigate_driftveil":"#e89557","frigate_giant":"#93d5ff",
        "frigate_seaside":"#71cec4","frigate_p2":"#c993d2"}[key]
    left=offset+144
    def metal(l,t,r,b):
        d.rectangle((l,t,r,b),fill=IRON,outline=INK,width=2)
        for x in range(l+3,r-1,8):
            d.line((x,t+2,x,b-2),fill=RAIL)
            d.line((x+1,t+2,x+1,b-2),fill=FOG)
            for y in [t+6,b-5]:
                d.rectangle((x+3,y-1,x+5,y+1),fill=RAIL)
                d.point((x+3,y-1),fill=PEARL)
    for l,r in [(left,offset+239),(offset+352,offset+447)]:
        metal(l,457,r,530)
        d.rectangle((l,465,r,522),fill=RAIL,outline=INK)
        for y in range(468,521,6):
            d.line((l+2,y,r-2,y),fill="#688099",width=2)
        for v in [461,526]:
            d.line((l+1,v,r-1,v),fill=GOLD,width=2)
        if l==left:
            for x in [l+12,l+23]:
                d.line((x+6,470,x,475,x+6,480),fill=PEARL,width=2)
        axis=offset+(200 if l==left else 392)
        for j in (-1,1):
            a=axis+j*9
            for y in (480,507):
                d.line((a-4,y,a,y-j*4,a+4,y),fill=PEARL,width=2)
    # The outer boarding stair halts at the actual anchor icon.
    a=offset+136
    metal(a-29,452,a+7,530)
    for v in (452,527):
        d.rectangle((a-29,v-2,a+7,v+3),fill=INK)
        d.line((a-26,v,a+4,v),fill=FOG)
    for v in (463,506):
        d.rectangle((a-20,v-7,a-10,v+7),fill=INK,outline=FOG)
        d.rectangle((a-18,v-5,a-12,v+3),fill=ink)
        d.line((a-17,v-4,a-13,v-4),fill=PEARL)
    d.line((a-6,472,a+9,472),fill=ink,width=6)
    anchor_mark(8+shift,29)(pic)
    # Keep the ring on the bridge opaque so the player never appears
    # to be able to walk through the middle of the hull.
    u=296+offset;v=496
    for delta,col in [(7,INK),(4,RAIL),(0,IRON)]:
        d.ellipse((u-53,v-53+delta,u+53,v+53+delta),fill=col,outline=INK,width=2)
    for radius,col in [(49,FOG),(46,INK),(43,RAIL),(36,IRON),(31,INK),(28,"#314c70")]:
        d.ellipse((u-radius,v-radius,u+radius,v+radius),fill=col,outline=INK)
    for dx,dy in [(29,29),(41,0),(29,-29),(0,-41),(-29,-29),(-41,0),(-29,29),(0,41)]:
        d.ellipse((u+dx-3,v+dy-3,u+dx+3,v+dy+3),fill=ink,outline=INK)
    d.arc((u-22,v-22,u+22,v+22),155,283,fill=ink,width=3)
    for j in (0,1,2,3):
        x=u-14+j*9
        d.line((x,v-12,x,v+10),fill=INK,width=6)
        d.line((x-1,v-10,x-1,v+7),fill=FOG,width=2)
    for r in (u-51,u+47):
        d.rectangle((r,477,r+4,516),fill=INK,outline=FOG)


def plate(d,u,v,n,color):
    d.rounded_rectangle((u-8,v-8,u+8,v+8),3,fill=INK,outline=PEARL)
    d.line((u-6,v-6,u+6,v-6),fill=color)
    number(d,u,v+1,n,color)


def distance(pic,late):
    d=ImageDraw.Draw(pic)
    for i,x in enumerate([52,72,92,112,143,163,183,203]):
        u=16*x+8
        v=43*16+4
        for m in (-1,1):
            a=u+7*m
            d.line((a,v+2,a,v+10),fill=INK,width=3)
            d.line((a,v+3,a,v+9),fill=FOG)
        plate(d,u,v,i+1,TEAL if late else GOLD)
    for x in (47,209):
        u=16*x
        for v in range(45*16+6,50*16-6,10):
            d.rectangle((u-6,v,u+5,v+4),fill=PEARL,outline="#ae947e")


def platform_numbers(pic):
    d=ImageDraw.Draw(pic)
    from .tubeline import BAYS
    for i,(lo,hi) in enumerate(BAYS):
        for x in (195,317):
            plate(d,x,(lo+hi+1)*8,i+1,GOLD if x<210 else TEAL)


def village(pic):
    # White flowers hang from the outside of the upper span only.
    # Neither the waterway nor either lower bank gets a new obstruction.
    d=ImageDraw.Draw(pic)
    for x in (44,48,57,61):
        u=x*16;v=27*16+5
        d.rounded_rectangle((u,v,u+30,v+8),2,fill="#a26b4e",outline="#503b42")
        d.line((u+2,v+6,u+28,v+6),fill="#cb9368",width=2)
        for i in range(1,26,4):
            a=u+i;b=v-1-speckle(i,x)%4
            d.ellipse((a,b,a+6,b+5),fill="#548756",outline="#345958")
            d.ellipse((a+1,b-2,a+4,b+1),fill=PEARL if i%3 else "#ee8470")
            d.point((a+2,b),fill=GOLD)


def curbs(pic,p):
    d=ImageDraw.Draw(pic)
    # Paired dotted strips join the two marked crossings to the
    # promenade. Stop short of the blue anchor, sign and curb stones.
    for j in (37,61):
        for x in (range(18,23) if j==37 else range(19,24)):
            if (x,j) in p.ports or not p.dry[j,x]:continue
            u=x*16;v=j*16
            for i in range(0,16,4):
                d.line((u+i,v+5,u+i+1,v+5),fill="#aa9368")
                d.line((u+i,v+6,u+i+1,v+6),fill="#fff2c8")
                d.line((u+i,v+9,u+i+1,v+9),fill="#c7aa74")
    for x,y in [(21,35),(28,34),(22,46),(28,51),(22,56),(23,62)]:
        if not p.fixed[y,x]:continue
        u=x*16;v=y*16
        d.rounded_rectangle((u-15,v-1,u+30,v+16),3,fill="#bca478",outline="#8d815f")
        d.line((u-15,v+15,u+29,v+15),fill="#dfc699")
