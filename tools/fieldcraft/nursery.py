"""Two-cell props and irregular stands of native trees.

A two-tile bed occupies x-1 and x. Keep the centre on the seam between
those cells. Low plants substitute for a canopy beside a door, water,
a posted notice or a standing character. The walkable grid stays fixed.
"""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from .bungalows import FOLDER,uri
from .tiles import BOND,speckle,sprite

FOLIAGE={
    "beech":("395200","398b31","83c562","b4ff83"),
    "juniper":("234c35","2f8043","63ad55","9cdb78"),
    "lime":("40592c","4f9041","94c859","d1e775"),
    "spruce":("2d513b","367953","55a66d","8edd88"),
    "bay":("275136","27865a","57ba6a","98e486"),
    "hazel":("614233","a36134","d78b46","f0c860"),
    "rowan":("604134","ad533a","dc7346","eda954"),
    "rime":("6a859c","94b5c8","cbe0ea","fbffff"),
    "snow":("788ea0","abc1cb","deeff5","ffffff")}


@lru_cache(None)
def crown(kind):
    tree=sprite("tree")
    if kind=="beech":return tree
    data=np.array(tree)
    for dye,replacement in zip(FOLIAGE["beech"],FOLIAGE[kind]):
        mask=np.all(data[:,:,:3]==tuple(bytes.fromhex(dye)),axis=2)
        data[mask,:3]=tuple(bytes.fromhex(replacement))
    return Image.fromarray(data)


def hedge(kind,flower=False):
    ink,mid,light,shine=["#"+s for s in FOLIAGE[kind]]
    im=Image.new("RGBA",(32,16))
    d=ImageDraw.Draw(im)
    d.ellipse((1,8,30,15),fill="#486750")
    d.ellipse((4,10,29,15),fill="#34553f")
    for x in (5,15,25):
        v=6+int(x!=15)*2
        d.ellipse((x-5,v-5,x+6,v+6),fill=mid,outline=ink)
        d.polygon([(x-4,v+1),(x-2,v-4),(x+2,v-5),(x+5,v-2),(x+2,v+1),(x-1,v-1)],fill=light)
        d.line((x-3,v-1,x-2,v-3,x+1,v-4),fill=shine,width=2)
        d.line((x+1,v+4,x+4,v+1),fill=ink)
    for x,y in [(4,8),(11,6),(16,11),(22,6),(29,10)]:
        d.line((x-1,y,x,y+1),fill=light)
        d.point((x-2,y),fill=shine)
    if flower:
        for x,y in [(4,7),(10,6),(17,8),(24,5),(28,9)]:
            d.line((x-2,y,x+2,y),fill="#d35b51",width=3)
            d.line((x-1,y-1,x+1,y-1),fill="#ffc982",width=2)
            d.point((x,y),fill="#fff4bb")
        d.rectangle((1,9,30,15),fill="#ab755a",outline="#644457")
        d.rectangle((0,9,31,11),fill="#edb583",outline="#734854")
        d.line((1,10,30,10),fill="#ffdf9e")
        d.line((2,12,29,12),fill="#d28f63")
        for x in (4,15,26):d.line((x,12,x,14),fill="#734854")
    return im


def pollard(kind,street):
    """A low fork and irregular outline leave the second row visible."""
    ink,mid,light,shine=["#"+s for s in FOLIAGE[kind]]
    im=Image.new("RGBA",(32,31))
    d=ImageDraw.Draw(im)
    d.ellipse((0,21,31,30),fill="#537659")
    if street:
        d.rounded_rectangle((0,21,31,30),radius=2,fill="#ac8a73",outline="#504651")
        d.rectangle((1,23,30,25),fill="#f4d7a4",outline="#835949")
        d.line((2,26,28,26),fill="#d4aa81")
        for x in (4,15,26):d.line((x,26,x,29),fill="#835949")
        d.ellipse((3,19,28,23),fill="#71574b")
    d.polygon([(10,25),(13,20),(9,13),(22,14),(18,21),(21,25)],fill="#814f41",outline="#513b44")
    d.line((14,23,15,19,11,14),fill="#d3a05c",width=2)
    for x,y,w in [(9,13,8),(22,13,8),(15,8,9),(16,15,6)]:
        d.ellipse((x-w,y-w+2,x+w,y+w-1),fill=mid,outline=ink)
        d.arc((x-w+2,y-w+4,x+w-1,y+w-2),25,140,fill=ink,width=2)
        d.ellipse((x-w+2,y-w+3,x+w-4,y+1),fill=light)
        d.line((x-w+3,y-2,x-3,y-w+4,x+1,y-w+4),fill=shine,width=2)
        for i,j in [(-3,0),(0,3),(2,1),(4,0)]:
            d.line((x+i-1,y+j,x+i,y+j+1),fill=light if j else shine)
    return im


def crop_stone(kind,n):
    """Bedded lodes with chips and a fan of refracting prisms. The
    base extends across both solid cells and casts no shadow on a third."""
    colors={
        "garnet":("493849","724956","ab654b","dc9660","ffcf7a","fff1bc"),
        "mica":("373148","604b63","95616a","c58e73","edba8f","ffeec2"),
        "quartz":("383b59","45638a","4a99b1","80c9d7","bce9ee","f4fffd"),
        "amethyst":("483956","60507f","8463ad","b38ccf","ebb7f1","fff2ff"),
        "jade":("31465b","345e6a","4c928b","83cfaf","b3f4cf","fffdd4")}
    line,shade,main,middle,light,white=["#"+a for a in colors[kind]]
    im=Image.new("RGBA",(32,32))
    d=ImageDraw.Draw(im)
    d.ellipse((0,23,31,31),fill="#534950")
    d.ellipse((2,21,28,29),fill=shade,outline=line)
    if kind in ("mica","garnet"):
        for x,y,w,h in ([(12,23,10,18),(23,25,7,11),(7,28,5,6)] if n==0 else
                        [(20,23,9,17),(8,26,7,14),(22,28,5,7)]):
            d.polygon([(x-w,y-3),(x-w+2,y-h+6),(x-3,y-h),(x+4,y-h+2),(x+w,y-6),
                       (x+w-2,y),(x-1,y+1)],fill=main,outline=line)
            d.polygon([(x-w+2,y-4),(x-3,y-h+1),(x+3,y-h+3),(x+1,y-6)],fill=middle)
            d.polygon([(x+1,y-1),(x+6,y-h+7),(x+w-1,y-4),(x+w-2,y-1)],fill=shade)
            d.line((x-w+3,y-h+6,x-3,y-h+1,x+2,y-h+2),fill=light)
            d.line((x-3,y-2,x,y-5,x+3,y-5,x+5,y-9),fill=shade,width=2)
            d.line((x-2,y-2,x,y-4,x+3,y-4,x+5,y-8),fill=light)
            d.point((x+1,y-4),fill=white)
    else:
        for x,y,tilt,h,r in ((17,24,2-4*n,23,6),(9,26,-4,13+5*n,4),(23,26,3,17-4*n,4),(15,29,2,10,3)):
            t=x+tilt
            d.polygon([(x-r,y-1),(t-r,y-h+r),(t,y-h),(t+r,y-h+r),(x+r,y-2),(x,y+1)],
                      fill=shade,outline=line)
            d.polygon([(t-r+1,y-h+r),(t,y-h+1),(t+r-1,y-h+r),(t,y-h+r+3)],fill=light)
            d.polygon([(t-r+1,y-h+r),(t,y-h+r+3),(x,y),(x-r+1,y-2)],fill=middle)
            d.line((t,y-h+2,t+r-2,y-h+r),fill=white,width=2)
            d.line((x-r+1,y-4,t-r+1,y-h+r+1),fill=light,width=2)
            d.line((t+2,y-h+r+2,x+2,y-3),fill=main)
    for x,v in ((2,26),(10,28),(26,27),(20,29)):
        d.line((x-1,v,x+2,v-1),fill=light)
        d.point((x+2,v),fill=main)
    return im


def create():
    def save(key,img):img.save(FOLDER/(key+".png"),optimize=True)
    for k in FOLIAGE:
        if k!="beech":save("copse_"+k,crown(k))
    for k in ("beech","bay","hazel","rime"):
        save("bed_"+k,hedge(k))
        save("fork_"+k,pollard(k,False))
    save("street_roses",hedge("beech",True))
    save("park_linden",pollard("juniper",True))
    for k in ("garnet","mica","quartz","amethyst","jade"):
        for n in range(2):save("lode_"+k+str(n),crop_stone(k,n))


def palette(p,x,y,ice=False):
    key=p.id[6:]
    if ice:return ("snow","snow","rime")
    if key in {"15","16","laverre","dendemille","zone_155"}:
        return ("hazel","lime","beech","rowan","lime")
    if key in {"8","12","19","azure","coumarine","coumarine_hill","shalour","cyllage","ambrette"}:
        return ("bay","beech","juniper","bay")
    if key in {"14","forest","20","village","zone_323"}:
        return ("spruce","beech","juniper","beech","spruce")
    return ("beech","beech","juniper","beech","lime")


def align(p):
    """Retain all support masks and the stepping order. Where possible,
    a crossing glimpse through the trees is as broad as the footpath."""
    from .plan import cells,footprint
    for row in getattr(p,"paired_props",[]):
        ref,x,y,anchor=row
        name=ref.split("/")[-1].removesuffix(".png")
        n=speckle(x,y,p.salt)
        anchor[0]+=8
        if name in ("crystal","ore"):
            mineral=("mica" if n%5==1 else "garnet") if name=="ore" else (
                "amethyst" if p.id in ("kalos_unknown_dungeon","kalos_zone_326") else
                "jade" if p.id in ("kalos_terminus_cave","kalos_glitter") else "quartz")
            row[0]=uri("lode_"+mineral+str(n%2))
            anchor[:]=[24,32]
        elif name in ("tree","snowtree","snow_fir"):
            shade=cells(x-1,y-2,x,y-1)
            ice=name!="tree"
            near=shade&(p.reserved|p.ports|p.arrivals)
            water=any(j>=0 and p.wet[j,i] for i,j in shade)
            street=sum(j>=0 and p.dry[j,i] and p.road[j,i]!="" for i,j in shade)
            urban=any(p.road[y,i] in BOND or p.land[y,i] in BOND for i in (x-1,x))
            tones=palette(p,x,y,ice)
            if near or water or street>=3:
                bed="rime" if ice else "hazel" if "hazel"in tones else "bay" if "bay"in tones else "beech"
                tight=near or water or any(p.road[y-1,i] in BOND and not urban for i in (x-1,x))
                if tight:
                    row[0]=uri("street_roses" if not ice and not water and urban else "bed_"+bed)
                    anchor[:]=[24,16]
                else:
                    row[0]=uri("park_linden" if urban and not ice else "fork_"+bed)
                    anchor[:]=[24,31]
            elif not ice:
                k=stand(p,x,y)
                if p.id.startswith("kalos_lumiose"):k="juniper"
                if k!="beech":row[0]=uri("copse_"+k)
        # Some fixtures stand in front of other details. Keep their
        # post-adjustment silhouettes out of the next planting mask.
        l,t,r,b=footprint(row)
        p.cover.update(cells(l,t,r,b))



def stand(p,x,y,ice=False):
    """A few tree species per slope. Stagger the edges of the stands,
    leaving broken silhouettes here and there along the verge."""
    tones=palette(p,x,y,ice)
    n=speckle(x,y,p.salt)
    if hasattr(p,"glades"):
        u,v,k=min(p.glades,key=lambda pt:(pt[0]-x)**2+(pt[1]-y)**2)
        if (u-x)**2+(v-y)**2 < 114+n%67 and n%5:return k
    a=(x+n%3)//6
    b=(y+n//3%3)//5
    pick=speckle(a,b,p.salt)
    return tones[pick%len(tones)]


@lru_cache(None)
def undergrowth(kind,v):
    """Wild low branches and ferns grow to the forest edge. The clipped
    hedge is reserved for gardens, not drawn around every hillside."""
    ink,mid,light,shine=["#"+s for s in FOLIAGE[kind]]
    im=Image.new("RGBA",(16,16))
    pen=ImageDraw.Draw(im)
    pen.ellipse((0,7,15,15),fill=ink)
    for x,y,r in ((4,6+(v&1),5),(11,6+((v>>1)&1),5),(7+(v//4)%3,10,5)):
        pen.ellipse((x-r,y-r,x+r,y+r),fill=mid,outline=ink)
        pen.polygon([(x-r+1,y),(x-2,y-4),(x+2,y-4),(x+4,y-1),
                     (x+2,y-2),(x+1,y+1),(x-2,y-1)],fill=light)
        pen.line((x-3,y-2,x-1,y-4,x+1,y-4),fill=shine)
        pen.line((x-1,y+2,x+2,y+1),fill=light)
    if v in (1,4) and kind not in ("rime","snow"):
        for x,y in ((4,6),(10,9),(7,12)):
            pen.line((x-1,y+1,x+1,y+1),fill=ink)
            pen.line((x-1,y,x+1,y),fill="#ebb464" if v==4 else "#8b93cb")
            pen.point((x,y-1),fill="#ffe9b3" if v==4 else "#ded6ff")
    return im
