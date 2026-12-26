"""Align a gate's depth with the threshold, not the foot of a large
shadow plane. Give entrances approached from behind their own elevation.
"""
from PIL import Image,ImageDraw
from .bungalows import FOLDER,uri,hip,draw as bungalow,ROOFS,EDGE,GOLD,IVORY,POST
from .civic import glass
from .frontage import checkpoint,lamp

# Registry footpoint -> actual standing line, in cells.
FRONT={("checkpoint",6):5,("checkpoint",12):11,("reserve",14):13,
       ("civic_ribbon",6):5,("civic_museum",17):11,("civic_summit",18):15,
       ("civic_reserve_view",10):9}


def orient(p,row):
    name,x,y,a=row
    if p.id=="sinnoh_survival" and name.endswith("/field_glass.png") and (x,y)==(23,19):
        row[3]=[10,36]
    if "/street_layers/architecture/" not in name:return
    style=name.split("/")[-1][:-4]
    if style=="crossing":
        # Each wing terminates just outside the side stairs, including
        # the two guards in front of the east gate before the third badge.
        tiers=[r["at"] for r in p.warps if r["trigger"] in ("left","right") and
               abs(x-r["at"][0])<=4 and y-r["at"][1] in (2,3)]
        if len(tiers)!=2:raise ValueError((p.id,style,tiers))
        k=tiers[0][0]
        assert k==tiers[1][0] and x!=k
        row[3]=[16*(x-k)+8+(128 if x<k else -16),130]
    elif p.id=="sinnoh_amity_square" and style in ("checkpoint","checkpoint_back"):
        assert {(x-1,51),(x,51)}<=p.ports and y==58
        row[0]=uri("checkpoint_back")
        row[3]=[48,140]
    elif p.id=="sinnoh_pal_park" and style in ("reserve","reserve_back"):
        assert {(x-1,52),(x,52)}<=p.ports and y==58
        row[0]=uri("reserve_back")
        row[3]=[56,134]
    elif p.id=="sinnoh_great_marsh_6" and style=="civic_reserve_view_back":
        row[3]=[56,151]
    elif (style,y) in FRONT:
        face=FRONT[style,y]
        assert any(abs(i-x)<=2 and j==face for i,j in p.ports),(p.id,style)
        row[2:]=[face,[a[0],a[1]+16*(face-y)]]
    elif p.id=="sinnoh_213" and style in ("hotel","hotel_pass"):
        # Two real doorways. Reserve the north sill for the player
        # coming off the terrace. The front door stays on row 18.
        row[0]=uri("hotel_pass")
        row[3]=[40,84]
    elif p.id=="sinnoh_222" and style=="sun" and x==60:
        # The east overhang used to bury the visible PP Up in its roof.
        row[0]=uri("sun_annex")
    elif p.id=="sinnoh_survival" and style in ("civic_goods","terrace_shop"):
        row[0]=uri("terrace_shop")
        row[3]=[39,48]


def terrace_shop():
    """A mountain outlet. The upper lane ends one tile behind the eaves."""
    p=Image.new("RGBA",(63,48))
    d=ImageDraw.Draw(p)
    ink,shade,tile,lit,ridge=ROOFS["blue"]
    d.rounded_rectangle((0,33,62,47),3,fill=(32,47,55,64))
    d.rectangle((3,17,53,46),fill="#f5ddab",outline=POST)
    d.line((4,20,52,20),fill="#aa8061",width=3)
    for x in (4,50):
        d.rectangle((x,22,x+2,45),fill="#e9ab60",outline=POST)
        d.line((x+1,23,x+1,40),fill="#ffe79f")
    hip(p,0,0,56,15,ROOFS["blue"],True)
    d.rectangle((2,19,53,23),fill=shade,outline=EDGE)
    for x in range(3,53,5):d.line((x,20,x,22),fill=ridge,width=2)
    d.rectangle((10,21,35,47),fill=shade,outline=ink)
    d.rectangle((12,23,33,47),fill=EDGE,outline=IVORY)
    glass(d,37,26,12,13)
    for x in (38,42,45):
        d.rectangle((x,33,x+2,36),fill=GOLD if x==38 else "#e6776a",outline=EDGE)
    d.line((37,40,48,40),fill=POST)
    d.ellipse((13,4,33,23),fill=shade,outline=ink)
    d.ellipse((15,6,31,21),fill=IVORY,outline=lit)
    d.arc((19,9,27,17),180,360,fill=ink,width=2)
    d.polygon([(17,12),(29,12),(27,17),(20,17)],fill=tile,outline=ink)
    d.line((21,15,25,15),fill=ridge)
    lamp(d,7,29)
    for i in (30,38):
        d.rectangle((51,i,61,i+7),outline=EDGE,fill="#d69755")
        d.line((53,i+5,59,i+1),fill=POST)
        d.line((52,i+1,60,i+1),fill=IVORY)
    return p


def create():
    checkpoint(102,164,True,True).save(FOLDER/"reserve_back.png",optimize=True)
    bungalow("sun",64,89,25,81,"blue").save(FOLDER/"sun_annex.png",optimize=True)
    terrace_shop().save(FOLDER/"terrace_shop.png",optimize=True)
    bungalow("hotel",88,84,40,75,"blue").save(FOLDER/"hotel_pass.png",optimize=True)
