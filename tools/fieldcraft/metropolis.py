"""Jubilife: two through roads, inhabited blocks and a pedestrian arcade.
No display window is assigned a door jamb unless there is a real transfer.
"""
import numpy as np
from PIL import Image,ImageDraw
from .tiles import speckle,sprite
from .bungalows import FOLDER,uri,hip,gable,ROOFS,SILL,POST,EDGE,IVORY,GOLD,window
from .civic import glass,portal,sliding
from .spires import band,stone
from .frontage import lamp
from .porches import route_marker,topiary
from .marina import board,fountain
from . import boulevard

# Widths fit the service alleys, especially the single-cell path with
# a field item just west of the northern terminal block.
ELEVATIONS={
    "annex":(64,179,"cream","teal",4,False),
    "press":(64,177,"grey","blue",4,False),
    "gallery":(64,148,"sand","teal",3,False),
    "balcony":(64,159,"cream","rust",3,False),
    "residence":(80,140,"cream","slate",3,True),
    "row":(128,118,"sand","teal",2,False),
    "wing":(64,211,"ice","slate",5,False),
    "depot":(80,172,"teal","blue",4,False),
    "archive":(64,169,"sand","teal",4,False),
    "trading":(176,104,"teal","slate",2,False)
}
SITES=(
    ("annex",23,19),("depot",50,11),("trading",15,34),
    ("wing",10,42),("wing",28,42),("residence",10,52),
    ("row",28,57),("residence",37,52),
    ("press",57,36),("archive",57,48),("gallery",57,57),("balcony",53,57)
)


def front(name,w,h,wall,style,floors,door):
    p=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(p)
    colors=ROOFS[style]
    x=w//2
    y=h-7
    left=5
    terrace=y-28-floors*22
    stone(p,left,terrace,w-1-left,y,wall)
    hip(p,0,terrace-31,w-1,terrace,colors,metal=name not in ("annex","residence","row"))
    if name in ("press","archive","wing","depot"):
        cx=18 if name!="wing" else x
        d.rectangle((cx-9,terrace-41,cx+9,terrace-19),fill="#97a7b4",outline=EDGE)
        d.rectangle((cx-11,terrace-42,cx+11,terrace-37),fill=IVORY,outline=EDGE)
        glass(d,cx-6,terrace-34,13,11)
        if name=="press":
            for i in (0,7):
                d.line((cx+i,terrace-58+i,cx+i,terrace-42),fill=EDGE,width=2)
                d.ellipse((cx+i-2,terrace-59+i,cx+i+2,terrace-55+i),fill=GOLD,outline=POST)
    else:
        for cx in range(21,w-11,26):
            window(p,cx-6,terrace-19,11,8)
    count=(w-18)//15
    for j in range(floors):
        b=terrace+8+j*22
        for i in range(count):
            a=10+round((i+.5)*(w-20)/count)
            if name in ("annex","residence","row","balcony","gallery"):
                window(p,a-5,b+1,10,10,flowers=(i+j*2)%5==2)
            else:glass(d,a-6,b,12,13,(j*3+i+floors)%11==0)
        band(d,left-1,b+14,w-left,colors,4)
    if door:
        gable(p,x,terrace+2,22,colors,height=22)
        portal(p,x,y,9,20,style,open_gate=False,door=True)
        for a in (16,w-16):window(p,a-4,y-17,9,9,flowers=True)
    else:
        # Flush shop windows at ground level read as glass, never doors.
        d.rectangle((left+1,y-22,w-left-2,y-4),fill=colors[0],outline=EDGE)
        glass(d,left+4,y-20,w-2*left-8,13,name=="balcony")
        for i in range(left+8,w-8,12):
            d.line((i,y-19,i,y-9),fill=IVORY)
        if name in ("balcony","archive","annex","wing"):
            for k in (1,3):
                if k>=floors:continue
                z=terrace+k*22
                d.rectangle((2,z-5,w-3,z+3),fill=colors[1],outline=EDGE)
                d.line((3,z-4,w-4,z-4),fill=colors[3])
                for i in range(5,w-4,6):
                    d.line((i,z-3,i,z+1),fill=IVORY)
                for a in (10,26,43):
                    d.rectangle((a-2,z-6,a+9,z-2),fill="#438051",outline="#394f4b")
                    d.line((a-1,z-6,a+4,z-7,a+8,z-5),fill="#94bd68",width=2)
                    d.point((a+4,z-6),fill=GOLD)
        if name in ("gallery","row","trading","balcony","press"):
            for i in range(7,w-10,6):
                d.rectangle((i,y-22,min(w-7,i+5),y-17),fill=IVORY if i%12==1 else colors[3],outline=colors[1])
    return p


def create():
    for name,row in ELEVATIONS.items():
        out=front(name,*row)
        out.save(FOLDER/("metro_"+name+".png"),optimize=True)


def buildings(p):
    # Old office at the eastern edge had a rendered door but no building
    # interior. Ground-floor shutters and garden walls take its place.
    p.retire_sheet("press.pn","office.p","flats.pn","civic_cy","63c8bb2d","d582d2ac")
    for name,left,foot in SITES:
        w,h=ELEVATIONS[name][:2]
        x=left+w//32
        # Even-width apartment frontages aim at the walker's actual x.
        anchor=w//2 if name=="residence" else x*16+8-left*16
        row=[uri("metro_"+name),x,foot,[anchor,h]]
        p.additions.append(row)
        p.props.append(row)
    for x,y in ((52,19),):
        p.additions.append([uri("mine_door_blue"),x,y,[10,30]])
        p.props.append(p.additions[-1])
    for x,y in ((11,29),(12,32),(23,10),(25,10),(28,29),(28,48),(30,48),
                (32,48),(34,48),(54,52),(56,52),(58,40),(59,29),(59,42),
                (58,15),(56,15),(38,7),(33,7),(15,8),(11,8),(10,44),(12,44)):
        p.additions.append(["tree",x,y,[8,48]])
        p.props.append(p.additions[-1])


def roadway(p):
    # Main street narrows into the 202 and 204 gateless crossings. The
    # directional warps still cover the full width of both route entries.
    lanes=np.zeros_like(p.dry)
    lanes[21:25,2:62]=True
    lanes[2:61,45:49]=True
    assert np.all(p.dry[lanes])
    def draw(im):
        art=np.asarray(im).copy()
        mask=np.repeat(np.repeat(lanes,16,0),16,1)
        boulevard.street(art,mask,(94,102,123))
        im.paste(Image.fromarray(art))
        d=ImageDraw.Draw(im)
        for a in range(55,954,24):
            if any(l<=a<=r for l,r in ((160,210),(306,365),(560,614),(656,837),(880,955))):continue
            d.line((a,367,a+11,367),fill="#f2d28b",width=2)
        for a in range(53,948,24):
            if any(l<=a<=r for l,r in ((258,460),(501,561),(670,737),(832,903))):continue
            d.line((751,a,751,a+10),fill="#f0ca8c",width=2)
        for y in (342,393):
            for a,b in ((36,716),(788,987)):
                d.line((a,y,b,y),fill="#8a9cae")
        for x in (726,777):
            for a,b in ((44,334),(404,947)):
                d.line((x,a,x,b),fill="#8a9cae")
        # Flush kerbs at the four transitions, no giant steps into a wall.
        for x in (32,980):
            for j in range(5):
                d.line((x+2*j,337,x+2*j,398),fill=IVORY if j%2 else SILL)
        for y in (32,964):
            for j in range(6):
                d.line((720,y+2*j,783,y+2*j),fill=IVORY if j%2 else POST)
    p.depth.append(draw)
    boulevard.zebra(p,(45,17,4,True),(45,26,4,True),(45,32,4,True),(45,43,4,True),
                    (45,54,4,True),(11,21,4,False),(20,21,4,False),(36,21,4,False),
                    (42,21,4,False),(50,21,4,False),(56,21,4,False))
    boulevard.drain(p,(45,15),(48,29),(48,56),(10,24),(53,24),(41,21),(45,49))


def basins(im):
    d=ImageDraw.Draw(im)
    for x,y in ((39,28),(18,51),(24,51)):
        u,v=x*16,y*16
        for n,c in enumerate(("#6a797a","#dee2d5","#b4bbb9","#4e7b93","#75bedb")):
            z=31-n
            d.rounded_rectangle((u-z,v-z,u+z-1,v+z-1),radius=12-n,fill=c)
        fountain(d,u,v+2)


def corner(d,x,y):
    d.ellipse((x-6,y-6,x+6,y),fill="#8c9c8e")
    d.rectangle((x-5,y-6,x+5,y-1),fill="#788594",outline=EDGE)
    d.line((x,y-5,x,y-33),fill=EDGE,width=4)
    d.line((x-1,y-7,x-1,y-30),fill="#7396ad")
    d.line((x-8,y-25,x+8,y-25),fill=EDGE,width=3)
    for u in (x-7,x+7):lamp(d,u,y-29)
    d.rectangle((x-4,y-38,x+4,y-32),fill="#476877",outline=EDGE)
    d.rectangle((x-2,y-36,x+2,y-34),fill=GOLD)


def squares(p):
    p.paving((2,2,61,60),(0,18,63,27),(40,0,55,63))
    p.box("lawn",(0,0,63,63))
    p.land[p.dry]="pavers"
    p.box("pavers",(8,9,21,19),(28,8,31,19),(31,16,42,19),
          (31,26,56,46),(15,42,27,48),(10,53,26,57),(36,53,52,57),
          (7,19,60,25),(42,3,49,58))
    p.box("garden",(10,10,11,15),(18,10,19,15),(22,8,27,19),(27,6,41,7),
          (32,26,42,29),(44,26,44,27),(55,27,56,28),(16,48,25,52),
          (32,36,37,39),(49,36,56,39),(53,45,56,49),(36,47,41,52),
          (9,26,13,28),(15,26,26,27),(15,35,16,41),(27,26,30,29))
    p.box("pavers",(10,54,26,55),(17,43,31,44),(32,32,56,33),
          (37,41,54,44),(32,16,41,17),(11,16,21,17),(50,45,52,50))
    p.bed("mix",(9,10,10,13),(15,26,17,27),(21,26,23,27),
          (32,26,33,27),(36,36,37,36),(51,46,51,47),(55,46,55,47),(16,47,18,48),
          (23,47,25,48),(54,35,55,36),(54,48,55,49))
    p.box("garden",(15,56,19,57),(32,34,36,35),(28,9,29,13),(11,43,13,45))
    p.bed("mix",(16,56,18,57),(33,34,35,35),(28,10,29,12))
    p.hedge("iron",(2,18,2,20),(2,25,2,27),(3,18,5,18),(3,27,5,27),
            (6,9,6,19),(7,8,20,8),(27,6,40,6),
            (9,27,9,57),(10,58,42,58),(50,58,61,58))
    p.hedge("hedge",(8,10,8,19),(9,19,12,19),(20,19,22,19),
            (22,9,22,18),(27,8,27,19),(55,4,55,19))
    # Keep the rear garden beyond the two wells and the narrow plaza
    # near the terminal connected. Windows do not acquire collision.
    p.hedge("hedge",(15,28,26,28),(16,40,16,44),(26,40,26,40),
            (27,37,27,41),(33,38,33,40))
    p.hedge("hedge",(10,26,13,26),(13,27,13,30),(15,29,15,30),(14,31,14,33),
            (27,26,29,26),(30,26,30,29),(31,31,31,34),(27,35,27,36),(16,37,16,39),
            (27,46,35,46),(27,47,27,56),(35,47,35,56),(37,47,41,47),
            (53,51,56,51),(57,37,57,40),(57,49,57,50),(54,28,54,30),(55,37,55,39),
            (32,7,40,7),(55,3,55,3))
    p.hedge("iron",(28,7,31,7),(60,15,60,19),(56,15,59,15),(60,25,60,26),
            (43,3,43,6),(49,2,55,2),(62,26,62,58),(61,26,61,26),(41,60,42,60))
    p.depth.append(basins)


def festival(p):
    buildings(p)
    squares(p)
    p.square("pavers",(0,21,63,24),(44,0,48,60),(42,0,55,1),(40,62,49,63),
             (45,61,47,62),(43,59,49,60),(40,60,40,62),
             (11,18,21,21),(29,18,44,20),(14,25,15,30),
             (33,26,33,32),(31,30,43,31),(54,25,56,31),(43,30,44,42),(49,30,49,42),
             (36,45,43,46),(49,45,55,47),(39,53,46,54),(42,47,43,54),(51,46,52,54),(47,10,48,15))
    p.square("pavers",(12,16,20,17),(15,17,16,20),(32,16,40,17),(35,18,36,20),
             (49,20,55,20),(50,31,55,32),(31,32,44,33),(49,32,56,33),
             (40,40,41,43),(51,41,52,43),(17,43,44,44),(21,42,21,42),(43,17,44,17),(49,43,56,44),
             (20,43,21,54),(11,54,26,55),(12,53,13,54),(39,53,40,54))
    for x,y in ((13,15),(17,15),(36,15),(52,19),(51,30),(52,40),(39,52),(12,52)):
        p.doormat(x,y+1,"slate")
    p.boundary()
    roadway(p)
    for x,y in ((6,20),(30,20),(57,20),(6,25),(30,25),(57,25),(43,16),(49,16),
                (43,28),(49,28),(43,39),(49,39),(43,53),(49,53)):
        if not p.fixed[y,x]:raise ValueError(("street lamp",x,y))
    def light(im):
        d=ImageDraw.Draw(im)
        for x,y in ((6,20),(30,20),(57,20),(6,25),(30,25),(57,25),(43,16),(49,16),
                    (43,28),(49,28),(43,39),(49,39),(43,53),(49,53)):
            corner(d,16*x+8,16*y+15)
    p.depth.append(light)
    wayfinding(p)
    waterside(p)
    p.linking([(52,41),(40,40),(21,42),(12,53),(39,53),(46,62),(51,31),
        (63,22),(52,20),(46,1),(36,16),(17,16),(13,16),(0,22),(54,0),(40,60),(14,29)])


def wayfinding(p):
    signs={
        (43,16):"← 祝庆电视台、宝可表公司　↑ ２０４号道路\n过街后向东是公寓。",
        (43,28):"← 环球终端从南面进门，请沿人行道绕到学校。\n→ 友好商店　↓ 训练家学校",
        (43,53):"↑ 学校在路左边，宝可梦中心在右边。\n继续向北走到十字路口，向西是２１８号道路，向东是２０３号道路。"
    }
    for pos,msg in signs.items():board(p,{pos},msg)
    def final(im):
        d=ImageDraw.Draw(im)
        for x,y in signs:
            u,v=x*16+8,y*16+9
            d.rectangle((u-10,v-17,u+10,v-5),fill="#286277",outline=EDGE)
            for s in (-1,1):
                d.line((u+s*4,v-14,u+s*8,v-11,u+s*4,v-8),fill=IVORY,width=2)
            d.line((u,v-14,u,v-9),fill=GOLD)
    p.depth.append(final)



def waterside(p):
    # Two real two-cell obstructions face each other across the aisle.
    # Keep both the north approach and the lane between the seats free.
    for x in (22,25):
        for y in (55,56):
            board(p,{(x,y)},"喷泉旁的水雾飘过来，给赶路的伙伴送了一阵清凉。")
            p.objects[-1].update(bridge_seat=True,seat_prompt="要在喷泉旁坐一会儿吗？")
    p.square("pavers",(20,55,21,57),(23,54,24,57),(26,55,26,57),(21,57,26,57))
    def draw(im):
        d=ImageDraw.Draw(im)
        for x,f in [(22,1),(25,-1)]:
            u,v=x*16+8,55*16
            d.rounded_rectangle((u-7,v+2,u+7,v+31),3,fill="#817e72")
            for y in (v+4,v+25):
                d.rectangle((u-6,y,u+6,y+4),fill="#4b5b68",outline="#37404e")
            for i in [-3,0,3,6]:
                a=u+i*f
                d.rectangle((a-1,v+2,a+1,v+26),fill="#955840",outline="#724335")
                d.line((a-1,v+3,a-1,v+25),fill="#f5ba74")
            # The taller back is on the outside of the pair.
            a=u-5*f
            d.rounded_rectangle((a-2,v,a+2,v+27),2,fill="#c57146",outline="#673c34")
            d.line((a-1,v+2,a-1,v+25),fill="#ffdb87")
            for y in (v+1,v+23):
                d.rectangle((u-6,y,u+6,y+3),fill="#4d656e",outline="#384251")
                d.line((u-5,y+1,u+5,y+1),fill="#b3cec1")
                d.point((a,y+1),fill="#ffe07d")
    p.depth.append(draw)
    p.linking([(21,53),(21,56),(24,57),(23,55),(24,54),(26,54),(26,57)])
