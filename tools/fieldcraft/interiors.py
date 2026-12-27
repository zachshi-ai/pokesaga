"""Hand-set Sinnoh rooms. Coordinates refer to the character's feet.
Keep each native return address and every book, PC, counter and stair.
The camera frames the furnished room, not the unused matrix padding.
"""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .native import street,coords
from .tiles import sprite,speckle
from .neighbours import station
from .habitation import INK,DARK,GOLD,PALE,leaf,casement,clock
from .caverns import arrivals


def hall(names,*,survey=None):
    return street("sinnoh",names,"plank","plank",survey=survey)


def indoor(p,*,keep=False,box=None,disjoint=False):
    p.indoor=True
    p.visit=p.dry.copy()
    p.data["street_plan"]=1
    if disjoint:p.data["street_disjoint"]=True
    if not keep:
        # Keep retired model anchors available for rebuilding and
        # inspecting the native layout without drawing a second chair.
        if p.art["p"]:p.art["room_sources"]=p.art["p"]
        p.props.clear()
        p.art["p"]=[]
        p.art.pop("shadow_models",None)
    if box:p.art["camera_bounds"]=list(box)


def aisle(p,*groups):
    for line in groups:p.linking(line)


def light(d,u,v,shade="#3a7778"):
    """Brass reading lamp, a single pixel glints on the shade."""
    d.ellipse((u-3,v+2,u+3,v+4),fill="#b68249",outline="#67434a")
    d.line((u,v+3,u,v-6),fill="#704945",width=2)
    d.line((u,v+2,u,v-4),fill=GOLD)
    d.polygon([(u-4,v-3),(u-2,v-8),(u+2,v-8),(u+4,v-3)],fill=shade,outline=INK)
    d.line((u-1,v-7,u+1,v-7),fill="#8fc1af")
    d.line((u-3,v-3,u+3,v-3),fill=PALE)


def book(d,x,y,color,flat=False):
    d.rectangle((x,y,x+7,y+8),fill="#674448",outline="#50383d")
    d.line((x+1,y+7,x+6,y+7),fill=PALE)
    d.rectangle((x,y,x+7,y+6),fill=color,outline="#5a3841")
    d.line((x+1,y+1,x+1,y+5),fill="#cd9860")
    d.line((x+3,y+2,x+5,y+2),fill=GOLD)
    if flat:d.point((x+4,y+4),fill=PALE)


def open_book(d,u,v):
    for i in (-1,1):
        d.rectangle((min(u,u+i*6),v,max(u,u+i*6),v+7),fill="#854947",outline="#64434a")
        d.rectangle((min(u+i,u+i*5),v,max(u+i,u+i*5),v+5),fill="#ffedc3")
        for y in (1,3):d.line((u+2*i,v+y,u+4*i,v+y),fill="#cca57b")
    d.line((u,v,u,v+5),fill="#b09172")


def balustrade(d,level,body):
    """The treads stop a row short of the front rail. Match the solid
    stair well, including its short dog-leg at the top of the last flight."""
    l,r=(7,10) if level==1 else (5,10) if level==2 else (5,8)
    t=64 if level!=3 else 48
    edge="#5a4041"; wood="#976144"; oak="#c98e5a"
    def guard(left,right,y):
        a=left*16+1;b=right*16+14
        d.rectangle((a,y-6,b,y-1),fill=edge)
        d.line((a+1,y-5,b-1,y-5),fill=oak)
        for x in range(a+3,b-1,6):
            d.rectangle((x,y-14,x+2,y-4),fill=wood,outline=edge)
            d.line((x+1,y-12,x+1,y-6),fill=oak)
        d.rectangle((a,y-16,b,y-12),fill=wood,outline=edge)
        d.line((a+1,y-15,b-1,y-15),fill="#f8ce8c")
        for x in (a+1,b-1):
            d.rectangle((x-2,y-17,x+2,y-2),fill=wood,outline=edge)
            d.line((x-1,y-16,x-1,y-4),fill=oak)
            d.rectangle((x-3,y-20,x+3,y-16),fill=oak,outline=edge)
            d.line((x-1,y-19,x+1,y-19),fill=GOLD)
    # Brass and oak handrails guard only the impassable side. The approach
    # on either side, in particular both arrow mats on 2F, stays clear.
    guard(l,r,t+32)
    if level==3:
        guard(7,8,96)
        light(d,128,80,body)
    elif level==1:
        # Short returns bookcase under the stairs to the left of the entry.
        d.rectangle((l*16,51,l*16+14,77),fill=wood,outline=edge)
        for row in (54,65):
            for x,c in enumerate(("#587292",body,"#ae4c42","#bc9468")):
                d.rectangle((114+x*3,row,115+x*3,row+7),fill=c)
                d.point((114+x*3,row+5),fill=GOLD)
            d.line((113,row+8,125,row+8),fill=oak)
    else:
        for x in (119,135):light(d,x,80,body)


def catalog(key,doc):
    if key=="sinnoh_library":
        for field in ("collision","counter"):doc["physics"][field][10][17]=0
    if key.endswith("library_2f"):
        # Phantom wall left by the wide upstairs stair projection. This
        # is the approach to the last volume in the eastern stack.
        doc["physics"]["collision"][5][20]=0


@hall("library canalave_library_2f canalave_library_3f",survey=catalog)
def reading(p):
    level=1 if p.id=="sinnoh_library" else int(p.id[-2])
    top=20 if level!=3 else 4
    indoor(p,keep=True,box=(6,top-2,346,202))
    if level==1:
        station(p,{"LASS":(5,10)})
        aisle(p,[(11,11),(12,9),(11,4)],[(11,5),(2,5),(1,6),(5,7),(1,10),(6,9)],
                [(11,6),(15,5),(20,5),(19,10),(15,11),(15,9)])
    if level==2:
        station(p,{"HIKER":(5,10)})
        aisle(p,[(4,4),(2,5),(3,6),(5,8),(1,10),(7,10),(9,8),(11,4)],
                [(11,4),(13,4),(20,5),(20,6),(12,8),(13,10),(20,10)])
    if level==3:
        aisle(p,[(4,3),(4,6),(1,9),(5,10),(5,7),(9,8),(10,11),(14,8),(20,10)],
                [(4,4),(4,6),(10,4),(14,3),(17,4),(20,4),(20,6),(15,6)])
    def paint(pic):
        # The house donor, bindings, stairs and numbered landing plates
        # are existing library art. Retain their precise shelf alignment.
        pic.paste(DARK,(0,0,pic.width,pic.height))
        doc,x,y=p.art["scene"]
        pic.alpha_composite(sprite(doc),(x,y))
        d=ImageDraw.Draw(pic)
        brass="#dfb97a";oak="#815441";shadow="#4c3e49"
        body,edge,trim=[("#357274","#2d525b","#78b6a1"),("#446395","#374773","#89aec3"),
                        ("#ac4e4e","#723a45","#e9896c")][level-1]
        balustrade(d,level,body)
        # End walls and fitted panel moulding frame the rows. The
        # directional mats at a landing stay on the actual action tile.
        for x in (9,335):
            d.rectangle((x,top,x+7,195),fill=oak,outline=shadow)
            d.line((x+1,top+1,x+1,193),fill="#c69762")
            for y in range(top+4,189,37):
                d.rectangle((x-1,y,x+8,y+6),fill=oak,outline=shadow)
                d.line((x,y+1,x+7,y+1),fill=brass)
                d.line((x+2,y+3,x+5,y+3),fill="#ac704a")
        d.rectangle((10,191,342,198),fill="#764d46",outline=shadow)
        d.line((11,192,341,192),fill=brass)
        d.line((11,196,341,196),fill="#926345")
        def braid(l,t,r,b):
            d.rectangle((l,t,r,b),fill=body,outline=edge,width=2)
            d.rectangle((l+2,t+2,r-2,b-2),outline=trim)
            for h in (l+4,r-4):
                d.line((h,t+2,h,b-2),fill=edge)
                for j in range(t+7,b-4,10):
                    d.line((h-1,j,h+1,j),fill=brass)
                    d.line((h,j-1,h,j+1),fill=brass)
                    d.point((h,j),fill=PALE)
            for j in range(t+6,b-6,8):
                for i in range(l+8+(j//8%2)*4,r-6,8):d.point((i,j),fill=trim)
        if level==1:
            braid(163,91,204,194)
            d.rectangle((175,191,192,198),fill=body)
            for j in (181,186):d.line((178,j,184,j+3,190,j),fill=PALE,width=2)
            d.line((175,196,192,196),fill=brass)
            # Copper bell at the open end, returns on the other side.
            d.rectangle((207,129,209,189),fill=shadow)
            d.line((208,131,208,186),fill="#c89667")
            d.line((222,143,222,189),fill="#6a4442")
            light(d,215,137,body)
            d.ellipse((213,158,219,163),fill="#9b643f",outline="#6c4642")
            d.line((214,159,216,157,218,159),fill=GOLD,width=2)
            d.point((216,156),fill=PALE)
            book(d,118,177,body)
            book(d,133,165,edge)
            # Open gate for the clerk. Keep the front and west counters.
            pic.paste(pic.crop((288,160,304,176)),(272,160))
            d.rectangle((272,156,287,159),fill=oak,outline=shadow)
            d.line((273,156,286,156),fill=brass)
            d.rectangle((272,176,286,179),fill=oak,outline=shadow)
            d.line((273,177,285,177),fill=brass)
            open_book(d,271,178)
        elif level==2:
            braid(96,110,161,174)
            # Two seats tucked beneath a single long desk. Preserve the
            # scholar's position facing the aisle and the books beyond it.
            for y in (123,164):
                d.line((110,y,146,y),fill=edge)
                d.line((112,y-1,144,y-1),fill=trim)
            light(d,113,147,"#377e76")
            book(d,137,142,"#aa5943",True)
            # A brass inlay in the mat immediately below the reading table.
            for i in (-1,1):
                d.line((128,166,128+i*5,164,128+i*9,164),fill=brass)
                d.line((128,167,128+i*5,165,128+i*9,165),fill=edge)
        else:
            # Three two-seat desks are tucked into the shared carpet.
            braid(32,111,213,179)
            for x in (63,127,191):
                light(d,x-15,146,"#338076")
                d.line((x-11,116,x+11,116),fill=brass)
                d.line((x-10,117,x+10,117),fill=edge)
        # Slim coloured book plates. On the top floor each pair indexes
        # a different text, including the reverse face of the central case.
        for n in p.props:
            name,x,y=n[:3]
            if "/case_" not in name:continue
            size=sprite(name).width
            bottom=(y+1)*16
            d.line((x*16+3,bottom,(x*16)+size-3,bottom),fill="#846444",width=2)
            if level==3:
                for i in range(size//32):
                    a=16*x+32*i+15
                    colour=("#a34443","#32636e","#a1713e","#685382","#456041","#994968","#39508b")[
                        ({9:0,17:2,15:4}[x]+i)%7]
                    d.rectangle((a-4,bottom,a+4,bottom+2),fill=colour,outline=shadow)
                    d.line((a-2,bottom+1,a+2,bottom+1),fill=GOLD)
        # Hour hand and the reading-room notice sit on solid wall pixels.
        if level==1:clock(d,261,top+14)
    p.depth.append(paint)



def layout(doc,ground,blocks=(),counter=(),*,spawn=None,move=None,desks=None):
    """Draw collision from the same footprints that are used for furniture.
    A ledge, hidden trigger, person or return must not become a cupboard.
    Standing staff can be behind a solid service desk.
    """
    from .plan import cells
    def room(boxes):
        return {pt for box in boxes for pt in (cells(*box) if len(box)==4 else [tuple(box)])}
    floor=room(ground)
    service=room(counter)
    solid=room(blocks)|service
    ph=doc["physics"]
    wet=np.asarray(ph.get("water",False))
    if wet.any():raise ValueError((doc["id"],"wet interior"))
    blocked=np.ones_like(ph["collision"],bool)
    desk=np.zeros_like(blocked)
    for x,y in floor-solid:blocked[y,x]=False
    for x,y in service:desk[y,x]=True
    if move:
        todo=set(move)
        for n in doc["npcs"]:
            name=n["local_id"].removeprefix("LOCALID_")
            if name in move:
                n["at"]=list(move[name]);todo.discard(name)
        if todo:raise KeyError((doc["id"],todo))
    if spawn:doc["spawn"]=list(spawn)
    required=arrivals()[doc["id"]]|{tuple(doc["spawn"])}
    for door in doc["warps"]:
        x,y=door["at"]
        if door["trigger"]=="door":
            if not blocked[y,x]:raise ValueError((doc["id"],x,y,"walk behind door"))
            y+=1
        required.add((x,y))
    required.update(tuple(n["at"])for n in doc["npcs"] if n["at"][0]>=0 and n["at"][1]>=0
                    and n["at"][0]<blocked.shape[1] and n["at"][1]<blocked.shape[0]
                    and n.get("local_id") not in (desks or ()))
    for x,y in required:
        if blocked[y,x]:raise ValueError((doc["id"],x,y,"occupied"))
    ph["collision"]=blocked.astype(int).tolist()
    ph["authored_counters"]=True
    if desk.any():ph["counter"]=desk.astype(int).tolist()
    else:ph.pop("counter",None)


def box_pc(doc,x,y):
    # One two-cell terminal was imported as two competing signposts.
    # The upper cell is the monitor. The lower one is the keyboard.
    entries=[o for o in doc["objects"]if o.get("source_script")=="Platinum_StoragePC"]
    keyboard=max(entries,key=lambda n:n["at"][1])
    for o in entries:
        if o is not keyboard:doc["objects"].remove(o)
    keyboard["at"]=[x,y]
    doc["storage_desk"]=[x,y]
