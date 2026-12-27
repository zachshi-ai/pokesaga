"""Sight lines on the approach to city landmarks.

The walkable world stays in its original coordinate frame. Beyond the
edge of that frame a narrow strip of forest/shore continues the scenery.
It can contain eaves and branches but no doors, actors or movement cells.
"""
from PIL import Image
from .tiles import sprite,surface,speckle
from .bungalows import uri
from .alpine import spruce

# Zoom, then (centre x,y, falloff radius x,y, maximum look up in pixels).
# Keep the hero's feet and the next step in frame even at the summit.
OUTLOOK={
    "209":(1.75,[(56,9,11,12,80,1.32)]),
    "fuego_ironworks_outside":(1.6,[(9,12,16,13,110,1.0)]),
    "204":(1.9,[(11,2,9,6,23)]),
    "212":(1.35,[(10.5,0,13,10,83),(22,37,10,8,86)]),
    "206":(1.77,[(14.5,112,9,9,39)]),
    "celestic":(1.95,[(15,4,8,5,31),(2,4,6,5,29),(25,4,6,5,29)]),
    "snowpoint":(1.60,[(14.5,5,8,9,70),(15,31,7,6,27),(1,17,6,5,12),(27,17,6,5,12)]),
    "oreburgh":(1.54,[(49,11,10,8,57),(26,21,8,7,30),(22,11,10,8,43),(55,29,7,7,40)]),
    "pastoria":(1.75,[(34,10,9,7,50),(13,28,8,6,36)]),
    "canalave":(1.78,[(7,28,8,7,39),(7,10,7,8,29)]),
    "jubilife":(1.28,[(15,16,13,10,82),(36,16,11,10,94),(52,20,9,8,55),
                       (21,43,15,15,84),(52,12,9,8,70),(52,32,6,6,16)]),
    "solaceon":(1.88,[(9,6,7,5,28),(22,17,8,5,21)]),
    "floaroma":(1.86,[(20,43,8,7,26)]),
    "eterna":(1.48,[(17,9,11,9,78),(27,37,7,6,40),(24,51,8,7,22),
                     (11,36,6,7,40),(11,48,6,7,40),(50,11,7,7,46)]),
    "hearthome":(1.57,[(31,20,12,9,71),(12,39,7,8,48),(51,26,7,6,29),
                        (11,12,9,9,64),(53,12,9,9,64)]),
    "214":(1.57,[(14.5,5,8,8,55)]),
    "league":(1.25,[(15,15,14,9,89),(10,55,8,6,28),(19,53,7,5,12)]),
    "league_open":(1.25,[(15,15,14,9,89),(10,55,8,6,28),(19,53,7,5,12)]),
    "veilstone":(1.22,[(45,14,16,9,104),(29,28,9,8,61),(12,36,8,7,28),(29,15,7,7,33)]),
    "sunyshore":(1.32,[(54,54,11,9,91),(13,12,8,6,29),(17.5,26,9,7,28)]),
    "battle_frontier":(1.27,[(49,17,16,14,92),(12,38,12,10,82),(84,38,12,10,83),
                              (27,66,13,10,88),(70,66,13,10,86)]),
    "fight":(1.5,[(23,7,8,8,75),(45,8,11,8,36)]),
    "resort":(1.54,[(24,6,9,7,62)]),
    "sandgem":(1.95,[(8,11,7,6,24),(17,11,8,6,24),(27,11,6,6,24)]),
    "twinleaf":(2.,[(9,12,7,4,19),(20,12,7,4,19),(10,22,6,4,19),(20,22,6,4,19)])}
# Left, top, right margins. Extend only the edge that intersects a facade.
BORDERS={"209":(0,80,0),"fuego_ironworks_outside":(0,96,0),"204":(0,64,0),"212":(0,144,0),"206":(0,80,0),"214":(0,48,0),"snowpoint":(32,80,0),"eterna":(0,64,0),"celestic":(0,32,0),
         "resort":(0,32,0),"fight":(0,64,0),"veilstone":(32,0,0),"hearthome":(32,0,32)}


# These paths touch row zero. The player's feet are on the last cell
# but their head would otherwise be outside the camera limits.
CRESTS={"211","215","216","217","great_marsh_1","great_marsh_2",
        "great_marsh_3","great_marsh_4","solaceon"}
REEFS={"220","sunyshore"}
for key in sorted(CRESTS|REEFS):
    OUTLOOK.setdefault(key,(2.,[]))
    BORDERS[key]=(0,48,0)


def woodland(pic,x,y,seed,ice):
    if ice:spruce(pic,x,y,seed%3)
    else:pic.alpha_composite(sprite(uri("yard_maple"+str(seed%3))),(16*x-8,16*y))


def border(p,name):
    left,top,right=BORDERS[name]
    w=p.w*16
    h=p.h*16
    p.art["camera_bounds"]=[-left,-top,w+right,h]
    pages=[]
    def add(im,dx,dy,description):
        file=p.id+"-rim-"+description+".png"
        key="res://assets/street_layers/"+file
        pages.append((file,im,[key,dx,dy]))
    snow=name in ("snowpoint","216","217")
    if top:
        pic=Image.new("RGBA",(w+left+right,top))
        a=left//16
        for y in range(top//16):
            for i in range(pic.width//16):
                x=i-a
                material="snow" if snow else "garden"
                if name=="fight" and x<14:material="sea"
                if name=="resort" and 2<=x<=4:material="trail"
                if name=="eterna":material="bank"
                pic.paste(surface(material,speckle(i,y,p.salt)%8),(i*16,y*16))
        for y in range(-2,top//16-1,2):
            for i in range(-1+(y%4)//2,pic.width//16,2):
                x=i-a
                if name=="fight" and x<14:continue
                if name=="resort" and 0<=x<=4:continue
                if name=="eterna" and x not in range(6,25):continue
                woodland(pic,i,y,speckle(i,y,p.salt),snow)
        if name in CRESTS:crest(pic,p,name)
        if name in REEFS:
            # The eastern half of this shoreline continues beyond the
            # last exit to the north. Continue the enclosing breakwater
            # in the closed view, matching its active neighbour exactly.
            shelf=sprite(uri("horizon_tide"))
            lip=shelf.crop((0,shelf.height-top,shelf.width,shelf.height))
            assert top==48 and w==1024 and left==0
            pic.paste((59,124,185,255),(0,0,w,top))
            for u in range(512,w,lip.width):
                pic.paste(lip,(u,0))
        if name=="206":
            from .switchback import north
            north(pic)
        if name in ("204","212"):top_landmark(pic,name,top)
        add(pic,-left,-top,"north")
    for margin,west in ((left,True),(right,False)):
        if not margin:continue
        pic=Image.new("RGBA",(margin,h))
        for y in range(p.h):
            for x in range(margin//16):
                kind="snow" if snow else "lawn"
                if snow and y==46:kind="snowpath"
                if snow and y>55:kind="icewater"
                pic.paste(surface(kind,speckle(x,y,p.salt)%8),(x*16,y*16))
        for y in range(-1,p.h,2):
            if snow and (y in range(10,20) or y in range(34,47) or y>=53):continue
            woodland(pic,0,y,speckle(2 if west else 4,y,p.salt),snow)
        add(pic,-margin if west else w,0,"west" if west else "east")
    return pages


def frame(p):
    if p.region in ("bw","b2"):
        from .matrix_links import north
        return north(p)
    name=p.id.removeprefix("sinnoh_")
    if name not in OUTLOOK or p.region!="sinnoh":return []
    zoom,views=OUTLOOK[name]
    for _,_,rx,ry,rise,*scale in views:
        assert rx and ry and rise+26<=160/(scale[0] if scale else zoom),(p.id,rise)
    p.art["field_framing"]={"zoom":zoom,"views":views}
    return border(p,name) if name in BORDERS else []

def top_landmark(im,name,top):
    """A gate centre can lie precisely on row zero. Draw the same section
    into the north page and the main field, including the steps."""
    from PIL import ImageDraw
    from .profile import arch,lantern
    if name=="212":
        x=176
        for j in (-1,0):
            for i in range(8,14):
                im.paste(surface("lawn",speckle(i,j,23)%8),(i*16,top+16*j))
        house=sprite(uri("checkpoint"))
        im.alpha_composite(house,(x-40,top-126))
        d=ImageDraw.Draw(im)
        # Low side fences show the limits of the two open cells.
        for l,r in ((118,140),(211,232)):
            d.rectangle((l,top+5,r,top+10),fill="#a87450",outline="#654049")
            d.line((l,top+6,r,top+6),fill="#e3bc79")
            for u in (l+3,r-3):
                d.rectangle((u-2,top+1,u+2,top+13),fill="#95624b",outline="#654049")
                d.line((u-1,top+2,u+1,top+2),fill="#edc784")
        if top:
            lantern(d,x-28,top-12,"slate")
            lantern(d,x+28,top-12,"slate")
    elif name=="204":
        from .outcrops import EARTH,fracture
        from .porches import stones
        palette=["#"+c for c in EARTH]
        d=ImageDraw.Draw(im)
        # A broad face with a slightly higher spur over the opening.
        layer=fracture(EARTH)
        for x in range(109,269):
            h=24-abs(x-184)//5+speckle(x//7,0,31)%3
            if abs(x-184)<36:h+=7
            start=top-h
            end=top+14 if x>=129 and x<241 else top+5
            for y in range(max(0,start),min(end,im.height)):
                i=layer[(y-top+32)%288,x]
                if y>=end-4:i=max(int(i)-1,0)
                d.point((x,y),fill=palette[i])
            d.line((x,end-2,x,end),fill=palette[0])
            d.line((x,start-1,x,start+3),fill=palette[4])
            d.line((x,start-2,x,start-1),fill=palette[6])
            d.point((x,start-3),fill=palette[0])
        arch(im,11,1+top//16,"rose",1)
        if top:
            stones(d,139,top-29,4,(13,-2))
            stones(d,209,top-32,3,(9,3))

def crest(im,p,k):
    """A visible stop above the playable upper bank. Do not turn a dead
    end into an apparent exit, and keep the full hero in the frame."""
    from PIL import ImageDraw
    d=ImageDraw.Draw(im)
    if k=="216":
        from .corners import ridge
        bluff=Image.new("RGBA",(320,320))
        ridge(bluff,"ice")
        for i in range(512,im.width,320):im.paste(bluff,(i,-272))
    if k=="211":
        # The upper reach is a spring cut into the bank. Its mouth is
        # decorative. No climb action is suggested beyond the active map.
        from .outcrops import fracture,EARTH
        palette=["#"+c for c in EARTH]
        slope=fracture(EARTH)
        for x in range(226,365):
            for y in range(48):
                if abs(x-296)<=49-y//2+speckle(y//3,11,12)%6:
                    d.point((x,y),fill=palette[slope[y,x]])
        d.pieslice((270,30,321,61),180,360,fill="#36334a",outline="#49313e",width=2)
        for x in range(272,320):
            j=38+abs(x-295)//8+speckle(x//4,67)%2
            d.line((x,j,x,47),fill="#549fbc")
            d.point((x,j),fill="#7dcad2")
            if x%13<8:d.point((x,j+4),fill="#cbf2eb")
        for x in (268,321):
            d.polygon([(x-6,47),(x-6,40),(x-1,33),(x+5,38),(x+6,47)],
                      fill="#a36e58",outline="#5a3f48")
            d.line((x-5,40,x-1,34,x+4,39),fill="#e8bb85")
    if k.startswith("great_marsh"):
        a=0 if k.endswith(("1","3")) else 512
        for i in range(0,im.width,5):
            n=speckle(i+a,4,83)
            y=43
            for j in range(3):
                x=i+j*2
                h=5+(n//(1+j*4))%10
                d.line((x,y,x+j-1,y-h),fill="#405b42")
                d.line((x-1,y,x+j-2,y-h+2),fill="#8dac4e")
                if (n+j)%6==0:d.line((x+j-1,y-h-2,x+j-1,y-h+1),fill="#ab5938",width=2)
        # Pair of field markers above a shared boardwalk
        if k.endswith(("1","2")):
            for x in range(432-a,704-a,18):
                d.line((x,44,x+18,44),fill="#775047",width=4)
                d.line((x,42,x+18,42),fill="#e3c38e")
                d.rectangle((x-2,38,x+2,47),fill="#9f704d",outline="#573d41")
                d.line((x-1,39,x+1,39),fill="#eed497")
