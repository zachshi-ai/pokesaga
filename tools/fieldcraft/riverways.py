"""Riverside districts, upper roads and the passages under them."""
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage

from .native import coords
from .districts import district,retire,local,fixture,notice,row,rail,support,pads,building,shop,guests
from .avenues import enter
from .east_unova import neighbors
from .plan import cells
from .tiles import sprite,speckle,surface
from .boulevard import disc
from .quays import medallion
from .promenades import opaque,stairs


def mark(grid,value,*areas):
    for a,b,c,d in areas:
        grid[b:d+1,a:c+1]=value


def survey(p,solid,water,grass,dark,*,require=()):
    """Set walkable ground and water together. Never silently bury an
    entrance, a character, an existing pickup or a step with a new bank.
    """
    assert not (solid & water).any() and not ((grass|dark)&(water|solid)).any()
    for x,y in p.arrivals|p.reserved|set(require):
        if solid[y,x]:raise ValueError((p.id,"buried",x,y))
    p.wet=water.copy()
    p.fixed=solid.copy()
    p.hard=coords(solid|water)
    p.dry=~(solid|water)
    p.step=p.encounters=grass|dark|water
    p.habitat={pos:("shade" if dark[pos[1],pos[0]] else "green") for pos in coords(grass|dark)}
    ph=p.data["physics"]
    ph["collision"]=solid.astype(int).tolist()
    ph["water"]=water.astype(int).tolist()
    ph["grass"]=p.encounters.astype(int).tolist()
    ph["dark_grass"]=dark.astype(int).tolist()
    ph["phenomena"]=["".join(r) for r in np.where(water,"4",np.where(grass,"1","0"))]
    p.data["street_plan"]=1
    p.substrate=lambda _,pic:opaque(pic)
    p.underlay[:,:]=True
    p.reveal_water=True
    p.land[water]="sea"


def treeline(p,border):
    """Impassable canopy with a ragged, lighter front. At most the
    outside few pixels of a crown may project into a passage."""
    def paint(im):
        trunk=sprite("tree")
        shade=surface("fern",1)
        for x,y in sorted(coords(border)):
            im.paste(shade,(16*x,16*y))
        branches=Image.new("RGBA",im.size)
        for y in range(0,p.h+3,2):
            for i in range(-1,p.w+3,2):
                x=i+(y//2)%2
                if not border[max(0,y-3):y+1,max(0,x-1):x+2].any():continue
                branches.alpha_composite(trunk,(x*16-16,y*16-32))
        mask=Image.fromarray(border.astype(np.uint8)*255).resize(im.size,Image.Resampling.NEAREST)
        im.paste(Image.alpha_composite(im.convert("RGBA"),branches),mask=mask)
    p.feature(paint)


def village_ground(p,late):
    # The upper road has two landings, three dwellings on each side, a
    # broad central span and no access to the bank over the parapets.
    wild=~p.wet & p.encounters
    dark=np.array(p.data["physics"]["dark_grass"],bool)
    water=np.zeros_like(wild)
    mark(water,True,(34,0,58,13),(38,10,60,16),(39,13,61,27),(41,36,63,47),
         (39,36,41,44),(64,37,65,49),(37,45,64,47),(34,47,67,63))
    mark(water,False,(42,11,45,12),(43,12,46,13),(46,11,46,12),
         (47,36,53,43),(47,44,50,44),(63,46,65,47),(34,13,37,13))
    # Low island carries the original pickups in both periods.
    mark(water,False,(41,10,46,13),(43,14,45,14))
    solid=np.ones_like(wild)
    mark(solid,False,(7,10,12,50),(9,9,31,16),(9,7,28,12),(11,8,30,17),
         (29,11,38,19),(34,15,39,28),(31,16,34,21),
         (35,36,39,45),(29,43,37,51),(8,42,29,51),(13,41,28,52),
         (41,10,46,13),(43,14,45,14),
         (47,36,53,43),(47,44,50,44),
         (56,9,70,16),(63,8,78,15),(73,7,91,16),(79,16,88,17),(61,13,69,27),
         (92,20,96,53),(90,22,94,26),(66,35,69,52),(63,40,67,46),
         (62,42,95,53),(74,41,89,56),(70,44,95,52),
         (6,29,97,33),(13,26,34,35),(35,28,68,35),(69,26,91,35))
    # Six shops are upstairs. Their rears face the channel on both banks.
    for x in [17,24,31,72,79,86]:
        mark(solid,False,(x-2,23,x+2,26))
    mark(solid,False,(34,38,35,40),(12,17,13,23),(8,49,14,49))
    if not late:mark(solid,False,(76,40,89,54))
    for x,y in p.reserved|p.arrivals:
        if 0<=x<p.w and 0<=y<p.h:
            solid[y,x]=False
            water[y,x]=False
    # The native grass flags have the same locations in both periods. Keep
    # every land encounter area, including the dark grass on the small isle.
    solid[water|wild]=False
    water[wild]=False
    forest=solid.copy()
    survey(p,solid,water,wild & ~dark,dark)
    p.box("quay",(13,26,91,35),(13,23,33,25),(70,23,88,25))
    p.box("plank",(13,26,34,28),(69,26,91,28),(13,34,91,35))
    p.land[water]="sea"
    p.land[forest]="fern"
    # A planted margin backs the sports grounds and the verges of the bridge.
    treeline(p,forest)
    span_layers(p)


# The columns specify disjoint arches. Only the two centre openings are
# water. The deck above all four is dry, independent of the surfing flag.
ARCHES=[(37,38,False),(41,45,True),(55,60,True),(66,67,False)]


def span_layers(p):
    z=np.zeros((p.h,p.w),np.uint8)
    z[20:41,34:70]=2
    z[28:36,12:92]=4
    z[25:29,13:34]=4
    z[25:29,70:91]=4
    # Any switch of levels happens at a real ramp at the end of the row.
    z[26:28,13:35]=4
    z[26:28,69:92]=4
    for left,right,_ in ARCHES:
        z[28:36,left:right+1]=15
    p.data["physics"]["elevation"]=z.tolist()
    p.art["overpass"]={"lower":2,"upper":4,"deck":[35*16,28*16,34*16,8*16],
        "underlay":"res://assets/street_layers/"+p.id+"-vault.png",
        "arches":[[a,b] for a,b,_ in ARCHES],
        "wet_columns":[x for a,b,wet in ARCHES if wet for x in range(a,b+1)]}


def vault(p):
    """The view under the bridge. Same row pitch and foreshore at each mouth."""
    im=Image.new("RGBA",(34*16,8*16),"#242639")
    d=ImageDraw.Draw(im)
    for a,b,wet in ARCHES:
        for x in range(a,b+1):
            for y in range(8):
                u=(x-35)*16
                v=y*16
                h=speckle(x,y,75)
                im.paste(surface("canal" if wet else "quay",h%8),(u,v))
                if wet and h%4==2:
                    d.line((u+4,v+9,u+7,v+8,u+10,v+9),fill="#91cfd9")
        for x in ((a-35)*16,(b-34)*16-1):
            d.rectangle((x-3,0,x+3,127),fill="#39435a",outline="#232c42")
            for j in range(7,128,16):
                d.line((x-2,j,x+1,j),fill="#657690")
                if j%32==7:d.line((x-1,j+1,x-1,j+4),fill="#ffdf92",width=2)
    return im


def checkpoint(p,x,y,face,hue=0):
    """A tiled side entrance with a lit opening on the actual trigger."""
    if (x,y) not in p.ports:raise ValueError(("portal",x,y))
    def paint(pic):
        gate=Image.new("RGBA",(98,94))
        d=ImageDraw.Draw(gate)
        deep,body,glint=[("#874442","#c66d4b","#e7ae6e"),
            ("#385378","#4a8a9c","#88c5be"),("#44644b","#77a755","#b9d175")][hue]
        ink="#473e50"
        d.rounded_rectangle((1,79,92,93),5,fill=(33,45,51,95))
        d.rectangle((6,28,82,88),fill="#dbc09a",outline=ink,width=2)
        d.rectangle((7,84,81,89),fill="#896355",outline=ink)
        for i in range(4):
            v=54+8*i
            d.line((8,v,78,v),fill="#b28668")
            for j in range(11+7*(i%2),76,14):d.line((j,v,j,v+7),fill="#b28668")
        for a in (14,34):
            d.rectangle((a,52,a+13,73),fill="#6c939f",outline=ink,width=2)
            d.line((a+6,54,a+6,72),fill=ink,width=2)
            d.line((a+2,63,a+11,63),fill=ink)
            d.line((a+2,55,a+10,55),fill="#b5e3d4")
            d.line((a-1,74,a+14,74),fill="#f9e5b1",width=2)
        d.polygon([(1,47),(8,12),(68,12),(89,45),(66,51),(6,51)],fill=deep,outline=ink,width=2)
        for i in range(5):
            a=8-i
            b=67+2*i
            v=14+6*i
            d.line((a,v,b,v),fill=glint)
            d.line((a,v+3,b+1,v+3),fill=body,width=4)
        d.rectangle((7,9,70,16),fill=body,outline=ink)
        d.line((9,11,68,11),fill=glint)
        d.rectangle((1,45,86,51),fill=deep,outline=ink)
        d.line((3,46,86,46),fill=glint,width=2)
        d.polygon([(57,45),(74,23),(91,45),(91,79),(67,85),(57,78)],fill=body,outline=ink)
        d.rectangle((66,52,89,85),fill="#172940",outline=ink)
        for a in (57,87):
            d.rectangle((a,48,a+5,86),fill="#ffde97",outline=ink)
        d.line([(55,46),(74,22),(94,46)],fill=ink,width=6)
        d.line([(55,45),(74,21),(94,45)],fill=glint,width=3)
        d.rectangle((57,45,92,52),fill=deep,outline=ink)
        d.rectangle((68,35,80,47),fill="#f5df9a",outline=ink)
        d.line((76,38,72,41,76,44),fill=deep,width=2)
        for a in range(4):
            d.line((71+a*6,86,76+a*6,91),fill="#a99480",width=5)
        if face=="right":gate=gate.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        pic.alpha_composite(gate,(x*16+8-(85 if face=="left" else 13),16*y+8-78))
    p.depth.append(paint)
    medallion(p,x,y,face)


def abutments(p):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        # Parapets and exposed stone masonry. A narrow ledge and a
        # projecting shadow sit below the last walkable deck plank.
        for row in [28,36]:
            v=16*row
            x1,x2=(35*16,69*16) if row==28 else (13*16,92*16)
            for shift,c in [(-4,"#56454b"),(-3,"#bc9170"),(-2,"#f1d7a4"),(-1,"#805a4d")]:
                d.line((x1,v+shift,x2-1,v+shift),fill=c)
            if row==36:
                for i in range(x1,x2,16):
                    d.rectangle((i,v,i+15,v+13),fill="#86706a",outline="#514859")
                    d.line((i+1,v+2,i+14,v+2),fill="#bba585",width=2)
                    d.line((i+1,v+7,i+14,v+7),fill="#57464f")
                    d.line((i+8,v+7,i+8,v+12),fill="#57464f")
                for a,b,wet in ARCHES:
                    l,r=a*16,(b+1)*16-1
                    for x in range(l,r+1):
                        cut=round((1-((x-(l+r)/2)/((r-l)/2))**2)**.5*15)
                        d.line((x,v+14-cut,x,v+14),fill="#253549" if wet else "#373346")
                        d.line((x,v+13-cut,x,v+15-cut),fill="#d3b98b")
                    for x in (l-3,r-2):
                        d.rectangle((x,v-4,x+6,v+18),fill="#947960",outline="#4f4352")
                        d.line((x+2,v,x+2,v+15),fill="#efd2a0")
                        d.line((x,v+18,x+6,v+18),fill="#cebea5")
                    if wet:
                        d.line((l+4,v+14,r-3,v+14),fill="#5e94ac")
            for i in range(x1+5,x2-1,32):
                d.rectangle((i-3,v-10,i+4,v+1),fill="#bb8c64",outline="#58434a")
                d.rectangle((i-4,v-11,i+5,v-7),fill="#e2b17b",outline="#58434a")
                d.line((i-3,v-10,i+3,v-10),fill="#fff0b3")
        for j,k in ((12,1),(90,-1)):
            for i in range(4):
                a=(j+1)*16+k*(i*6-8)
                d.rectangle((a-3,29*16,a+2,34*16-1),fill="#eed6ab",outline="#856754")
                d.line((a+2*k,29*16+1,a+2*k,34*16-2),fill="#bb916c",width=2)
        # Each arch label is visible only from the bank. Pedestrians
        # and swimmers have distinct entrances.
        for x in [37,66]:
            for y in (26,37):
                a,b=x*16+15,y*16+8
                d.ellipse((a-7,b-7,a+7,b+7),fill="#487482",outline="#485163")
                for dy in (0,4):
                    k=1 if y==26 else -1
                    d.line([(a-3,b-dy*k),(a,b+(3-dy)*k),(a+3,b-dy*k)],fill="#f2efcc",width=2)
    p.depth.append(paint)


@district("bw b2","village",path="promenade",yards=True)
def viaduct(p):
    late=p.id.startswith("b2")
    retire(p,"c75518af","3ca11fff","456ca4f8")
    for actor in p.npcs:
        if actor["at"]==[37,29]:
            p.guests.discard((37,29))
            actor["at"]=[36,29]
            p.guests.add((36,29))
            p.reserved.add((36,29))
    village_ground(p,late)
    homes={17:"forest",24:"harvest",31:"mill",72:"terrace",79:"salon",86:"tavern"}
    for x,key in homes.items():
        shop(p,key,x,26,width=5 if key!="salon" else 4,depth=3,mat="cocoa")
        p.lane(3,(x,26),(x,31),k="plank")
    enter(p,[(x,26) for x in homes]+([] if late else [(81,46)]),{(6,31):(-1,0),(97,31):(1,0)})
    p.lane(5,(6,31),(97,31))
    p.lane(2,(14,27),(33,27),k="plank")
    p.lane(2,(70,27),(89,27),k="plank")
    checkpoint(p,6,31,"left")
    checkpoint(p,97,31,"right",1)
    if late:
        checkpoint(p,34,39,"left",2)
    else:
        shop(p,"terrace",81,46,width=5,depth=3)
        p.lane(2,(81,46),(81,48))
    abutments(p)
    # The two independent bank paths. No exit in mid-air is needed to
    # reach the neighbourhood underneath the village.
    p.lane(3,(10,31),(10,14),(28,14),(30,15),(35,15),(37,17),(37,26),k="trail")
    p.lane(2,(37,26),(37,41),(34,44),(32,44),(32,47),k="quay")
    p.box("quay",(37,21,38,27))
    p.lane(2,(37,21),(37,26),k="quay")
    p.lane(2,(35,39),(37,39),k="quay")
    p.lane(3,(10,31),(10,40),(12,41),(20,41),(25,41),(29,43),(32,43),k="trail")
    p.lane(2,(29,14),(32,12),(34,12),k="trail")
    p.lane(2,(9,11),(10,14),k="trail")
    p.lane(3,(94,31),(94,46),(91,48),(73,48),(67,48),(67,43),k="trail")
    p.lane(2,(66,45),(66,16),(68,13),(72,11),k="quay")
    p.lane(1,(72,11),(86,11),k="trail")
    p.lane(2,(66,43),(60,43),k="quay")
    p.lane(2,(66,14),(59,14),k="trail")
    p.lane(2,(10,40),(10,43),k="trail")
    p.lane(2,(32,43),(35,43),k="trail")
    p.lane(2,(67,49),(75,49),k="trail")
    p.lane(2,(90,52),(92,51),(93,48),k="trail")
    p.lane(5,(6,31),(97,31))
    p.square('quay',(35,28,68,28))
    p.square('plank',(13,34,91,35))
    p.square("promenade",(7,29,13,33),(91,29,96,33))
    p.linking([(7,31),(17,27),(24,27),(31,27),(47,31),(72,27),(79,27),(86,27),(96,31)])
    p.linking([(7,31),(9,12),(37,21),(37,24),(37,38),(35,39),(32,44),(10,40)])
    p.linking([(96,31),(91,48),(66,43),(67,24),(67,15),(83,11)])
    if not late:p.linking([(96,31),(81,47)])
    # The centre islands are small enough to walk. Preserve the blades
    # above a dark-grass cell even where a path threads its edge.
    p.square("trail",(44,12,44,14),(47,43,52,43),(53,40,53,43),(48,43,48,44))
    p.lane(2,(64,17),(66,17),k="trail")
    riverside(p,late)
    p.sail((37,19),(39,19),(44,18),(44,12),(44,20),(44,38),(48,43),(56,42),(56,16),(64,17))


def tower_art():
    """Two short masonry towers at the pier, with tapering steel stays."""
    def draw(im):
        d=ImageDraw.Draw(im)
        outline="#40394b"
        y=28*16-1
        for x in (47*16+12,53*16+6):
            sign=-1 if x<800 else 1
            for u in (50,112,172):
                a=x+u*sign
                # All upper cables are above the northern balustrade.
                d.line((a,y,x,y-100),fill=outline,width=6)
                d.line((a,y-2,x,y-102),fill="#b67b55",width=3)
                d.line((a,y-3,x,y-103),fill="#e8bd82")
                d.rectangle((a-5,y-12,a+5,y+2),fill="#8d6658",outline=outline)
                d.line((a-4,y-10,a+4,y-10),fill="#e7bd85",width=2)
        for offset,colour in ((0,outline),(-3,"#9a7553"),(-6,"#f2ca89"),(-8,outline)):
            d.line((48*16,y-72+offset,53*16,y-72+offset),fill=colour,width=3)
        for a in (47*16+12,53*16+6):
            d.rectangle((a-12,y-93,a+12,y+3),fill="#93706a",outline=outline,width=2)
            d.rectangle((a-10,y-92,a+5,y+1),fill="#c39269")
            d.line((a-8,y-91,a-8,y-3),fill="#f5d299",width=3)
            for j in range(9):
                v=y-9-10*j
                d.line((a-10,v,a+10,v),fill="#76534e",width=2)
                col=a-4+(j%2)*7
                d.line((col,v,col,v-7),fill="#795650")
            for k in (0,-74,-100):
                v=y+k
                d.rectangle((a-15,v-9,a+15,v+1),fill="#e6ba86",outline=outline,width=2)
                d.line((a-12,v-3,a+12,v-3),fill="#a97b65",width=2)
            d.rectangle((a-5,y-99,a+5,y-84),fill="#3c5c62",outline=outline)
            d.line((a-2,y-97,a-2,y-91),fill="#95d0c8",width=2)
            d.polygon([(a-17,y-110),(a,y-130),(a+17,y-110)],fill="#466875",outline=outline,width=2)
            d.line((a-11,y-111,a,y-124),fill="#9dc6bc",width=2)
            d.line((a,y-126,a,y-146),fill=outline,width=2)
            d.polygon([(a+1,y-144),(a+14,y-140),(a+1,y-135)],fill="#be5145",outline=outline)
            d.line((a+2,y-142,a+6,y-141),fill="#ffbd78")
        x,y=50*16+8,28*16-78
        d.ellipse((x-15,y-15,x+15,y+15),fill="#48747b",outline=outline,width=2)
        d.ellipse((x-11,y-11,x+11,y+11),fill="#fff3c8",outline=outline)
        d.line((x-5,y-4,x,y,x+2,y-8),fill=outline,width=2)
    art=Image.new("RGBA",(1060,452))
    draw(art)
    return art.crop((560,296,1056,452))


def create():
    from .bungalows import FOLDER
    tower_art().save(FOLDER/"town_clockspan.png")


def towers(p):
    # An actual foreground silhouette. Swimmers go under the stays.
    p.additions.append([building("clockspan"),50,27,[248,152]])


def court(p,x,y,w,h,tennis):
    # Painted in one band on the hard court. The net and basketball goals
    # are obstacles at their actual feet. Both long sides remain traversable.
    from .districts import support
    cx=x+w//2
    cy=y+h//2
    if tennis:
        support(p,cells(cx,y+1,cx,y+h-2))
    else:
        support(p,{(x,cy),(x+w-1,cy)})
    p.land[y:y+h,x:x+w]="quay"
    def draw(im):
        d=ImageDraw.Draw(im)
        a,b=x*16+5,y*16+4
        r,t=(x+w)*16-5,(y+h)*16-4
        c,m=16*cx+8,16*cy+8
        ink,fill,side,trim=("#31636a","#519993","#637e9c","#b8e0c9") if tennis else (
            "#915a4f","#cb835e","#cda273","#dfbc88")
        white="#fff2ca"
        d.rounded_rectangle((a-4,b-4,r+4,t+4),4,fill=ink,outline="#4d5264")
        d.rectangle((a,b,r,t),fill=side)
        a+=11;b+=9;r-=11;t-=9
        d.rectangle((a,b,r,t),outline=white,fill=fill,width=2)
        if tennis:
            for v in (b+11,t-11):d.line((a,v,r,v),fill=white,width=2)
            for u in (a+41,r-41):d.line((u,b+11,u,t-11),fill=white,width=2)
            d.line((a+41,m,r-41,m),fill=white,width=2)
            for v in range(b,t,4):d.line((c-3,v,c+4,v-3),fill=ink)
            for u in (-3,0,3):d.line((c+u,b,c+u,t),fill=ink)
            d.line((c-4,b,c-4,t),fill=white,width=2)
            for v in (b,t):d.rectangle((c-6,v-4,c+5,v+5),fill=ink,outline="#253853")
        else:
            d.ellipse((c-19,m-19,c+19,m+19),fill=side,outline=white,width=2)
            d.line((c,b,c,t),fill=white,width=2)
            for u,f in ((a,1),(r,-1)):
                d.arc((u-42,m-42,u+42,m+42),-90 if f==1 else 90,90 if f==1 else 270,fill=white,width=2)
                d.rectangle((min(u,u+28*f),m-14,max(u,u+28*f),m+14),fill=side,outline=white,width=2)
                d.rectangle((u-4,m-8,u+4,m+7),fill="#785754",outline="#464056")
                d.rectangle((u-5,m-23,u+5,m-1),fill="#f9f5da",outline="#815659")
                d.ellipse((u+4*f-5,m-17,u+4*f+5,m-8),outline="#a8453c",width=2)
    p.depth.append(draw)


def terrace_meals(p):
    """The food stand has four small tables, not blank roofs on the river."""
    space=[]
    for x,y in [(79,50),(85,50),(79,53),(85,53)]:
        r=x-1 if x==79 else x-2
        support(p,cells(r,y,x,y))
        space.append((x,r,y))
    p.box("plank",(76,48,89,54))
    p.square("plank",(76,48,89,54))
    def paint(im):
        d=ImageDraw.Draw(im)
        for x,r,y in space:
            a,b,c=16*r,16*y,16*x+15
            d.rectangle((a+2,b+4,c-2,b+14),fill="#855a49",outline="#443f49")
            d.rounded_rectangle((a,b-5,c,b+9),3,fill="#ffd894",outline="#64464c")
            d.rectangle((a+3,b-3,c-3,b+6),fill="#d45e58")
            for i in range(a+6,c-3,10):
                d.rectangle((i,b-3,i+3,b+6),fill="#f9bb91")
            d.ellipse((c-17,b-3,c-6,b+5),fill="#fff7de",outline="#574854")
            d.rectangle((c-13,b,c-10,b+2),fill="#68953c")
    p.depth.append(paint)


def riverside(p,late):
    towers(p)
    # Two continuous rows of houses. Locate seats in bays off the main
    # street. Never obscure the action square at the foot of a door.
    for x in (17,24,31,72,79,86):
        row(p,"planter_compact",(x-2,26),(x+2,26),width=1)
    row(p,"bench",(20,34),(30,34),(73,34),(84,34))
    row(p,"lantern",*((x,y) for x in (14,27,34,46,54,69,82,90) for y in (28,35)))
    rail(p,"iron",(15,35,19,35),(21,35,25,35),(28,35,33,35),(70,35,76,35),(78,35,81,35),(84,35,89,35))
    rail(p,"hedge",(13,26,14,26),(89,26,91,26))
    for x in [12,20,27,75,82,91]:
        if (x,28) not in p.support:row(p,"planter_compact",(x,28),width=1)
    for x in (24,79):disc(p,x,31,23)
    disc(p,50,31,27,("#785347","#c78963","#fbe2a6","#3d8285"))
    notice(p,8,28,"村庄桥西口　穿过桥面可以去１２号道路。\n向北或向南走，都能到河边。")
    notice(p,95,34,"村庄桥东口　桥对面是１１号道路。\n从南边绕到河边可走桥洞。")
    notice(p,35,21,"向南沿拱洞走，能到下游。想要上桥，请回到树林边的路口。")
    notice(p,69,41,"灰色步道通往上游的深草丛。两条水道都能从桥下通过。")
    row(p,"lantern",(35,26),(68,26),(35,37),(68,37),(8,35),(92,28),
        (12,27),(96,35),(30,16),(63,15),(70,46),(91,42))
    row(p,"planter_compact",(8,33),(12,33),(92,33),(96,29),width=1)
    # Outer gardens and freestanding groves keep the side paths visible.
    from .districts import plant
    plant(p,(7,18,8,25),(12,19,13,23),(8,36,10,38),(12,36,13,39),(29,18,32,21),
        (15,17,24,18),(31,50,32,51),(92,21,93,24),(95,22,96,25),
        (68,17,69,22),(61,10,62,11),(71,8,72,10),(91,42,92,43),
        (67,36,69,39),(93,51,96,52))
    rail(p,"fence",(12,15,17,15),(20,15,25,15),(12,39,17,39),(19,39,25,39),
         (91,36,91,40),(92,38,92,40),(63,18,63,22))
    p.bed("mix",(12,34,12,35),(8,26,8,27),(13,16,17,16),(22,16,25,16),(11,38,14,39),
        (29,17,29,18),(69,15,71,16),(74,16,75,16),(91,9,91,10),(95,38,96,40),
        (93,43,93,44),(92,27,93,27),(12,43,14,44),(65,40,66,41))
    p.bed("iris",(8,17,8,19),(31,13,33,13),(36,21,36,24),(34,43,35,44),
        (68,24,69,27),(68,38,69,39),(68,12,70,12),(91,45,92,45),(88,52,89,52))
    # Riverside changes between periods. Keep the human and companion
    # seating positions of the old food court. Later it hosts a tennis club.
    if late:
        court(p,15,7,13,7,False)
        court(p,74,45,17,11,True)
        p.lane(2,(67,43),(75,43),(91,43),(94,46),k="trail")
        p.lane(2,(83,43),(83,44),k="trail")
        p.lane(2,(90,48),(92,48),k="trail")
        p.lane(2,(21,14),(21,11),k="trail")
        p.lane(2,(66,14),(64,12),(64,10),k="trail")
        row(p,"bench",(79,42),(87,42),(17,16),(25,16))
        local(p,72,49,"球童","别踩球场上的白线呀。走北边的观众通道，就能穿到球网对面。",10)
        local(p,21,12,"投篮的小孩","小时候这里摆满了野餐篮。现在我每天放学都来投几次篮。",16,"right")
        neighbors(p,{(36,43):("看桥人","桥洞里凉快，上游还有一大片深色的草丛。"),
            (36,29):("老住户","去河岸得从桥头下。站在桥面上可够不着水。"),
            (62,31):("旅人","这座桥的两端，一边三户人家，门口都摆着花盆。"),
            (28,13):("教练","站在篮板正面，看清白色方框再投。"),
            (80,30):("住户","南边的网球场以前是一家露天小店。"),
            (35,35):("观景客","看，小岛上有东西在闪。顺着水面能绕到那儿。"),
            (94,28):("守桥人","去西边就走中间那条大路。下桥的岔路在两头。")})
    else:
        terrace_meals(p)
        p.square("plank",(76,47,89,54))
        p.box("plank",(76,47,89,54))
        rail(p,"white",(76,55,80,55),(83,55,88,55))
        row(p,"bench",(16,11),(24,11),(76,43),(87,43))
        row(p,"tree",(18,9),(23,9),(27,10),(12,10),width=2,depth=2)
        p.bed("rose",(14,8,16,10),(19,10,22,11),(26,11,28,11))
        rail(p,"white",(15,12,18,12),(22,12,25,12))
        local(p,20,10,"散步的老人","对岸那家小店的三明治真香。偶尔我会打包带来这座小花园。",25)
        neighbors(p,{(80,50):("客人","我们刚从东边的路上过来，先吃点东西歇歇脚。"),
            (80,53):("小客人","它一看到果酱就摇尾巴！"),
            (86,50):("客人","天气晴朗的时候，最喜欢坐在河边吃午饭。"),
            (86,53):("常客","卖三明治的小店就在北面。走过桌子时小心些。")})
    p.linking([(7,31),(37,23),(37,39),(35,39),(32,46),(10,40)])
