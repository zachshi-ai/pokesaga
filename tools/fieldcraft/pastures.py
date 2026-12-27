"""Walking from the lookout to the stockade, then downriver."""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .districts import district,retire,local,notice,fixture,shop,rail,guests,reopen
from .tiles import sprite,surface,speckle
from .plan import raster,cells,write_json,pack,ROOT
from .native import coords
from .riverways import survey,mark
from .sanctuary import grove_edge
from .highlands import boardwalk
from .east_unova import neighbors
from .trailers import streams
from .meadows import sign
from .promenades import waterfall
from .habitation import each,init,trim_room,PALETTES,exhibit,footprints,furnish,carpet,doormat

WOOD="#8c5844"
OAK="#c88e57"
HONEY="#fad886"
GRASS="#64be76"
INK="#403746"
LIGHT="#fff2c3"
BRICK="#b64d3c"


def patch(p,*rects):
    out=np.zeros_like(p.fixed)
    mark(out,True,*rects)
    return out


def contour(p,*points):
    return raster(p.w,p.h,"polygon",points).copy()


def grove(p,land,water,*,grass=(),deep=(),hardscape=()):
    # The projected ledge tiles are solid. The step starts one cell in
    # front of them and ends on the far bank, which must stay open.
    banks=np.asarray(p.data["physics"].get("ledge",np.zeros_like(land)),int)
    lip=banks>0
    green=patch(p,*grass)&land
    dark=patch(p,*deep)&land
    for x,y in p.arrivals|p.reserved:
        if not p.inside((x,y)):continue
        if (x,y) in p.ports:
            green[y,x]=dark[y,x]=False
    solid=~(land|water)|lip
    assert not (water&lip).any()
    dark&=~(solid|water)
    survey(p,solid,water,green&~(dark|water|solid),dark)
    woods=solid&~lip&~patch(p,*hardscape)
    p.land[land&~water]="lawn"
    p.land[woods]="fern"
    grove_edge(p,woods)
    if lip.any():edges(p,banks)
    p.base="lawn"
    p.path="trail"


def edges(p,banks):
    def paint(pic):
        for x,y in sorted(coords(banks)):
            n=banks[y,x]
            t=surface("lawn",speckle(x,y)%8).copy()
            d=ImageDraw.Draw(t)
            for v,col in enumerate(("#52894e","#78aa4f","#b8d96a","#f0d088","#cf9a5b","#9e6442","#955944","#6b4d3d","#6e8755")):
                d.line((0,v+3,15,v+3),fill=col)
            d.line((2,4,6,4),fill="#e1ed9c")
            d.line((9,7,13,7),fill="#f4cd87")
            d.line((6,8,7,10,11,10),fill="#855340")
            if n==1:t=t.transpose(Image.Transpose.ROTATE_180)
            if n==8:t=t.transpose(Image.Transpose.ROTATE_270)
            if n==4:t=t.transpose(Image.Transpose.ROTATE_90)
            pic.paste(t,(16*x,16*y))
    p.depth.append(paint)


def bale(d,x,y,w=1):
    for i in range(w):
        a=(x+i)*16;b=y*16
        d.rounded_rectangle((a,b-4,a+15,b+14),2,fill=OAK,outline=WOOD)
        d.rounded_rectangle((a,b-6,a+15,b+3),2,fill="#f1c25f",outline=WOOD)
        for v in (-4,-2,1,6,9,12):
            d.line((a+2,v+b,a+11+(v%3),b+v),fill=HONEY)
        for j in (4,11):
            d.line((a+j,b-5,a+j,b+13),fill="#805137")
            d.line((a+j+1,b-4,a+j+1,b+1),fill="#ffe4aa")


def timber(pic,x,y,south=False):
    """An open timber lintel, not a door into a painted building."""
    u=16*x+8;v=16*y+7
    d=ImageDraw.Draw(pic)
    for t in (-1,1):
        j=u+t*21
        d.rectangle((j-4,v-28,j+4,v+5),fill=WOOD,outline=INK)
        d.rectangle((j-3,v-27,j,v+2),fill=OAK)
        d.rectangle((j-6,v-3,j+6,v+6),fill="#a88e7c",outline="#564951")
        d.line((j-4,v-2,j+4,v-2),fill="#f3d3ac")
        d.line((j,v-15,j-t*11,v-25),fill=WOOD,width=4)
        d.line((j-t*3,v-15,j-t*10,v-24),fill=HONEY)
    d.rectangle((u-28,v-37,u+28,v-25),fill=OAK,outline=INK)
    d.line((u-26,v-34,u+26,v-34),fill=WOOD)
    d.line((u-26,v-36,u+26,v-36),fill=HONEY)
    for i in (-21,21):d.rectangle((u+i-2,v-33,u+i+2,v-29),fill="#60575b",outline=INK)
    d.rounded_rectangle((u-10,v-39,u+10,v-24),3,fill=LIGHT,outline=WOOD)
    d.ellipse((u-4,v-32,u+4,v-26),fill=BRICK)
    for i in (-6,0,6):
        d.ellipse((u+i-2,v-38+abs(i)//4,u+i+2,v-34+abs(i)//4),fill=BRICK)
    if south:
        d.rectangle((u-17,v-2,u+17,v+8),fill="#bb8c59",outline=WOOD)
        d.line((u-15,v,u+15,v),fill=HONEY)


@district("b2","ranch")
def entrance(p):
    retire(p,"ranch_64")
    p.data["name"]="算木牧场·南门"
    land=patch(p,(13,21,13,21),(10,22,17,24),(7,23,18,27),(10,26,17,29),
               (12,28,16,31),(9,26,12,28),(24,23,26,28),(24,24,27,26))
    water=patch(p,(19,24,23,31),(20,20,23,24),(21,17,22,20),(18,27,19,28))
    grove(p,land,water,hardscape=[(9,21,17,21),(24,22,26,22)])
    streams(p)
    p.lane(3,(14,31),(14,27),(13,26),(13,22))
    p.lane(1,(13,22),(13,21))
    p.lane(2,(13,25),(9,25))
    p.lane(2,(15,26),(18,26))
    p.square("plank",(17,25,18,26),(24,25,25,26))
    p.bed("mix",(7,23,9,23),(24,23,25,23),(10,28,11,28))
    p.bed("iris",(16,22,17,22),(15,24,16,24))
    rail(p,"fence",(9,21,12,21),(14,21,17,21),(10,29,11,29),(24,22,26,22))
    notice(p,9,24,"算木牧场　穿过爪印门，北边红屋顶是休息室。往西经过羊圈可以去林地。")
    notice(p,17,24,"牧场渡口　两岸各有一座下水台，学会冲浪就能去对岸找放牧人。")
    local(p,26,25,"放牧人","上游水浅。出了南门，顺流钻过两座桥就能到下游的石滩。",20,"left")
    p.depth.append(lambda pic:timber(pic,13,21))
    p.arrow(13,21,"up")
    p.linking([(14,31),(9,25),(13,22),(17,25),(18,26)])
    p.linking([(24,26),(25,25)])
    p.sail((18,26),(19,26),(24,26),(21,25),(21,31))



def passage(at,name,landing,**meta):
    return {"at":list(at),"trigger":"step","source_warp":"ranch_gate",
            "to":{"region":"unova","map":"unova_"+name,"at":list(landing),"unova_native":True,**meta}}


def seed_rooms():
    """The annex is local to this project. It has no wild encounters,
    trainer/event bank, or separate fast-travel point."""
    for i,(key,title,parent,x,y) in enumerate([
        ("ranch_lodge","算木牧场·休息室","b2_zone_445",39,37),
        ("windmill_home","算木镇·磨坊之家","floccesy",18,20),
        ("trail_hut","算木镇·巡林小屋","floccesy",24,20),
    ]):
        seed(key,title,parent,x,y,7101+i)


def seed(key,title,parent,x,y,zone):
    file=ROOT/("content/unova_native/b2/unova_"+key+".json")
    if file.exists():return
    dims=[16,12]
    doc={"id":file.stem,"region":"unova","name":title,"unova_native":True,
        "unova_zone":key,"unova_zone_id":zone,"unova_event_bank":-1,
        "unova_encounter":"","unova_era":"b2","unova_origin":[0,0],"unova_mechanisms":[],
        "unova_script_links":[],"unova_dynamic_exits":False,"unova_technical":False,
        "unova_technical_reason":"","unova_anchors":{},"unova_cast":[],"spawn":[7,8],"size":dims,
        "physics":{"size":dims,"collision":[[1]*16 for _ in range(12)]},
        "warps":[passage((i,9),parent,(x,y+1),arrival_from=[x,y],facing="down")for i in (6,7,8)],
        "npcs":[],"objects":[],"allow_fly":False,"allow_cycling":False,"allow_running":True,
        "hoenn_art":{"s":dims,"t":pack(bytes(384)),"p":[]}}
    write_json(file,doc)


@each([],["ranch_lodge"])
def lodge(p):
    pieces=[("books",1,2,3),("leaf",4,2),("work",10,2,3),("leaf",13,2),
            ("sofa",1,5,3),("tea",4,6,2),("bed",11,5),("bed",13,5)]
    wall=footprints(pieces)
    p.npcs.append({"at":[9,4],"name":"饲育员","street_resident":True,"local_id":"ranch_lodge",
                   "unova_gfx":35,"facing":"left","road_service":"ranch","lines":["进屋歇歇吧。"]})
    init(p,(7,8),(0,0,16,11),cells(1,2,14,8)|cells(6,9,8,9),wall=wall)
    p.linking([(6,8),(8,8),(7,6),(9,5),(2,3),(11,3),(12,7)])
    exhibit(p,2,2,"巡场簿　出屋往南，在栅栏开口折向西。经过羊圈，沿西侧林道往北走。")
    exhibit(p,11,2,"这里有晒干的牧草、干净毛巾，还有一卷给受伤的伙伴用的绷带。")
    theme=PALETTES[0]
    def inside(pic):
        d=trim_room(pic,1,2,14,8,theme,windows=[(5,3)])
        carpet(d,(6,3,9,8),theme,1)
        carpet(d,(1,5,5,7),theme,0)
        furnish(d,theme,pieces)
        from .home_studies import farmhouse
        farmhouse(d,p.data["unova_zone_id"])
        doormat(d,6,9,3,theme)
    p.depth.append(inside)


def silo(pic,x,y):
    a=x*16+8;b=y*16+14
    d=ImageDraw.Draw(pic)
    d.ellipse((a-27,b-15,a+29,b+3),fill="#6d765a")
    d.rounded_rectangle((a-21,b-58,a+20,b),6,fill=OAK,outline=INK,width=2)
    for i in range(9):
        x=a-18+i*4
        d.line((x,b-52,x,b-3),fill=HONEY if i<5 else WOOD,width=2)
        d.line((x+2,b-54,x+2,b-4),fill=WOOD)
    for u in (b-45,b-26,b-10):
        d.rectangle((a-21,u,a+20,u+5),fill="#748689",outline=INK)
        d.line((a-19,u+1,a+16,u+1),fill="#b7cbbf")
    d.ellipse((a-24,b-66,a+23,b-50),fill=BRICK,outline=INK)
    d.polygon([(a-24,b-59),(a,b-79),(a+23,b-59)],fill=BRICK,outline=INK)
    d.polygon([(a-23,b-58),(a,b-78),(a-9,b-55)],fill="#e9844d")
    d.ellipse((a-10,b-83,a+9,b-73),fill=BRICK,outline=INK)
    d.line((a-6,b-81,a+1,b-81),fill="#f8995c")
    for x in (a+7,a+15):
        d.line((x,b-52,x,b+1),fill=INK,width=3)
        d.line((x,b-51,x,b-1),fill="#a5ad9c")
    for u in range(b-49,b-2,6):d.line((a+6,u,a+16,u),fill=INK,width=2)



def stable(p):
    """Separate the working barn from the public door, with an open
    apron in front of both and a gate below the southern range."""
    if (39,37)not in p.ports:
        p.warps.append(passage((39,37),"ranch_lodge",(7,8),arrival_from=[7,9],facing="up"))
        p.ports.add((39,37))
        p.reserved.add((39,37))
    shop(p,"harvest",39,37,depth=2)
    p.depth.append(lambda pic:silo(pic,47,36))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        bale(d,44,36,2)
        bale(d,50,36)
        bale(d,35,43,3)
        bale(d,35,44,3)
        bale(d,38,43,2)
        bale(d,38,44,2)
        bale(d,23,42,2)
        timber(pic,45,54,True)
    p.depth.append(paint)
    p.arrow(45,54,"down")
    notice(p,41,38,"牧场休息室　从屋前往南走到羊圈的栅栏口，沿土路往西。")
    notice(p,48,53,"南门　过了牧场南门就是２０号道路。")
    p.lane(3,(45,54),(45,39),(39,39),(39,37))
    p.lane(2,(44,39),(48,39),(49,38))
    rail(p,"fence",(42,36,43,36),(49,35,51,36),(36,42,41,42),
             (42,54,44,54),(46,54,48,54))
    p.bed("iris",(36,37,37,38),(50,37,51,39),(49,52,50,52))
    p.bed("mix",(43,50,43,52),(38,40,39,40))


@district("b2","b2_zone_445")
def fields(p):
    p.data["name"]="算木牧场·放牧场"
    retire(p,"a6f0cb3f")
    # Keep the original hedge maze and the five one-way ledges.
    # The east stream flows past the hay yard. It has no possible
    # connection to the search party's dry clearing on the other bank.
    land=p.dry.copy()
    mark(land,False,(0,0,63,9),(0,60,63,63),(54,0,63,63))
    mark(land,True,(22,10,23,12),(25,10,28,13),(21,34,23,39),(16,40,22,41),
        (50,20,52,28),(47,22,48,27),(43,49,50,53),(45,54,45,54),(35,37,51,41),
        (39,37,39,39),(23,43,24,43),(49,43,53,50))
    # Keep the eastern tree hollow at the event-bank coordinate (59,12).
    # A cut in each hedge gives Surf a landing without a land bridge.
    mark(land,True,(54,14,54,15),(58,13,60,15),(59,16,60,16))
    river=patch(p,(55,6,57,21),(56,17,58,37),(54,31,57,46),
        (54,47,56,54),(52,50,55,55),(55,39,58,47),(53,28,55,30))
    yards=[(16,36,16,45),(20,50,20,58),(23,42,24,42),(17,46,28,46),(32,49,41,49),
           (20,49,29,49),(37,35,41,36),(42,36,51,36),(46,34,48,35),(49,35,51,35),(31,37,31,42),(32,42,41,42),
           (35,43,39,44),(41,43,41,44),(41,47,41,48),(42,54,48,54)]
    # Fields are grouped along the banks and behind the pasture fence.
    # Leave the central trail, the sheep and any landing gaps open.
    grove(p,land,river,grass=[(8,46,13,47),(10,47,15,48),(14,48,18,48),(15,49,18,50),
        (7,55,9,57),(21,54,23,56),(25,38,28,40),(34,47,38,48),(28,10,30,12),
        (31,12,33,14),(39,10,41,11),(45,13,48,14),(46,15,49,16),(48,17,50,17),
        (48,21,48,24),(46,25,48,27),(47,28,51,29),(38,24,40,25),(36,26,39,27),
        (26,23,28,25),(32,18,34,20),(18,17,19,19),(22,20,23,21),(25,24,26,25),
        (49,42,52,45),(50,46,52,48),(7,49,9,53),(9,49,12,50),(15,55,18,58),
        (27,51,29,53),(28,12,30,16),(21,14,23,17),(24,12,27,13),(41,19,43,21),
        (32,24,37,25),(39,26,41,27),(38,47,39,48),(19,40,20,41),(8,44,10,45),
        (27,20,28,21),(10,36,13,37),(26,26,28,27)],hardscape=yards)
    streams(p)
    p.lane(1,(47,14),(51,14),(52,15),(54,15),(54,14))
    p.lane(1,(58,14),(59,14),(59,13))
    p.sail((46,14),(54,14),(57,14),(58,14),(59,13))
    stable(p)
    from .relic import start
    # The stockade is entered from the south. Never drop into the
    # search loop beyond the one-way ledges on a direct visit.
    start(p,(45,47))
    p.rural=True
    p.art["field_framing"]={"zoom":1.19,"views":[[45,47,15,10,109,1.08],[40,39,11,9,29]]}
    tack(p)
    # Hold the two gates level with the marked track. A sign is set
    # beside the west fork, not on the short cut across the sheep pen.
    rail(p,"fence",(16,36,16,39),(16,42,16,45),(17,46,28,46),(20,49,29,49),(20,50,20,50),
         (20,54,20,58),(31,37,31,42),(32,42,35,42),(41,43,41,44),(41,47,41,49),
         (32,49,40,49))
    pasture_water(p,7,38,4)
    pasture_water(p,21,50,3)
    p.lane(2,(45,46),(35,46),(33,45),(29,45),(27,44),(26,42),(23,40),(13,40))
    p.lane(2,(13,40),(12,40),(12,44))
    p.lane(2,(13,40),(22,40),(22,24),(19,23),(19,12),(28,12),(31,12),(32,11),(42,11),
           (42,13),(46,13),(46,26),(51,26),(51,21))
    p.lane(1,(22,28),(22,25),(21,23),(19,23))
    p.lane(1,(33,13),(33,24),(31,24))
    p.lane(1,(46,16),(47,16))
    p.lane(1,(46,12),(46,23))
    p.lane(2,(28,28),(33,28),(33,33))
    p.lane(1,(32,16),(33,20),(33,24))
    notice(p,20,39,"巡场道　北边是树林。走到树篱尽头先向西，再沿着北面的树篱往东。")
    p.bed("iris",(6,37,8,38),(27,42,28,42),(10,56,12,57),(18,24,19,24))
    p.bed("mix",(17,38,18,39),(13,52,14,53),(22,51,24,51),(35,11,37,11))
    p.data["unova_staging"]={
        "u2_ranch_rival":{"story":[25,44],"guest1":[23,44]},
        "u2_herdier":{"story":[52,20],"guest1":[51,21],"guest2":[50,23]}}
    for guest in p.data["unova_staging"].values():
        for u,v in guest.values():
            if not p.dry[v,u] or (u,v) in p.ports:raise ValueError((p.id,"actor in hedge",u,v))
            p.reserved.add((u,v))
    # The original flock is decorative in the event bank. In the field
    # it can be approached from the side without obstructing the trail.
    for row in p.data["unova_cast"]:
        if row["model"]!=363:continue
        x,y=row["at"]
        p.reserved.discard((x,y))
        local(p,x,y,"咩利羊","咩——它晃了晃尾巴，羊毛上跳出几粒小火花。",363,row["facing"])
        p.npcs[-1]["unova_local_id"]=row["local_id"]
    guests(p,"u2_ranch_rival","u2_herdier",[(23,44,34,"up","牧场主人","哈约克最后一次叫，好像是在树林东北角。沿西边的林道进去吧。")])
    guests(p,"u2_herdier","",[(47,51,34,"left","牧场主人","听，哈约克已经回来帮忙看羊了。"),
        (48,51,307,"left","哈约克","汪、汪！它绕着主人的靴子转了一圈。")])
    p.linking([(45,53),(39,38),(45,46),(25,42),(13,41),(22,37),(22,24),(19,12),(40,11),(46,16),(51,25)])



def pasture_water(p,x,y,w):
    from .districts import support
    support(p,cells(x,y,x+w-1,y))
    def paint(pic):
        a=x*16+2;b=y*16;r=a+w*16-5
        d=ImageDraw.Draw(pic)
        d.rounded_rectangle((a-2,b+5,r+2,b+17),4,fill="#719456")
        d.rectangle((a,b,r,b+13),fill=OAK,outline=INK)
        d.rectangle((a,b-2,r,b+8),fill=HONEY,outline=INK)
        d.rectangle((a+3,b,r-3,b+6),fill="#69b4e0",outline="#4c6c78")
        for u in range(a+6,r-4,9):
            d.line((u,b+4,u+3,b+3),fill="#d2f6ff")
            d.line((u,b+9,u,b+12),fill=WOOD)
    p.depth.append(paint)



def reeds(p,*at):
    from .districts import support
    for x,y in at:
        if not p.dry[y,x] or p.step[y,x]:raise ValueError((x,y,"reeds"))
    support(p,set(at))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in at:
            u=16*x;v=16*y
            d.ellipse((u,v+7,u+14,v+15),fill="#579162")
            for i in range(5):
                cx=u+1+i*3
                z=v+speckle(x+i,y)%6
                d.line((cx,v+12,cx+i-2,z),fill="#356f43",width=2)
                d.line((cx+1,v+11,cx+i-1,z),fill="#a0cf5b")
                if i%2:d.line((cx,v+11,cx-2,v+6),fill="#b4db6c",width=2)
                else:d.ellipse((cx+i-3,z-3,cx+i,z+1),fill="#995534",outline="#654438")
    p.depth.append(draw)


@district("b2","19")
def first_bank(p):
    p.data["name"]="１９号道路"
    main=contour(p,(19,25),(18,20),(23,18),(26,20),(29,18),(32,14),(42,14),(46,13),
                 (51,17),(56,12),(61,14),(59,20),(61,22),(60,26),(51,27),(46,25),
                 (40,27),(28,26),(24,28),(22,30),(20,30))
    mark(main,True,(19,24,22,30),(20,31,20,31),(52,15,59,22),(49,16,52,20),
           (45,16,47,21),(53,21,63,25),(17,21,20,24),(21,18,24,24),(59,17,61,20),
           (51,3,59,7),(49,4,51,8),(55,8,60,9),(57,10,59,15))
    meadow=patch(p,(25,3,32,5),(26,2,30,6),(24,3,28,4),(43,2,47,3),(44,1,47,2))
    water=contour(p,(10,11),(14,8),(23,7),(33,5),(37,4),(40,2),(46,2),
                  (50,5),(47,9),(45,11),(45,15),(39,16),(33,14),(31,11),(26,11),
                  (21,13),(16,14),(12,14))
    mark(water,True,(23,5,34,9),(27,6,31,7),(35,6,40,15),(38,10,44,15),(41,2,46,4))
    water[meadow]=False
    mark(main,True,(14,15,23,16),(13,14,17,15),(18,16,21,20))
    main[15,13]=False
    grove(p,main|meadow,water,grass=[
        (25,20,30,22),(27,19,29,19),(27,23,31,24),(31,18,32,21),(32,16,34,18),
        (39,17,43,18),(41,19,43,20),(43,17,45,17),(45,21,46,22),(51,16,52,19),
        (53,18,55,21),(57,20,58,21),(59,16,60,17),(58,8,59,11),(52,4,53,6),
        (24,3,27,4),(26,5,28,5),(16,15,17,16)])
    streams(p)
    # Main way. The open southern strip skirts the grass during the
    # tutorial. The chosen detour makes a second loop around the pond.
    p.lane(3,(20,31),(20,25),(22,24),(25,24),(27,25),(32,25),(37,24),(41,24),
           (43,23),(49,23),(53,24),(59,23),(63,23))
    p.lane(2,(21,24),(22,20),(25,20),(34,20),(36,22),(36,24))
    p.lane(2,(19,21),(19,16),(16,15))
    p.lane(2,(35,21),(35,17),(36,16))
    p.lane(2,(41,23),(45,23),(46,19),(47,18))
    p.lane(2,(52,23),(52,18),(49,18))
    p.lane(2,(53,23),(56,21),(56,16),(53,15))
    p.lane(1,(56,16),(58,13),(58,6),(53,6),(50,6))
    p.lane(2,(59,23),(60,19),(61,19))
    p.lane(1,(29,6),(29,4))
    p.lane(1,(44,3),(44,2),(47,2))
    p.square("plank",(35,16,36,16),(35,17,36,17))
    p.square("trail",(27,25,31,26))
    p.arrow(20,31,"down")
    rail(p,"fence",(23,27,25,27),(32,27,38,27),(44,26,46,26),(58,26,62,26))
    reeds(p,(34,15),(37,16),(38,16),(27,6),(14,15))
    p.bed("mix",(23,22,24,22),(22,27,22,29),(43,25,44,25),(55,22,56,22))
    p.bed("iris",(30,3,31,4),(46,20,47,20),(17,22,18,23),(54,4,56,5))
    notice(p,23,23,"１９号道路　沿土路向东是算木镇。北边的长草里常有野生宝可梦。")
    notice(p,37,17,"河湾木台　等伙伴学会冲浪，回来看看北岸吧。")
    neighbors(p,{(45,25):("散步的女孩","上面的土坡只能往西跳。要看高处的池子，得从右边的林道绕过去。")})
    p.reserved.discard((59,7))
    local(p,59,7,"短裤小子","我喜欢沿着河岸跑。从这里往西，能望见对面小岛上的亮光。",11,"left")
    p.data["unova_staging"]={"u2_catch":{"story":[21,24]}}
    p.linking([(20,30),(20,24),(22,20),(35,20),(35,16),(38,24),(47,18),(52,23),
               (49,18),(53,15),(58,7),(61,19),(63,23)])
    p.sail((35,16),(36,14),(29,8),(29,4),(31,9),(40,6),(44,3),(47,2))



def spillway(p,l,t,r,b):
    waterfall(p,l,t,r,b,[])
    def spray(pic):
        d=ImageDraw.Draw(pic)
        for i in range(l*16,(r+1)*16):
            j=speckle(i,t,94)
            v=t*16-2+j%5
            z=(b+1)*16-5+j%6
            c=["#68b5d4","#82cbd8","#7ec4d6","#aadfee"][j%4]
            d.line((i,v,i,z),fill=c)
            d.line((i,v-3-j%4,i,v+4),fill="#dcfff7")
            d.line((i,z-5-j%6,i,z+4),fill="#d9f9f5")
            if not i%4:
                for y in range(v+6,z-8,17):
                    d.line((i,y+j%4,i,y+8+j%5),fill="#b4ede7",width=2)
        for i in range(l*16+3,(r+1)*16-3,6):
            y=(b+1)*16+3+speckle(i,b)%5
            d.arc((i-5,y-3,i+6,y+2),0,180,fill="#d7f9ff",width=2)
    p.depth.append(spray)


def rocky_slope(p,*rects):
    """Boulders rise from a shadow at water level. Keep all rocks on
    the inside of the bank so the remaining shore can be used to land."""
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in rects:
            for j in range(t,b+1):
                for i in range(l,r+1):
                    assert p.fixed[j,i],(i,j)
                    x=16*i;y=16*j
                    d.rectangle((x,y,x+15,y+15),fill="#7b7754")
                    for k in range(2):
                        off=speckle(i,j,k+37)%3
                        u=x+6*k;v=y+3*off+4*k
                        d.ellipse((u,v+4,u+9,v+10),fill="#554341",outline="#44423f")
                        d.ellipse((u,v+1,u+9,v+8),fill="#967b60",outline="#755647")
                        d.line((u+1,v+5,u+2,v+3,u+6,v+2,u+8,v+3),fill="#ddc083",width=2)
                        d.point((u+4,v+4),fill="#f7dbad")
    p.depth.append(paint)


def switchback(p):
    # Return from the cave in the southern pool. The threshold is in
    # the dark crack, so the landing below it stays free for the boat.
    def grotto(pic):
        d=ImageDraw.Draw(pic)
        u=9*16+8
        v=53*16+4
        for r,c in [(38,INK),(36,"#887461"),(32,"#b69664"),(27,"#796353")]:
            d.rounded_rectangle((u-r,v-r-7,u+r,v+6),r//2,fill=c)
        for i in range(18):
            a=u-33+speckle(i,55)%57
            b=v-34+speckle(i,45)%20
            d.line((a,b,a+6,b-3,a+10,b),fill="#ad9364",width=2)
        for r,c in [(17,INK),(15,"#654b40"),(12,"#191d2a")]:
            d.ellipse((u-r,v-2*r+3,u+r,v+2),fill=c)
            d.rectangle((u-r,v-r,u+r,v),fill=c)
        for i in range(3):
            d.rectangle((u-9-i*3,v+4*i,u+9+i*3,v+3+4*i),fill=OAK,outline=WOOD)
        for i in (u-37,u+23):
            d.line((i,v+12,i+9,v+13,i+18,v+10),fill="#cbf7ee",width=2)
    p.depth.append(grotto)


@district("b2","20")
def two_bridges(p):
    p.data["name"]="２０号道路"
    retire(p,"station_64")
    west=patch(p,(0,0,4,1),(2,1,5,4),(3,3,11,6),(6,5,10,10),(6,12,10,13),
        (6,15,13,24),(4,18,7,21),(0,21,17,23),(10,1,17,6),(12,0,16,1),
        (10,6,15,8),(13,8,17,12),(12,11,13,14),(16,4,25,6),
        (19,21,29,23),(14,21,18,23),(27,20,30,28),(25,26,28,32),
        (21,26,23,34),(25,32,28,36),(22,30,27,31))
    # Two bends at different heights. Pass the long grass to the west
    # and use the elevated path to reach the gate, without a water move.
    east=patch(p,(24,3,33,7),(25,7,30,16),(26,16,29,21),(31,14,32,16),(32,5,34,22),(33,14,37,23),
        (32,21,47,25),(34,24,41,30),(40,24,46,27),(39,8,41,21),
        (41,6,43,14),(40,18,50,19),(46,14,50,19),(43,9,57,13),
        (53,10,60,13),(45,17,48,24),(49,14,53,16),(44,14,45,16),
        (34,26,38,31),(27,4,28,4),(31,4,31,6))
    # Low coves. Autumn visitors camp between the two little groves.
    south=patch(p,(9,53,9,53),(7,54,11,54),(21,58,26,60),(24,58,27,61),
        (27,57,37,60),(29,54,35,59),(30,47,35,55),(31,45,34,49),
        (35,49,51,51),(37,47,41,50),(35,51,38,54),(42,50,49,55),
        (48,54,51,57),(43,55,48,57),(36,57,50,59),(34,59,38,61),
        (51,35,54,38),(52,33,55,36))
    # Broad, shallow bends join the ranch stream and the lower lake.
    # Height is continuous under both bridges. Only the east fork drops.
    water=patch(p,(19,0,23,3),(19,7,23,19),(14,18,21,20),(16,16,19,18),
        (14,24,18,30),(16,27,19,38),(17,36,20,41),(20,40,23,56),(22,41,33,43),
        (23,44,33,44),(19,50,21,55),(11,49,17,56),(6,47,14,52),(3,46,7,56),
        (5,45,10,47),(8,55,19,57),(11,44,14,47),(13,46,16,49),(12,47,17,53),
        (51,18,56,26),(48,25,55,32),(43,28,53,33),(41,31,50,36),
        (35,33,45,36),(31,35,38,37),(31,37,33,41),(55,19,59,22))
    mark(water,False,(6,49,12,54),(8,48,11,52),(14,21,18,23),(19,4,23,6))
    mark(water,True,(5,53,6,54),(12,53,13,55),(7,55,11,56),(19,20,20,20))
    water[south]=False
    constraints=patch(p,(21,30,23,31),(24,30,24,31))
    # The low plateau below the west lip is a shortcut, not a trap.
    mark(west,False,(24,25,24,29),(24,32,24,35))
    west[constraints]=True
    green=[(5,18,8,19),(6,17,7,18),(10,16,13,18),(3,3,5,4),(11,3,12,4),
        (24,7,26,10),(25,11,26,15),(27,10,29,15),(27,6,29,9),
        (25,28,26,29),(26,31,28,32),(21,32,22,33),(40,20,41,21),
        (45,12,48,13),(49,15,52,16),(49,16,50,17),(29,52,32,56),
        (31,48,32,52),(33,53,34,54),(38,48,39,50),(23,58,24,59),(49,56,51,57)]
    thick=[(34,25,38,29),(38,26,41,30),(35,26,37,30),(37,21,39,22),
        (42,24,44,26),(45,24,46,25)]
    paved=[(55,6,59,9),(6,49,12,53),(30,38,30,40),(34,38,34,40)]
    grove(p,west|east|south,water,grass=green,deep=thick,hardscape=paved)
    boardwalk(p,[(19,23,4,6,False),(14,18,21,23,False)],deck=(13,3,12,22))
    spillway(p,31,38,33,40)
    shop(p,"tollhouse",57,10,mat="slate")
    # Alternate route back from the north corner of Floccesy. The two
    # early ledges have a continuous, bidirectional path to the east.
    p.lane(2,(0,0),(3,0),(4,3),(7,4),(14,4))
    p.lane(2,(8,4),(8,10))
    p.lane(2,(8,12),(8,13))
    p.lane(2,(8,15),(8,21))
    p.lane(2,(14,6),(14,10),(15,10))
    p.lane(3,(0,22),(26,22),(27,21),(27,6),(26,5),(14,5),(14,0))
    p.lane(2,(15,3),(16,2),(17,2))
    p.lane(2,(26,22),(28,24),(27,27))
    p.lane(2,(27,14),(29,14))
    p.lane(2,(27,5),(33,5),(33,21),(38,22),(42,22),(45,21),(46,19),(48,18),(50,18))
    p.lane(2,(40,22),(40,11),(56,11),(56,10),(57,10))
    p.lane(2,(42,11),(42,6))
    p.lane(2,(34,22),(34,30))
    p.lane(2,(23,30),(26,30),(27,36))
    p.lane(1,(22,27),(23,27),(23,33))
    p.square("plank",(14,22,18,22),(19,5,23,5))
    p.lane(1,(9,53),(9,54))
    p.lane(2,(25,60),(27,59),(33,58),(34,50),(41,50),(44,51),(44,53),(48,53))
    p.lane(2,(34,50),(33,45))
    p.lane(2,(48,53),(48,58),(35,58))
    p.lane(1,(51,36),(53,36))
    rocky_slope(p,(6,49,12,52),(7,53,8,53),(10,53,11,53),(30,38,30,40),(34,38,34,40))
    switchback(p)

    p.rural=True
    p.lane(2,(40,11),(40,18),(46,18))
    p.lane(1,(30,15),(33,15))
    p.lane(1,(33,30),(34,30))
    p.lane(2,(10,22),(8,22),(8,20))
    p.lane(1,(24,31),(23,31))
    p.lane(1,(27,27),(26,30))
    p.square("plank",(32,45,33,45))
    p.lane(1,(22,30),(23,30))
    reeds(p,(13,19),(13,20),(17,9),(24,3),(22,34),
        (22,58),(31,46),(51,35),(52,34))
    rail(p,"fence",(6,6,7,6),(10,7,12,7),(11,19,12,19),
         (26,17,26,17),(32,8,32,11),(34,8,34,12),(36,23,38,23),
         (54,13,56,13),(44,10,46,10),(52,10,54,10),(44,50,45,50),(40,57,42,57))
    p.bed("mix",(4,20,6,20),(10,15,13,16),(13,1,17,3),(24,6,26,6),
          (31,7,32,7),(28,18,29,20),(36,16,37,19),(38,18,39,19),
          (50,12,53,14),(42,14,45,16),(47,55,49,57))
    p.bed("iris",(7,7,7,9),(10,21,12,23),(35,24,37,25),(39,23,41,24),
          (42,8,43,9),(21,27,22,29),(23,59,24,60),(35,53,37,54),(37,49,39,51),
          (47,49,48,50),(53,36,55,37))
    notice(p,25,21,"２０号道路　西边是算木镇。过了北桥，沿着溪流往北走，就到算木牧场。")
    notice(p,39,20,"东面关卡通往立涌市。南边那片颜色深的草丛里，常有两只宝可梦一起出现。")
    notice(p,35,49,"河湾营地　秋天的落叶盖满林间小路时，常有人来这里对战。")
    neighbors(p,{(31,5):("桥边的大叔","小溪从两座桥下流过。学会冲浪后，顺着水流往南就能找到洞口。")})
    p.linking([(0,22),(26,22),(27,14),(24,5),(14,5),(14,0),(0,0),(15,10),(17,2),
               (27,26),(29,14),(33,5),(33,21),(40,21),(40,11),(42,7),(56,10),(34,29),(49,18)])
    p.linking([(22,27),(23,30),(27,36)])
    p.linking([(33,45),(34,50),(25,60),(44,53),(47,53),(48,58),(35,58)])
    p.sail((20,21),(16,22),(16,19),(21,15),(21,5),(21,0),(16,27),(17,36),
           (21,43),(20,52),(13,55),(9,55),(9,54),(20,52),(31,43),(33,45))
    p.sail((51,36),(48,35),(33,37),(39,34),(49,29),(53,21))


@each([],["windmill_home","trail_hut"])
def mill_homes(p):
    mill=p.id.endswith("_home")
    if mill:
        theme=PALETTES[5]
        pieces=[("stove",1,2,2),("books",4,2,3),("bed",12,2),("leaf",14,2),
                ("tea",3,5,3),("sofa",9,7,3),("tea",10,5,2),("leaf",14,8)]
        person=(4,4,"磨坊主人",24,"旧风车还在转。太阳一照，叶片的影子就会扫过西边那块紫色的花田。","down")
        notes=[(4,2,"一本磨得起了毛边的记事簿。最后一行写着，送去牧场的干草已经在羊圈北边码好了。"),
               (1,2,"炉里烘着刚磨好面粉做的面包。闻起来有一股麦香。")]
        checks=[(1,3),(5,3),(8,4),(13,5),(12,7)]
    else:
        theme=PALETTES[4]
        pieces=[("books",1,2,3),("leaf",4,2),("chart",6,2,4),("work",12,2,3),
                ("sofa",1,7,3),("tea",2,5,2),("leaf",13,7),("tea",10,6,2)]
        person=(10,4,"巡林员",28,"出门向西，沿阿戴克家东边的林道一直往北，穿过树洞就是誓约之林。","left")
        notes=[(7,2,"地图上用蓝色的线画出了溪流。从牧场的南门下水，钻过两座桥就能去西南边的洞穴。"),
               (13,2,"一叠手绘的路标草图。往东去立涌市，往北去牧场。")]
        checks=[(2,3),(7,3),(13,3),(12,6),(5,6)]
    x,y,name,gfx,line,facing=person
    p.npcs.append({"at":[x,y],"name":name,"street_resident":True,"local_id":"mill_local",
                   "unova_gfx":gfx,"facing":facing,"lines":[line]})
    init(p,(7,8),(0,0,16,11),cells(1,2,14,8)|cells(6,9,8,9),wall=footprints(pieces))
    p.linking([(7,8),*checks])
    for note in notes:exhibit(p,*note)
    def inside(pic):
        d=trim_room(pic,1,2,14,8,theme,windows=[(8 if mill else 10,2)])
        carpet(d,(6,5,8,8),theme,1)
        carpet(d,(9,4,12,7) if mill else (1,4,4,7),theme,0)
        furnish(d,theme,pieces)
        from .home_studies import farmhouse
        farmhouse(d,p.data["unova_zone_id"])
        doormat(d,6,9,3,theme)
    p.depth.append(inside)


def hillside(p):
    from .districts import support
    # The narrow slot at x=31 was a dead strip behind the northeast
    # forest. Connect the two real seam rows to the same signed branch.
    reopen(p,(13,8,24,10),(13,11,15,15),(14,16,15,24),
              (22,4,23,8),(24,6,27,9),(26,3,28,8),(27,1,29,3),
              (28,0,31,1),(24,8,29,9),(19,5,20,8),(19,4,20,5))
    support(p,cells(31,2,31,11))
    reopen(p,(28,8,29,14),(28,13,30,15),(30,12,31,13))
    p.lane(1,(28,8),(28,11),(29,12),(29,14),(31,14),(31,15))
    p.bed("iris",(28,13,28,15),(30,12,31,12))
    p.linking([(27,8),(31,15)])
    mask=patch(p,(7,0,31,14),(22,15,31,15),(29,16,31,18))
    mark(mask,False,(19,0,22,1),(23,0,24,1),(18,0,18,1))
    wood=mask&p.fixed
    p.underlay[mask]=True
    p.land[wood]="fern"
    p.land[mask&p.dry]="lawn"
    grove_edge(p,wood)
    p.lane(2,(21,8),(27,8),(27,2),(29,0),(31,0))
    p.lane(2,(20,8),(20,3),(21,3))
    p.bed("iris",(19,5,19,7),(24,7,25,7),(26,3,26,5))
    p.bed("mix",(22,4,23,6),(13,9,13,13),(15,12,15,15))
    rail(p,"fence",(16,10,20,10),(23,10,25,10))
    notice(p,23,7,"北边是誓约之林。沿东侧小路绕过树丛，能抄近路去算木牧场。")
    p.arrow(21,2,"up")
    def hollow(pic):
        d=ImageDraw.Draw(pic)
        d.rounded_rectangle((21*16-1,20,22*16+3,39),7,fill="#283538",outline="#29382a",width=2)
        d.rectangle((21*16,31,22*16+1,37),fill="#253232")
        for j in (0,4):
            d.line((339,41+j,344,37+j,349,41+j),fill="#ffedc5",width=2)
    p.depth.append(hollow)
    p.linking([(14,8),(21,3),(27,8),(31,0),(31,1)])
    retire(p,"street_farmhouse","street_workroom")
    for x,target,model in [(18,"windmill_home","mill"),(24,"trail_hut","forest")]:
        y=20
        if (x,y)not in p.ports:
            p.warps.append(passage((x,y),target,(7,8),arrival_from=[7,9],facing="up"))
            p.ports.add((x,y))
            p.reserved.add((x,y))
        reopen(p,(x-1,20,x+1,21))
        shop(p,model,x,y)
        p.linking([(17,23),(x,21)])
    p.lane(2,(21,23),(21,22),(24,22))
    p.bed("rose",(22,20,22,21),(26,20,26,21))
    p.paving((16,19,26,22))



LEAVES={"b2_19","b2_20","b2_ranch","b2_b2_zone_445","b2_floccesy","b2_b2_zone_614"}


def autumn(p,ground):
    """Trees shade the verges and bank. The footprints, including dark
    grass, ledge lips and both bridge elevations, are season independent."""
    from .boulevard import color_codes
    source=ground
    if p.id=="b2_floccesy":
        source=sprite(p.art["scene"][0]).copy()
        source.alpha_composite(ground)
    palette=color_codes(source)
    pixels=np.zeros((p.h*16,p.w*16,4),np.uint8)
    canopy=ndimage.binary_dilation(p.fixed)&~(p.wet|p.encounters)
    mask=np.repeat(np.repeat(canopy,16,axis=1),16,axis=0)
    for shades,target in [
        ("395200","6c4426"),("398b31","ac5937"),("83c562","e59b3f"),("b4ff83","ffdc71"),
        ("244c36","513439"),("28734c","954340"),("58ab70","cf5a36"),("90d673","fca54c"),
        ("18a46a","b36937"),("397e54","975343"),("3a9744","cc7635"),
        ("89d57c 69c56c 5dd02e","f5b154"),("313939","503837")]:
        idx=mask&np.isin(palette,[int(col,16) for col in shades.split()])
        pixels[idx]=list(bytes.fromhex(target))+[255]
    from .windbreaks import season
    season(palette,pixels,"autumn")
    pic=Image.fromarray(pixels)
    d=ImageDraw.Draw(pic)
    edge=p.dry&~p.encounters&ndimage.binary_dilation(p.fixed,iterations=2)&~p.paths
    for x,y in sorted(coords(edge)-p.reserved-p.cover-set(p.accents)):
        if speckle(x,y,p.salt)%5:continue
        for a in range(2+speckle(y,x)%3):
            u=x*16+2+speckle(a,x,y)%11
            v=y*16+4+speckle(y,a,x)%10
            d.line((u-2,v,u+1,v),fill="#91613d")
            d.line((u-1,v-1,u+1,v-2),fill="#ffc353" if a%2 else "#dd693a",width=2)
    return pic

def tack(p):
    """Keep a gate behind the hay cart so a player entering the yard can
    turn either west toward the flock or north to the lodge."""
    from .districts import support
    from .habitation import exhibit
    support(p,cells(33,50,35,51))
    support(p,cells(39,51,40,51))
    rail(p,"fence",(34,55,38,55))
    p.lane(1,(44,52),(42,52),(40,53),(37,53),(36,52),(34,52))
    p.lane(1,(40,46),(40,41),(39,40))
    p.bed("mix",(37,54,41,54),(42,43,42,44),(9,41,10,41),(17,52,18,52))
    p.bed("iris",(34,40,35,41),(18,44,20,44),(12,38,13,38),(47,48,48,48),(51,39,52,40))
    exhibit(p,34,51,"草料车上夹着一张巡场图。往北是休息室，西边隔着两道木栏的是羊圈。")
    def load(pic):
        d=ImageDraw.Draw(pic)
        u,v=34*16+8,51*16+8
        d.ellipse((u-23,v-10,u+22,v+6),fill="#578658")
        d.line((u-18,v-5,u+18,v-5),fill=INK,width=3)
        d.rectangle((u-22,v-23,u+21,v-4),fill=WOOD,outline=INK)
        for j in (-22,-18,-14):
            d.line((u-21,v+j,u+20,v+j),fill=OAK,width=2)
        for j in (-17,-4,10):
            d.rounded_rectangle((u+j-4,v-24,u+j+10,v-11),3,fill=HONEY,outline=WOOD)
            d.line((u+j,v-23,u+j,v-12),fill=OAK,width=2)
            d.line((u+j+6,v-23,u+j+6,v-12),fill=WOOD)
            d.line((u+j-2,v-20,u+j+8,v-20),fill="#ffdb7d")
        for t in (-11,-7):
            d.rectangle((u-22,v+t,u+21,v+t+3),fill=OAK,outline=WOOD)
        for j in (-15,14):
            x=u+j
            d.ellipse((x-6,v-7,x+6,v+5),fill=WOOD,outline=INK)
            d.line((x-4,v-1,x+4,v-1),fill=HONEY)
            d.line((x,v-5,x,v+3),fill=HONEY)
            d.rectangle((x-1,v-2,x+1,v),fill=INK)
        bale(d,39,51,2)
        for x,y in ((17,53),(16,53),(13,54),(11,54),(10,55),(9,55),
                    (10,39),(11,39),(13,43),(14,44),(22,53),(23,53),(45,43),(46,43)):
            if p.encounters[y,x] or p.fixed[y,x] or (x,y) in p.reserved:continue
            a=x*16+3+speckle(x,y)%6
            b=y*16+5+speckle(x+1,y)%7
            c="#b48b5e" if p.road[y,x] else "#608e5e"
            for t,j in ((0,0),(7,3)):
                d.polygon([(a+t,b+j),(a+t+1,b-3+j),(a+t+2,b+j)],fill=c)
                d.line((a+t+4,b-2+j,a+t+4,b+j),fill=c)
    p.depth.append(load)
