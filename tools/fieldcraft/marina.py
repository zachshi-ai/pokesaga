"""Dock furniture and vessels fitted to the real moorings, swimmers
and blocked water. Preserve the sailors and their boarding scripts."""
from PIL import Image,ImageDraw
from .bungalows import FOLDER,uri,IVORY,GOLD,POST,SILL,EDGE,ROOFS,hip
from .civic import glass
from .spires import vane
from .tiles import speckle,surface
from .porches import route_marker

PAPER="#fbedd4"
MASK="#37475f"
FOAM="#98dae5"
WAKE="#5086b2"
MODELS={
    "2a60d16f":("lagoon",73,92),"3e0e79e6":("outdoor",64,83),
    "43b33e0b":("launch",137,64),"c55c7a5d":("tug",150,73),
    "05f2a6be":("sloop",62,149),"a25dccb2":("cargo",48,68),
    "bf14306e":("packed",48,47),"6944ccc7":("trawler",121,143),
    "c6d17cbc":("antenna",58,150),"d2778c35":("coldstore",33,60)
}
# The bitmap includes a wake, with a separate gunwale. Recentre it on
# the blocked cells. Check the hull in game coordinates at build time.
SLIPS={
    ("pastoria",52,41):("blue",[72,80]),
    ("pastoria",52,44):("teal",[72,80]),
    ("fight",9,14):("blue",[40,80]),
    ("fight",11,17):("teal",[56,64]),
    ("fight",8,27):("rust",[72,80]),
    ("fight",10,24):("tug",[40,106]),
    ("snowpoint",5,60):("icebreaker",[40,105])
}


def identify(p,n,x,y,a):
    if not n.startswith("res://assets/platinum_native/scenery/"):return None
    key=n.split("/")[-1][:8]
    if key not in MODELS:return None
    name,w,h=MODELS[key]
    if name in ("launch","tug"):
        name,a=SLIPS[p.id[7:],x,y]
    if name=="lagoon" and x==27:name="bath"
    if name=="lagoon":a=[40,88]
    if name=="outdoor":a=[40,67]
    if name=="coldstore":a=[24,61]
    if name=="cargo":
        name=["cargo","supply","freight"][(x//4+y//8)%3]
    return [uri("quay_"+name),x,y,a]


def steamer(p,tone,small=False,cutter=False):
    d=ImageDraw.Draw(p)
    ink,shade,tile,lit,ridge=ROOFS[tone]
    w=109 if small else 126
    y=p.height-10
    for row in range(2):
        for x in range(3+row*6,w-12-row*4,8):
            q=speckle(x,row,w)
            v=y+3+row*2
            d.line((x+1,v,x+6,v),fill=[WAKE,FOAM,"#cdedf1"][q%3])
            if q%5==0:d.point((x+5,v-1),fill=PAPER)
    d.polygon([(4,y-17),(w-37,y-17),(w-29,y-21),(w,y-21),
               (w-6,y-10),(w-19,y),(w-28,y+2),(16,y+2),(8,y-2)],
              fill=tile,outline=MASK)
    d.line((5,y-15,w-30,y-15,w-21,y-19,w-2,y-19),fill=PAPER,width=3)
    d.line((12,y-2,w-27,y-2,w-15,y-6,w-9,y-11),fill=ink,width=2)
    d.line((14,y-4,w-27,y-4,w-16,y-8),fill=GOLD)
    d.line((22,y,w-28,y),fill=shade)
    for u in range(16,w-21,12):
        d.ellipse((u,y-13,u+5,y-8),fill=MASK,outline=ridge)
        d.line((u+2,y-12,u+3,y-12),fill=PAPER)
    d.polygon([(3,y-18),(9,y-23),(w-32,y-23),(w-21,y-28),(w-5,y-27),(w,y-22),
        (w-31,y-17)],fill="#d39967",outline=MASK)
    l=(49 if small else 35)+(9 if cutter else 0)
    r=w-22
    if cutter:
        for u in (11,24):
            d.rectangle((u,y-31,u+12,y-19),fill=SILL,outline=POST)
            d.line((u+2,y-21,u+10,y-29),fill=IVORY)
            d.line((u+2,y-29,u+10,y-21),fill=POST)
        d.line((10,y-30,23,y-37,39,y-32),fill=ink,width=5)
        d.line((10,y-30,23,y-37,39,y-32),fill=GOLD,width=2)
        d.line((25,y-37,25,y-32),fill=EDGE)
        d.ellipse((23,y-33,27,y-29),outline=ink)
    d.polygon([(l-6,y-19),(l-2,y-36),(r-7,y-36),(r,y-22),(r,y-19)],
              fill=PAPER,outline=MASK)
    glass(d,l+2,y-32,r-l-9,9)
    d.rectangle((l-4,y-(37 if cutter else 38),r-5,y-35),fill=lit,outline=MASK)
    d.line((l-3,y-37,r-7,y-37),fill=ridge)
    if not cutter:
        d.rectangle((l+8,y-43,l+34,y-38),fill=IVORY,outline=MASK)
        d.line((l+11,y-41,l+31,y-41),fill=MASK,width=2)
        d.rectangle((l+5,y-44,l+37,y-43),fill=tile,outline=MASK)
        d.rectangle((l-7,y-41,l+1,y-22),fill=shade,outline=MASK)
        d.rectangle((l-9,y-42,l+3,y-38),fill=tile,outline=MASK)
        d.line((l-6,y-37,l,y-37),fill=IVORY,width=2)
    else:
        # Low retractable derrick. The sailor occupies the next tile up.
        d.line((l,y-36,r-12,y-36),fill=GOLD)
    for u in range(7,w-12,7):
        v=y-20 if u<w-35 else y-23
        d.line((u,v-4,u,v+1),fill=MASK)
        d.line((u,v-5,u+6,v-5),fill=PAPER)
    for x in (15,w-19):
        d.ellipse((x-4,y-22,x+4,y-14),fill="#be574b",outline=MASK)
        d.ellipse((x-2,y-20,x+2,y-16),fill=MASK,outline=IVORY)
    if small:
        for x in (56,66,76):
            d.line((x,y-37,x+7,y-37),fill="#ffffff",width=2)


def parasol(d,x,y,style):
    dark,shade,tile,light,ridge=ROOFS[style]
    d.ellipse((x-10,y+11,x+15,y+23),fill="#378bb0")
    d.line((x,y,x,y+15),fill=POST,width=3)
    d.line((x,y,x,y+15),fill=IVORY)
    for j in range(8):
        d.pieslice((x-14,y-11,x+14,y+11),j*45-23,(j+1)*45-23,
            fill=tile if j%2 else IVORY,outline=dark)
    d.ellipse((x-2,y-2,x+2,y+2),fill=GOLD,outline=POST)


def pool(p,name):
    d=ImageDraw.Draw(p)
    # The shallows have their own parapet. They are not one of the
    # routes where the field script accepts Surf.
    y=1 if name=="outdoor" else 20
    for a,b,color in ((0,0,POST),(1,-2,IVORY),(4,1,"#b98b65"),(6,2,"#37668c"),
                       (7,3,"#458fbf"),(9,5,"#5ab9d4")):
        d.rounded_rectangle((a,y+5+b,63-a,y+68-a),radius=max(4,14-a),fill=color)
    for u,v in ((14,26),(39,21),(26,39),(43,51),(18,55),(34,54)):
        d.line((u,y+v,u+5,y+v,u+6,y+v-1,u+11,y+v-1),fill="#a7e6ed")
        d.point((u+2,y+v+2),fill=IVORY)
    for u in (10,22):
        d.line((u,y+19,u,y+7,u+2,y+5,u+3,y+6,u+3,y+12),fill=MASK,width=3)
        d.line((u,y+17,u,y+7,u+2,y+5),fill=PAPER)
    d.line((11,y+15,21,y+15),fill=IVORY,width=2)
    if name=="bath":parasol(d,47,29,"teal")
    else:parasol(d,47,15 if name=="outdoor" else 30,"rust" if name=="lagoon" else "blue")


def sloop(p):
    d=ImageDraw.Draw(p)
    # Viewed from the stern. Both moon islands use the same channel.
    for x in (2,5,54,57):
        for y in (33,49,79,105,118):
            d.line((x,y,x,y+4,x+1,y+8),fill=FOAM if y%3 else PAPER)
    d.polygon([(7,53),(13,35),(30,15),(48,35),(55,53),(54,120),(45,135),(17,135),(8,120)],
              fill="#3e6091",outline=MASK)
    d.polygon([(9,53),(15,35),(30,18),(46,35),(53,53),(51,117),(42,130),(19,130),(10,117)],
              fill=IVORY,outline=FOAM,width=2)
    for y in range(47,118,5):
        d.line((13,y,49,y),fill=SILL,width=4)
        d.line((13,y,49,y),fill=POST)
    d.rectangle((16,51,45,104),fill=PAPER,outline=MASK)
    d.rounded_rectangle((17,47,44,91),radius=8,fill="#74b4d3",outline=MASK)
    glass(d,19,93,24,10)
    d.line((31,57,31,84),fill="#4b82aa",width=6)
    d.line((31,33,31,69),fill=EDGE,width=2)
    vane(d,31,42)
    d.ellipse((23,73,37,86),fill=PAPER,outline=EDGE)
    d.ellipse((25,75,35,84),outline="#c45146",width=3)
    for u in (16,43):
        d.rectangle((u,113,u+4,122),fill=MASK,outline=POST)


def cargo(p,name):
    d=ImageDraw.Draw(p)
    roof=ROOFS[{"cargo":"teal","supply":"blue","freight":"rye","packed":"rust"}[name]]
    ink,shade,tile,lit,ridge=roof
    w,h=p.size
    y=h-5
    d.rounded_rectangle((1,y-31,w-1,y+4),radius=4,fill=(52,52,67,85))
    d.rectangle((2,y-43,w-3,y),fill=tile,outline=ink)
    d.rectangle((4,y-41,w-5,y-16),fill=lit,outline=EDGE)
    for x in range(7,w-4,5):
        d.line((x,y-40,x,y-18),fill=shade,width=2)
        d.line((x+1,y-40,x+1,y-18),fill=ridge)
    d.rectangle((3,y-14,w-4,y-2),fill=shade,outline=ink)
    for x in (7,17,28,38):
        d.line((x,y-13,x,y-3),fill=ink,width=2)
        d.line((x+1,y-13,x+1,y-3),fill=lit)
    d.rectangle((5,y-11,15,y-6),fill=IVORY,outline=EDGE)
    d.line((7,y-9,12,y-9),fill=shade)
    for x in (22,25):d.point((x,y-5),fill=GOLD)
    if name=="packed":
        for u in (3,29):
            d.rounded_rectangle((u,1,u+14,15),radius=4,fill="#f0faf9",outline="#afc9dc")
            d.line((u+1,16,u+12,16),fill="#7292b6")


def trawler(p):
    d=ImageDraw.Draw(p)
    # Crane above a moored fishing vessel under repair on the slip.
    d.rectangle((3,109,88,137),fill="#8896a8",outline=MASK)
    for x in range(5,88,8):d.line((x,110,x,135),fill="#b5c6cb",width=3)
    d.line((5,137,87,137),fill=PAPER,width=2)
    d.rectangle((82,34,96,129),fill="#c38a3c",outline=EDGE)
    for v in range(39,127,11):
        d.line((84,v,94,v+10),fill=POST,width=2)
        d.line((84,v+10,94,v),fill=GOLD)
    d.line((23,48,87,24,111,36),fill=EDGE,width=9)
    d.line((23,48,87,24,111,36),fill="#d4974a",width=6)
    d.line((24,46,86,22,111,34),fill=GOLD,width=2)
    d.rectangle((77,23,98,47),fill=GOLD,outline=POST)
    glass(d,79,26,17,12)
    d.line((32,46,32,64),fill=MASK)
    d.arc((29,61,35,68),0,225,fill=MASK,width=2)
    d.polygon([(4,89),(86,89),(71,112),(19,112)],fill="#bd5648",outline=EDGE)
    d.line((7,91,83,91),fill=IVORY,width=2)
    d.rectangle((20,75,63,88),fill=IVORY,outline=EDGE)
    glass(d,23,77,35,9)
    d.line((17,74,66,74),fill="white",width=3)
    for x in (19,40,65):
        d.ellipse((x-4,89,x+4,97),fill=EDGE,outline=MASK)
        d.ellipse((x-2,91,x+2,95),fill="#c05245")
    for x in (20,59):d.line((x,112,x,123),fill=POST,width=5)


def antenna(p):
    d=ImageDraw.Draw(p)
    # Guy wires stay on the footprint of the dish behind the front fence.
    d.ellipse((10,96,47,115),fill="#6a7490",outline=EDGE)
    d.ellipse((11,92,46,108),fill="#b5ced7",outline=EDGE)
    # Low azimuth mount. The plaza has one open row *behind* the dish,
    # so every opaque pixel fits inside the four-cell deep pedestal.
    d.line((21,86,36,99),fill=EDGE,width=2)
    d.line((36,86,21,99),fill="#65778f",width=2)
    for x in (20,36):d.line((x,83,x,101),fill="#436183",width=3)
    d.ellipse((5,61,52,92),fill="#647fa3",outline=EDGE)
    d.ellipse((4,57,51,86),fill="#d5e8e2",outline=MASK)
    d.ellipse((7,60,48,83),fill="#90afc9",outline=IVORY)
    for x,y in ((7,68),(34,80),(44,66)):
        d.line((x,y,23,57),fill=MASK)
    d.ellipse((19,52,27,60),fill="#e9a850",outline=MASK)
    d.line((21,54,24,54),fill=IVORY)


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    for name,w,h in MODELS.values():
        variants={"lagoon":["lagoon","bath"],"cargo":["cargo","supply","freight"],
                  "coldstore":["coldstore","snowman","sign"],
                  "launch":["blue","teal","rust"],"tug":["tug","icebreaker"]}.get(name,[name])
        for style in variants:
            p=Image.new("RGBA",(w,h))
            if name=="launch":steamer(p,style)
            elif name=="tug":steamer(p,"rust",style=="icebreaker",True)
            elif name in ("lagoon","outdoor"):pool(p,style)
            elif name in ("cargo","packed"):cargo(p,style)
            elif name=="coldstore":
                from .frozen_port import coldstore,marker
                if style=="coldstore":coldstore(p)
                else:
                    p=Image.new("RGBA",(32,32))
                    marker(p,style=="snowman")
            elif name=="sloop":sloop(p)
            elif name=="antenna":antenna(p)
            elif name=="trawler":trawler(p)
            else:raise ValueError(name)
            p.save(FOLDER/("quay_"+style+".png"),optimize=True)


def board(p,cells,message):
    """Attach one piece of text to both ends of an illustrated sign."""
    p.objects[:]=[o for o in p.objects if not (o.get("street_notice") and tuple(o["at"]) in cells)]
    for x,y in sorted(cells):
        if (x,y) in p.guests|p.ports or not p.fixed[y,x] or p.wet[y,x]:
            raise ValueError((p.id,"unanchored notice",x,y))
        if not any(p.inside(pt) and p.dry[pt[1],pt[0]] for pt in ((x,y-1),(x,y+1),(x-1,y),(x+1,y))):
            raise ValueError((p.id,"notice out of reach",x,y))
        if any(o.get("at")==[x,y] for o in p.objects):raise ValueError((p.id,"overlapping notice",x,y))
        p.objects.append(dict(kind="sign",at=[x,y],text=message,baked=True,street_notice=True))
        p.reserved.add((x,y))
    p.data["objects"]=p.objects


def embankment(p,slips=(),*,town=False,ice=False):
    """Water contours use the actual surfing mask. The slip shares its
    water texture with the harbour but is occupied by the vessel itself.
    Rocks retain the old collision, including the channel off Pastoria."""
    import numpy as np
    from scipy import ndimage
    mask=p.wet.copy()
    filled=np.zeros_like(mask)
    for l,t,r,b in slips:
        for j in range(t,b+1):
            for i in range(l,r+1):
                if mask[j,i] or not p.fixed[j,i] or filled[j,i]:
                    raise ValueError((p.id,"slip overlaps lane, water or boat",i,j))
                filled[j,i]=True
    mask|=filled
    region=np.repeat(np.repeat(mask,16,axis=0),16,axis=1)
    gap=ndimage.distance_transform_edt(np.pad(mask,1,mode="edge"))[1:-1,1:-1]
    theme=("#4b91b5","#579dbd","#5aacbe","#78bcc9") if town else (
            ("#4c78a7","#598ebd","#73a5c7","#96cbd9") if ice else
            ("#407bb0","#4c8cc0","#569fc8","#65b0ce"))
    def tide(im):
        from PIL import ImageColor
        paint=np.array(im)
        x,y=np.meshgrid(np.arange(im.width),np.arange(im.height))
        scale=Image.fromarray(gap.astype("float32")).resize(im.size,Image.Resampling.BILINEAR)
        depth=np.asarray(scale)+.13*np.sin((y+np.cos(x/11)*3)/4)+.16*np.cos(x/18+y/13)
        colors=np.asarray([ImageColor.getrgb(c) for c in theme],dtype="uint8")
        i=np.select([depth<1.12,depth<1.9,depth<3.7],[3,2,1],default=0)
        paint[region,:3]=colors[i[region]]
        paint[region,3]=255
        rim=region&~ndimage.binary_erosion(region,border_value=1)
        paint[rim,:3]=(60,109,146)
        im.paste(Image.fromarray(paint))
        d=ImageDraw.Draw(im)
        for j,i in zip(*np.nonzero(mask)):
            i,j=int(i),int(j)
            u,v=i*16,j*16
            seed=speckle(i,j,p.salt)
            if j>0 and not mask[j-1,i]:
                d.line((u,v+1,u+15,v+1),fill="#43879f")
                d.line((u,v+2,u+5,v+2,u+8,v+3,u+15,v+3),fill="#a9dbde")
            if j+1<p.h and not mask[j+1,i]:
                d.line((u,v+14,u+15,v+14),fill="#a0d8df")
            if seed%4!=1:
                a=u+2+seed%4
                b=v+5+seed//5%7
                c="#98d0dd" if seed%2 else "#69b4d0"
                d.line((a,b,a+4,b,a+6,b-1,a+9,b-1),fill=c)
                if seed%9==0:d.line((a,b-1,a+3,b-1),fill="#ddf4ed")
            if town and gap[j,i]<2 and seed%8==3:
                d.ellipse((u+3,v+7,u+12,v+11),fill="#69a16f",outline="#377776")
                d.line((u+4,v+8,u+9,v+8),fill="#94c279")
                d.line((u+8,v+9,u+12,v+10),fill="#65b0ce")
    p.depth.insert(0,tide)


def timber(d,l,t,r,b):
    for y in range(t,b+1,7):
        v=min(y+6,b)
        d.rectangle((l,y,r,v),fill="#b57e57",outline="#805844")
        d.line((l+1,y+1,r-1,y+1),fill="#e2b784")
        u=l+15+speckle(l,y,31)%max(1,r-l-25)
        d.line((u,y+2,u,v),fill="#805844")
        for i in (l+3,u-2,u+2,r-3):
            d.point((i,y+3),fill="#655041")
    for x in (l+1,r-2):
        d.line((x,t,x,b),fill="#835447",width=2)
        d.line((x+1,t+1,x+1,b-1),fill="#e3b681")


def bins(d,x,y):
    d.rectangle((x-8,y-4,x+7,y+4),fill="#91553a",outline=POST)
    for j in range(-6,7,4):
        d.line((x+j,y-3,x+j,y+3),fill=SILL)
        d.ellipse((x+j-1,y-6,x+j+2,y-2),fill="#78a14a",outline="#46694b")
        d.point((x+j,y-5),fill=GOLD if j<0 else "#f27b4b")


def pastoria(p):
    embankment(p,[(48,38,56,43),(48,37,49,37),(50,36,51,37),(50,44,51,55),
                 (46,54,49,55),(40,54,41,55),(42,52,45,53)])
    # One concourse with tree-shaded edges. East and west visitors meet
    # below the sign, in sight of the two-cell observatory entrance.
    p.paving((28,12,36,15),(32,8,37,9),(33,37,37,44))
    p.square("promenade",(31,10,38,14),(34,9,35,10))
    p.square("teak",(32,36,37,38),(35,38,37,44))
    p.verge("lawn",(32,39,34,40))
    p.bed("iris",(32,39,34,39),(34,40,34,41))
    p.bed("iris",(44,14,46,14),(35,19,36,20),(31,20,32,20),
          (22,33,23,34),(32,31,33,31),(22,49,24,49),(3,44,6,45))
    # The four blocked squares in front of the observatory were showing
    # the last few pixels of an unrelated image from the scenery pass.
    board(p,{(i,15) for i in range(30,34)},"大湿地导览图\n往北进观景楼。园内分为六区，木栈道通往各处观察点。\n往西南是宝可梦中心，往东是２１３号道路。")
    def details(im):
        d=ImageDraw.Draw(im)
        for x in (485,536):
            d.rectangle((x,236,x+3,254),fill=SILL,outline=POST)
        d.rectangle((480,229,543,248),fill=POST,outline=EDGE)
        d.rectangle((482,231,541,246),fill="#f1e2b7",outline=SILL)
        for i in range(3):
            for j in range(2):
                x=485+i*13
                y=232+j*7
                d.rectangle((x,y,x+10,y+5),fill="#80b766",outline="#608763")
                d.line((x+2,y+2,x+6,y+2),fill="#bce284")
        d.line((523,234,535,234),fill=POST)
        d.line((524,237,538,237),fill=SILL)
        d.line((524,240,532,240),fill=POST)
        d.line((524,243,537,243),fill=SILL)
        d.polygon([(478,231),(482,225),(541,225),(545,231)],fill="#467c6c",outline=EDGE)
        d.line((482,227,541,227),fill="#8dc388")
        # A tee-shaped pier with a single deck, never grass through boards.
        timber(d,512,576,607,623)
        timber(d,560,624,607,719)
        for x in (513,606):
            for y in (578,620):
                d.rectangle((x-2,y-3,x+2,y+3),fill=POST,outline=EDGE)
                d.ellipse((x-3,y-5,x+3,y),fill=SILL,outline=POST)
        for j in range(638,716,19):
            d.line((604,j,607,j+1),fill=IVORY,width=2)
    p.depth.append(details)


def fountain(d,x,y,ice=False):
    # The 3x3 island limits every raised rim. White foam, not pavement,
    # at the foot of the jets: a swimmer can still circle the whole island.
    rim="#385672" if not ice else "#65869a"
    mid="#6695a0" if not ice else "#9ebcd2"
    spray="#6cbbe7" if not ice else "#88bbe4"
    for r,h,dy,c in [(26,21,5,"#5496b5"),(25,21,3,"#a7dbe3"),(23,20,2,rim),
                     (22,19,1,mid),(22,18,-2,rim),(21,17,-2,PAPER),(19,15,-2,mid),
                     (18,14,-2,rim),(17,13,-2,spray)]:
        d.ellipse((x-r,y+dy-h,x+r,y+dy+h),fill=c)
    for a in [-9,0,9]:
        d.line((x+a,y+16,x+a,y+19),fill=rim)
    for i in range(0,360,60):
        d.arc((x-16,y-15,x+16,y+10),i,i+35,fill=IVORY)
    d.ellipse((x-9,y-8,x+9,y+4),fill=mid,outline=rim)
    d.rectangle((x-4,y-20,x+4,y),fill=PAPER,outline=rim)
    d.line((x+3,y-18,x+3,y-1),fill=mid,width=2)
    d.polygon([(x-12,y-17),(x+12,y-17),(x+6,y-9),(x-6,y-9)],fill="#a4bec0",outline=rim)
    d.ellipse((x-13,y-23,x+13,y-14),fill=IVORY,outline=rim)
    d.ellipse((x-11,y-21,x+11,y-15),fill=spray,outline=mid)
    for sign in (-1,1):
        line=[(x+sign*u,y+v) for u,v in ((2,-28),(6,-33),(9,-31),(11,-26),(12,-21))]
        d.line(line,fill=FOAM,width=3)
        d.line(line,fill="#f7feff")
    d.line((x,y-19,x,y-39),fill=spray,width=6)
    d.line((x-1,y-19,x-1,y-40),fill="#d4f9ff",width=2)
    d.ellipse((x-4,y-43,x+4,y-34),fill="#85ddee",outline="#bdebfa")
    d.line((x-2,y-39,x-1,y-41,x+1,y-41),fill="#ecfeff",width=2)
    for i in [-13,-9,7,12]:
        u=x+i
        v=y-17
        d.line((u,v,u,v+8,u+i//4,v+13),fill="#a3e9ff",width=2)
        d.line((u,v,u,v+5),fill=IVORY)
        d.line((u+i//4-1,v+13,u+i//4+2,v+13),fill=IVORY)


def champion_arch(im,x,y):
    from .civic import portal,star
    from .spires import band,stone,vault
    d=ImageDraw.Draw(im)
    # Doors on x-16..x+15 span both working warp columns. The wide
    # shoulders on either side sit above the last row of collision.
    stone(im,x-47,y-78,x+46,y,"cream")
    for a in (-1,1):
        u=x+a*35
        stone(im,u-11,y-86,u+10,y,"red")
        band(d,u-13,y-89,u+12,ROOFS["blue"])
        vane(d,u-3,y-90,"rust")
        for b in (68,52):
            glass(d,u-6,y-b,12,10,True)
        d.rectangle((u-6,y-34,u+5,y-13),fill=GOLD,outline=POST)
        d.rectangle((u-4,y-33,u+3,y-16),fill="#b64842")
        d.line((u-4,y-25,u,y-20,u+3,y-25),fill=IVORY)
        d.line((u-7,y-34,u+6,y-34),fill=IVORY)
    vault(im,x,y-77,17,28,"blue",True)
    band(d,x-27,y-63,x+26,ROOFS["rust"])
    d.rectangle((x-22,y-58,x+21,y-37),fill="#436687",outline=EDGE)
    for u in range(x-19,x+20,6):
        d.line((u,y-56,u,y-39),fill="#5a85a0",width=2)
    d.ellipse((x-14,y-62,x+14,y-35),fill=GOLD,outline=EDGE)
    d.ellipse((x-12,y-60,x+12,y-37),fill="#af483a",outline=IVORY)
    star(d,x,y-49)
    portal(im,x,y-1,16,28,"rust")


def fight(p):
    p.retire_sheet("6c6e7bd4")
    embankment(p,[(7,11,14,13),(8,15,15,17),(8,20,15,22),(4,24,11,26)])
    # Retain the garden behind the fences. The plots themselves are
    # native berry soil, so leave the fruit scripts and their cells alone.
    p.existing((30,12,35,14))
    board(p,{(19,17)},"对战区港口　← 雪峰市渡轮\n往北穿过货场是２２５号道路。\n沿红砖直行，在两座喷泉间向北走就是对战开拓区。")
    def quay(im):
        from .sinnoh_gardens import palms
        palms(p,im)
        d=ImageDraw.Draw(im)
        for x in (40,53):
            fountain(d,x*16+8,40)
        from .spires import band
        for y in (1,8,16,24,32):
            band(d,704,y,799,ROOFS["blue"])
        champion_arch(im,47*16,126)
        route_marker(d,312,285)
        # The visible quay is the full embarkation deck.
        timber(d,144,288,255,319)
        for x in (151,216,249):
            d.line((x,287,x+4,287),fill=IVORY,width=2)
        # The breakwater stops before the first surfable row.
        for u in range(0,126,20):
            riprap(d,u,134+(u//10)%4)
        for u in range(10,126,24):
            riprap(d,u,146+(u//12)%4)
        for u in range(105,254,23):
            riprap(d,u,458+(u//10)%5)
        for l,r in ((20,31),(17,19)):
            for i in range(l*16+2,r*16,14):
                d.line((i,284,i+7,284),fill=IVORY,width=2)
                d.line((i,321,i+7,321),fill=IVORY,width=2)
        # Two paired stone cuts marking the junction at the centre of
        # the spectator stand. The branch narrows to two cells at the door.
        for u in (45*16+3,49*16-4):
            d.line((u,129,u,284),fill=PAPER,width=2)
            d.line((u-2,129,u-2,284),fill=POST)
        for y in range(135,280,24):
            for u in (45*16+3,49*16-4):
                d.rectangle((u-2,y-2,u+2,y+2),fill=GOLD,outline=POST)
    p.depth.append(quay)


def riprap(d,u,v):
    d.ellipse((u-14,v-9,u+14,v+11),fill="#315e81")
    d.arc((u-17,v-8,u+16,v+13),0,180,fill="#a2dce4",width=2)
    rim=[(u-13,v+4),(u-11,v-6),(u-5,v-11),(u+4,v-10),(u+10,v-5),
         (u+13,v+2),(u+8,v+7),(u+2,v+9),(u-9,v+8)]
    d.polygon(rim,fill="#657281",outline=MASK)
    d.polygon([(u-10,v-5),(u-5,v-10),(u+3,v-9),(u+8,v-4),(u,v),(u-9,v-1)],fill="#a6a797")
    d.line((u-9,v-6,u-5,v-9,u,v-9),fill="#ddd7b9",width=2)
    d.line((u+2,v+8,u+4,v+2,u+9,v-1),fill="#445068",width=2)
    d.point((u-4,v+3),fill="#9eaba1")


def shoals(p):
    def draw(im):
        d=ImageDraw.Draw(im)
        # A natural line of rocks separates a small surf cove from the
        # open sea. The two moored boats fill the middle section.
        for x,y in [(48,37)]+[(50,v)for v in (36,44,46,48,50,52,54)]+[(48,54),(46,54),(40,54),(42,52),(44,52)]:
            last=0 if y==37 else 1
            for i in range(2):
                for j in range(last+1):
                    assert p.fixed[y+j,x+i] and not p.wet[y+j,x+i],(x+i,y+j)
            u=x*16+16
            v=y*16+12
            if last:riprap(d,u,v)
            else:
                d.ellipse((u-12,v-8,u+9,v+1),fill="#738290",outline=MASK)
                d.line((u-8,v-6,u-3,v-7,u+3,v-6),fill="#b9b7a6")
    p.depth.append(draw)


def retaining(p,areas,style="bank"):
    """Retaining wall on blocked cells. Include both the grass cap and
    the south-facing stone, leaving a deliberate opening at every stair."""
    for rect in areas:
        p.paving(rect)
        x,y,r,b=rect
        for j in range(y,b+1):
            for i in range(x,r+1):
                if p.fixed[j,i] and not p.wet[j,i]:p.land[j,i]=style


def estate(p):
    # The west and east landing are connected only by the timber bridge.
    # A narrow back lane leads to the item behind the villa.
    retaining(p,[(11,15,15,23),(12,12,31,19),(29,19,31,31),
                 (11,27,15,31),(16,29,31,31)],"bank")
    p.paving((11,0,31,10),(13,15,31,29),(11,20,13,24))
    p.box("lawn",(19,18,25,19),(16,20,28,21),(15,4,18,7),(25,24,28,27))
    p.bed("iris",(18,4,19,5),(14,7,15,8),(9,8,11,8),(3,27,5,28),(25,27,26,28))
    # West rear walk is reached from the water. The villa wall stays
    # solid under the lane. Never paint a path that ends at the front step.
    p.lane(1,(12,14),(15,14))
    p.lane(1,(13,14),(13,21),(12,21),(12,22))
    p.lane(1,(17,14),(29,14),(29,10))
    p.bed("rose",(29,6,30,9),(29,11,30,12),(16,23,17,23))
    p.hedge("white",(15,17,28,17),(15,18,15,22),(29,18,29,22))
    p.hedge("white",(11,23,15,23),(11,27,15,27),(16,29,28,29),
            (29,23,29,28),(29,16,29,17))
    p.hedge("hedge",(14,15,30,15),(14,16,14,22),(14,23,15,23),(15,27,15,28))
    p.ornament("rock",16,14)
    p.hedge("hedge",(13,12,26,12),(26,7,26,11))
    p.hedge("white",(13,1,13,7),(28,1,28,5))
    def walkway(im):
        d=ImageDraw.Draw(im)
        timber(d,96,207,143,319)
        for x in (97,142):
            for y in (209,249,286,316):
                d.rectangle((x-2,y-5,x+3,y+1),fill=POST,outline=EDGE)
                d.ellipse((x-2,y-7,x+3,y-3),fill=SILL,outline=POST)
                d.point((x,y-6),fill=IVORY)
        # Two pairs of working berry plots flank the portico.
        for x in (16,27):
            d.rounded_rectangle((16*x,338,16*x+31,350),5,fill="#815a44",outline="#604449")
            for i in (4,12,20,28):
                d.line((x*16+i,341,x*16+i-3,347),fill="#aa7150")
        for x in (13,14,15,29,30):
            for y in range(15,30):
                if p.fixed[y,x] and not p.fixed[y-1,x]:
                    d.line((x*16,16*y,x*16+15,y*16),fill="#537250")
        for x,y in ((13,7),(14,22),(22,6),(26,7),(26,10)):
            if p.fixed[y,x]:
                bins(d,x*16+8,y*16+9)
    p.depth.append(walkway)
