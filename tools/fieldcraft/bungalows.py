"""Facades with measured door anchors and directional lighting.

The existing DS door, movement cell, base line and draw order stay intact.
Everything above the sill is drawn at game resolution. A shop, miners'
row house and a beach villa need different roofs and window groupings.
"""
from PIL import Image, ImageDraw
from .tiles import ROOT

FOLDER=ROOT/"assets/street_layers/architecture"
# Footage from the project's own scene registry. Each record is the old
# sprite key, silhouette size and the centre & bottom of the SEPARATE door.
HOMES={
    "cfa70da7":("suite",72,96,24,84,"blue"),
    "61c475da":("coast",64,87,24,86,"blue"),
    "8f02b4f0":("iron",66,82,25,80,"slate"),
    "fcecd4d8":("hotel",88,103,40,95,"blue"),
    "e179a749":("lake",92,108,43,97,"aqua"),
    "85dde5ad":("villa",117,96,56,89,"teal"),
    "187b7dfa":("metro",68,83,26,80,"slate"),
    "31525240":("fen",68,79,26,74,"rye"),
    "0c74588a":("ranch",74,92,29,88,"rust"),
    "9eaf5df5":("club",66,82,24,77,"moss"),
    "2f0c143a":("isle",66,82,24,76,"rust"),
    "294fb9b7":("park",68,83,26,78,"moss"),
    "283d7a8b":("fans",64,122,24,119,"rose"),
    "4644daa8":("miner",63,91,23,89,"slate"),
    "a1ebd570":("alpine",76,96,30,93,"teal"),
    "b2a4b311":("lodge",66,89,25,88,"aqua"),
    "2154e0e9":("sun",80,89,25,81,"blue"),
    "4ef4c8f3":("bloom",72,100,28,99,"rust"),
    "8148e9b9":("arcade",80,117,40,115,"rose"),
}
ROOFS={
    "blue":("#324f7a","#41699a","#5389c2","#76a4d7","#a8cce1"),
    "aqua":("#405476","#5e7a99","#7597b5","#91aec3","#b9d6e7"),
    "teal":("#284e61","#346775","#40848b","#679f9e","#a0d3c1"),
    "moss":("#385554","#51755e","#699763","#8bb96d","#bbd886"),
    "rye":("#645541","#987543","#b39251","#d3af65","#ead48b"),
    "rust":("#6b3d43","#994b3b","#c96146","#df8057","#f4b273"),
    "rose":("#6d405e","#97516a","#c26173","#d97b82","#f1b2a0"),
    "slate":("#394357","#495972","#627997","#8095ae","#aec2cd"),
}
EDGE="#424351"
POST="#81604f"
BEAM="#a76f48"
SILL="#d49f67"
IVORY="#ffedc9"
GLASS="#74acc2"
GOLD="#f9ce6c"


def uri(style):
    return "res://assets/street_layers/architecture/"+style+".png"


def window(p,x,y,w=11,h=12,shutter=False,flowers=False):
    d=ImageDraw.Draw(p)
    d.rectangle((x-2,y-2,x+w+1,y+h+1),fill="#95745b",outline="#71534c")
    d.line((x-1,y-1,x+w,y-1),fill=IVORY)
    d.rectangle((x,y,x+w-1,y+h-1),fill=GLASS,outline=EDGE)
    d.rectangle((x+1,y+1,x+w-2,y+2),fill="#53839e")
    d.polygon([(x+1,y+h//2),(x+w//2,y+3),(x+w-2,y+3),(x+1,y+h-3)],fill="#b6d8d4")
    d.line((x+w//2,y+1,x+w//2,y+h-2),fill="#436587")
    d.line((x+1,y+h//2,x+w-2,y+h//2),fill="#526481")
    d.line((x-3,y+h+1,x+w+2,y+h+1),fill="#785544")
    d.line((x-3,y+h,x+w+2,y+h),fill=IVORY)
    if shutter:
        for q in [x-5,x+w+2]:
            d.rectangle((q,y,q+2,y+h-1),fill="#52977f",outline="#3e6257")
            for a in range(y+2,y+h-1,3):d.point((q+1,a),fill="#90b486")
    if flowers:
        d.rectangle((x-2,y+h+1,x+w+1,y+h+4),fill="#bd704c",outline=POST)
        for i in range(x-1,x+w+1,3):
            d.rectangle((i,y+h-1,i+2,y+h+1),fill="#4b8452")
            d.point((i+1,y+h-2),fill="#81b449")
            d.line((i,y+h,i+1,y+h),fill=GOLD if i%2 else "#ed6b6a")


def hip(p,x0,y0,x1,foot,colors,metal=False):
    d=ImageDraw.Draw(p)
    ink,shade,tile,lit,ridge=colors
    run=foot-y0
    inset=min(13,(x1-x0)//6,run//2)
    d.polygon([(x0,foot),(x0+inset,y0),(x1-inset,y0),(x1,foot),
               (x1-1,foot+5),(x0+1,foot+5)],fill=EDGE)
    for y in range(y0+1,foot):
        dx=round(inset*(foot-y)/run)
        left=x0+dx+1
        right=x1-dx-1
        row=(y-y0)%6
        base=lit if y<y0+run//4 else tile if y<y0+3*run//4 else shade
        d.line((left,y,right,y),fill=base)
        if metal:
            for x in range(x0+6,right,8):
                if x<left:continue
                d.point((x,y),fill=shade)
                d.point((x+1,y),fill=lit)
        else:
            if row==0:
                d.line((left,y,right,y),fill=shade if base!=shade else ink)
            for x in range(x0+4+3*((y-y0)//6%2),right,7):
                if not left<=x<=right-5:continue
                if row==1:d.line((x+1,y,x+4,y),fill=lit if base!=lit else ridge)
                if row in (0,4,5):d.point((x,y),fill=shade if base!=shade else ink)
        d.line((left,y,left+2,y),fill=ridge if row!=0 else tile)
        d.line((right-2,y,right,y),fill=ink if row==0 else shade)
    for i,c in enumerate([ink,ridge,lit,shade]):
        d.line((x0+inset,y0+i,x1-inset,y0+i),fill=c)
    for i,c in enumerate([ink,lit,shade,ink,EDGE]):
        d.line((x0+1,foot+i,x1-1,foot+i),fill=c)
    for x in range(x0+4,x1-2,7):
        d.line((x,foot+5,x+1,foot+5),fill=POST)


def gable(p,cx,base,radius,colors,wall="#ebd29c",height=None):
    d=ImageDraw.Draw(p)
    height=height or radius-3
    ink,shade,tile,lit,ridge=colors
    d.polygon([(cx-radius,base),(cx,base-height),(cx+radius,base)],fill=wall,outline=POST)
    for y in range(base-height+5,base,4):
        delta=int(radius*(height-base+y)/height)-2
        d.line((cx-delta,y,cx+delta,y),fill="#cca479")
    d.line((cx,base-height+3,cx,base),fill=BEAM,width=2)
    d.line((cx-radius,base,cx+radius,base),fill=POST,width=2)
    d.line((cx-radius+1,base-1,cx+radius-1,base-1),fill=IVORY)
    for i,col in enumerate([EDGE,ink,shade,tile,lit,ridge,ink]):
        d.line((cx-radius-2,base+1-i,cx,base-height+1-i,cx+radius+2,base+1-i),fill=col)
    if height>=12:
        d.ellipse((cx-4,base-11,cx+4,base-3),fill=IVORY,outline=POST)
        d.ellipse((cx-2,base-9,cx+2,base-5),fill="#6093ad",outline=EDGE)
        d.point((cx-1,base-8),fill=IVORY)


def chimney(p,x,y):
    d=ImageDraw.Draw(p)
    d.rectangle((x,y,x+8,y+19),fill=BEAM,outline=EDGE)
    d.rectangle((x+1,y+1,x+4,y+17),fill="#ca8265")
    for v in range(y+5,y+17,4):
        d.line((x+1,v,x+7,v),fill=POST)
        d.point((x+2,v+1),fill="#edb688")
    d.rectangle((x-2,y-2,x+10,y+3),fill=SILL,outline=EDGE)
    d.line((x,y,x+8,y),fill=EDGE,width=2)
    d.line((x,y+2,x+8,y+2),fill="#bc825d")


def brickwork(p,bounds,shade):
    x,y,r,b=bounds
    d=ImageDraw.Draw(p)
    d.rectangle(bounds,fill=shade,outline=EDGE)
    for row,v in enumerate(range(y+3,b-3,6)):
        d.line((x+1,v,r-1,v),fill="#bd9b7a" if shade=="#d6b38b" else "#d6ba8f")
        for u in range(x+3+7*(row%2),r-3,14):
            d.line((u,v+1,u,v+5),fill="#ccaa84" if shade=="#d6b38b" else "#dec79c")
            d.point((u+1,v+1),fill=IVORY)
    d.line((x+1,y+2,x+1,b-1),fill=IVORY,width=2)
    d.line((r-2,y+1,r-2,b-1),fill="#a48873",width=3)
    d.rectangle((x,b-5,r,b),fill="#a68b73",outline=EDGE)
    d.line((x+1,b-5,r-1,b-5),fill="#d5be9b")
    for u in range(x+5,r,9):d.line((u,b-4,u,b-2),fill="#836c5e")



def draw(style,w,h,cx,dy,color):
    colors=ROOFS[color]
    ink,shade,tile,lit,ridge=colors
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    snowy=style=="lodge"
    coast=style in ["villa","isle","hotel","lake","coast","sun","suite"]
    crafts=style in ["iron","miner","metro"]
    double=style in ["fans","arcade","lake","hotel","villa","bloom"]
    timber=style in ["lodge","ranch","alpine","fen","club"]
    # Door height is dictated by the native 21-pixel door layer drawn later.
    lintel=dy-21
    foot=min(dy+2,h-2)
    cornice=lintel-(25 if double else 9)
    if style in ["fans","arcade"]:cornice-=9
    top=max(5,cornice-32-(3 if timber else 0))
    wall="#d6b38b" if timber else "#efd7a5" if not crafts else "#e7cdae"
    d.rounded_rectangle((2,foot-4,w-1,min(foot+4,h-1)),radius=3,fill=(41,49,72,87))
    brickwork(p,(4,cornice,w-5,foot),wall)
    d.rectangle((6,cornice+3,w-7,cornice+8),fill="#a9896b")
    d.line((7,cornice+9,w-9,cornice+9),fill="#d6b383")
    for px in (6,w-11):
        d.rectangle((px,cornice+2,px+4,foot-6),fill=BEAM if timber else "#c1a07a",outline=POST)
        d.line((px+1,cornice+3,px+1,foot-7),fill=SILL if timber else IVORY)
        d.line((px+1,foot-8,px+3,foot-8),fill=POST)
    if double:
        for px in ([12,cx-6,w-26] if w>=80 else [15,w-28]):
            window(p,px,cornice+9,12,10)
        d.rectangle((3,lintel-5,w-4,lintel-2),fill="#bf8960",outline=POST)
        d.line((4,lintel-4,w-5,lintel-4),fill="#ffe0a3")
        if style in ["hotel","villa","lake","arcade"]:
            for px in range(8,w-8,4):
                d.line((px,lintel-9,px,lintel-5),fill="#816455")
            d.line((6,lintel-10,w-7,lintel-10),fill="#866957",width=2)
            d.line((6,lintel-10,w-7,lintel-10),fill=IVORY)
    if style=="ranch":
        for x in range(13,w-10,6):
            d.line((x,lintel+1,x,foot-6),fill=BEAM)
            d.line((x+1,lintel+1,x+1,foot-6),fill=SILL)
        d.line((10,foot-7,25,lintel),fill=POST,width=2)
    hip(p,0,top,w-1,cornice,colors,metal=crafts)
    if snowy:
        for y in range(top+2,cornice-2):
            off=round((cornice-y)*10/(cornice-top))+3
            d.line((off,y,w-off-1,y),fill=("#f4fcff" if y<cornice-6 else "#cfdfeb"))
        for x in range(5,w-4,5):d.line((x,cornice-4,x,cornice+(x%3)),fill="#d3edfd",width=2)
    if style in ("miner","fen","ranch","lodge","park","metro","arcade","iron","alpine"):
        chimney(p,w-20,top-2)
    if style=="iron":
        for y in range(top+5,cornice,8):
            d.line((9,y,w-11,y),fill=shade)
            for x in range(10,w-11,8):d.point((x,y),fill=ridge)
    if style in ["alpine","lodge","ranch","coast","isle","bloom"]:
        gable(p,cx,cornice+3,min(19,cx-5),colors,wall)
    if style in ["lake","hotel","fans","arcade","villa"]:
        gable(p,cx,cornice+1,14 if style!="villa" else 19, colors,wall)
    if style=="suite":
        gable(p,cx,cornice+1,15,colors,wall,14)
        window(p,cx-4,cornice-7,8,6)
        chimney(p,w-22,top-1)
    if style=="villa":
        # Paired shallow bays. Keep the original entrance between the wings.
        for x in (18,w-20):
            hip(p,x-16,top+12,x+16,cornice+3,colors)
            gable(p,x,cornice+3,12,colors,wall,11)
        chimney(p,w-33,top-1)
    if style in ["coast","park","sun","metro"]:
        # Small glazed skylight on the long sunward plane.
        x,y=w-26,top+10
        d.rectangle((x,y,x+11,y+10),fill=ink,outline=EDGE)
        d.rectangle((x+1,y+1,x+9,y+8),fill=GLASS,outline=ridge)
        d.line((x+2,y+5,x+5,y+2),fill=IVORY)
        d.line((x+5,y+1,x+5,y+8),fill=ink)
        d.line((x+1,y+5,x+9,y+5),fill=shade)
    # Windows flank the actual door, with no white panels over an entrance.
    for left,right in ((10,cx-14),(cx+14,w-11)):
        if right-left<9:continue
        n=2 if right-left>=31 else 1
        for i in range(n):
            span=(right-left)//n
            width=min(span-2,13)
            x=left+(span-width)//2+i*span
            window(p,x,lintel+3,width,11,shutter=coast and span>=20,
                flowers=style in ["villa","park","bloom","fans","isle","fen","sun","arcade","suite"])
    d.rectangle((cx-11,lintel-2,cx+10,dy-1),fill="#3d3d4e",outline=POST)
    for px in (cx-13,cx+10):
        d.rectangle((px,lintel-1,px+2,dy-1),fill=BEAM,outline=POST)
        d.line((px+1,lintel+1,px+1,dy-3),fill=SILL if timber else IVORY)
        d.line((px,dy-3,px+2,dy-3),fill="#8d7054")
    d.polygon([(cx-16,lintel-2),(cx-12,lintel-7),(cx+11,lintel-7),(cx+15,lintel-2),
               (cx+15,lintel),(cx-16,lintel)],fill=tile,outline=ink)
    d.line((cx-14,lintel-2,cx+13,lintel-2),fill=ridge)
    if style in ["sun","fans","bloom","isle","club","suite"]:
        for x in range(cx-13,cx+12,6):
            d.line((x+1,lintel-6,x,lintel-2),fill=IVORY,width=3)
    if style in ("alpine","ranch","lodge","club"):
        d.rectangle((cx-6,lintel-10,cx+5,lintel-4),fill=POST,outline=EDGE)
        d.line((cx-4,lintel-8,cx+3,lintel-8),fill=GOLD)
        d.line((cx-3,lintel-6,cx+2,lintel-6),fill=SILL)
    if style=="fans":
        d.polygon([(cx,lintel-6),(cx-6,lintel-12),(cx-4,lintel-15),(cx,lintel-13),
            (cx+4,lintel-15),(cx+6,lintel-12)],fill="#ed6475",outline=EDGE)
    for y,c in enumerate((POST,IVORY,"#907361"),dy):
        d.line((cx-12,y,cx+11,y),fill=c)
    return p


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    for name in HOMES.values():
        draw(*name).save(FOLDER/(name[0]+".png"),optimize=True)


if __name__=="__main__":
    create()
