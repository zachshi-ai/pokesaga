"""Front doors, working yards and pedestrian approaches for two hillside cities."""
from PIL import Image, ImageDraw
from .bungalows import FOLDER,EDGE,IVORY,GOLD,ROOFS,POST,window,draw as home,uri
from .urban import block
from .districts import retire,row,fixture,reopen,support,local,notice,rail
from .plan import cells
from .tiles import speckle,sprite,surface

def warehouse(w,h,roof,door=0,sheet=False):
    # Repeated trusses, recessed loading doors and masonry pilasters tie
    # the row together. Only the accessible conversions have a street door.
    im=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(im)
    line,dark,mid,light,high=ROOFS[roof]
    trim="#634754"
    tan,lit,shade=("#b86d53","#dc9b71","#964d49") if not sheet else ("#cca072","#efd197","#a06a57")
    y=h-34
    d.rounded_rectangle((1,h-10,w-1,h-1),3,fill=(48,42,53,88))
    d.rectangle((2,y,w-3,h-4),fill=tan,outline=trim)
    for v in range(y+1,h-5,4):
        d.line((3,v,w-4,v),fill=shade)
        for x in range(4+v%8,w-4,8):
            d.line((x,v-2,x,v),fill=shade)
            if speckle(x,v,w)%5==1:d.line((x+1,v-2,x+3,v-2),fill=lit)
    for x in (2,w-8):
        d.rectangle((x,y,x+5,h-5),fill=shade,outline=trim)
        for v in range(h-8,y,-6):
            d.rectangle((x+1,v-2,x+4,v),fill=lit)
    d.rectangle((2,h-8,w-3,h-3),fill="#897078",outline=trim)
    d.line((3,h-7,w-4,h-7),fill="#d1b496")
    # Corrugated barrel roof with two small glazed roof lights.
    top=6
    d.polygon([(0,y+3),(1,top+9),(5,top),(w-6,top),(w-2,top+9),(w-1,y+3)],fill=mid,outline=line)
    for x in range(6,w-6,5):
        d.line((x,top+1,x,y-3),fill=dark)
        d.line((x+1,top+2,x+1,y-5),fill=light)
    for v,col in [(top+2,high),(top+7,light),(y-6,light),(y-5,line),(y-3,dark),(y,high),(y+1,dark)]:
        x=5 if v<y-6 else 2
        d.line((x,v,w-1-x,v),fill=col,width=2 if col==dark else 1)
    d.rectangle((4,top-2,w-5,top+1),fill=light,outline=line)
    for cx in range(16,w-8,29):
        d.rectangle((cx-7,top+6,cx+7,top+13),fill=dark,outline=line)
        for x in (cx-5,cx+1):
            d.rectangle((x,top+7,x+4,top+11),fill="#6595ab")
            d.line((x+1,top+9,x+3,top+7),fill="#cff2df")
    for x in range(14,w-11,18):
        if door and abs(door-x)<18:continue
        window(im,x-5,y+11,11,12)
        d.line((x-5,y+9,x+5,y+9),fill=IVORY)
        d.line((x-4,y+8,x+4,y+8),fill=trim)
    if door:
        u=door;v=h-4
        d.rectangle((u-10,v-23,u+10,v),fill="#65424b",outline=EDGE)
        d.rectangle((u-8,v-20,u+8,v-1),fill="#263346",outline=POST)
        d.rectangle((u-7,v-19,u+6,v-4),fill=dark)
        d.rectangle((u-5,v-17,u+4,v-11),fill="#94c4c6",outline=line)
        d.line((u-4,v-16,u+3,v-16),fill="#ccedde")
        d.rectangle((u+3,v-8,u+5,v-7),fill=GOLD)
        d.rectangle((u-12,v-25,u+12,v-20),fill=line,outline=trim)
        for x in range(u-11,u+10,4):d.rectangle((x,v-24,x+3,v-21),fill=IVORY if (x-u)%8==1 else light)
        d.line((u-9,v,u+9,v),fill="#f3d09a",width=2)
    return im


def campus():
    im=block(112,88,"cream",doors=[56],clock=True,vents=False)
    d=ImageDraw.Draw(im)
    for x in (18,87):
        d.rectangle((x,39,x+7,61),fill="#377e7e",outline=EDGE)
        d.rectangle((x+1,41,x+6,44),fill="#87c5ae")
        d.polygon([(x,62),(x+3,59),(x+7,62)],fill="#e5ceb4")
        d.rectangle((x+2,49,x+5,54),fill=IVORY)
        d.line((x+3,49,x+3,53),fill=POST)
    return im


def create():
    for name,w,h,c,x,t in [
            ("pottery",80,73,"rust",40,False),("workroom",80,74,"teal",40,True),
            ("painter",80,76,"slate",40,False),("store",80,71,"rye",40,False),
            ("house",80,74,"rust",40,True),("closed",64,71,"slate",0,False),
            ("weave",80,79,"aqua",40,False),("loft",64,75,"teal",0,True)]:
        warehouse(w,h,c,x,t).save(FOLDER/("goods_"+name+".png"))
    campus().save(FOLDER/"aspertia_academy.png")
    stile=Image.new("RGBA",(40,48))
    d=ImageDraw.Draw(stile)
    d.rectangle((3,5,37,47),fill="#ad8365",outline=POST)
    d.rectangle((10,12,30,47),fill="#735040",outline=EDGE)
    d.rectangle((13,17,26,47),fill="#263449")
    d.rectangle((14,30,25,35),fill="#568298")
    d.rectangle((15,31,24,32),fill="#abe6da")
    for v in range(6,24,4):
        d.rectangle((1,v,38,v+3),fill="#876256",outline="#5f4550")
        d.line((3,v+1,37,v+1),fill="#c2946a")
    d.rectangle((0,23,39,27),fill="#ecc78d",outline=POST)
    d.line((9,46,30,46),fill="#ebcf92")
    stile.save(FOLDER/"goods_steps.png")


def face(p,x,y,name):
    rows=[p.art["p"],p.props]
    for group in rows:
        target=next(i for i,r in enumerate(group)if r[1:3]==[x,y])
        path=uri(name)
        w,h=sprite(path).size
        group[target]=[path,x,y,[w//2,h]]


def goods(p):
    # Three external stair towers keep the same pair of landings. The
    # metal steps stop right at their existing raised threshold.
    for x,y,name in [(13,20,"house"),(18,20,"store"),(21,17,"steps"),(43,17,"steps"),
            (52,5,"steps"),(49,8,"weave"),(55,8,"closed"),(36,20,"closed"),(40,20,"pottery"),
            (50,20,"painter"),(55,20,"loft"),(11,5,"closed"),(15,5,"loft")]:
        face(p,x,y,"goods_"+name)
    face(p,16,7,"town_lane_coffee")
    # Align the coffee terrace with its own door, not the building behind it.
    # Its outdoor tables sit between the old low fence and the sidewalk.
    reopen(p,(13,7,13,9),(9,9,13,9),(8,10,12,11),(18,9,25,10),(24,8,25,9),
             (21,21,25,21),(43,21,47,21),(48,9,51,10),(53,9,56,10))
    # Canal of grass at the east side of each stair instead of one stray
    # tile from the underlying scene.
    p.paving((9,6,17,11),(18,10,26,12),(28,8,44,10),(47,4,58,12),(10,16,57,23))
    p.box("lawn",(6,6,13,12),(18,10,22,12),(22,16,22,21),(44,16,44,21),
          (7,16,11,21),(56,13,57,14),(57,16,57,21))
    p.lane(2,(9,10),(16,10))
    p.lane(2,(11,10),(11,7))
    p.bed("rose",(9,7,9,9),(13,8,13,9),(18,11,20,11),(22,17,22,20),(44,17,44,20))
    p.bed("mix",(10,16,11,20),(57,17,57,20))
    p.square("sandstone",(47,9,56,11),(11,21,20,21),(35,21,42,21),(48,21,56,21))
    rail(p,"white",(27,20,27,20),(31,20,32,20),(53,8,53,8))
    # Furnish the former loading apron, without taking space from the
    # raised staircase landings, the tracks or their east/west walkways.
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for x,y in ((21,18),(43,18),(52,6)):
            u=x*16;v=y*16
            for j in range(12):
                a=v+j*4
                d.rectangle((u-1,a,u+16,a+3),fill="#997963" if j%2 else "#ae8366")
                d.line((u-1,a,u+16,a),fill="#ffe5ae")
                d.line((u-1,a+3,u+16,a+3),fill="#6d524d")
            for b in (u-3,u+16):
                d.rectangle((b,v,b+2,v+45),fill="#caaf87",outline="#684c48")
                for i in (0,22,44):d.rectangle((b-1,v+i,b+3,v+i+3),fill="#ffd797",outline="#7b5344")
        # Keep the existing rails. Tie the ends of the service lane
        # into the same coping up to the east gate.
        d.line((160,383,941,383),fill="#86665d")
        d.line((160,382,941,382),fill="#f7dfa8")
    p.depth.append(paint)


def rail_square(p):
    # Stop the apron at the actual goods line. The furniture below is
    # already anchored to the street, outside the rail bed.
    p.paving((9,6,17,11),(18,10,27,11),(18,16,30,21),(41,16,48,21),(31,6,41,9))
    p.box("lawn",(9,6,13,9),(18,10,25,11),(22,16,22,20),(44,16,44,20),
          (10,16,11,20),(56,16,57,20))
    p.box("sandstone",(14,6,17,11),(24,10,31,11),(41,10,55,11))
    p.box("quay",(31,5,41,9))
    p.lane(2,(16,9),(16,12))
    p.lane(2,(11,10),(11,8))
    p.square("sandstone",(48,9,56,9))
    from .skyway import seat
    seat(p,11,7,"靠在椅背上，能听见杯子碰到托盘的声音。")
    # The goods loft occupies the old bench. Recess the seat into the
    # verge beyond the end of the building, facing the open pavement.
    reopen(p,(57,21,60,21))
    p.box("sandstone",(57,20,60,21))
    p.square("promenade",(57,21,60,21))
    seat(p,59,20,"从这里能一直望到东侧关口。")
    p.linking([(55,22),(58,21),(60,21),(62,22)])
    p.bed("iris",(18,10,22,10),(10,17,11,20))
    p.bed("rose",(22,16,22,19),(44,16,44,19))


def mirror(p):
    for x,y,kind in [(7,33,"aspertia_academy"),(11,45,"town_lane_balcony"),(27,18,"town_forest"),
                     (6,56,"town_forest"),(15,56,"town_lane_farm")]:
        face(p,x,y,kind)
    for x,y in [(16,45),(27,29)]:
        for group in (p.art["p"],p.props):
            for r in group[:]:
                if r[1:3]==[x,y]:
                    if group is p.art["p"]:p.art.setdefault("street_replaced",[]).append(r)
                    group.remove(r)


def avenue(p):
    mirror(p)
    # Move the unsupported upper parcels into planted courtyards.
    reopen(p,(5,35,9,36),(13,35,18,36),(19,32,19,37),(24,33,28,35),
             (4,46,9,46),(13,46,17,46),(8,51,13,51),(11,57,14,58),
             (23,20,27,22),(14,19,17,22),(24,18,24,19),(29,19,29,19))
    p.paving((4,32,10,38),(13,32,25,38),(18,6,24,19),(15,19,29,23),
             (4,39,23,50),(4,51,18,60),(23,16,29,20),(23,29,29,35),
             (19,51,22,56),(15,24,18,31))
    # The old freestanding office had no door. Its plot now serves as
    # a small stepped reading garden on the way to the lookout.
    reopen(p,(24,26,29,31),(16,40,18,45),(9,39,17,39),(9,42,9,45),(14,42,16,45))
    support(p,cells(10,43,13,45)|cells(24,16,28,18))
    p.box("lawn",(24,26,29,30),(15,24,18,31),(9,39,18,45))
    p.paving((24,24,29,35),(10,40,18,45))
    from .skyway import seat
    seat(p,27,27,"这里能看到去展望台的石阶。先沿路往北，再往西上坡。")
    seat(p,16,41,"操场的口令声一直传到这里。")
    p.lane(2,(27,32),(27,28))
    p.lane(2,(17,47),(17,42))
    p.bed("rose",(14,42,15,45),(15,40,16,40),(24,26,25,28),(29,26,29,28))
    p.bed("iris",(24,29,25,30),(29,29,29,30),(10,39,13,39),(9,42,9,44))
    fixture(p,"tree",13,41)
    fixture(p,"tree",19,41)
    rail(p,"white",(26,25,29,25),(9,39,13,39))
    rail(p,"white",(15,30,18,30))


def boulevard(p):
    p.box("lawn",(9,39,18,45),(4,50,8,55),(14,50,18,55),(24,24,29,30),(15,24,18,31),
          (19,9,19,14),(24,15,29,19),(23,36,26,41))
    p.box("pavers",(4,34,18,36),(4,45,9,46),(14,46,18,46),(19,15,22,20))
    p.square("quay",(5,34,9,35),(13,35,18,35))
    p.square("promenade",(5,36,21,38),(19,31,22,39),(19,19,22,23),(19,47,22,49))
    p.bed("mix",(24,37,25,40),(19,10,19,13),(14,40,14,44))
    p.bed("iris",(9,39,9,41),(15,26,16,29),(14,51,17,52))
    p.paving((5,51,8,54),(14,51,18,52))
    p.bed("rose",(5,51,8,52),(25,19,26,19),(28,19,29,19))


def banks(p):
    from .trailers import streams
    from .skyway import seat
    # A strip of the next mesh was walkable behind the forest. Close it,
    # together with the isolated slivers that lay behind tall scenery.
    for rect in [(25,0,25,6),(4,28,10,28),(12,40,12,40),(12,63,17,63)]:
        support(p,cells(*rect))
    reopen(p,(18,26,19,28),(19,51,21,51),(19,57,21,57),(19,58,19,58),(23,7,24,15),
             (25,13,29,15),(25,7,25,12),(4,35,4,35))
    # The garden is a scenic alternative between home and school. Do
    # not extend the promenade to the other bank. It still needs Surf.
    p.lane(2,(21,49),(21,54),(20,55),(20,57),(17,58),(15,58))
    p.paving((19,50,22,57),(13,57,19,61),(28,60,29,63),(18,6,24,15),
             (24,11,29,16),(19,26,24,30),(19,42,23,45))
    p.box("lawn",(19,52,22,56),(28,60,29,63),(19,7,19,14),(23,7,29,15),(15,24,18,30))
    p.square("promenade",(18,58,19,58),(17,59,18,60))
    p.square("trail",(28,61,29,62))
    p.bed("mix",(19,52,19,54),(28,60,29,60),(23,8,23,13),(26,13,28,13))
    p.bed("iris",(16,26,16,28),(28,63,29,63),(16,61,17,61))
    p.paving((23,7,25,13),(16,24,18,29))
    p.lane(2,(20,27),(17,27))
    p.lane(2,(21,14),(27,14))
    seat(p,17,25,"沿北面的阶梯上展望台。那儿可以看到很远的地方。")
    seat(p,27,12,"再往北就出城了。家人常在这里等旅行的孩子回来。")
    p.bed("rose",(15,27,16,28),(26,12,29,12),(26,15,29,15))
    p.square("promenade",(20,6,22,8))
    p.box("pavers",(18,6,19,7),(23,6,24,7))
    p.box("lawn",(24,35,25,36))
    p.bed("iris",(24,35,25,36))
    rail(p,"white",(22,52,22,56))
    p.linking([(15,58),(18,59),(20,56),(21,48),(21,28),(17,27),(21,14),(27,14)])
    p.sail((18,60),(23,61),(28,61))
    p.box("lawn",(23,57,24,58),(24,59,28,59),(27,60,27,60),(27,63,27,63))
    p.paving((23,58,23,58),(24,59,26,59),(27,60,27,60),(27,63,27,63))
    streams(p)
    def reeds(pic):
        d=ImageDraw.Draw(pic)
        for a,b in ((23,58),(26,59),(27,60),(27,63)):
            for t in (3,7,12):
                u,v=a*16+t,b*16+13
                d.ellipse((u-4,v-3,u+3,v+1),fill="#41875b")
                d.line((u,v,u-3,v-6,u,v-3,u+3,v-7),fill="#5a9854",width=2)
                d.line((u,v-2,u-1,v-9),fill="#b6d352")
                d.line((u-2,v-10,u-2,v-7),fill="#a36446",width=2)
                d.point((u-2,v-10),fill=GOLD)
    p.depth.append(reeds)
