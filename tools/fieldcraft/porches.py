"""Twinleaf's village green and Sandgem's beach road.

Keep each entrance and both mailboxes at the positions in the local story.
The return guide and the atlas approach share one check-in point at the
north fork. The bedroom, house exit and home spawn are independent of it.
"""
from PIL import Image,ImageDraw
from .bungalows import (FOLDER,uri,EDGE,IVORY,GOLD,SILL,POST,ROOFS,
                        brickwork,hip,window,gable,draw as house)
from .frontage import lamp
from .civic import sliding,glass
from .urban import clinic
from .tiles import speckle
from . import groves
from .plan import read,write_json,ROOT

GUIDE=(18,4)
LANDING=(GUIDE[0]-1,GUIDE[1])
CABINS={
    "player":("alpine",80,80,24,76,"teal"),
    "rival":("ranch",80,80,24,76,"rust"),
    "helper":("bloom",80,80,24,76,"blue"),
    "pine":("park",64,64,24,60,"moss"),
    "cider":("miner",64,64,24,60,"rye"),
    "sail":("coast",64,64,24,60,"aqua")
}


def guide(key,m):
    person,=(n for n in m["npcs"] if n.get("atlas")=="world")
    person.update(at=list(GUIDE),facing="left")
    assert all(not m["physics"]["collision"][y][x] for x,y in (GUIDE,LANDING))


def entrances(changes):
    """Only the regional travel item uses a guide's coordinates. A regular
    door or the player's home spawn can be on the other side of the town.
    Save the same landing in the atlas, map marker and runtime map data."""
    from .plan import FACES,VECTORS
    atlas=read("world_destinations")
    touched=False
    for _,_,_,doc in changes:
        if doc["id"] not in ("sinnoh_twinleaf","kalos_vaniville"):continue
        person,=(n for n in doc["npcs"] if n.get("transit"))
        x,y=person["at"]
        i=FACES.index(person["facing"])
        dx,dy=VECTORS[i]
        at=[x+dx,y+dy]
        for cell in ([x,y],at):
            a,b=cell
            if doc["physics"]["collision"][b][a] or any(w["at"]==cell for w in doc["warps"]):
                raise ValueError((doc["id"],"landing blocked",cell))
        region=atlas["regions"][doc["region"]]
        town=region["hub"]
        assert town["map"]==doc["id"]
        town.update(at=at,npc_at=[x,y],facing=FACES[(i+2)%4])
        marker,=(pin for pin in region["locations"] if pin["map"]==doc["id"])
        marker["at"]=at
        doc["atlas_landing"]=at
        touched=True
    if touched:write_json(ROOT/"content/world_destinations.json",atlas)


def cabin(blueprint):
    kind,w,h,x,y,shade=blueprint
    p=house(*blueprint)
    d=ImageDraw.Draw(p)
    d.rectangle((x-9,y-20,x+8,y-2),fill=POST,outline=EDGE)
    for u in range(x-7,x+9,4):
        d.line((u,y-18,u,y-4),fill=SILL,width=2)
        d.point((u,y-4),fill=IVORY)
    glass(d,x-7,y-19,14,9,lit=kind in ("alpine","miner"))
    d.rectangle((x+3,y-8,x+5,y-6),fill=GOLD,outline=POST)
    d.point((x+4,y-7),fill=IVORY)
    if w==80:
        lamp(d,x-13,y-12)
        if kind!="ranch":
            d.rectangle((x+11,y-20,x+13,y-14),fill=POST)
            d.polygon([(x+10,y-19),(x+16,y-19),(x+16,y-12),(x+13,y-10),(x+10,y-12)],
                      fill="#e46d58" if kind=="alpine" else "#77b59a",outline=EDGE)
            d.line((x+12,y-16,x+14,y-16),fill=IVORY)
    return p


def lab():
    p=Image.new("RGBA",(112,80))
    d=ImageDraw.Draw(p)
    d.rounded_rectangle((1,64,111,79),radius=5,fill=(36,46,65,79))
    brickwork(p,(4,37,107,74),"#edd2a5")
    hip(p,1,14,110,39,ROOFS["teal"],metal=True)
    # A lit observation dome, a weather mast and a public entrance at x=72.
    for u in (11,36,91):
        glass(d,u,50,18 if u!=91 else 12,14)
        d.line((u-2,66,u+14,66),fill=POST)
    d.line((99,3,99,24),fill=EDGE,width=2)
    d.line((94,7,103,7),fill=EDGE)
    d.line((95,6,102,6),fill=IVORY)
    d.rectangle((97,1,100,4),fill="#dd6c54",outline=EDGE)
    d.ellipse((11,2,46,37),fill="#6396aa",outline=EDGE)
    d.arc((13,4,44,35),190,340,fill="#e6eee6",width=2)
    d.arc((19,5,37,34),180,355,fill="#a4d6e0")
    d.arc((24,5,33,34),180,355,fill="#466280")
    d.rectangle((10,19,47,26),fill="#66848e",outline=EDGE)
    d.line((11,20,46,20),fill=IVORY)
    for i in range(13,46,4):d.point((i,24),fill="#abcad0")
    d.polygon([(12,27),(45,27),(51,36),(8,36)],fill=ROOFS["teal"][1])
    for u in (60,80):
        d.rectangle((u,41,u+4,75),fill=SILL,outline=POST)
        d.line((u+1,42,u+1,72),fill=IVORY)
    gable(p,72,43,18,ROOFS["blue"])
    p.alpha_composite(sliding(20,26),(62,50))
    for x in (58,86): lamp(d,x,52)
    return p


def maple(tone):
    """Staggered leaf masses on a two-cell woodland footprint."""
    colors=[
        ("#334e3a","#337046","#528d4c","#78ae52","#9dd568","#cfed7c"),
        ("#2e4c42","#2c6a52","#379262","#53af69","#81ca77","#b5e780"),
        ("#31473a","#3c6a43","#5d9541","#8db842","#b8db5c","#f3ec87")
    ][tone]
    ink,shade,lo,mid,leaf,top=colors
    p=Image.new("RGBA",(32,48))
    d=ImageDraw.Draw(p)
    d.ellipse((0,37,31,47),fill=(44,70,65,100))
    d.rectangle((11,27,20,45),fill="#715745",outline=ink)
    d.line((12,34,13,43,10,45),fill="#a48053",width=2)
    d.line((17,36,16,44),fill=ink)
    d.polygon([(6,43),(9,36),(24,34),(26,42),(19,39),(15,42),(12,40)],fill=shade,outline=ink)
    r=speckle(3,tone,117)
    def clump(cx,y,w,h,c1,c2,c3):
        d.ellipse((cx-w,y-h,cx+w,y+h),fill=c1,outline=ink)
        d.ellipse((cx-w+1,y-h+1,cx+w-2,y+1),fill=c2)
        for dx,dy in [(-w+1,2),(-w+2,-2),(0,3),(-2,-h+3),(w-2,0),(1,-1)]:
            u,v=cx+dx,y+dy
            d.line((u-2,v,u,v-2,u+2,v),fill=c3 if dx<2 else c2)
            d.line((u-1,v+1,u,v,u+1,v+1),fill=c1)
    for x,y in [(8,33),(23,34),(14,35)]:
        clump(x,y,7,6,shade,lo,mid)
    for x,y in [(7,27),(23,26),(14,29)]:
        clump(x,y,7,7,lo,mid,leaf)
    clump(11,21,8,7,mid,leaf,top)
    clump(21,21,6,7,lo,mid,leaf)
    clump(16+(r%3)-1,16+tone,7,7,mid,leaf,top)
    return p


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    def save(k,p):p.save(FOLDER/("yard_"+k+".png"),optimize=True)
    for k,blueprint in CABINS.items(): save(k,cabin(blueprint))
    save("lab",lab())
    save("privet",topiary(False))
    save("juniper",topiary(True))
    p=Image.new("RGBA",(64,64))
    care=clinic(64,64)
    # The door in this town sits on the left side of the service building.
    p.alpha_composite(care)
    d=ImageDraw.Draw(p)
    d.rectangle((8,36,56,61),fill="#bad5d4",outline="#496280")
    glass(d,39,41,15,13)
    p.alpha_composite(sliding(18,22),(15,40))
    for x in (11,36):lamp(d,x,45)
    save("clinic",p)
    for i in range(3):save("maple%d"%i,maple(i))
    groves.create()


def village(p):
    """Substitute props in place, without a second copy of the old house."""
    rows=[]
    for n,x,y,a in p.props:
        k=n.split("/")[-1].split(".")[0]
        style=None
        if n.startswith("res://assets/platinum_native/streets/"):
            if k=="cottage":style="sail" if p.id.endswith("sandgem") else "pine" if y<15 else "cider"
            else:style=k
        if n=="lab":style="lab"
        if n=="center":style="clinic"
        if style:n=uri("yard_"+style)
        rows.append([n,x,y,a])
    p.props=rows
    p.art["p"]=rows.copy()


def route_marker(d,x,y):
    # A roofed guide board. The sight line to the guide's face is clear.
    for u in (x-5,x+5):
        d.rectangle((u-1,y-16,u+1,y),fill=SILL,outline=POST)
    d.rectangle((x-9,y-22,x+9,y-7),fill=SILL,outline=EDGE)
    d.rectangle((x-7,y-20,x+7,y-9),fill=IVORY,outline=POST)
    d.polygon([(x-5,y-17),(x-2,y-18),(x+4,y-16),(x+1,y-13),(x-5,y-12)],
              fill="#8ac478")
    d.line((x-4,y-12,x-1,y-15,x+4,y-12),fill="#4898aa")
    d.rectangle((x+2,y-18,x+4,y-16),fill="#df4e42")
    d.polygon([(x-11,y-21),(x-8,y-26),(x+8,y-26),(x+11,y-21)],
              fill=ROOFS["teal"][2],outline=EDGE)
    d.line((x-8,y-24,x+8,y-24),fill=ROOFS["teal"][4])


def stones(d,x,y,n,direction,light="#e6ce9e"):
    dx,dy=direction
    for j in range(n):
        u=x+j*dx+dy*((j%2)*2-1)//4
        v=y+j*dy+dx*((j%2)*2-1)//4
        w=3+j%3
        d.rounded_rectangle((u-w,v-1,u+w,v+2),radius=2,fill="#ad9167")
        d.rounded_rectangle((u-w,v-2,u+w,v+1),radius=2,fill=light)
        d.line((u-w+2,v-2,u+w-1,v-2),fill="#ffedc4")


def roundel(d,x,y):
    # Compass set into the surface beneath the town map, not a raised plinth.
    for r,c in ((21,"#bb9b6d"),(20,IVORY),(18,"#d7ad72"),(16,"#ead29e")):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    for dx,dy in ((1,0),(0,1),(-1,0),(0,-1)):
        d.polygon([(x,y),(x+14*dx,y+14*dy),(x+4*dy,y-4*dx)],fill="#bca978")
        d.polygon([(x,y),(x+14*dx,y+14*dy),(x-4*dy,y+4*dx)],fill="#fff2c7")
    d.ellipse((x-4,y-4,x+4,y+4),fill=GOLD,outline=POST)


def wharf(d,x,y):
    # The water and every surf approach begin south of the boards.
    d.rectangle((x,y,x+46,y+12),fill=POST)
    for a in range(x+1,x+46,6):
        d.rectangle((a,y+1,min(x+45,a+4),y+11),fill="#bc8b58")
        d.line((a,y+1,a,y+10),fill="#f2c58e")
        d.point((a+2,y+3),fill=POST)
        d.point((a+2,y+9),fill=POST)


def pond(p):
    p.paving((0,0,31,31))
    p.hedge("fence",(7,0,10,0),(21,0,24,0))
    p.hedge("hedge",(6,0,6,2),(25,0,25,2))
    def trim(im):
        d=ImageDraw.Draw(im)
        # A small direction marker links the navigator with the map
        # board. The guide stands on the same road as the arriving player.
        for x,y in [(281,75),(292,84),(306,80)]:
            stones(d,x,y,2,(5,1))
        route_marker(d,20*16+9,62)
        roundel(d,264,232)
        for x,y in [(9,12),(20,12),(10,22),(20,22)]:
            stones(d,x*16+8,y*16+9,3,(0,7))
        for x in (8,23):
            u=x*16+8
            d.rectangle((u-8,50,u+7,61),fill=SILL,outline=POST)
            d.line((u-7,52,u+5,52),fill=IVORY)
            d.line((u-6,60,u+6,52),fill=POST)
            d.line((u-6,53,u+6,60),fill=POST)
        # A straight coping follows the first legal water tile, with only a
        # few reeds at the bank. The hidden keystone stays on the west lip.
        x0,x1=12*16,20*16-1
        for x in (x0,x1):
            for y in range(432,512,10):
                u=x-4
                d.rounded_rectangle((u,y,u+8,y+9),radius=2,fill="#a59678",outline="#576961")
                d.line((u+1,y+1,u+6,y+1),fill="#d6cba2")
        for x in range(x0,x1,9):
            d.rounded_rectangle((x,428,x+8,434),2,fill="#8b8868",outline="#56735c")
            d.line((x+1,429,x+7,429),fill="#e2dbb7")
        for x in (x0+9,x0+17,x1-10):
            d.line((x-3,420,x,432,x+2,419),fill="#448256",width=2)
            d.line((x,432,x-1,421),fill="#b8d65d")
        wharf(d,232,417)
        for u,v in [(208,458),(225,448),(294,482),(301,475),(286,489)]:
            d.ellipse((u-5,v-3,u+4,v+2),fill="#468356",outline="#336c58")
            d.arc((u-4,v-2,u+3,v+1),150,310,fill="#aed45e")
            d.line((u,v,u+4,v+1),fill="#47a0b6")
        for x,y in ((211,462),(282,490)):
            d.point((x,y),fill=IVORY)
    p.depth.append(trim)


def seafront(p):
    p.paving((0,0,31,31))
    # The old centre left two rows of truly blocked, apparently empty
    # grass behind the shop. Tuck the nursery into that plot.
    for x in (11,13,15,17,19):
        p.ornament(uri("yard_maple"+str(x%3)),x,7,offset=[24,48])
    p.hedge("hedge",(11,8,15,8),(26,26,29,26))
    p.hedge("white",(6,27,19,27))
    def decor(im):
        # A single continuous wash from the town road into the pale shoal.
        # Start on sand-coloured pixels only. Keep flower borders and grass.
        import numpy as np
        pixels=np.array(im)
        yy,xx=np.indices((im.height,im.width))
        approach=((p.road=="trail")|(p.land=="sand"))[yy//16,xx//16]
        sand=approach&(pixels[:,:,0]>pixels[:,:,1])&(pixels[:,:,1]>160)&(pixels[:,:,2]>100)
        wash=np.minimum(np.clip((yy-229)/176,0,1),np.clip((xx-237)/133,0,1))
        coat=np.floor(wash[:,:,None]*np.array([4,16,34]))
        pixels[sand,:3]=np.minimum(255,pixels[sand,:3]+coat[sand])
        im.paste(Image.fromarray(pixels))
        d=ImageDraw.Draw(im)
        stones(d,122,380,5,(8,0))
        stones(d,263,377,4,(8,0))
        # The beach path peters out in the sand, with shell fragments at
        # its edges. No hard block or barrier at the Route 219 boundary.
        for x,y in [(285,410),(425,365),(406,392),(347,466),(460,384),(324,420)]:
            d.arc((x-3,y-2,x+3,y+3),175,329,fill="#dca977",width=2)
            d.line((x-2,y,x+2,y),fill="#fff2ca")
    p.depth.append(decor)


FIR="res://assets/galar/landmarks/snow_fir.png"
DRIFT="res://assets/switch_fields/props/snowtree.png"
SHORT=uri("yard_privet")
SINGLE=uri("yard_juniper")
MAPLES=tuple(uri("yard_maple"+str(i)) for i in range(3))
TREES={"tree",FIR,DRIFT,SHORT,SINGLE,*MAPLES,*groves.SPECIES.values()}


def topiary(solo):
    p=Image.new("RGBA",(16 if solo else 32,24))
    d=ImageDraw.Draw(p)
    d.ellipse((1,17,p.width-1,23),fill=(25,63,46,84))
    for x in ([8] if solo else [8,24]):
        d.rectangle((x-2,11,x+1,21),fill=SILL,outline=POST)
        d.ellipse((x-8,4,x+7,18),fill="#387643",outline="#34553e")
        d.ellipse((x-7,3,x+6,14),fill="#6da943",outline="#38593e")
        d.ellipse((x-5,4,x+3,10),fill="#9cc957")
        for dx,dy in [(-5,7),(0,9),(-2,13),(4,11),(3,15)]:
            d.line((x+dx-2,dy,x+dx,dy-2,x+dx+1,dy),fill="#d2ec7c" if dy<11 else "#88be53")
            d.point((x+dx,dy+1),fill="#41774d")
    return p


def woodland(p,n,x,y,snow):
    """Register the crown to the blocked pair. Native scenes use the
    second column of the pair as their origin. Only some narrow strips
    are planted in the opposite direction. Do not obscure the footpath
    behind a single row or let the edge of the trunk hang in the water.
    """
    from .tiles import sprite
    def ground(i,j):
        return 0<=i<p.w and 0<=j<p.h and p.fixed[j,i] and not p.wet[j,i]
    if not ground(x,y):raise ValueError((p.id,"tree without a base",x,y))
    w=ground(x-1,y)
    e=ground(x+1,y)
    old=w and ground(x-1,y-1) and ground(x,y-1)
    east=e and ground(x+1,y-1) and ground(x,y-1)
    if not (w or e) or (p.id=="sinnoh_eterna" and (x,y)==(28,46)):
        return [SINGLE,x,y,[8,24]]
    left=old or (not east and w)
    if not old and not east:
        if p.id=="sinnoh_eterna" and y in (44,46) and e:left=False
        if p.id=="sinnoh_battle_frontier" and y==15 and x<50 and e:left=False
        n=SHORT
    else:
        n=groves.grove(p,x,y,snow or n in (FIR,DRIFT) or n in groves.WINTER,MAPLES,DRIFT,FIR)
    tree=sprite(n)
    # Small crown differences dissolve horizontal seams without moving
    # the feet outside their support cells or covering a northern path.
    lift=0
    if n not in (SHORT,SINGLE) and ground(x,y-2) and ground(x-1 if left else x+1,y-2):
        lift=speckle(x,y,p.salt+71)%5
    return [n,x,y,[tree.width//2+(8 if left else -8),tree.height+lift]]


def roots(p):
    from .tiles import sprite
    sites=set()
    for n,x,y,(ax,ay) in p.props:
        if n not in TREES:continue
        # Use the full bottom width. A shifted tree can have a legitimate
        # centre and still plant one side of its trunk on the next path.
        first=x+(8-ax)//16
        last=x+(8-ax+sprite(n).width-1)//16
        for i in range(first,last+1):
            if (i,y) in sites or not p.inside((i,y)) or not p.fixed[y,i] or p.wet[y,i]:
                p.problems.append(("tree base",n,i,y))
            sites.add((i,y))
    return len(sites)
