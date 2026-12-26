"""Street-facing structures fitted to the doorway, landing and depth in the project."""
from PIL import Image,ImageDraw
from .bungalows import (FOLDER,EDGE,IVORY,ROOFS,BEAM,POST,SILL,GOLD,brickwork,
                        chimney,window,hip,gable,draw as house)

# Names include orientation. A door looking north must meet the steps on
# the roof side of the same sprite, 96 pixels above the southern footing.
STYLES={
    "4dcc1cd2":("crossing",128,121),
    "06492a1f":("checkpoint",80,148),
    "9a284474":("reserve",102,164),
    "0434d0f7":("flats",62,138),
    "4635cdc7":("foundry",81,126),
    "82e23f94":("press",60,142),
    "a98926f9":("office",75,121),
    "c74730fc":("shipwright",66,82),
    "1f473aa1":("stores",63,91),
    "c8e9848c":("loft",73,117),
}


def lamp(d,x,y):
    d.line((x,y-6,x,y+4),fill=EDGE,width=2)
    d.rectangle((x-3,y-3,x+3,y+3),fill="#cf8a46",outline=EDGE)
    d.rectangle((x-2,y-2,x+1,y+1),fill="#fff4b8")
    d.line((x-3,y-3,x+3,y-3),fill=POST)
    d.line((x-2,y-4,x+2,y-4),fill=SILL)
    d.point((x+1,y),fill=GOLD)


def watch(p,cx,y,roof):
    d=ImageDraw.Draw(p)
    d.ellipse((cx-8,y-8,cx+8,y+8),fill=POST,outline=EDGE)
    d.ellipse((cx-7,y-7,cx+7,y+7),fill=IVORY,outline=GOLD)
    for a,b in ((0,6),(0,-6),(-6,0),(6,0)):
        d.point((cx+a,y+b),fill=POST)
    d.line((cx-3,y-3,cx,y,cx+4,y-4),fill=roof[0])
    d.point((cx,y),fill=BEAM)


def crossing(w,h):
    """East/west gatehouse with open stairs right on the two legal edge cells."""
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    roof=ROOFS["blue"]
    cx=w//2
    # Native horizontal thresholds cover y=66..97. Inner shadow and coping
    # stop within the existing base, so the entrance is still visible.
    for flip in [False,True]:
        def u(i):return w-1-i if flip else i
        def slab(a,b,l,r,t):
            d.rectangle((min(u(a),u(b)),l,max(u(a),u(b)),r),fill=t)
        slab(0,27,60,102,EDGE)
        slab(0,27,62,100,"#a89785")
        slab(0,27,65,97,"#544a54")
        for i in range(0,22,5):
            for j,c in enumerate(["#8c817d","#e8dbbd","#d8c7a9","#c3b196","#93827c"]):
                d.line((u(i+j),66,u(i+j),96),fill=c)
        for y in [61,99]:
            slab(0,24,y,y+2,"#8f6750")
            d.line((u(0),y,u(24),y),fill="#f3c876")
        slab(14,25,58,103,"#4a3941")
        slab(17,25,65,96,"#292e41")
        slab(13,14,63,98,"#8b6046")
        lamp(d,u(11),59)
    brickwork(p,(20,41,w-21,h-3),"#efd7a5")
    for x in [21,43,81,103]:
        d.rectangle((x,56,x+3,113),fill="#b49064",outline=POST)
        d.line((x+1,56,x+1,111),fill="#f8d798")
    hip(p,15,9,w-16,59,roof)
    gable(p,cx,60,22,roof,height=23)
    watch(p,cx,55,roof)
    for x in [28,51,67,88]:
        window(p,x,71,11,14,flowers=x in (28,88))
    d.rectangle((21,94,w-22,98),outline=POST,fill=BEAM)
    d.line((22,95,w-23,95),fill="#fce0a7")
    for x in range(26,103,9):
        d.rectangle((x,102,x+5,108),fill="#708fa3",outline=EDGE)
        d.point((x+2,104),fill="#c6e6da")
    return p


def checkpoint(w,h,park,back):
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    roof=ROOFS["rust" if park else "blue"]
    x=48 if park else 40
    foot=h-20
    lintel=foot-36
    brickwork(p,(5,50,w-6,h-5),"#efd7a5")
    for px in (7,w-13):
        d.rectangle((px,52,px+5,h-10),fill=BEAM,outline=POST)
        d.line((px+1,55,px+1,h-13),fill=SILL,width=2)
    if back:
        # The path enters from behind. Leave the top landing open.
        d.rectangle((x-19,31,x+19,58),fill="#6c5a50",outline=EDGE)
        for j in range(34,58,4):
            d.line((x-16,j,x+16,j),fill=IVORY)
            d.line((x-16,j+1,x+16,j+1),fill="#b6aea1",width=2)
        d.rectangle((x-17,50,x+17,60),fill="#302f46")
        lamp(d,x-17,35)
        lamp(d,x+17,35)
        hip(p,2,58,w-3,86,roof)
        for u in range(16,w-20,18):window(p,u,101,12,15,flowers=True)
        return p
    hip(p,1,10,w-2,lintel-8,roof)
    gable(p,x,lintel-6,24,roof,height=24)
    if park:
        for dx,dy,c in [(-6,-16,"#6eb65e"),(7,-16,"#458763"),(0,-20,"#b6cf5c")]:
            a,b=x+dx,lintel+dy
            d.ellipse((a-5,b-5,a+5,b+5),fill=c,outline="#4d6253")
            d.line((a-3,b-2,a,b-4),fill="#e1ed9e")
            d.line((a,b,x,lintel-9),fill="#4d6253")
    else:watch(p,x,lintel-17,roof)
    d.rectangle((x-19,lintel,x+18,foot+1),fill=POST,outline=EDGE)
    d.rectangle((x-16,lintel+2,x+15,foot-1),fill="#2a334b")
    d.rectangle((x-16,foot-14,x+15,foot),fill="#525366")
    for i in range(foot-7,h,4):
        d.line((x-16,i,x+15,i),fill="#766d73")
        d.line((x-16,i+1,x+15,i+1),fill=IVORY)
        d.line((x-16,i+2,x+15,i+2),fill="#b7ae96",width=2)
    for side in (-1,1):
        lamp(d,x+21*side,lintel+8)
        u=x+side*19
        d.rectangle((u-2,foot-2,u+2,h-1),outline=EDGE,fill=SILL)
        if park:window(p,x+31*side-5,lintel+16,11,15,flowers=True)
        else:
            d.line((u+side*5,foot+1,u+side*11,foot+1),fill="#478668",width=5)
            d.line((u+side*6,foot-2,u+side*10,foot-2),fill="#96bb4d",width=2)
    return p


def tower(style,w,h):
    """Inhabited upper floors. Blind ground floors don't imply a door."""
    p=Image.new("RGBA",(w,h))
    steel=style in ("press","office","foundry")
    roof=ROOFS["slate" if steel else "teal"]
    d=ImageDraw.Draw(p)
    floor=h-5
    cornice=floor-(76 if h>=120 else 55)
    brickwork(p,(3,cornice,w-4,floor),"#e7cdae" if steel else "#efd7a5")
    if style in ("press","office"):
        hip(p,0,10,w-1,cornice-1,roof,metal=True)
        d.rectangle((w-27,17,w-13,31),fill="#b9b1a8",outline=EDGE)
        d.ellipse((w-25,19,w-15,29),fill="#6c7789",outline=EDGE)
        for y in range(21,30,2):d.line((w-24,y,w-16,y),fill="#404965")
    else:
        hip(p,0,11,w-1,cornice-2,roof)
        if style=="foundry":
            chimney(p,11,5)
            for x in range(24,w-15,16):
                window(p,x,21,10,9)
        else:gable(p,w//2,cornice,17,roof)
    for y in range(cornice+9,floor-21,22):
        for x in range(10,w-17,17):window(p,x,y,10,10,flowers=not steel and x%2==0)
        d.rectangle((2,y+14,w-3,y+17),fill=roof[2],outline=roof[0])
        d.line((4,y+15,w-5,y+15),fill=roof[4])
    if style in ["foundry","office"]:
        cx=43 if style=="foundry" else 37
        bottom=123 if style=="foundry" else 117
        d.rectangle((cx-12,bottom-24,cx+11,bottom),outline=EDGE,fill=POST)
        d.rectangle((cx-10,bottom-21,cx+9,bottom),fill="#353853")
        d.line((cx-11,bottom,cx+11,bottom),fill=IVORY,width=2)
        d.rectangle((cx-16,bottom-26,cx+15,bottom-22),outline=EDGE,fill=roof[2])
        d.line((cx-14,bottom-25,cx+13,bottom-25),fill=roof[4])
        window(p,10,floor-17,10,9)
        window(p,w-20,floor-17,10,9)
    else:
        for x in range(11,w-13,16):window(p,x,floor-17,8,8,flowers=True)
    return p


def select(key,rows,x,y):
    name,w,h=STYLES[key]
    if name=="checkpoint" and any(t.get("trigger")=="down" and
            abs(x-t["at"][0])<=1 and y-t["at"][1]==6 for t in rows):name+="_back"
    return name,w,h


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    for name,w,h in STYLES.values():
        path=FOLDER/(name+".png")
        if name=="checkpoint":
            checkpoint(w,h,False,True).save(FOLDER/"checkpoint_back.png")
            out=checkpoint(w,h,False,False)
        elif name=="crossing":out=crossing(w,h)
        elif name=="reserve":out=checkpoint(w,h,True,False)
        elif name=="shipwright":out=house("iron",w,h,25,80,"blue")
        else:out=tower(name,w,h)
        out.save(path,optimize=True)


if __name__=="__main__":
    create()
